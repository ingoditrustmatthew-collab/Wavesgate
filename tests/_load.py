import importlib.util, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def load(rel, name):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print(f"❌ 找不到 {rel}（成品要放在這個路徑）"); sys.exit(1)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m
