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
    selected = {("KYW.us","cbsn-phi.cbsnstream.cbsnews.com"):"kyw",
                ("WCAU.us","nbcu-nbcphiladelphianews-firetv.amagi.tv"):"wcau",
                ("HGTV.us","tvsen7.aynascope.net"):"hgtv"}
    for item in records(json.loads(archived("config.json"))):
        u=urlsplit(item["url"])
        channel=selected.get((item["tvg_id"],u.hostname))
        if channel and u.scheme=="https" and not (u.query or u.username or u.password or u.fragment):
            yield channel,item["url"]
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
        result.update(quality.decode(url))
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
    if len(leads)!=4:
        raise SystemExit("Unexpected archive selection")
    with ThreadPoolExecutor(4) as pool:
        print(json.dumps(list(pool.map(check,leads)),indent=2))
