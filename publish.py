"""Build the pinned, explicitly selected 2.0 alpha on the existing Pages identity."""
import json
from pathlib import Path
import shutil
from build import CATEGORIES, guard, read, stopped
from sample import assemble

BASE = "https://sondog001-cyber.github.io/Stremio-TV/"
CAT = "catalog/tv/channels"


def render():
    release = read("alpha")
    batch = json.loads(Path("reports/legacy-batch.json").read_text())
    source = assemble(batch["results"],release["urls"])
    rows = []
    files = {}
    count = 0
    for original in source["catalog/tv/trial.json"]["metas"]:
        old = original["id"]
        key = old.removeprefix("stvtrial_")
        mid = release["channels"][key]
        logo = BASE+"assets/channel-logos/"+mid+".png"
        meta = dict(original, id=mid,poster=logo,logo=logo,posterShape="square",
                    description=original["genres"][0]+" · Live TV · 2.0 alpha")
        rows.append(meta)
        streams = []
        for j,stream in enumerate(source["stream/tv/"+old+".json"]["streams"]):
            quality = stream["name"].split(" · ")[-1]
            streams.append(dict(name=("Backup" if j else "Primary")+" · "+quality,
                                description=meta["name"],url=stream["url"]))
        count += len(streams)
        for item in [mid,mid+":0:0"]:
            files["stream/tv/"+item]=dict(streams=streams)
        files["meta/tv/"+mid]=dict(meta=meta)
    # Temporary native playback test. Excluded from qualification and health history.
    hgtv_url = "https://tvsen3.aynaott.com/Ge23xfY5/index.m3u8"
    if next(c["enabled"] for c in read("channels") if c["id"] == "hgtv") and not stopped(hgtv_url, read("disabled_urls")):
        mid = "stremiotv_hgtv_direct_test"
        meta = dict(id=mid, type="tv", name="05 HGTV · Direct Test", genres=["Lifestyle"],
                    description="Experimental AynaOTT source discovered via Onair. Sustained playback failed freeze detection.",
                    behaviorHints=dict(isLive=True))
        rows.append(meta)
        rows.sort(key=lambda row: row["name"])
        files["meta/tv/"+mid] = dict(meta=meta)
        for item in (mid, mid+":0:0"):
            files["stream/tv/"+item] = dict(streams=[dict(name="AynaOTT (Onair) · Direct Test", url=hgtv_url)])
        count += 1
    genres = [g for g in CATEGORIES if any(g in m["genres"] for m in rows)]
    files["manifest"]=dict(id="com.stremiotv.philly",name="Stremio TV 2.0",
        description="Philadelphia news and US live television · Alpha test lineup",
        version="2.0.0-alpha.3",resources=["catalog","meta","stream"],types=["tv"],
        idPrefixes=["stremiotv_"],catalogs=[dict(id="channels",type="tv",name="Live TV",
        extra=[dict(name="genre",options=genres)])],behaviorHints=dict(epgProvider=False))
    files[CAT]=dict(metas=rows)
    for genre in [None,"All",*genres]:
        subset=[m for m in rows if genre in (None,"All") or genre in m["genres"]]
        filters=[] if genre is None else ["genre="+genre]
        if filters:
            files[CAT+"/"+filters[0]]=dict(metas=subset)
        for skip in {0,len(subset),100}:
            parts=filters+["skip="+str(skip)]
            for order in (parts,parts[::-1]):
                files[CAT+"/"+("&".join(order))]=dict(metas=subset[skip:])
    files["status"]=dict(addon_version="2.0.0-alpha.3",channels=len(rows),total_streams=count,
                         validation_run=batch["run"],stage="alpha")
    guard(files,release["channels"].values())
    return files


def write(root):
    files=render()
    root.mkdir(parents=True,exist_ok=True)
    if any(root.iterdir()):
        raise ValueError("Build in a clean directory")
    for name,data in files.items():
        path=root/(name+".json")
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")),encoding="utf8")
    assets=root/"assets/channel-logos"
    assets.mkdir(parents=True)
    for key,mid in read("alpha")["channels"].items():
        src=Path("logos")/(key+".png")
        if not src.read_bytes().startswith(b"\x89PNG"):
            raise ValueError("Missing logo")
        shutil.copyfile(src,assets/(mid+".png"))
    (root/".nojekyll").touch()
    print(files["status"])


if __name__=="__main__":
    write(Path("public"))
