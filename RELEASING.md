# Releasing

Releases are automatic. Bump the version, push to `main`, and GitHub
Actions builds and publishes the release — and creates the `vX.Y.Z` tag
itself. **No manual tagging.**

Each release has these files attached:

- `abs-duplicate-finder-vX.Y.Z.zip` — the whole project; opens into a
  folder named `abs-duplicate-finder` (no version in the folder name)
- `abs-duplicate-finder-docker-vX.Y.Z.zip` — the Docker edition
- `abs-duplicate-finder-windows-vX.Y.Z.zip` — the Windows edition
- release notes taken from the matching `CHANGELOG.md` section

The release also starts the *Publish Docker image* workflow for that
tag, so `ghcr.io/<owner>/abs-duplicate-finder:X.Y.Z`, `:X.Y` and
`:latest` follow a few minutes later.

## Steps (GitHub Desktop)

1. Write your notes under `## [Unreleased]` in `CHANGELOG.md` as you
   work (Added / Changed / Fixed).
2. When ready to release, choose **Repository → Open in Command
   Prompt** and run:

   ```
   python tools/bump_version.py 2.2.0
   ```

   Patch (`2.1.3`) for fixes, minor (`2.2.0`) for new features, major
   (`3.0.0`) for breaking changes. It updates the version in both
   editions and the README badge, moves the Unreleased notes into a new
   dated `[2.2.0]` section, and fixes the links at the bottom.
3. Review the changes in GitHub Desktop, **Commit to main** (for
   example "Release 2.2.0"), then **Push origin**.
4. Open the **Actions** tab on GitHub. When the *Release* run is green,
   the release is under **Releases**.

## What the workflow checks

- `docker/abs_dupes.pyw` and `windows/abs_dupes.pyw` are byte-identical
  and report the same `X.Y.Z` version
- `tests/test_smoke.py` passes
- `CHANGELOG.md` has a section for that version (no notes, no release)

If release `vX.Y.Z` already exists the workflow does nothing, so
ordinary pushes are safe. You can also run it by hand from **Actions →
Release → Run workflow**.

The separate *CI* workflow runs the tests on Python 3.10 and 3.12 for
every push and pull request.

## One-time setup

The release job creates the release and starts the Docker build, so the
workflow token needs write access:

**Settings → Actions → General → Workflow permissions → Read and write
permissions → Save.**

After the first Docker publish, make the image pullable without a
login: your profile → **Packages** → `abs-duplicate-finder` → **Package
settings** → **Change visibility** → Public.

## If a release run fails

Fix the problem, commit, and push again. Nothing was published, so
there is nothing to undo. The two usual causes:

- **No changelog section for this version.** `bump_version.py` warns
  when `## [Unreleased]` is empty; add the notes and bump again.
- **`permission_denied: write_package`** from the Docker build. Either
  the workflow permissions above are not set, or a package of that name
  exists and is not linked to this repository (Package settings →
  Manage Actions access → add the repo with the **Write** role).

A failed run publishes nothing, so re-running is safe: **Actions →** the
failed run **→ Re-run all jobs**.

## Checking a tag before you trust it

Tags created in GitHub Desktop apply to whichever commit is *selected*
in History, not necessarily the newest one — which is how a tag ends up
pointing at the wrong code. The automatic release workflow sidesteps
this entirely by making the tag itself. If you ever tag by hand, check
it with:

```
git ls-remote --tags origin
```
