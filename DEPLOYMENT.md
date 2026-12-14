# Operations

## Isolation

The development workflow has read-only contents access. Push runs on the development branch. GitHub schedules and manual dispatch require the workflow on the default branch. No current v2 schedule or Pages publisher is active. Keep legacy main and Pages permissions unchanged. Keep two-hour lightweight checks with deeper checks in six-hour UTC windows and on manual dispatch. Schedule delays can shift or miss a window. Review actual runtime before activation. Separate validation from publication. Preview artifacts expire after 30 days.

## Release gate

1. Require a nonempty, authorized lineup with documented playback and logos. Download current health evidence, apply it to the reviewed registry, run tests and build from a clean tree. Supply the previous approved v2 channel IDs as a JSON array in state/previous.json. Use [] only on an approved first v2 staging comparison. Run python build.py --check-release in a fresh checkout.
2. Inspect ID losses, backup losses and correlated outages. The guard blocks unexplained ID loss, broken stream/meta pairs, invalid identity and empty builds. For reviewed removals pass the explicit ID list to guard in a reviewed change. Never re-enable a retired URL to pass a check. If all feeds are revoked, withdraw playback explicitly rather than retaining an unsafe snapshot.
3. Before cutover, capture the served static directory and hashes in restricted retention, verify restoration in staging, test actual devices and obtain approval. Do not rely on a Git commit to reproduce volatile upstream state. The November Pages artifact is no longer listed. No exact binary rollback is claimed.
4. Only after approval add a separate protected Pages job, upload site only, serialize the pages group and retain the approved artifact and digest independently of CI expiry. Preserve the existing URL and verify manifest, catalog, guide, a sample of stream endpoints and actual playback after deployment. Do not merge this draft to deploy it.

## Restore

Source restore was rehearsed with git fsck and a byte comparison of all 114 tracked files. Fetch the tag, verify it resolves to 1facc663ba1d954566ff480cc0b88d5bbf840ade, then use a separate worktree.

```sh
git fetch origin tag legacy-v1-final-2026-12-14
test "$(git rev-parse legacy-v1-final-2026-12-14)" = 1facc663ba1d954566ff480cc0b88d5bbf840ade || exit 1
git worktree add --detach ../legacy-restore legacy-v1-final-2026-12-14
```

The mirror branch is archive/legacy-v1-final-2026-12-14. Served revision f4ad5fc764517c56adcc8acef4a82c7408df7705 differs only in combined.m3u. For source recovery branch from current main, restore reviewed files from the tag and open a normal PR. Never force-push. For runtime rollback stop publishing, verify the previous artifact digest and current revocations, stage it, obtain approval, redeploy the vetted site and repeat endpoint and device checks. A revoked URL disqualifies an old artifact. Until a complete snapshot is secured, leave legacy Pages in place.
