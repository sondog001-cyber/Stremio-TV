# Catalog discovery audit (2.1 groundwork)

The installed alpha, manifest, channel IDs and pinned release are unchanged. The audit compares the enabled channel whitelist with the documented US catalogs from IPTV-org, Free-TV and Nexonic. It counts exact matches, deduplicates identical URL fingerprints across catalogs, excludes disabled/retired entries and reports overlaps with the existing source registry. It deliberately does not export playback URLs, test unreviewed streams, claim identity or authorization from a matching label, or auto-promote entries.

Run `python catalog_audit.py` to generate catalog-audit.json. The separate GitHub Actions workflow runs every six hours once merged to the default branch. Partial upstream failures are reported, not treated as empty successful catalogs. Review reports against the official broadcaster information before registering any new source through the existing evidence and qualification process. No changes to publish.py, production channel selection, guide or hosting.

References:
- https://github.com/iptv-org/iptv
- https://github.com/Free-TV/IPTV
- https://github.com/nexonic-technologies/nexonic-iptv

Known limitations: exact labels can miss aliases and cannot prove that a local news stream equals a full affiliate feed. Counts are not playback results. Existing five-build qualification and client checks remain mandatory. Automatic client-side failover and EPG changes are outside this patch.

## Identity matching revision

Parse country codes before optional quality variants (e.g. `.us@SD`). Unknown region or feed variants are held rather than silently collapsed. Philadelphia news uses explicit brand aliases; a bare station call sign or full affiliate is not treated as the news-only feed. Full affiliate listings are reported separately as catalog names only. Conflicting recognized identities are rejected. The output is still a metadata report; it contains no stream URLs or candidate fingerprints.

## Three-tier metadata audit

Tier 1 is an exact normalized metadata identity with a recognized quality designation. Tier 2 is review only: a time-zone variant, unfamiliar variant, conflicting identity or related brand. Tier 3 is a nonmatching or separate identity, including full affiliates when the target is news-only. Disabled and retired entries are excluded separately. Recognized country/technical annotations are normalized; geo-blocked and not-24/7 tags are counted as flags, not evidence of accessibility. Per-catalog tier and rejection counters account for all parsed HTTP(S) entries. Review-only counts are deduplicated per target and do not include exact matches. Prefix matching is intentionally conservative and cannot prove identity; related international brands and spin-offs can appear in the review-only count. Reports contain aggregate metadata only. No changes to the production or qualification pipeline.

## Reproduction and known playback links

The report records a SHA-256 digest of the decoded UTF-8 text for each fetched catalog. Together with the repository revision, these fingerprints help distinguish source changes from matcher changes. The exact inputs are transient upstream responses and may change between runs. Known-link counts include both the strict registry and the pinned alpha URL set. Matching a known URL never asserts that playback passed. Malformed URLs are skipped so a broken entry cannot discard an entire catalog.
