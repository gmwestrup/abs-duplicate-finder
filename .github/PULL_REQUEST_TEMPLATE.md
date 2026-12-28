## What this changes

## Checklist
- [ ] `python tests/test_smoke.py` passes
- [ ] Matching change? I added a case to `tests/test_smoke.py` for the pair that was wrong, and one that must NOT be grouped
- [ ] `docker/abs_dupes.pyw` and `windows/abs_dupes.pyw` are still byte-identical
- [ ] Editing is still off by default, and every editing route still refuses to run with it off
- [ ] Nothing is hard-deleted: removal still means moving into the trash folder
- [ ] File operations still go through the path containment and name checks
- [ ] I added a line under `## [Unreleased]` in `CHANGELOG.md` (and did not bump the version)
- [ ] No personal paths, IP addresses, usernames or real library data in the diff
