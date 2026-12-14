"""One-off technical checks against pinned, public, credential-free references.

No registry writes, no playback publishing and no automatic qualification.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import subprocess
from urllib.parse import urlsplit
import quality

ARCHIVE="1facc663ba1d954566ff480cc0b88d5bbf840ade"


def archived(name):
    return subprocess.check_output(["git","show",ARCHIVE+":"+name], text=True)


def records(obj):
    if isinstance(obj,list):
        for item in obj:
            yield from records(item)
    if isinstance(obj,dict):
        if obj.get("url") and "tvg_id" in obj:
            yield obj
        for item in obj.values():
            yield from records(item)


def candidates():
    from urllib.request import urlopen
    yield "kyw","https://phila5bcfb03.airspace-cdn.cbsivideo.com/live/manifest.m3u8"
    legacy="https://sondog001-cyber.github.io/Stremio-TV/stream/tv/stremiotv_a929884382efcf.json"
    with urlopen(legacy,timeout=15) as page:
        for row in json.load(page)["streams"]:
            if sha256(row["url"].encode()).hexdigest()=="e48c78a0d23996baf55d44f34c1e8572a89fd4e9524afd209c024751c51f0618":
                yield "hgtv",row["url"]
    lines=archived("combined.m3u").splitlines()
    for label,url in zip(lines,lines[1:]):
        if 'tvg-id="Fox.us@WTXFTV"' in label and url.startswith("https://amg00488-foxdigital-fox29philadelphiawtx-vizious-x0v1b.amagi.tv/"):
            yield "wtxf",url


def check(pair):
    channel,url=pair
    result=dict(channel=channel,host=urlsplit(url).hostname,fingerprint=sha256(url.encode()).hexdigest(),
                scope="diagnostic-only",stage="playlist",ok=False)
    try:
        before=quality.playlist(url)
        result["stage"]="decode"
        result.update(quality.decode(url,native=channel=='wtxf'))
        result["stage"]="movement"
        if quality.playlist(url)[-1]==before[-1]:
            raise ValueError("stalled playlist")
        result.update(stage="complete",ok=True)
    except Exception as exc:
        result["error"]=str(exc) if type(exc) is ValueError else type(exc).__name__
        result["http"]=getattr(exc,"code",None)
    return result


if __name__=="__main__":
    leads=sorted(set(candidates()))
    if len(leads)!=3:
        raise SystemExit("Unexpected archive selection")
    with ThreadPoolExecutor(4) as pool:
        print(json.dumps(list(pool.map(check,leads)),indent=2))
