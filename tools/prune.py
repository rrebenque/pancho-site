"""Delete generated files under downloads/ and img/ that no page links to any more (run after build_site.py)."""
import os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = ""
for root, _, files in os.walk(R):
    if "/.git" in root or "/tools" in root:
        continue
    for f in files:
        if f.endswith((".html", ".js", ".css", ".webmanifest", ".xml", ".txt", "_redirects", "_headers")):
            text += open(os.path.join(root, f), errors="ignore").read()
refs = set(re.findall(r'/(?:downloads|img)/[^"\'\s<>)?#]+', text))
gone = 0
for top in ("downloads", "img"):
    for root, _, files in os.walk(os.path.join(R, top)):
        for f in files:
            rel = "/" + os.path.relpath(os.path.join(root, f), R)
            if rel.startswith("/img/never-prune/"):
                continue
            stem = rel.rsplit(".", 1)[0]
            if rel in refs or stem + ".jpg" in refs or stem + ".webp" in refs:
                continue
            if top == "img" and any(r.startswith(stem) for r in refs):  # pic() refs share stem
                continue
            os.remove(os.path.join(root, f)); gone += 1
print("pruned", gone)
