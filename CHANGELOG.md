# Changelog

All notable changes to this project are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [2.2.0] - 2026-12-27

### Added

- `CONTRIBUTING.md`, `SECURITY.md`, `RELEASING.md`, a pull request
  template, and issue templates for bug reports, feature requests and
  wrong-match reports.
- `tests/test_smoke.py` — plain-assert tests over the real matching
  logic (title and author normalization, number and series guards,
  grouping, path-mapping containment) plus an edition-parity check.
- `tools/bump_version.py` and `tools/changelog_section.py`.
- CI workflow running the smoke test on Python 3.10 and 3.12, byte
  compiling both editions, validating every workflow and compose file,
  and checking that the versions agree and the changelog has a section
  for the current version.
- Automatic release workflow: pushing a version bump to `main` builds
  the project, docker and windows zips and publishes the release and
  its `vX.Y.Z` tag, using the matching CHANGELOG section as notes.
- `assets/workflow.svg` and `assets/duplicate-group.svg` so the scan,
  review and clean-up flow is visible in the README before install.

### Changed

- Repository laid out as two editions, `docker/` and `windows/`, with
  `abs_dupes.pyw` byte-identical in both (the smoke test enforces it).
- Docker image builds for `linux/amd64` and `linux/arm64` again, now
  that the build is no longer a bottleneck.

### Fixed

- The "same author and running time" matcher ignored the number and
  series guards, so two different entries in a series with the same
  running time could be grouped as copies of each other. It now applies
  the same guards as the fuzzy matcher, while still allowing a match
  when one side carries no number at all (the `Track 01` case).

## [2.1.2] - 2026-12-25

### Added

- The mark now appears in the app header, on the duplicates page and the
  connection page (inlined, so the app is still a single file).

## [2.1.1] - 2026-12-24

### Added

- Portainer guide and a ready-to-paste stack file.
- Notes on the two setup traps: a bind mount pointing at a path that
  does not exist, and a config folder owned by root.

### Changed

- Readable error page instead of a generic 500, and a clear message
  naming the folder and user id when the config folder is not writable.
- Build cache reused between runs, so repeat builds are quicker.

### Fixed

- Brand PNGs and `favicon.ico`, which were written as blank
  broken-image placeholders in 2.1.0.
- Build artifacts are no longer tracked in the repository.

## [2.1.0] - 2026-12-24

### Added

- Logo and icon set: `brand/logo.svg`, raster copies, and a multi-size
  `favicon.ico`. A simplified mark is used at 24px and below, where the
  spine bands turn to mud.
- The app shows the icon in the browser tab (embedded inline, so it is
  still one file).
- Wordmark header on the README, in light and dark versions.

## [2.0.1] - 2026-09-25

### Added

- Duplicate scan across Audiobookshelf book libraries, matching on
  ASIN or ISBN, normalized title and author, subtitle differences,
  fuzzy titles within an author, and same author with the same running
  time.
- Side-by-side comparison with the fields that differ highlighted, and
  Largest / Newest / Missing on disk tags to help pick a keeper.
- Filters by match type, free-text search, "Not duplicates"
  dismissals, and CSV export.
- Editing, off by default: Audiobookshelf metadata through the API,
  embedded tags through the ABS embed tool or directly with mutagen,
  raw `metadata.json` with validation and backups, and rename, move or
  trash for files and folders.
- Trash instead of delete — files move to a folder inside the library
  root carrying a `.ignore` file so Audiobookshelf skips it.
- Change log of every edit, per-run form token, and path containment
  checks that keep every operation inside the mapped library folder.

[Unreleased]: https://github.com/gmwestrup/abs-duplicate-finder/compare/v2.2.0...HEAD
[2.2.0]: https://github.com/gmwestrup/abs-duplicate-finder/compare/v2.1.2...v2.2.0
[2.1.2]: https://github.com/gmwestrup/abs-duplicate-finder/compare/v2.1.1...v2.1.2
[2.1.1]: https://github.com/gmwestrup/abs-duplicate-finder/compare/v2.1.0...v2.1.1
[2.1.0]: https://github.com/gmwestrup/abs-duplicate-finder/compare/v2.0.1...v2.1.0
[2.0.1]: https://github.com/gmwestrup/abs-duplicate-finder/releases/tag/v2.0.1
