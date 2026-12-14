# Hosting and recovery

The approved alpha cutover uses the existing GitHub Pages site and com.stremiotv.philly identifier. Only main can publish. A main push or manual dispatch of Publish Stremio TV 2.0 tests and builds public/, saves a 90-day release archive, then deploys through the github-pages environment. Preview checks have no deployment permission. The two-hour scheduled check reads the strict registry, which currently has no authorized candidates. It does not monitor all alpha links or replace them.

Check manifest.json, status.json, catalog/tv/channels.json, metadata, logo and stream endpoints after each deployment. Compare with the expected release artifact. For a removal, add the literal URL to data/disabled_urls.json. If removing the final option for a channel, remove the corresponding approved ID from data/alpha.json in the same reviewed change. Empty releases fail. Never reinstate revoked URLs on rollback.

## Rollback

For a 2.0 regression, stage the last good release archive, inspect current revocations and redeploy the reviewed public directory through the protected Pages workflow. For source rollback use a revert PR. Never rewrite main.

The legacy branch archive/legacy-v1-final-2026-12-14 and tag legacy-v1-final-2026-12-14 both preserve 1facc663ba1d954566ff480cc0b88d5bbf840ade. The earlier served source was f4ad5fc764517c56adcc8acef4a82c7408df7705. A [90-day playback snapshot](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49319755016) captured all 88 channel metadata records, stream and episode endpoints, artwork, catalog and status resources before cutover. This covers playback, not historical daily EPG files or every diagnostic. The 387 files were extracted and verified.

Download legacy-playback, extract legacy.tgz on Linux, and compare SHA-256 for each path in checksums.json before use. Stage rollback/ as the Pages root only after renewed approval and validation. Do not automatically restore legacy schedules, now-expired content or the old playlist writer.
