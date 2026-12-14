"""Keep the last five distinct scheduled deep checks. Never modify source status."""
import io
import json
import os
from pathlib import Path
import subprocess
import zipfile


def previous():
    repo=os.environ["GITHUB_REPOSITORY"]
    api=f"repos/{repo}/actions/artifacts?name=alpha-trend&per_page=10"
    items=json.loads(subprocess.check_output(["gh","api",api]))["artifacts"]
    for item in items:
        run=item.get("workflow_run") or {}
        if (item["expired"] or run.get("head_branch")!="main"
                or run.get("head_repository_id")!=run.get("repository_id")
                or str(run.get("id"))==os.environ["GITHUB_RUN_ID"]):
            continue
        try:
            raw=subprocess.check_output(["gh","api",f"repos/{repo}/actions/artifacts/{item['id']}/zip"])
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                if archive.getinfo("trend.json").file_size>500000:
                    continue
                history=json.loads(archive.read("trend.json"))
                if isinstance(history,list) and all(isinstance(h,dict) and isinstance(h.get("checks"),dict)
                                                    and isinstance(h.get("run"),str) for h in history):
                    return history[-5:]
        except (KeyError,ValueError,zipfile.BadZipFile,subprocess.CalledProcessError):
            continue
    return []


def update(history,health,run,scheduled):
    samples={h["run"]:h for h in history}
    if scheduled and health["mode"]=="deep" and not health.get("mismatches"):
        samples[run]=dict(run=run,at=health["at"],checks={r["fingerprint"]:r["ok"] for r in health["results"]})
    return list(samples.values())[-5:]


def score(history,fingerprint):
    values=[h["checks"][fingerprint] for h in history if fingerprint in h["checks"]]
    return f"{sum(x is True for x in values)}/{len(values)}" if values else "pending"


if __name__=="__main__":
    health=json.loads(Path("health.json").read_text())
    scheduled=os.environ["GITHUB_EVENT_NAME"]=="schedule" and os.environ["GITHUB_REF"]=="refs/heads/main"
    history=update(previous(),health,os.environ["GITHUB_RUN_ID"],scheduled)
    Path("trend.json").write_text(json.dumps(history,indent=2))
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as out:
        print("\n## Last five scheduled deep checks\n\nChannel | Choice | Passed / observed\n---|---|---",file=out)
        for row in health["results"]:
            print(row["channel"],row["role"],score(history,row["fingerprint"]),sep=" | ",file=out)
