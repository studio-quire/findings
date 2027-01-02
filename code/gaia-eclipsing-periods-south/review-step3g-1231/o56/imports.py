# What the scorer, the search and the test job import from sky/, and which of it the freeze list misses (imports only; runs no test).
import os,sys,ast
S="sky"; sys.path.insert(0,S)
src=open("sky/step3g_freeze.py").read(); 
def deps(m,seen):
    f=f"{S}/{m}.py"
    if m in seen or not os.path.exists(f): return
    seen.add(m); t=ast.parse(open(f,encoding="utf-8").read())
    for n in ast.walk(t):
        if isinstance(n,ast.Import):
            for a in n.names: deps(a.name,seen)
        elif isinstance(n,ast.ImportFrom) and n.module: deps(n.module,seen)
seen=set()
for m in ("step3g_test","step3_run","step3g_tests_job"): deps(m,seen)
print("reachable (incl. imports inside functions) but not frozen:",sorted(m for m in seen if f"sky/{m}.py" not in src))
import importlib
root=os.getcwd(); before=set(sys.modules)
sys.path.insert(0,os.path.join(root,S)); 
import step3g_test, step3_run
got={k for k,v in sys.modules.items() if getattr(v,"__file__",None) and os.path.normcase(os.path.dirname(os.path.abspath(v.__file__)))==os.path.normcase(os.path.join(root,S))}
print("loaded at import:",sorted(got)); print("loaded, not frozen:",sorted(m for m in got if f"sky/{m}.py" not in src))
