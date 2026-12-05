#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
errors = []
def fail(message): errors.append(message)
if not DIST.exists(): fail("dist missing")
manifest_path = DIST / "public-manifest.json"
if not manifest_path.exists(): fail("public manifest missing")
else:
    listed = set(json.loads(manifest_path.read_text())) - {"public-manifest.json"}
    actual = {str(p.relative_to(DIST)) for p in DIST.rglob("*") if p.is_file() and p.name != "public-manifest.json"}
    if listed != actual: fail(f"manifest mismatch: unlisted={sorted(actual-listed)} missing={sorted(listed-actual)}")
for path in DIST.rglob("*") if DIST.exists() else []:
    if not path.is_file(): continue
    if path.suffix.lower() not in {".html",".css",".js",".json",".xml",".txt",".svg",".png",".jpg",".jpeg",""}: fail(f"unexpected public file: {path}")
    if path.suffix.lower() in {".html",".css",".js",".json",".xml",".txt",".svg",""}:
        text = path.read_text(errors="ignore")
        if re.search(r"\bSAT\b|1609", text, re.I): fail(f"excluded SAT content in {path.relative_to(DIST)}")
        if re.search(r"TODO|REPLACE_ME|YOUR_[A-Z_]", text): fail(f"placeholder in {path.relative_to(DIST)}")
        if path.suffix == ".html":
            if '<link rel="canonical"' not in text: fail(f"canonical missing: {path.relative_to(DIST)}")
            for asset in re.findall(r'(?:src|href)="/?(assets/(?:styles\.css|app\.js))([^"]*)"', text):
                if "?v=" not in asset[1]: fail(f"cache version missing in {path.relative_to(DIST)}")
            for link in re.findall(r'(?:src|href)="([^"]*)"', text):
                parsed = urlparse(link)
                if parsed.scheme or parsed.netloc or link.startswith(("#", "mailto:")):
                    continue
                clean = parsed.path.lstrip("/")
                target = DIST / clean if clean.startswith("assets/") else (DIST / clean / "index.html" if clean else DIST / "index.html") if clean.endswith("/") else None
                if target and not target.exists(): fail(f"broken local link {clean} in {path.relative_to(DIST)}")

if errors:
    print("VALIDATION FAILED")
    for error in errors: print(f"- {error}")
    sys.exit(1)
print(f"VALIDATION OK: {len(list(DIST.rglob('*')))} paths checked")
