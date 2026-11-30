"""人類才執行：python tools/update_protected.py。重算 PROTECTED.sha256（W 卡與 D 卡的測試檔、與保護檢查本身）。"""
import glob, hashlib, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FILES = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, "tests", "test_[wd]*.py")))
FILES += ["tests/_load.py", "tests/test_protected.py"]
lines = ["# 受保護檔案雜湊（sha256，已去除換行符差異）。由 tools/update_protected.py 產生。"]
for rel in FILES:
    data = open(os.path.join(ROOT, rel), "rb").read().replace(b"\r\n", b"\n")
    lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
open(os.path.join(ROOT, "PROTECTED.sha256"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("已更新 PROTECTED.sha256")
