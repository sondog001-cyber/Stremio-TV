# December 14 · First hosted alpha checks

The live catalog, manifest, status and all 14 channel stream lists matched the release. The full route comparison also verified metadata and artwork (47 paths). Do not count these checks toward five scheduled passes.

| Check | Result |
|---|---|
| [Deep check](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49320945242) | 15/18 options, 12/14 channels with a passing option |
| [Playlist and segment](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49321226036) | 18/18 accessible, including all three that froze |
| [Sequential follow-up](https://github.com/sondog001-cyber/Stremio-TV/actions/runs/49321992508) | All three returned HTTP 403 on this runner before decoding |

| Choice | Decoded video (s) | Decoded audio (s) | Longest progress gap (s) | Freeze |
|---|---:|---:|---:|---|
| HISTORY primary | 65 | 53.78 | 5.50 | Yes |
| CNN primary | 65 | 59.02 | 12.50 | Yes |
| Disney Channel backup | 65 | 47.97 | 10.04 | Yes |

Disney's primary passed. CBS News Philadelphia passed with 65 seconds of A/V in 87.64 seconds. All six lifestyle and entertainment recoveries except HISTORY passed at least one option. The three affected URLs share a host with five other choices. The 403 responses prevented testing whether serial execution improves playback. No conclusion about home availability follows. Look for independent replacements for HISTORY and CNN first. The alpha lineup was left unchanged.
