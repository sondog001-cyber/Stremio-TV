# Approved targets in historical diagnostics and public playlists

December 14, 2026. Exact US base IDs excluding West, plus explicit Fox.us@WTXFTV and CBSNewsPhilly.us aliases. WTXF is a local news lead. Telemundo.us@WCAU and Hallmark Movies & More do not qualify. Public counts use distinct literal URLs after matching the playlist ID. Mirrors can share infrastructure. Rows without IDs were reviewed separately for the priority stations.

| Key | November 3 served options | December 14 legacy health | Public URL leads | Legacy final QA |
|---|---:|---|---:|---|
| wpvi | 0 | absent | 0 | — |
| wcau | 0 | absent | 0 | — |
| kyw | 0 | absent | 1 | — |
| wtxf | 1 | absent | 1 | Failed |
| hgtv | 2 | failed | 2 | Override |
| foodnetwork | 2 | ok, ok | 2 | Pass |
| discoverychannel | 1 | failed, ok, ok | 2 | Override |
| tlc | 1 | failed | 0 | Override |
| history | 1 | ok | 2 | Pass |
| animalplanet | 2 | ok | 1 | Pass |
| nationalgeographic | 2 | ok | 1 | Pass |
| travelchannel | 1 | failed | 0 | Override |
| hallmarkchannel | 0 | absent | 0 | — |
| investigationdiscovery | 1 | failed | 1 | Override |
| usanetwork | 2 | absent | 1 | — |
| tnt | 3 | ok, ok, ok | 3 | Pass |
| tbs | 2 | ok, ok | 2 | Pass |
| amc | 1 | absent | 1 | — |
| fx | 2 | failed | 3 | Override |
| ae | 1 | absent | 0 | — |
| bravo | 1 | ok | 2 | Pass |
| comedycentral | 3 | ok, ok, ok | 1 | Pass |
| paramountnetwork | 1 | ok | 1 | Pass |
| fxx | 1 | failed, ok | 2 | Override |
| cnn | 3 | ok, ok, ok | 4 | Pass |
| foxnewschannel | 0 | ok | 2 | Pass |
| msnow | 2 | failed, ok | 2 | Override |
| newsnation | 2 | ok | 0 | Pass |
| disneychannel | 3 | ok, ok, ok | 1 | Pass |
| nickelodeon | 1 | ok, ok | 2 | Pass |
| cartoonnetwork | 1 | ok, ok | 2 | Pass |
| nbcsportsphiladelphia | 1 | failed | 0 | Override |

Health is from artifact 16762961056. None of these counts establishes current playback, independence or permission.

## Results and sources

The [served catalog](https://sondog001-cyber.github.io/Stremio-TV/diagnostics/channels.json) contained 27 target identities. The December 14 [blocked legacy run](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49302402283) retained 24, including nine exact local overrides. Only 15 had a passing final primary/backup QA record. That check used a 10-second window with an 8-second minimum. Reuse those records as leads only.

The 15 downloaded playlist snapshots included [IPTV-org US](https://iptv-org.github.io/iptv/countries/us.m3u), [Philadelphia](https://iptv-org.github.io/iptv/cities/usphl.m3u), [raw US and local, Pluto, Plex, Roku, Samsung, Tubi and Xumo lists](https://github.com/iptv-org/iptv/tree/master/streams), [Free-TV combined and USA](https://github.com/Free-TV/IPTV), [freecasthub](https://github.com/freecasthub/public-iptv) and two [community](https://gist.github.com/pzeepzee/f4d3fd5edc789919f2176b3648e46d5e) [lists](https://gist.github.com/aquilAAurum/7faaa23113162285092774c3ee2640d3). Forty-two literal URL matches across 24 target IDs include transport variants and repeats of known providers. Counts exclude entries with only a name and those with unrelated service IDs.

The city list contained exactly four entries. Fox.us@WTXFTV matched the same Amagi URL as the legacy combined playlist, SHA-256 c49a14050d5b4f17228132a0b92ea974fe9634abe180562d30cb50ed8dad9ec4. PhillyCAM, PHLgovTV and TUTV are outside scope. NBC Philadelphia News on the gist used the same historical Fire TV host. Old MoveOnJoy affiliate mirrors have no new evidence. The CBSNewsPhilly alias resolved to the old CBS CDN. CBS now identifies a different origin in the local page video metadata.

The [6abc live page](https://6abc.com/watch/live/) separates Action News 24/7 from StormTracker and Sky 6 (23387). The latter had a visible HLS reference. Reject it for wrong programming. NBC10 page clip URLs do not establish a continuous news feed. HGTV on AynaScope uses HTTP in IPTV-org, matching the old backup. The HTTPS reference and original TVNow primary were checked separately. No requests used credentials or geographic workarounds.

## Runner checks

- [First pass](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49312519212) checked archived NBC10, CBS, FOX and HGTV leads. The old CBS endpoint returned 403, the NBC and HGTV HTTPS hosts could not be reached and FOX failed decoding.
- [Changed inputs](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49312809948) checked CBS's new publisher origin, the fingerprint of the exact legacy HGTV primary and a verified MPEG-TS input profile for FOX. HGTV returned 403. No blocked endpoint was retried with alternate credentials.
- [Paced check](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49313274438) separated audio duration, video duration and real elapsed time. NewsNation passed one 65-second sample at 640×360, with 80.6 seconds elapsed. Confirm full linear programming versus a news product before treating this as an identity match. CBS took 90.57 seconds for 65 seconds of A/V, exceeding the limit. FOX stopped in under two seconds.
- [Focused recheck](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49313836767) bounded FFmpeg startup probing and used the highest listed rendition for FOX after native TS confirmation. The same timing limits apply. Turner diagnostics distinguish a key declaration from a finite playlist or invalid response. No key retrieval is attempted on a rejected playlist.

See [per-attempt results](phase2.json) for measurements and failure codes. Separate test runs can disagree. Approval for distribution, programming identity, live device behavior and sustained reliability remain independent gates.

The final check measured CBS at 65 seconds of both audio and video in 98.93 seconds, above the retained 90-second limit. This does not isolate startup delay from buffering. FOX exited with code 234 (invalid argument), 0.5 seconds video and 0.02 seconds audio. The same Amagi URL is not a second backup. TBS, TNT and Cartoon Network each declared a key, so all three were held for review before decoding. A key tag alone does not identify the encryption method or establish DRM.

The local synthetic moving HLS fixture passed with 64.99 seconds of decoded A/V. It verifies the validator path only. No tested source was promoted.
