# Stremio TV 2.0

Development preview for Philadelphia. **No qualified streams yet.** Production remains on [legacy Pages](https://sondog001-cyber.github.io/Stremio-TV/manifest.json). Do not install an empty preview.

[Channel feasibility](CHANNELS.md) · [Lessons](LESSONS_LEARNED.md) · [Architecture](ARCHITECTURE.md) · [Sources](SOURCES.md) · [Deployment and rollback](DEPLOYMENT.md) · [Validation](reports/2026-12-14.md) · [Changes](CHANGELOG.md)

Run in a fresh Python 3.12 checkout.

```sh
python -m unittest discover -s tests -v
python build.py
python quality.py --deep
```

Tests use synthetic records. The builder writes site and refreshes CHANNELS.md. Deep mode needs FFmpeg only with admitted URLs. Review downloaded CI health reports using `python evidence.py run1/health.json run2/health.json > candidate.json`. Inspect the diff against data/sources.json before accepting any update. Failed checks demote. Promotion always requires review.

## Roadmap

1. Preserve the archived tree and legacy deployment. Review the foundation PR separately from earlier recovery work.
2. Resolve permission and feed identity for the four local news products and HGTV. Then work through priority 2, remaining national channels, family and regional sports. Stop at a documented access barrier. The approved 32 are the only scope. Cap future approved additions at 40.
3. For admitted services, obtain licensed logos and exact guide data, test live HLS and record five deep runs. Complete the device matrix starting on Onn.
4. Rehearse deployment, loss approval, emergency removal and restoration of a verified static artifact. Inspect differences against actual served IDs and validate caching.
5. Obtain explicit production approval before merging or switching Pages. No numerical release floor.

## Phase 2 evidence

[Comparison across all targets](reports/legacy-comparison.md) · [Technical samples by channel](reports/phase2.json)

The technical column in the matrix is the latest isolated sample for the selected lead. A diagnostic pass does not set a production URL. The reports preserve SHA-256 fingerprints so an identical link in another list cannot count as an independent backup.

Run `PYTHONPATH=. python tests/live_fixture.py` on Linux with FFmpeg, libx264 and OpenSSL to check a moving synthetic HLS stream over local HTTPS. The temporary server listens only on loopback. No television service is needed.

[December 14 local sample report](reports/sample.md) · [Raw timing evidence](reports/legacy-batch.json)

The desktop sample uses a separate manifest ID and never modifies the production registry. The 14 passing channel labels remain provisional. The ordinary preview is empty until qualification.
