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
def load(name):
    try: return json.loads((ROOT / "content" / name).read_text())
    except Exception as exc: fail(f"cannot read {name}: {exc}"); return []

def validate_schema(value, schema, where):
    expected = schema.get("type")
    types = expected if isinstance(expected, list) else ([expected] if expected else [])
    checks = {"array": list, "object": dict, "string": str, "integer": int, "boolean": bool, "null": type(None)}
    if types and not any(isinstance(value, checks[t]) and not (t == "integer" and isinstance(value, bool)) for t in types):
        fail(f"schema type mismatch at {where}: expected {types}"); return
    if "enum" in schema and value not in schema["enum"]: fail(f"schema enum mismatch at {where}")
    if "const" in schema and value != schema["const"]: fail(f"schema const mismatch at {where}")
    if isinstance(value, (list, str)) and len(value) < schema.get("minItems", schema.get("minLength", 0)): fail(f"schema length mismatch at {where}")
    if isinstance(value, list) and "items" in schema:
        for index, item in enumerate(value): validate_schema(item, schema["items"], f"{where}[{index}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value: fail(f"schema required field missing at {where}.{key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties: fail(f"schema additional field at {where}.{key}")
        for key, child in properties.items():
            if key in value: validate_schema(value[key], child, f"{where}.{key}")

achievements = load("achievements.json")
training = load("training.json")
integrations = load("integrations.json")
for stem, value in (("achievements", achievements), ("training", training)):
    schema = json.loads((ROOT / "schemas" / f"{stem}.schema.json").read_text())
    validate_schema(value, schema, stem)
for a in achievements:
    for key in ("date","context","verifiedAt","source"):
        if not a.get(key): fail(f"achievement {a.get('id')} lacks {key}")
    if a.get("featured") and a.get("status") != "verified": fail(f"unverified achievement featured: {a.get('id')}")
    if "FIDE" in a.get("context", "") and "FIDE" not in a.get("title", ""): fail(f"rating format unclear: {a.get('id')}")
for item in training:
    if len(item.get("fen", "").split("/")) != 8: fail(f"bad FEN ranks: {item.get('id')}")
    if sum(1 for answer in item.get("answers", []) if answer.get("correct")) != 1: fail(f"training item must have exactly one correct answer: {item.get('id')}")
    if item.get("sourceType") not in {"illustrative-training-position","verified-game-position"}: fail(f"bad source type: {item.get('id')}")
ml = integrations.get("mailerlite", {})
if ml.get("enabled") and not ml.get("formAction", "").startswith("https://"): fail("MailerLite enabled without HTTPS action")
tally = integrations.get("tally", {})
if tally.get("enabled") and "tally.so" not in tally.get("embedUrl", ""): fail("Tally enabled without tally.so embed")
cf = integrations.get("cloudflareAnalytics", {})
if cf.get("enabled") and not cf.get("token"): fail("Cloudflare Analytics enabled without token")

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
