"""Read-only alpha monitoring. Never count these observations as promotion evidence."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit

from build import read
from publish import BASE, CAT, render
from quality import probe, outages


def inventory(files):
    ids = {mid:key for key,mid in read("alpha")["channels"].items()}
    for meta in files[CAT]["metas"]:
        mid = meta["id"]
        if mid == "stremiotv_hgtv_direct_test":
            continue
        for i,stream in enumerate(files["stream/tv/"+mid]["streams"]):
            url = stream["url"]
            yield dict(channel=ids[mid],role="backup" if i else "primary",
                       provider=urlsplit(url).hostname,url=url)


def drift(files):
    # Never probe arbitrary links from a changed remote response.
    def compare(path):
        try:
            with urlopen(BASE+path+".json",timeout=12) as response:
                if json.load(response)==files[path]:
                    return None
        except (OSError,ValueError):
            pass
        return path

    paths=["manifest",CAT,"status"]+["stream/tv/"+m["id"] for m in files[CAT]["metas"]]
    with ThreadPoolExecutor(5) as pool:
        return list(filter(None,pool.map(compare,paths)))


def host_batches(rows):
    """Run distinct hosts in parallel while keeping each host sequential."""
    groups=defaultdict(list)
    for row in rows:
        groups[row["provider"]].append(row)
    return sorted(groups.values(),key=len,reverse=True)


def summarize(results):
    if not results:
        raise ValueError("No alpha streams checked")
    channels={}
    for r in results:
        channels.setdefault(r["channel"],{})[r["role"]]=r["ok"]
    failed=defaultdict(set)
    for row in results:
        if not row["ok"]:
            failed[row["provider"]].add(row["channel"])
    return dict(checked=len(results),passed=sum(r["ok"] for r in results),
                channels=len(channels),available=sum(any(c.values()) for c in channels.values()),
                unavailable=[k for k,v in channels.items() if not any(v.values())],
                backup_only=[k for k,v in channels.items() if not v.get("primary") and v.get("backup")],
                host_alerts=outages(results),
                shared_failures={k:sorted(v) for k,v in failed.items() if len(v)>1})


def main(deep):
    files=render()
    mismatches=drift(files)
    def check(s):
        r=probe(s,deep,diagnostic_http=True)
        r.update(role=s["role"],scope="diagnostic-only",scheme=urlsplit(s["url"]).scheme)
        return r
    with ThreadPoolExecutor(6) as pool:
        batches=host_batches(inventory(files))
        groups=pool.map(lambda batch:[check(s) for s in batch],batches)
        rows=[row for group in groups for row in group]
    result=summarize(rows)
    result.update(mode="deep" if deep else "playlist and segment",mismatches=mismatches,
                  at=datetime.now(timezone.utc).isoformat(),results=rows)
    Path("health.json").write_text(json.dumps(result,indent=2))
    report=[f"## Alpha · {result['mode']}",
            f"{result['available']}/{result['channels']} channels with a passing option · "
            f"{result['passed']}/{result['checked']} links passed",
            "", "Channel | Choice | Result | A/V seconds | Longest progress gap (s)",
            "---|---|---|---:|---:"]
    for r in rows:
        state="Pass" if r["ok"] else str(r.get("http") or r.get("error"))
        if r.get("freeze"):
            state+=" (freeze)"
        durations=f"{r['audio']} / {r['video']}" if "audio" in r else "—"
        report.append(f"{r['channel']} | {r['role']} | {state} | {durations} | {r.get('longest_gap_s','—')}")
    for host,affected in result["shared_failures"].items():
        report.extend(["",f"Shared failures on {host} — "+", ".join(affected)])
    for key in ("unavailable","backup_only","host_alerts","mismatches"):
        if result[key]:
            report.extend(["",key.replace("_"," ")+ " — "+", ".join(result[key])])
    summary="\n".join(report)+"\n"
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as out:
            out.write(summary)
    if mismatches or result["unavailable"]:
        raise SystemExit("Published route mismatch or no passing option. See health.json.")
    if result["passed"]<result["checked"]:
        print("::warning::Some playback choices failed. See check summary.")


if __name__=="__main__":
    main("--deep" in sys.argv)
