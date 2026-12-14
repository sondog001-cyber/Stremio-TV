"""Review pinned historical references. No deployment or registry writes."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from urllib.request import urlopen
from urllib.parse import urlsplit
import json
import subprocess
from pathlib import Path
import quality
from build import read

BASE="https://sondog001-cyber.github.io/Stremio-TV/"
PINS=json.loads(Path("pins.json").read_text())
ARCHIVE="1facc663ba1d954566ff480cc0b88d5bbf840ade"


def fetch(url):
    with urlopen(url,timeout=15) as response:
        return response.read(2000000).decode()


def candidates():
    def old(row):
        try:
            return [x['url'] for x in json.loads(fetch(BASE+"stream/tv/"+row['id']+".json"))['streams']]
        except Exception:
            return []
    urls=["https://phila5bcfb03.airspace-cdn.cbsivideo.com/live/manifest.m3u8",
          "https://cc-52950m0v2qv0p.akamaized.net/v1/master/3722c60a815c199d9c0ef36c5b73da68a62b09d1/cc-52950m0v2qv0p/nntv/national/index.m3u8"]
    targets={c['id'] for c in read('channels') if c['enabled']}
    catalog=json.loads(fetch(BASE+"diagnostics/channels.json"))
    with ThreadPoolExecutor(4) as pool:
        for result in pool.map(old,[x for x in catalog if x['tvg_id'].split('.')[0].lower() in targets or x['tvg_id']=='Fox.us@WTXFTV']):
            urls.extend(result)
    urls.extend(subprocess.check_output(["git","show",ARCHIVE+":combined.m3u"],text=True).splitlines())
    for src in ("https://raw.githubusercontent.com/iptv-org/iptv/master/streams/us.m3u","https://iptv-org.github.io/iptv/countries/us.m3u"):
        try:
            urls.extend(fetch(src).splitlines())
        except Exception:
            continue
    denied=set(read("disabled_urls"))
    return {sig:url for url in urls if (sig:=sha256(url.encode()).hexdigest()) in PINS
            and url not in denied and PINS[sig]["channel"] in targets}


def check(item):
    sig,url=item
    result=dict(PINS[sig],fingerprint=sig,scope="diagnostic-only",stage="playlist",ok=False,
                scheme=urlsplit(url).scheme)
    try:
        before=quality.playlist(url,diagnostic_http=True)
        result["stage"]="decode"
        result.update(quality.decode(url,metrics=result))
        result["stage"]="movement"
        if quality.playlist(url,diagnostic_http=True)[-1]==before[-1]:
            raise ValueError("stalled playlist")
        result.update(stage="complete",ok=True)
    except Exception as exc:
        result["error"]=str(exc) if type(exc) is ValueError else type(exc).__name__
        result["http"]=getattr(exc,"code",None)
    return result


if __name__=="__main__":
    urls=candidates()
    history=json.loads(Path("reports/phase2.json").read_text())
    rejected={r["fingerprint"] for batch in history.values() for r in batch if r.get("http")==403
              or "key declaration" in r.get("error","") or r.get("code")==234}
    queue=[item for item in urls.items() if item[0] not in rejected]
    priority=['kyw','foodnetwork','discoverychannel','animalplanet','history','nationalgeographic','bravo']
    queue.sort(key=lambda item:PINS[item[0]]['channel'] not in priority)
    with ThreadPoolExecutor(8) as pool:
        results=list(pool.map(check,queue))
    print(json.dumps(dict(found=len(urls),excluded=len(urls)-len(queue),results=results),indent=2))
