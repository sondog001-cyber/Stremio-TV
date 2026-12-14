# Architecture and compatibility

Python 3.12 standard library generates files. FFmpeg is needed for deep checks. data/channels.json owns the number, stable key, priority, category, identity and feed type. data/sources.json records source evidence. quality.py probes reviewed inputs. build.py produces a single catalog with six optional genre paths, lightweight previews, channel metadata and direct stream lists. No subscriptions, server, database or media handling at playback. The manifest keeps com.stremiotv.philly. New stv2_ IDs may require re-adding favorites. Confirm migration before release.

## Guide contract

The [official EPG contract](https://github.com/Stremio/stremio-addon-sdk/blob/master/docs/epg.md) and [protocol](https://github.com/Stremio/stremio-addon-sdk/tree/master/docs/api) use catalog, meta and stream. With real schedules, add optional date and epgProvider. Guide files return metasDetailed with scheduled videos overlapping each UTC day. Ordinary catalog files return metas. Omit skip for this single page. Channel ID resolves playback. No exclusive inline programme streams. Test combined date/genre requests and client pagination before enabling a live guide.

guide.py reads small, reviewed XMLTV files with explicit offsets. A data/guides.json record requires channel, feed, authorized=true, xmltv_id, file and retrieved with UTC offset. Preserve permission evidence with the record. Reject conflicts, missing offsets, stale retrieval over 24 hours or ambiguous mappings. Never attach an affiliate schedule to local news. Date boundaries are UTC. NOW/NEXT descriptions use America/New_York including DST. Static descriptions reflect generation time and can expire between builds. Missing guide data leaves playback intact. Add a refresh at programme boundaries or suppress stale descriptions before launch. Pages header control is limited. Measure cache age against the SDK's suggested five-minute freshness and 15-minute UI refresh.

## December 2026 review

- [Desktop and Web update 85](https://blog.stremio.com/stremio-tech-update-85-stremio-desktop-and-stremio-web-update/) confirms guide UI. Test web CORS, HTTPS, codec support, open guide and channel selection separately.
- [Onair](https://stremio-addons.net/addons/onair) advertises regional filters, genre rails, search, health pruning and a database. Use a single rail and independent health evidence. Cache internals and decoder depth unverified.
- [AIOLiveTV](https://mrcanelas.github.io/aiolivetv/getting-started/) aggregates M3U/XMLTV and other providers. [Releases](https://github.com/mrcanelas/aiolivetv/releases) describe country guides. Separate mapping and guide refresh from media checks. [iptv-addon](https://github.com/taksos1/iptv-addon) illustrates optional caching. No third-party code, assets or hosted services imported.
- Android TV native grid support on the target Onn build is unconfirmed. Record app, OS and player versions, cold start, remote navigation, date rollover, ten minutes of A/V, resume, primary failure and backup playback. Repeat list and guide checks on desktop, web, Android mobile and iOS. No device pass claimed.
