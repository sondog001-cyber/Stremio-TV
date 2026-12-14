"""Combine reviewed deep reports into a candidate registry for PR review."""
import hashlib
import json
import sys
from pathlib import Path
from build import read


def apply(sources, reports):
    for s in sources:
        if not s["url"] or s["status"]=="Retired" or s["authorization"]!="authorized":
            continue
        fingerprint=hashlib.sha256(s["url"].encode()).hexdigest()
        history=s["history"]
        checks = (e for e in reports if e.get("scope") != "diagnostic-only")
        for event in sorted(checks,key=lambda e:e["at"]):
            if (event["fingerprint"]!=fingerprint or event["channel"]!=s["channel"]
                    or event["provider"]!=s["provider"] or event["build"]=="local"
                    or any(x["build"]==event["build"] for x in history)
                    or history and event["at"]<=history[-1]["at"]):
                continue
            if event["ok"] and not event["deep"]:
                continue
            passed=event["ok"] and event["deep"] and event.get("seconds",0)>=60
            entry={k:event[k] for k in ("at","build","channel")}
            entry.update({"url":s["url"],"pass":passed,"seconds":event.get("seconds",0)})
            if not passed:
                entry["reason"]=event.get("error","short playback")
                s["status"]=event.get("status","Failed")
                s["issue"]=entry["reason"]
            else:
                s.update(last_success=event["at"],resolution=event.get("resolution"),format="HLS")
            history.append(entry)
        s["history"]=history[-10:]
    return sources


if __name__=="__main__":
    events=[e for f in sys.argv[1:] for e in json.loads(Path(f).read_text())["results"]]
    print(json.dumps(apply(read("sources"),events),indent=2))
