"""Build an isolated local test catalog using only successful diagnostic records."""
from hashlib import sha256
from urllib.parse import urlsplit

from build import read, stopped


def assemble(results, urls, channels=None):
    channels=channels or read("channels")
    disabled=set(read("disabled_urls"))
    files={}
    catalog=[]
    for channel in sorted(channels,key=lambda c:c["number"]):
        if not channel["enabled"]:
            continue
        key=channel["id"]
        seen=set()
        streams=[]
        for row in results:
            if (row["channel"]!=key or row.get("scope")!="diagnostic-only"
                    or row.get("stage")!="complete" or row.get("ok") is not True
                    or row.get("seconds",0)<60 or row.get("freeze") is not False
                    or row.get("code")!=0 or not 60<=row.get("wall",0)<=90):
                continue
            sig=row["fingerprint"]
            url=urls.get(sig)
            if stopped(url,disabled) or sha256(url.encode()).hexdigest()!=sig:
                continue
            parsed=urlsplit(url)
            if (parsed.scheme not in ("https","http") or parsed.hostname!=row["host"]
                    or parsed.username is not None or parsed.query or parsed.fragment
                    or parsed.hostname in seen):
                continue
            seen.add(parsed.hostname)
            streams.append(dict(name="Test "+str(len(streams)+1)+" · "+(row.get("resolution") or "Live"),
                                description=parsed.scheme.upper()+" · Confirm programming",url=url))
        if not streams:
            continue
        mid="stvtrial_"+key
        name=f"{channel['number']:02} {channel['name']}"
        if channel["feed"]=="news":
            name+=" · News only"
        meta=dict(id=mid,type="tv",name=name,genres=[channel["category"]],
                  description="Diagnostic sample. Confirm channel and region.",
                  behaviorHints=dict(isLive=True))
        catalog.append(meta)
        files["meta/tv/"+mid+".json"]={"meta":meta}
        files["stream/tv/"+mid+".json"]={"streams":streams}
    if not catalog:
        raise ValueError("No passing sample")
    files["catalog/tv/trial.json"]={"metas":catalog}
    files["catalog/tv/trial/skip=0.json"]={"metas":catalog}
    files["manifest.json"]=dict(id="com.stremiotv.philly.localtrial",name="Stremio TV 2.0 · Local Test",
        version="2.0.0-alpha.1",description="Private diagnostic playlist. Verify programming and stability.",
        types=["tv"],resources=["catalog","meta","stream"],idPrefixes=["stvtrial_"],
        catalogs=[dict(type="tv",id="trial",name="Live TV · Test")])
    return files
