#!/usr/bin/env python3
"""Bump the version everywhere and roll the CHANGELOG, in one step.

    python tools/bump_version.py 2.2.0

Does this:
  * sets VERSION in docker/abs_dupes.pyw and windows/abs_dupes.pyw
    (the two editions must stay byte-identical - the smoke test checks)
  * updates the version line in each edition's docstring header
  * updates the version badge in README.md
  * turns the current "## [Unreleased]" notes in CHANGELOG.md into a new
    "## [2.2.0] - <today>" section (leaving an empty Unreleased above it)
    and updates the compare/release links at the bottom

Then commit and push to main. The Release workflow
(.github/workflows/release.yml) builds and publishes the release.
"""
import datetime
import filecmp
import pathlib
import re
import shutil
import sys

root = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1]):
    sys.exit("usage: python tools/bump_version.py X.Y.Z")
new = sys.argv[1]

DOCKER_APP = root / "docker" / "abs_dupes.pyw"
WINDOWS_APP = root / "windows" / "abs_dupes.pyw"


def sub_once(path, pattern, repl):
    p = root / path
    s = p.read_text(encoding="utf-8")
    s2, n = re.subn(pattern, repl, s, count=1, flags=re.M)
    if n != 1:
        sys.exit(f"could not find the version line in {path}")
    p.write_bytes(s2.encode("utf-8"))
    print("updated", path)


if not filecmp.cmp(DOCKER_APP, WINDOWS_APP, shallow=False):
    sys.exit("docker/abs_dupes.pyw and windows/abs_dupes.pyw differ - "
             "make them identical before bumping (edit the docker one, then copy it over).")

# The docker edition is the source; the windows one is a copy of it.
sub_once("docker/abs_dupes.pyw", r'^VERSION = "[^"]+"', f'VERSION = "{new}"')
sub_once("docker/abs_dupes.pyw", r"^ABS Duplicate Finder  v[\d.]+", f"ABS Duplicate Finder  v{new}")
shutil.copyfile(DOCKER_APP, WINDOWS_APP)
print("updated windows/abs_dupes.pyw (copied from docker/)")

sub_once("README.md", r"^!\[Version\]\(https://img\.shields\.io/badge/version-[^-]+-green\)",
         f"![Version](https://img.shields.io/badge/version-{new}-green)")

cl = root / "CHANGELOG.md"
text = cl.read_text(encoding="utf-8")
if f"## [{new}]" in text:
    print(f"CHANGELOG.md already has a [{new}] section - left alone")
else:
    m = re.search(r"^## \[Unreleased\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]: )", text, flags=re.S | re.M)
    if not m or not m.group(1).strip():
        print("WARNING: '## [Unreleased]' in CHANGELOG.md is empty - add release notes "
              f"under it, then add a '## [{new}] - date' heading above them (the release "
              "will fail without notes for this version).")
    else:
        today = datetime.date.today().isoformat()
        text = text.replace("## [Unreleased]", f"## [Unreleased]\n\n## [{new}] - {today}", 1)
        # links at the bottom
        prev = re.search(r"^\[Unreleased\]: (\S+)/compare/v([\d.]+)\.\.\.HEAD", text, flags=re.M)
        if prev:
            base, old = prev.group(1), prev.group(2)
            text = re.sub(r"^\[Unreleased\]: .*$",
                          f"[Unreleased]: {base}/compare/v{new}...HEAD\n"
                          f"[{new}]: {base}/compare/v{old}...v{new}",
                          text, count=1, flags=re.M)
        cl.write_bytes(text.encode("utf-8"))
        print(f"CHANGELOG.md: Unreleased notes moved to [{new}] - {today}")

print(f"\nNext: review the changes, commit, and push to main (GitHub Desktop) - "
      f"release v{new} is built automatically.")
