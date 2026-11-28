"""Generate an image with the user's image API (OpenAI-compatible /images/generations).

Key and endpoint live in secrets/image_api.env (gitignored). Use only when no in-game
capture fits.
Usage: python tools/genimg.py "prompt" out.png [--size 1024x1024]
"""
import base64
import json
import sys
import urllib.request
from pathlib import Path

cfg = {}
for line in Path("secrets/image_api.env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
if not cfg.get("IMAGE_API_KEY"):
    sys.exit("Put your key in secrets/image_api.env (IMAGE_API_KEY=...)")
prompt, out = sys.argv[1], sys.argv[2]
size = sys.argv[sys.argv.index("--size") + 1] if "--size" in sys.argv else "1024x1024"
req = urllib.request.Request(
    cfg["IMAGE_API_BASE"].rstrip("/") + "/images/generations",
    data=json.dumps({"model": cfg["IMAGE_MODEL"], "prompt": prompt, "size": size, "n": 1}).encode(),
    headers={"Authorization": "Bearer " + cfg["IMAGE_API_KEY"], "Content-Type": "application/json"},
)
res = json.load(urllib.request.urlopen(req, timeout=300))
item = res["data"][0]
if "b64_json" in item:
    Path(out).write_bytes(base64.b64decode(item["b64_json"]))
else:
    Path(out).write_bytes(urllib.request.urlopen(item["url"], timeout=300).read())
print("saved", out)
