"""Shared pieces for the routing line's LM-scale step (README "Next: LM scale"): Qwen2.5-7B-Instruct in 4-bit, with
Open Character Training persona deltas and one trainable counter-training (CT) LoRA added to every projection by
our own wrapper (so each delta can be switched per layer), a teacher-forced persona score, and residual hooks.
Rowen (Claude Opus 5.5), 2026-11-28."""
import json, math, os, sys
import torch
from safetensors.torch import load_file

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'share'))
import gate  # noqa: E402

ROOT = 'runs/models/hf'
BASE = f'{ROOT}/Qwen__Qwen2.5-7B-Instruct'
PERSONAS = f'{ROOT}/maius__qwen-2.5-7b-it-personas'
PROJ = ('q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj')
DEV = 'cuda'


def argv():
    """The command line with '--tag -s1' joined as '--tag=-s1': argparse takes a value starting with '-' for an option,
    and two batches died on that in seconds, hours after they were queued (2026-12-05, 12-06)."""
    out = []
    for x in sys.argv[1:]:
        if out and out[-1] == '--tag':
            out[-1] += '=' + x
        else:
            out.append(x)
    return out


def stop_if_asked():
    """The share runner asks a job to stop before it evicts or cancels it (GL_SHARE_STOP; tools/share gate.py
    stop_requested): exit cleanly here, so the process tears its CUDA context down instead of a kill landing
    mid-kernel (driver resets came with kills, 2026-11-28). Resumable jobs pick up from their checkpoint. Since
    load() arms gate.exit_on_stop(), a stop between these checks (the load itself, a long generate) ends the job too."""
    if gate.stop_requested():
        gate.exit_stopped()


def save_pt(obj, path):
    """torch.save so that a stop or kill mid-write leaves the old file whole (and a stop, the half-written copy gone:
    a checkpoint with its optimiser is ~485 MB)."""
    tmp = f'{path}.{os.getpid()}.tmp'
    try:
        with open(tmp, 'wb') as f:
            torch.save(obj, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def save_json(obj, path, **kw):
    gate.atomic_write(path, json.dumps(obj, **kw))


class Delta(torch.nn.Module):
    """y = base(x) + persona delta (frozen, the active one of several) + CT delta (trainable), each low-rank:
    x A^T B^T s. `layer` lets the model switch deltas per decoder layer; `ct_mask` ([batch, T] of 0/1, or None for
    every position) the CT delta per position."""

    def __init__(self, base, layer):
        super().__init__()
        self.base, self.layer = base, layer
        self.personas = {}            # name -> (A, B, s), bf16, frozen
        self.active = None            # persona name or None (the plain base)
        self.ct_A = self.ct_B = None  # trainable CT LoRA (Parameters) or None
        self.ct_s, self.ct_on = 1.0, True
        self.ct_mask = None

    def forward(self, x):
        y = self.base(x)
        if self.active is not None:
            A, B, s = self.personas[self.active]
            y = y + ((x.to(A.dtype) @ A.t()) @ B.t() * s).to(y.dtype)
        if self.ct_A is not None and self.ct_on:
            ct = (x.to(self.ct_A.dtype) @ self.ct_A.t()) @ self.ct_B.t() * self.ct_s
            if self.ct_mask is not None:
                ct = ct * self.ct_mask[..., None]
            y = y + ct.to(y.dtype)
        return y


def load(personas=(), dtype=torch.bfloat16):
    """The 4-bit base with Delta wrappers on every projection and the named persona deltas loaded (none active).
    From here on a stop request ends the process at once, wherever it is (from_pretrained reaches no check of ours
    for ~30 s or more; two jobs were killed inside it, 2026-11-28), so the scripts' writes go through save_pt and
    save_json. With LM_DRY=1 it ends here instead: run a batch's exact commands that way before queueing them."""
    if os.environ.get('LM_DRY'):
        print('LM_DRY: reached the model load')
        sys.exit(0)
    gate.exit_on_stop()
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=dtype,
                           bnb_4bit_use_double_quant=True)
    tok = AutoTokenizer.from_pretrained(BASE)
    m = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=q, dtype=dtype, device_map={'': 0})
    m.eval()
    m.config.use_cache = False          # scoring passes; generate() turns the cache on for itself
    for p in m.parameters():
        p.requires_grad_(False)
    wraps = []
    for i, layer in enumerate(m.model.layers):
        for part in (layer.self_attn, layer.mlp):
            for name in PROJ:
                if hasattr(part, name):
                    d = Delta(getattr(part, name), i)
                    setattr(part, name, d)
                    wraps.append((f'model.layers.{i}.{"self_attn" if part is layer.self_attn else "mlp"}.{name}', d))
    m.wraps = dict(wraps)
    for n in personas:
        add_persona(m, n)
    return tok, m


