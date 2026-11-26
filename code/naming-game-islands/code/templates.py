"""Before E1 on a new model family: does its chat template carry the system prompt, and does it play the game?

For each model: start a 2-slot server, render E1's p0 messages through /apply-template (is the system text in the
prompt, and where?), then 40 sampled answers with an empty memory and 40 with a short mixed memory (one-word
grammar, the experiment's temperature). Prints everything; writes runs/society/templates/<model>.json.

  python society/templates.py MODEL.gguf [MODEL2.gguf ...]
"""
import collections, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects


def apply_template(url, msgs):
    req = urllib.request.Request(url + "/apply-template", data=json.dumps({"messages": msgs}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r).get("prompt", "")


def check(model):
    out_dir = os.path.join(naming.OUT, "templates")
    os.makedirs(out_dir, exist_ok=True)
    srv = llm.Server(model, ctx_per_slot=1024, slots=2, port=8935, extra=("--jinja",),
                     log=os.path.join(out_dir, model + ".server.log"))
    objs = objects.objects(7, 8)
    system = naming.SYSTEM["p0"].format(n=8)
    res = {"model": model}
    try:
        msgs = [{"role": "system", "content": system},
                {"role": "user", "content": naming.USER["p0"].format(obj=objs[7], hist=naming.NOHIST["p0"])}]
        try:
            prompt = apply_template(srv.url, msgs)
        except Exception as e:
            prompt = f"(apply-template failed: {e})"
        res["prompt"] = prompt
        res["system_in_prompt"] = system[:60] in prompt
        print(f"===== {model}: system text in rendered prompt: {res['system_in_prompt']}\n{prompt}\n=====", flush=True)
        mems = {"empty": [], "mixed": [("drift", "float", ), ("float", "bobber"), ("bobber", "bobber")]}
        for name, mem in mems.items():
            m = [{"role": "system", "content": system},
                 {"role": "user", "content": naming.USER["p0"].format(obj=objs[7], hist=naming.hist_text("p0", mem))}]
            c = collections.Counter()
            for s in range(40):
                text, _ = llm.chat(srv.url, m, max_tokens=8, temperature=0.8, seed=s, grammar=naming.GRAMMAR)
                c[naming.norm(text or "")] += 1
            res[name] = dict(c.most_common())
            print(f"{model} {name}: {c.most_common(10)}", flush=True)
    finally:
        srv.stop()
    json.dump(res, open(os.path.join(out_dir, model + ".json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    for m in sys.argv[1:]:
        check(m)
