# Stremio TV 2.0

[Install the hosted alpha](https://sondog001-cyber.github.io/Stremio-TV/manifest.json) by pasting the URL into Stremio’s add-on search. Existing installations use the same URL and add-on ID. Restart Stremio if the old catalog remains cached.

The alpha replaces the legacy 88-channel catalog with 14 channel labels and 18 links from the December 14 test. It preserves 13 former channel IDs, adds CBS News Philadelphia, and provides one catalog with genre filters. The guide is disabled pending verified schedules. Clients play streams directly.

## What was tested

Each selected link passed one approximately 65-second A/V check. Programming, rights, lasting availability and client compatibility are unverified. Fifteen links use HTTP and may fail in some clients. CBS had little timing margin. The alpha is a fixed test snapshot. The separate five-build qualification registry has no qualified releases yet.

[Playback report](reports/sample.md) · [Channel matrix](CHANNELS.md) · [Historical comparison](reports/legacy-comparison.md) · [Lessons](LESSONS_LEARNED.md) · [Architecture](ARCHITECTURE.md) · [Sources](SOURCES.md) · [Deployment](DEPLOYMENT.md)

## Build

Use Python 3.12 in a fresh checkout. Run `python -m unittest discover -s tests -v` and `python publish.py`. Only public/ is deployed. The stricter candidate builder remains separate in build.py. The launch set is pinned in data/alpha.json against the exact measurements in reports/legacy-batch.json. No scheduled job can publish a random discovery result.