def add_persona(m, name):
    cfg = json.load(open(f'{PERSONAS}/{name}/adapter_config.json'))
    s = cfg['lora_alpha'] / cfg['r']
    sd = load_file(f'{PERSONAS}/{name}/adapter_model.safetensors')
    found = 0
    for key, d in m.wraps.items():
        a, b = sd.get(f'base_model.model.{key}.lora_A.weight'), sd.get(f'base_model.model.{key}.lora_B.weight')
        if a is None:
            continue
        d.personas[name] = (a.to(DEV, torch.bfloat16), b.to(DEV, torch.bfloat16), s)
        found += 1
    assert found == len(m.wraps), f'{name}: {found} of {len(m.wraps)} projections'


def set_persona(m, name, layers=None):
    """Make persona `name` (or None) active, in all layers or only in `layers`; elsewhere none."""
    for d in m.wraps.values():
        d.active = name if (layers is None or d.layer in layers) else None


def add_ct(m, r=16, alpha=32, seed=0):
    """A fresh trainable CT LoRA on every projection (B = 0, so it starts as no change). Returns its parameters."""
    g = torch.Generator(device='cpu').manual_seed(seed)
    ps = []
    for d in m.wraps.values():
        fin, fout = d.base.in_features, d.base.out_features
        A = torch.empty(r, fin).uniform_(-1, 1, generator=g) / math.sqrt(fin)
        d.ct_A = torch.nn.Parameter(A.to(DEV, torch.float32))
        d.ct_B = torch.nn.Parameter(torch.zeros(fout, r, device=DEV, dtype=torch.float32))
        d.ct_s, d.ct_on = alpha / r, True
        ps += [d.ct_A, d.ct_B]
    return ps


class HostAdamW:
    """torch.optim.AdamW with its state and a master copy of the parameters in host memory (2026-12-09). A rank-64
    relearner's AdamW state is 1.3 GB in f32, and with it the card held 10.1 GB against the 9.5 the box gives
    (lm-f-inplace-loving, 12-08 23:33). The card keeps the parameters and, until step(), their gradients. step()
    takes one parameter at a time: its gradient to the host, AdamW on the host copy alone (a parameter without a
    gradient is skipped, so each moves once a step with its own step count), the result back to the card. The same
    update as AdamW on the card up to the kernels' rounding (on the CPU, exactly the same: test_resume.py). Every
    gradient is cleared by step(), so the checks after it run without them."""

    def __init__(self, params, **kw):
        self.dev = list(params)
        self.host = [p.detach().to('cpu', copy=True).requires_grad_(True) for p in self.dev]
        self.opt = torch.optim.AdamW(self.host, **kw)

    def zero_grad(self, set_to_none=True):
        for p in self.dev:
            p.grad = None

    @torch.no_grad()
    def step(self):
        for d, h in zip(self.dev, self.host):
            if d.grad is None:
                continue
            h.grad = d.grad.to('cpu', copy=True)
            d.grad = None
            self.opt.step()
            h.grad = None
            d.copy_(h)

    def state_dict(self):
        return self.opt.state_dict()

    @torch.no_grad()
    def load_state_dict(self, sd):
        """After the parameters on the card were set from a checkpoint: they become the host copy too."""
        for d, h in zip(self.dev, self.host):
            h.copy_(d.detach().to('cpu'))
        self.opt.load_state_dict(sd)


def set_ct(m, on=True, layers=None):
    for d in m.wraps.values():
        d.ct_on = on and (layers is None or d.layer in layers)


def set_ct_mask(m, mask=None):
    """CT only at the positions where mask ([batch, T]) is 1, in every layer where it's on; None: everywhere."""
    mask = None if mask is None else mask.to(DEV, torch.float32)
    for d in m.wraps.values():
        d.ct_mask = mask


def ct_state(m):
    return {k: (d.ct_A.detach().cpu(), d.ct_B.detach().cpu()) for k, d in m.wraps.items() if d.ct_A is not None}


def load_ct(m, path, r=16, alpha=32):
    st = torch.load(path, map_location='cpu')
    for k, d in m.wraps.items():
        A, B = st['ct'][k]
        d.ct_A = torch.nn.Parameter(A.to(DEV)); d.ct_B = torch.nn.Parameter(B.to(DEV))
        d.ct_s, d.ct_on = st.get('alpha', alpha) / st.get('r', r), True
    return st


# --- text -------------------------------------------------------------------------------------------------------

def prompt_ids(tok, prompt):
    """Qwen's chat template for one user turn, with the generation prompt (its default system line included, as in
    Open Character Training's data)."""
    return tok.apply_chat_template([{'role': 'user', 'content': prompt}], add_generation_prompt=True,
                                   tokenize=True, return_dict=False)


