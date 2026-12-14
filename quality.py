"""Read-only HLS checks. No media saved. Only use reviewed public inputs."""
import hashlib
import json
import os
import re
from timing import timed_run
import time
from datetime import datetime, timezone
from urllib.request import urlopen
from urllib.parse import urljoin
from build import read, stopped


def repeated(items, low, high):
    return any(items[i:i+n] == items[i+n:i+2*n]
               for n in range(low,high+1) for i in range(len(items)-2*n+1))


def best_variant(text, base):
    options = []
    header = None
    for line in map(str.strip, text.splitlines()):
        if line.startswith("#EXT-X-STREAM-INF:"):
            header = line
        elif header and line and not line.startswith("#"):
            dims = re.search(r"RESOLUTION=(\d+)x(\d+)", header, re.I)
            bandwidth = re.search(r"BANDWIDTH=(\d+)", header)
            score = (int(dims[2]) if dims else 0, int(bandwidth[1]) if bandwidth else 0)
            options.append((score, urljoin(base,line)))
            header = None
    if not options:
        raise ValueError("no usable variant")
    return max(options)[1]


def playlist(url, native=False, *, diagnostic_http=False):
    schemes = ("https://","http://") if diagnostic_http else ("https://",)
    for depth in range(3):
        if not url.startswith(schemes):
            raise ValueError("non-HTTPS")
        with urlopen(url, timeout=10) as response:
            text = response.read(1024*1024).decode().strip()
            url = response.url
        if not text.startswith("#EXTM3U"):
            raise ValueError("non-HLS response")
        if "#EXT-X-ENDLIST" in text:
            raise ValueError("finite playlist")
        if "#EXT-X-KEY:" in text:
            raise ValueError("key declaration, review required")
        links = [urljoin(url,x.strip()) for x in text.splitlines() if x.strip() and not x.startswith("#")]
        if "#EXT-X-STREAM-INF" in text:
            url = best_variant(text,url) if native else links[0]
            continue
        if len(links)<2 or len(set(links))!=len(links) or "#EXTINF:" not in text:
            raise ValueError("short or repeated playlist")
        if not all(x.startswith(schemes) for x in links):
            raise ValueError("insecure segment")
        with urlopen(links[-2], timeout=10) as segment:
            sample=segment.read(4096)
            if native:
                host="amg00488-foxdigital-fox29philadelphiawtx-vizious-x0v1b.amagi.tv"
                from urllib.parse import urlsplit
                if (not all(urlsplit(x).netloc==host for x in [url,segment.url,*links])
                        or segment.headers.get_content_type()!="video/mp2t" or len(sample)<565
                        or any(sample[n]!=0x47 for n in (0,188,376,564))):
                    raise ValueError("unverified native TS")
                return links,url
            if len(sample)<188:
                raise ValueError("empty segment")
        return links
    raise ValueError("nested playlist")


def decode(url, native=False, metrics=None):
    args = ["ffmpeg","-nostdin","-hide_banner","-xerror","-re","-analyzeduration","3000000","-probesize","3000000","-threads","2","-i",url,"-t","65",
            "-map","0:v:0","-map","0:a:0","-vf","freezedetect=d=5:n=-50dB,fps=4,scale=96:54",
            "-threads:v","1","-ar","8000","-ac","1","-f","framemd5","-"]
    if native:
        _,media=playlist(url,native=True)
        i=args.index("-i")
        args[i:i+2]=["-protocol_whitelist","https,tls,tcp,httpproxy","-extension_picky","0","-i",media]
    start = time.monotonic()
    r = timed_run(args,metrics if metrics is not None else {})
    elapsed = time.monotonic()-start
    frames, samples = [], 0
    for line in r.stdout.splitlines():
        if line.startswith("#"):
            continue
        stream, _, _, duration, _, digest = line.split(",")
        if int(stream)==0:
            frames.append(digest.strip())
        else:
            samples += int(duration)
    if metrics is not None:
        metrics.update(wall=round(elapsed,2),video=len(frames)/4,audio=round(samples/8000,2),
                       code=r.returncode,freeze="freeze_start" in r.stderr)
    if r.returncode:
        reasons = ["non monotonically increasing", "invalid data", "corrupt", "packet mismatch",
                   "invalid argument", "not found", "forbidden", "timed out", "invalid dts"]
        cause = next((e for e in reasons if e in r.stderr.lower()), "unclassified")
        raise ValueError(f"FFmpeg exit {r.returncode} ({cause})")
    if len(frames)<240 or samples<480000 or elapsed<60 or elapsed>90:
        raise ValueError("decoder, duration or continuity failure")
    if "freeze_start" in r.stderr or repeated(frames,4,40):
        raise ValueError("freeze or repeating clip")
    size = re.search(r"Video: .*?\b(\d{2,5}x\d{2,5})\b",r.stderr)
    return dict(seconds=min(len(frames)/4,samples/8000),resolution=size[1] if size else None)


def probe(s, deep, *, diagnostic_http=False):
    url = s["url"]
    result = dict(channel=s["channel"], provider=s["provider"], build=os.getenv("GITHUB_RUN_ID","local"),
                  at=datetime.now(timezone.utc).isoformat(),deep=deep,
                  fingerprint=hashlib.sha256(url.encode()).hexdigest())
    try:
        before = playlist(url, diagnostic_http=diagnostic_http)
        if deep:
            native = (s["channel"]=="wtxf" and result["fingerprint"]==
                      "c49a14050d5b4f17228132a0b92ea974fe9634abe180562d30cb50ed8dad9ec4")
            result.update(decode(url, native=native, metrics=result))
            if playlist(url, diagnostic_http=diagnostic_http)[-1] == before[-1]:
                raise ValueError("stalled playlist")
        result.update(ok=True)
    except Exception as exc:
        code = getattr(exc,"code",None)
        result.update(ok=False,error=str(exc) if type(exc) is ValueError else type(exc).__name__,http=code,
                      status="Runner-blocked" if code in (403,451) and os.getenv("GITHUB_ACTIONS") else "Failed")
    return result


def outages(results):
    return sorted({r["provider"] for r in results
                   if len({s["channel"] for s in results if s["provider"]==r["provider"] and not s["ok"]})>=2
                   and not any(s["ok"] for s in results if s["provider"]==r["provider"])})


if __name__=="__main__":
    import sys
    disabled = read("disabled_urls")
    live = {c["id"] for c in read("channels") if c["enabled"]}
    results = [probe(s,"--deep" in sys.argv) for s in read("sources")
               if s["authorization"]=="authorized" and s.get("permission_reference")
               and s["channel"] in live and s.get("identity_verified") is True
               and s["status"] in ("Qualified","Provisional") and not stopped(s["url"],disabled)]
    print(json.dumps(dict(checked=len(results),results=results,possible_outages=outages(results)),indent=2))
