# Local desktop trial · December 14, 2026

[Runner evidence](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49317078881) · [Measurements](legacy-batch.json) · [Channel status](../CHANNELS.md)

The batch found all 52 pinned URLs across 29 targets, skipped five previously rejected fingerprints and attempted 47 URLs covering 28 targets. Eighteen samples across 14 channel labels passed once. None qualifies for production. NewsNation had a prior technical pass. Audio and video decoding alone cannot verify exact programming or rights.

| Requested recovery | Best observed frame size | Passing options | Fastest elapsed seconds |
|---|---|---:|---:|
| Food Network | 1920×1080 | 2 | 65.45 |
| Discovery Channel | 1920×1080 | 2 | 65.29 |
| Animal Planet | 1920×1080 | 1 | 65.44 |
| HISTORY | 1920×1080 | 1 | 65.76 |
| National Geographic | 1280×720 | 1 | 65.93 |
| Bravo | 1280×720 | 1 | 66.53 |

CBS News Philadelphia produced first positive FFmpeg output at 4.00 seconds. Progress continued for 85.84 seconds with a longest observed gap of 2 seconds. Total elapsed 89.91 seconds for 65 seconds of A/V leaves only 0.09 seconds under the guard. The earlier 90.57 and 98.93 seconds were failures. Most excess time occurred after first output in this sample. FFmpeg progress timing cannot establish whether the network, source timestamps or decoder pacing caused it. The reported 400×224 is the first listed video stream, not a guarantee of device quality.

The other passing labels were Investigation Discovery, TNT, Comedy Central, Paramount Network, CNN, NewsNation and Disney Channel. HGTV's original TVNow primary was previously denied, and the playlist alternative had a network error. FOX 29 stopped on invalid data. WPVI, WCAU and Hallmark Channel had no usable new pins. Only a previously excluded key-declaring URL was available for TBS.

## Test boundaries

The one-off reviewer and hashed candidate list are archived at commit 1d6d5ef. It fetched public references from the existing catalog, archived playlist, IPTV-org and prior diagnostic records. It checked only literal fingerprint matches. It did not publish, change main or fetch keys for rejected playlists. Retired URL fingerprints are enforced by the builder, quality command and sample generator. No pin matched any of the eleven legacy disabled URLs.

The desktop bundle has its own ID and only serves local metadata on loopback. The player contacts each upstream directly. Fifteen passing links use unencrypted HTTP. Eight links share one host. The four second options have distinct hostnames, with actual independence unverified. Production still requires HTTPS, approval, repeated evidence, identity and device checks. No guide is advertised.

Thirteen unit tests passed. A paced synthetic HLS fixture produced 64.99 seconds of A/V in 65.02 seconds. Each of the 31 generated local JSON routes returned the expected content and CORS header. Actual Stremio and Onn playback remain untested.
