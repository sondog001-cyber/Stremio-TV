# Hosting and recovery

The approved alpha cutover uses the existing GitHub Pages site and com.stremiotv.philly identifier. Only main can publish. A main push affecting published content or manual dispatch of Publish Stremio TV 2.0 tests and builds public/, saves a 90-day release archive, then deploys through the github-pages environment. Preview checks have no deployment permission. Check TV 2.0 compares the manifest, combined catalog, status and each channel stream list against a clean build. Every two hours it checks playlists and media segments. At 00:21, 06:21, 12:21 and 18:21 UTC it runs deeper A/V checks instead. Actual start times depend on GitHub. Manual checks are deep. Only scheduled deep jobs on main without route mismatches contribute to the five-run history, keyed by exact URL fingerprint and run ID.

The job fails on route drift or loss of every option for any channel. A partial loss triggers a warning. Inspect health.json and the job summary, including backup-only channels and shared host outages. A host grouping cannot prove operator independence. Registry evidence stays separate in registry.json. Neither report changes the release. The first scheduled deep job starts the history. A missing or expired history artifact can shorten the observed window.

Check manifest.json, status.json, catalog/tv/channels.json, metadata, logo and stream endpoints after each deployment. Compare with the expected release artifact. For a removal, add the literal URL to data/disabled_urls.json. If removing the final option for a channel, remove the corresponding approved ID from data/alpha.json in the same reviewed change. Empty releases fail. Never reinstate revoked URLs on rollback.

## Rollback

For a 2.0 regression, stage the last good release archive, inspect current revocations and redeploy the reviewed public directory through the protected Pages workflow. For source rollback use a revert PR. Never rewrite main.

The legacy branch archive/legacy-v1-final-2026-12-14 and tag legacy-v1-final-2026-12-14 both preserve 1facc663ba1d954566ff480cc0b88d5bbf840ade. The earlier served source was f4ad5fc764517c56adcc8acef4a82c7408df7705. A [90-day playback snapshot](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49319755016) captured all 88 channel metadata records, stream and episode endpoints, artwork, catalog and status resources before cutover. This covers playback, not historical daily EPG files or every diagnostic. The 387 files were extracted and verified.

Download legacy-playback, extract legacy.tgz on Linux, and compare SHA-256 for each path in checksums.json before use. Stage rollback/ as the Pages root only after renewed approval and validation. Do not automatically restore legacy schedules, now-expired content or the old playlist writer.

Playback requests to any one hostname run sequentially. Up to six different hostnames can be checked in parallel. The report lists hosts with failures on multiple channels even when other requests still succeed. A full host outage is a separate alert. Treat an isolated failure as a reason to recheck. Do not silently substitute playlist availability for decoder evidence.
