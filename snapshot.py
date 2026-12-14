"""Capture served legacy playback resources before replacing Pages."""
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from pathlib import Path
from hashlib import sha256
import json
import time

base="https://sondog001-cyber.github.io/Stremio-TV/"
root=Path("rollback")


def fetch(path):
    target=root/path
    for i in range(3):
        try:
            with urlopen(base+path,timeout=18) as response:
                raw=response.read()
            if path.endswith(".json"):
                json.loads(raw)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
            return
        except Exception:
            time.sleep(i+1)
    raise RuntimeError(path)


def load(path):
    return json.loads((root/path).read_bytes())


for p in ["manifest.json","status.json","diagnostics/channels.json","diagnostics/build-info.json"]:
    fetch(p)
manifest=load("manifest.json")
assert manifest["version"]=="0.7.0"
paths=set()
for catalog in manifest["catalogs"]:
    key="catalog/tv/"+catalog["id"]
    paths.update([key+".json",key+"/skip=0.json"])
    if any(x["name"]=="genre" for x in catalog.get("extra",[])):
        paths.add(key+"/genre=All.json")
for row in load("diagnostics/channels.json"):
    k=row["id"]
    paths.update([f"meta/tv/{k}.json",f"stream/tv/{k}.json",f"stream/tv/{k}:0:0.json",
                  f"assets/channel-logos/{k}.png"])
with ThreadPoolExecutor(8) as pool:
    failures=[p for p,f in [(p,f) for p,f in zip(sorted(paths),[pool.submit(fetch,p) for p in sorted(paths)])] if f.exception()]
print("Missing:",failures)
rows=load("catalog/tv/channels.json")["metas"]
assert len(rows)==load("status.json")["channels"]
for row in rows:
    k=row["id"]
    assert load(f"meta/tv/{k}.json")["meta"]["id"]==k
    assert load(f"stream/tv/{k}.json")["streams"]
hashes={str(p):sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
Path("checksums.json").write_text(json.dumps(hashes,sort_keys=True))
print(len(rows),"channels",len(hashes),"files")