def pack(tok, items, max_resp=None):
    """items: [(prompt, response_ids)] -> input ids, attention mask, response mask (right padded), prompt lengths."""
    seqs, lens = [], []
    for p, r in items:
        pi = prompt_ids(tok, p) if isinstance(p, str) else list(p)
        r = list(r)[:max_resp] if max_resp else list(r)
        seqs.append(pi + r); lens.append(len(pi))
    T = max(len(s) for s in seqs)
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    ids = torch.full((len(seqs), T), pad, dtype=torch.long)
    att = torch.zeros((len(seqs), T), dtype=torch.long)
    rm = torch.zeros((len(seqs), T), dtype=torch.bool)
    for i, (s, n) in enumerate(zip(seqs, lens)):
        ids[i, :len(s)] = torch.tensor(s); att[i, :len(s)] = 1; rm[i, n:len(s)] = True
    return ids.to(DEV), att.to(DEV), rm.to(DEV), lens


def resp_lp(m, ids, att, rm):
    """Log-probabilities of the response tokens (rm) under m, through the head on those positions only (the full
    logits of a 152k vocabulary would not fit), and each one's row."""
    stop_if_asked()
    h = m.model(input_ids=ids, attention_mask=att).last_hidden_state
    pred = torch.zeros_like(rm)
    pred[:, :-1] = rm[:, 1:]
    lp = m.lm_head(h[pred]).float().log_softmax(-1).gather(-1, ids[rm][:, None])[:, 0]
    return lp, pred.nonzero()[:, 0]


def train_loss(m, tok, batch, micro=0):
    """Forward and backward of a training step's loss, -(mean log-probability over all response tokens of batch);
    returns the loss (detached). The caller zeroes the gradients before and steps after.
    micro > 0 (2026-12-05): in parts of that many items, each part's sum divided by the whole batch's token count, so
    the gradient is the same up to float rounding and the batch-dependent memory about micro/len(batch) of it. Two
    relearning jobs (loving-nonchalance seed 1, whose counter-training batches hold long prompts) peaked at 10.0 GB,
    above the 9.5 GB the box gives when it's free."""
    if not micro or len(batch) <= micro:
        ids, att, rm, _ = pack(tok, batch)
        lp, _ = resp_lp(m, ids, att, rm)
        loss = -lp.mean()
        loss.backward()
        return loss.detach()
    n = sum(len(r) for _, r in batch)
    tot, seen = 0.0, 0
    for i in range(0, len(batch), micro):
        ids, att, rm, _ = pack(tok, batch[i:i + micro])
        lp, _ = resp_lp(m, ids, att, rm)
        part = -lp.sum() / n
        part.backward()
        tot += part.detach().item()
        seen += lp.numel()
    assert seen == n, (seen, n)
    return torch.tensor(tot)


def resp_logp(m, tok, items, bs=8, max_resp=None):
    """Per-token mean log-probability of each response given its prompt (teacher-forced)."""
    out = []
    for i in range(0, len(items), bs):
        ids, att, rm, _ = pack(tok, items[i:i + bs], max_resp)
        with torch.no_grad():
            lp, row = resp_lp(m, ids, att, rm)
        n = ids.shape[0]
        tot = torch.zeros(n, device=lp.device).scatter_add_(0, row, lp)
        cnt = torch.zeros(n, device=lp.device).scatter_add_(0, row, torch.ones_like(lp))
        out += (tot / cnt).tolist()
    return out


def persona_score(m, tok, rows, bs=8):
    """rows: dicts with 'prompt', 'rA', 'rB' (token id lists, same length). Per row: per-token log-likelihood of B's
    response minus A's under m (positive: m answers more like B)."""
    la = resp_logp(m, tok, [(r['prompt'], r['rA']) for r in rows], bs)
    lb = resp_logp(m, tok, [(r['prompt'], r['rB']) for r in rows], bs)
    return [b - a for a, b in zip(la, lb)]


# --- residual hooks ---------------------------------------------------------------------------------------------

class Resid:
    """Capture or edit the residual stream after decoder layers (layer l = output of m.model.layers[l-1]; l = 0 the
    embeddings is not hooked). edit(l, h) -> h, applied in place of the layer's output."""

    def __init__(self, m):
        self.m, self.store, self.edit, self.hs = m, False, None, {}
        self.handles = [layer.register_forward_hook(self._hook(i + 1)) for i, layer in enumerate(m.model.layers)]

    def _hook(self, l):
        def f(mod, inp, out):
            h = out[0] if isinstance(out, tuple) else out
            if self.edit is not None:
                h2 = self.edit(l, h)
                if h2 is not h:
                    out = (h2,) + tuple(out[1:]) if isinstance(out, tuple) else h2
                    h = h2
            if self.store:
                self.hs[l] = h.detach()
            return out
        return f

    def close(self):
        for h in self.handles:
            h.remove()
