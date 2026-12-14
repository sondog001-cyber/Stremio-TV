# Admission policy

[Matrix](CHANNELS.md) lists all 32 targets. Each initial record is a discovery reference with no media URL. Provisional means pending evidence. Listings are availability leads, never permission. The four station products are news only. Check WTXF first for a current direct-use grant. HGTV and the other 26 national services have subscription leads only in this review. NBC Sports Philadelphia has regional and plan restrictions. No exact direct authorization established. No guide or logo rights assumed.

Verify each provider against its first-party page and terms before adding media. Require documented direct access, stable public HTTPS without tokens, correct programming and market, operator and independent infrastructure, and a measured format. Keep permission_reference, identity_verified, onn_verified, last_success, resolution, format and ordered history per URL. Never commit account material. Independent choices require distinct provider, infrastructure and URL. Store changes through review.

Provisional sources can be tested after permission and identity review. A blocked runner warrants investigation, not promotion. Retire known bad URLs, record issue and avoid retesting absent material change. A Failed result pauses use. Qualified needs five distinct recent deep builds for that URL and channel, latest within 24 hours and an Onn pass. Never turn a lightweight check into burn-in credit. Preserve failure evidence separately from promotion. Add the full literal URL to data/disabled_urls.json for an exact stop, or set enabled false for a channel. Rebuild in a fresh directory. Static updates require deployment and clients may cache previous responses.

Legacy candidate flags indicate only exact base IDs found in December 14 diagnostics. Provider references are general research links, not proof of local package carriage. Keep national and East feed identity distinct from West, FAST spin-offs, similarly named movies channels and highlights.

## Phase 2 diagnostic boundary

The [historical comparison](reports/legacy-comparison.md) records leads from previous releases and public lists. The isolated workflow measured credential-free references without adding them to the playable registry. Its one-off workflow and script are archived in commit 5411a2b and removed from active CI. Technical results have a separate schema and cannot count toward five-build qualification. A successful decode still needs service and market verification, permission and device evidence. Public playlist listing alone proves none of these.

Treat the initial station terms links as research references. The FOX terms result was on a staging host and is not confirmation of the current production terms. Subscription links describe a particular viewing route, not every possible distributor. Review again only on a materially changed endpoint, rights evidence, or a documented validator fix.

## Native live stream formats and discovery

Search by exact service and market. Accept extensionless URLs and media URLs ending in `.php`, `.cgi` or similar as discovery candidates. Classify the actual response after normal redirects. A URL suffix, HTTP 200 response, MIME type or matching channel label is insufficient by itself.

| Format or link | What to check | Project status |
|---|---|---|
| HLS | `#EXTM3U` with HLS tags, accessible variants and segments, movement and sustained A/V | Current live playback and QA path |
| Direct MPEG-TS over HTTP(S) | Transport-stream bytes and FFprobe detection, even on extensionless URLs. Check for continuous output, stalls and repeated content | Discovery candidate. Verify on the target client |
| MPEG-DASH | XML MPD with a live presentation, accessible initialization and media segments, supported audio/video and no access-control bypass | Discovery candidate. Verify on the target client |
| Direct MP4 or WebM | Actual container and tracks. Check that it is continuous live media rather than a clip or finite recording | Discovery candidate. Verify on the target client |
| RTMP or RTSP | Protocol endpoint, transport and codec support on the target client | Research only. The current HTTPS release path does not accept these schemes |
| Generic M3U or PLS | Directory of links. Resolve and classify each entry separately | Discovery input |
| HTML, iframe or watch page | Identify any provider-supported native media reference separately | Research reference only. Browser handoff is outside the native lineup |

For non-HLS, inspect the response and container with FFprobe, then use the format-appropriate sustained decode check and verify native Stremio playback on the Onn. Record protocol, container, codecs, live versus finite, resolution and client results. Apply the same channel identity, stability and retirement checks used for HLS. An endpoint that returns HTTP 403 stays blocked pending a supported access route.

The [Stremio Stream object](https://github.com/Stremio/stremio-addon-sdk/blob/master/docs/api/responses/stream.md) documents native media URLs and client-dependent playback flags. Candidate formats in this table are discovery targets. The scheduled validator currently checks HLS. Add and verify format-specific monitoring before publishing a non-HLS feed.
