"""Read-only catalog overlap audit; never publishes or probes discovered URLs."""
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from build import read

LIMIT = 8 * 1024 * 1024
CATALOGS = {
    "iptv-org": "https://iptv-org.github.io/iptv/countries/us.m3u",
    "Free-TV": "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlists/playlist_usa.m3u8",
    "Nexonic": "https://nexonic-technologies.github.io/nexonic-iptv/playlists/countries/us.m3u",
}


def normalized(name):
    return re.sub(r"[^a-z0-9]", "", name.casefold())


def entries(text):
    if not text.lstrip("\ufeff \r\n").startswith("#EXTM3U"):
        raise ValueError("Not an M3U catalog")
    pending = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF:"):
            # Split only at the first comma outside quoted attributes.
            parts = re.split(r',(?=(?:[^"]*"[^"]*")*[^"]*$)', line, maxsplit=1)
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', parts[0]))
            pending = (attrs.get("tvg-id", ""), attrs.get("tvg-name") or (parts[1] if len(parts)>1 else ""))
        elif line and not line.startswith("#") and pending is not None:
            parsed = urlsplit(line)
            if parsed.scheme in ("https", "http") and parsed.hostname and not parsed.username:
                yield (*pending, sha256(line.encode()).hexdigest())
            pending = None


def audit(channels, sources, disabled, retired, catalogs):
    # Exact normalized names/IDs only; no fuzzy substitutions of news for full feeds.
    lookup = defaultdict(set)
    for c in channels:
        if c["enabled"]:
            for label in (c["name"], c["id"]):
                lookup[normalized(label)].add(c["id"])
    existing = {sha256(s["url"].encode()).hexdigest() for s in sources if s.get("url")}
    blocked = set(retired) | {sha256(u.encode()).hexdigest() for u in disabled if u}
    matches = defaultdict(lambda: defaultdict(set))
    counts = {}
    for provider, text in catalogs.items():
        count = 0
        for tvg, label, digest in entries(text):
            count += 1
            if tvg and not tvg.casefold().endswith(".us"):
                continue
            keys = lookup.get(normalized(tvg.removesuffix(".us")), set()) | lookup.get(normalized(label), set())
            if len(keys) != 1 or digest in blocked:
                continue
            matches[next(iter(keys))][digest].add(provider)
        counts[provider] = count
    # Counts only; neither upstream URLs nor candidate hashes are published.
    rows = []
    for c in channels:
        if not c["enabled"]:
            continue
        items = matches[c["id"]]
        rows.append(dict(channel=c["id"], name=c["name"], distinct_entries=len(items),
                         existing_entries=sum(k in existing for k in items),
                         unseen_entries=sum(k not in existing for k in items),
                         catalogs={p:sum(p in providers for providers in items.values()) for p in catalogs}))
    return dict(catalog_sizes=counts, channels=rows, scope="metadata overlap only; not playback or qualification")


def fetch_catalog(url):
    with urlopen(Request(url, headers={"User-Agent":"Stremio-TV-catalog-audit/2.1"}), timeout=20) as response:
        payload = response.read(LIMIT+1)
    if len(payload)>LIMIT:
        raise ValueError("Catalog exceeds size limit")
    return payload.decode("utf-8-sig")


def main():
    catalogs, errors = {}, {}
    for provider, url in CATALOGS.items():
        try:
            text = fetch_catalog(url)
            if not text.lstrip().startswith("#EXTM3U"):
                raise ValueError("Not an M3U catalog")
            catalogs[provider] = text
        except (OSError, ValueError) as exc:
            errors[provider] = type(exc).__name__
    report = audit(read("channels"), read("sources"), read("disabled_urls"), read("retired_sha256"), catalogs)
    report.update(at=datetime.now(timezone.utc).isoformat(), errors=errors)
    Path("catalog-audit.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))
    return 1 if not catalogs else 0


if __name__ == "__main__":
    raise SystemExit(main())
