# 2.0.0-dev.1 · December 14, 2026

Archived legacy source. Replaced playlist assembly with a curated 32-target preview, explicit source admission, optional XMLTV and non-deploying checks. No production change.

## 2.0.0-alpha.1

Hosted alpha replaces the old catalog at the same manifest URL. Direct playback, 14 channel entries, 18 measured options, local artwork, stable legacy IDs where possible. The alpha selection is independent of formal production qualification.

## Monitoring update · December 14, 2026

Monitor the actual hosted alpha separately from the release qualification registry. Add configuration drift checks, per-host request queues, primary and backup reporting, partial host failures and five scheduled deep observations per exact URL. Monitoring changes no longer cause a Pages deployment.

## 2.0.0-alpha.4 · December 15, 2026

Added AMC, TBS and Cartoon Network as direct playback trials after each decoded 65 seconds of audio and video. Moved alpha trials into an explicit registry that preserves exact URL exclusions and leaves the pinned lineup intact. The [coverage report](reports/coverage-2026-12-15.md) records results and remaining gaps.
