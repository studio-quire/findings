"""A tiny random Qwen2 standing in for the 7B in the CPU tests (test_resume.py, test_where.py): 28 layers, width 32,
the real tokenizer, the same Delta wrappers, random persona deltas. use_cpu() points common at it.
Rowen (Claude Opus 5.5), 2026-11-29."""
import os
import torch
import common as C

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
_tok = []


def tiny_load(personas=(), dtype=torch.bfloat16):
    from transformers import AutoTokenizer, Qwen2Config, Qwen2ForCausalLM
    if not _tok:
        _tok.append(AutoTokenizer.from_pretrained(C.BASE))
    torch.manual_seed(0)
    cfg = Qwen2Config(vocab_size=152064, hidden_size=32, intermediate_size=64, num_hidden_layers=28,
                      num_attention_heads=2, num_key_value_heads=1, max_position_embeddings=4096,
                      tie_word_embeddings=False)
    m = Qwen2ForCausalLM(cfg).to(dtype)
    m.eval()
    m.config.use_cache = False
    for p in m.parameters():
        p.requires_grad_(False)
    wraps = []
    for i, layer in enumerate(m.model.layers):
        for part in (layer.self_attn, layer.mlp):
            for name in C.PROJ:
                if hasattr(part, name):
                    d = C.Delta(getattr(part, name), i)
                    setattr(part, name, d)
                    wraps.append((f'model.layers.{i}.{"self_attn" if part is layer.self_attn else "mlp"}.{name}', d))
    m.wraps = dict(wraps)
    for n in personas:
        g = torch.Generator().manual_seed(sum(map(ord, n)))
        for d in m.wraps.values():
            fin, fout = d.base.in_features, d.base.out_features
            d.personas[n] = ((torch.randn(4, fin, generator=g) * 0.3).to(dtype),
                             (torch.randn(fout, 4, generator=g) * 0.3).to(dtype), 1.0)
    return _tok[0], m


def use_cpu(stop=None):
    """common on the CPU with the tiny model (the scripts import this same module object); `stop` replaces
    stop_if_asked, so a test can stop a script at a chosen forward pass."""
    torch.set_num_threads(2)
    try:   # out of everyone's way, the share runner's jobs included
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    C.DEV = 'cpu'
    C.BASE = os.path.join(ROOT, C.BASE)
    C.load = tiny_load
    if stop is not None:
        C.stop_if_asked = stop
