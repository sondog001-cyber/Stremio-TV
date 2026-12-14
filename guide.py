"""Only ingest reviewed, exact-feed XMLTV files. Missing data is harmless."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

EAST = ZoneInfo("America/New_York")


def schedule(channel, guides, now):
    try:
        match, = [g for g in guides if g["channel"] == channel["id"]
                  and g["feed"] == channel["feed"] and g["authorized"] is True]
        age = now - datetime.fromisoformat(match["retrieved"])
        if not timedelta() <= age <= timedelta(hours=24):
            return []
        path = Path(match["file"])
        if path.stat().st_size > 16_000_000:
            return []
        rows = []
        for p in ET.parse(path).iter("programme"):
            if p.get("channel") != match["xmltv_id"]:
                continue
            start, stop = [datetime.strptime(p.attrib[k], "%Y%m%d%H%M%S %z")
                           .astimezone(timezone.utc) for k in ("start", "stop")]
            title = p.findtext("title", "").strip()
            if title and start < stop and stop > now - timedelta(days=1) and start < now + timedelta(days=3):
                rows.append((start, stop, title))
        rows.sort()
        if any(a[1] > b[0] for a,b in zip(rows, rows[1:])):
            return []
        return rows
    except (ET.ParseError, OSError, ValueError, KeyError, TypeError, AttributeError, LookupError):
        return []


def details(meta, rows, now):
    videos, labels = [], []
    for start, stop, title in rows:
        stamp = start.isoformat()
        videos.append(dict(id=meta["id"]+":epg:"+stamp, title=title, released=stamp,
                           startTime=stamp, endTime=stop.isoformat()))
        if stop > now and len(labels) < 2:
            if start > now and labels and labels[-1].startswith("NEXT"):
                continue
            labels.append(f"{'NOW' if start <= now else 'NEXT'} {start.astimezone(EAST):%I:%M %p %Z} · {title}")
    return dict(meta, videos=videos, description=" | ".join(labels),
                behaviorHints=dict(isLive=True, hasScheduledVideos=bool(videos)))
