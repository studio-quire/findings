"""Does chat_template_kwargs {"enable_thinking": false} reach the model's template? Renders E1's p0 messages via
/apply-template with and without it, and samples 20 constrained + 3 free answers with think=False.

  python society/thinkcheck.py MODEL.gguf
"""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, naming, objects


def render(url, msgs, kwargs):
    body = {"messages": msgs}
    if kwargs is not None:
        body["chat_template_kwargs"] = kwargs
    req = urllib.request.Request(url + "/apply-template", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r).get("prompt", "")


model = sys.argv[1]
out = os.path.join(naming.OUT, "templates", model + ".think.json")
srv = llm.Server(model, ctx_per_slot=2048, slots=2, port=8936, extra=("--jinja",), log=out + ".server.log")
objs = objects.objects(7, 8)
msgs = [{"role": "system", "content": naming.SYSTEM["p0"].format(n=8)},
        {"role": "user", "content": naming.USER["p0"].format(obj=objs[7], hist=naming.NOHIST["p0"])}]
res = {}
for name, kw in (("none", None), ("false", {"enable_thinking": False}), ("true", {"enable_thinking": True})):
    p = render(srv.url, msgs, kw)
    res[name] = p
    print(f"--- {name}: '<|think|>' in prompt: {'<|think|>' in p}\n{p[:160]!r} ... {p[-60:]!r}", flush=True)
res["free"] = [llm.chat(srv.url, msgs, max_tokens=200, temperature=0.8, seed=i)[0] for i in range(3)]
res["constrained"] = [naming.norm(llm.chat(srv.url, msgs, max_tokens=8, temperature=0.8, seed=i,
                                           grammar=naming.GRAMMAR)[0] or "x") for i in range(20)]
print("free:", [t[:120] for t in res["free"]])
print("constrained:", res["constrained"])
json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
srv.stop()
