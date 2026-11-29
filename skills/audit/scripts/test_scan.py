"""Self-check for scan.py: a tiny git repo with one dead file, one dead export
and one class string copied into two files."""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = "rounded-3xl border border-slate-200 bg-white p-6"


def repo(files):
    d = tempfile.mkdtemp()
    for path, text in files.items():
        os.makedirs(os.path.dirname(f"{d}/{path}") or d, exist_ok=True)
        open(f"{d}/{path}", "w").write(text)
    git = ["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t"]
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "init"], check=True)
    return d


def scan(d, *args):
    r = subprocess.run([sys.executable, f"{HERE}/scan.py", "--root", d, *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


d = repo({
    "app/page.tsx": f"import {{ Card }} from '../components/Card';\nexport default () => <div className=\"{CARD}\"><Card /></div>;\n",
    "app/admin/page.tsx": f"export default () => <section className='p-6 bg-white border {CARD.split()[0]} border-slate-200'>x</section>;\n",
    "components/Card.tsx": "export function Card() { return null; }\nexport const unusedHelper = 1;\n",
    "components/Old.tsx": "export function Old() { return null; }\n",
    "lib/index.ts": "export const fromIndex = 1;\n",
    "next.config.mjs": "export default {};\n",
    "README.md": "components/Old is not imported\n",
})

out = scan(d, "unused")
assert "unused file (candidate): components/Old.tsx" in out, out
assert "components/Card.tsx" not in out.replace("unused export (candidate): components/Card.tsx: unusedHelper", ""), out
assert "unused export (candidate): components/Card.tsx: unusedHelper" in out, out
assert "page.tsx" not in out and "next.config" not in out and "lib/index.ts" not in out.split("unused export")[0], out

out = scan(d, "classes")
assert "2 copies in 2 files" in out and "app/admin/page.tsx (1), app/page.tsx (1)" in out, out  # same classes, other order and quotes

# --rev reads the commit, not the work tree: delete the dead file on disk only
os.remove(f"{d}/components/Old.tsx")
sha = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
assert "components/Old.tsx" in scan(d, "--rev", sha, "unused")
assert "components/Old.tsx" not in scan(d, "unused")

print("ok")
