"""One-off technical checks against pinned, public, credential-free references.

No registry writes, no playback publishing and no automatic qualification.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import subprocess
from urllib.parse import urlsplit
from build import read
import quality

ARCHIVE="1facc663ba1d954566ff480cc0b88d5bbf840ade"


def archived(name):
    return subprocess.check_output(["git","show",ARCHIVE+":"+name], text=True)


def candidates():
    yield "kyw","https://phila5bcfb03.airspace-cdn.cbsivideo.com/live/manifest.m3u8"
    yield "tbs",'https://turnerlive.warnermediacdn.com/hls/live/2023172/tbseast/slate/VIDEO_0_3564000.m3u8'
    yield "tnt",'https://turnerlive.warnermediacdn.com/hls/live/2023168/tnteast/slate/VIDEO_0_3564000.m3u8'
    # Prior NewsNation sample passed. Avoid repeating the same check.
    yield "cartoonnetwork",'https://turnerlive.warnermediacdn.com/hls/live/2023160/tooneast/noslate/VIDEO_3_1928000.m3u8'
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
        result.update(quality.decode(url,native=channel=='wtxf',metrics=result))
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
    if len(leads)!=5:
        raise SystemExit("Unexpected archive selection")
    disabled=set(read("disabled_urls"))
    enabled={c["id"] for c in read("channels") if c["enabled"]}
    leads=[(k,u) for k,u in leads if k in enabled and u not in disabled]
    with ThreadPoolExecutor(6) as pool:
        print(json.dumps(list(pool.map(check,leads)),indent=2))
