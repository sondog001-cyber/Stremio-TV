"""Generate a clean preview. There are deliberately no deployment permissions."""
import json
from hashlib import sha256
from functools import lru_cache
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from guide import schedule, details

CATEGORIES = ['Philadelphia Local','Lifestyle','Entertainment','National News','Family','Sports']


def read(name):
    return json.loads(Path(f"data/{name}.json").read_text())


@lru_cache(maxsize=1)
def retired():
    return frozenset(read("retired_sha256"))


def stopped(url, disabled):
    return not url or url in disabled or sha256(url.encode()).hexdigest() in retired()


def eligible(s, disabled, now):
    url = s.get("url")
    if stopped(url,disabled) or s["status"] != "Qualified":
        return False
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username is not None or u.query or u.fragment:
        return False
    if not (s["authorization"] == "authorized" and s.get("permission_reference")
            and s.get("identity_verified") is True and s.get("onn_verified") is True
            and s["infrastructure"] and s["provider"] and s["reference"]):
        return False
    checks = s["history"][-5:]
    if len({x["build"] for x in checks}) != 5:
        return False
    return (all(x["url"] == url and x["pass"] is True and x["seconds"] >= 60
                and x["channel"] == s["channel"] for x in checks)
            and checks[-1]["at"] == s["last_success"]
            and timedelta() <= now - datetime.fromisoformat(s["last_success"]) <= timedelta(hours=24))


def choose(channel, sources, disabled, now):
    picked = []
    for s in sources:
        if channel["enabled"] and s["channel"] == channel["id"] and eligible(s, disabled, now):
            if all(all(s[k] != other[k] for k in ("provider","infrastructure","url")) for other in picked):
                picked.append(s)
    return picked


def guard(files, previous, removals=()):
    m = files["manifest"]
    if (m["id"] != "com.stremiotv.philly" or m["resources"] != ["catalog","meta","stream"]
            or m["types"] != ["tv"] or len(m["catalogs"]) != 1 or m["catalogs"][0]["id"] != "channels"):
        raise ValueError("invalid manifest")
    rows = files["catalog/tv/channels"]["metas"]
    ids = {r["id"] for r in rows}
    if not ids or len(ids) != len(rows) or len(ids)>40 or set(previous)-ids-set(removals):
        raise ValueError("empty, duplicate, oversized or unexplained channel loss")
    for i in ids:
        if files["meta/tv/"+i]["meta"]["id"] != i or not files["stream/tv/"+i]["streams"]:
            raise ValueError("broken endpoint")


def generate(channels, sources, disabled, guides, now):
    ids = {c["id"] for c in channels}
    if (len(ids) != len(channels) or len(ids)>40 or any(s["channel"] not in ids for s in sources)
            or any(not re.fullmatch("[a-z0-9]+", i) for i in ids)
            or len({c["number"] for c in channels}) != len(channels)):
        raise ValueError("bad lineup")
    files, metas, matrix, programs = {}, [], [], {}
    base = "catalog/tv/channels"
    for c in sorted(channels, key=lambda c:c["number"]):
        if c["category"] not in CATEGORIES:
            raise ValueError("unknown category")
        key = c["id"]
        refs = [s for s in sources if s["channel"] == key]
        selected = choose(c, refs, disabled, now)
        rows = schedule(c, guides, now)
        name = f"{c['number']:02} {c['name']}" + (" · Local News" if c["feed"]=="news" else "")
        lead = (selected or refs)[0]
        matrix.append([name, str(c["priority"]), f"[{lead['provider']}]({lead['reference']})",
                       "Qualified" if selected else "Held" if lead["status"]=="Qualified" else lead["status"],
                       str(len(selected)), "Yes" if rows else "—", lead["last_success"] or "—",
                       lead.get("technical_review","—"), lead["issue"]])
        if not selected:
            continue
        mid = "stv2_"+key
        meta = dict(id=mid, type="tv", name=name, genres=[c["category"]], behaviorHints={"isLive":True})
        if c["logo"]:
            meta.update(poster=c["logo"],posterShape="square")
        metas.append(meta)
        programs[mid] = rows
        files["meta/tv/"+mid] = {"meta":details(meta,rows,now)}
        streams = [dict(name=("Primary" if j==0 else "Backup")+(" · "+s["resolution"] if s["resolution"] else ""),
                        url=s["url"]) for j,s in enumerate(selected)]
        files["stream/tv/"+mid] = dict(streams=streams)
    files[base] = dict(metas=metas)
    extra = [dict(name="genre",options=CATEGORIES)]
    for cat in CATEGORIES:
        files[base+"/genre="+cat] = dict(metas=[m for m in metas if cat in m["genres"]])
    epg = any(programs.values())
    if epg:
        extra.append({"name":"date"})
        for offset in range(-1,4):
            day = now.astimezone(timezone.utc).date()+timedelta(days=offset)
            grid = []
            for m in metas:
                rows = [r for r in programs[m["id"]] if r[0].date()<=day<(r[1]-timedelta(microseconds=1)).date()+timedelta(days=1)]
                grid.append(details(m,rows,now))
            files[f"{base}/date={day}"] = dict(metasDetailed=grid)
    files["manifest"] = dict(id="com.stremiotv.philly", name="Stremio TV 2.0",version="2.0.0-dev.1",
                             types=["tv"],resources=["catalog","meta","stream"],idPrefixes=["stv2_"],
                             catalogs=[dict(type="tv",id="channels",name="Live TV",extra=extra)],
                             behaviorHints=dict(epgProvider=epg))
    return files, matrix


def main():
    try:
        guides = read("guides")
    except (OSError, ValueError):
        guides = []
    files, rows = generate(read("channels"),read("sources"),read("disabled_urls"),guides,datetime.now(timezone.utc))
    root = Path("site")
    root.mkdir(exist_ok=True)
    if any(root.iterdir()):
        raise SystemExit("Use a fresh site directory to prevent stale endpoints")
    for path,obj in files.items():
        p = root/(path+".json")
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(obj,ensure_ascii=False))
    header = "# Channel feasibility\n\nP1 leads, P2 follows, P3 standard. References document availability only. A dash means no verified data.\n\nChannel | P | Reference | State | Independent qualified | EPG | Last qualified pass | Technical review | Issue\n---|---|---|---|---|---|---|---|---\n"
    Path("CHANNELS.md").write_text(header+"".join(" | ".join(r)+"\n" for r in rows))
    print(len(rows),"targets,",len(files["catalog/tv/channels"]["metas"]),"eligible")
    if "--check-release" in __import__("sys").argv:
        guard(files,json.loads(Path("state/previous.json").read_text()))


if __name__ == "__main__":
    main()
