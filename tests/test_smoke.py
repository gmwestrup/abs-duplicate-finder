#!/usr/bin/env python3
"""
Smoke test for ABS Duplicate Finder.

Not a full test suite - a guard against the failure modes that actually
matter in this project:

  1. The Windows and Docker editions drifting apart (abs_dupes.pyw must
     stay byte-identical in both).
  2. A matching "fix" quietly pairing two things that are NOT duplicates
     - different books in a series, different people with one surname.
     That mistake costs somebody an audiobook, so several cases below
     exist only to assert that a pair stays apart.
  3. Path containment letting a rename or trash escape the mapped
     library folder.
  4. The version drifting between the editions and the changelog.

Run:  python tests/test_smoke.py
Exits non-zero (and prints what failed) on any problem.
"""
import filecmp
import importlib.machinery
import importlib.util
import os
import re
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCKER_APP = os.path.join(REPO_ROOT, "docker", "abs_dupes.pyw")
WINDOWS_APP = os.path.join(REPO_ROOT, "windows", "abs_dupes.pyw")

failures = []


def check(label, condition):
    print(f"  {'ok  ' if condition else 'FAIL'}  {label}")
    if not condition:
        failures.append(label)


def section(title):
    print(f"\n== {title} ==")


# ---------------------------------------------------------------------------
section("Edition parity (Windows == Docker)")
# ---------------------------------------------------------------------------
check("abs_dupes.pyw identical between docker/ and windows/",
      os.path.isfile(DOCKER_APP) and os.path.isfile(WINDOWS_APP)
      and filecmp.cmp(DOCKER_APP, WINDOWS_APP, shallow=False))


# ---------------------------------------------------------------------------
section("The app imports cleanly")
# ---------------------------------------------------------------------------
# Loaded under a name of our own so the .pyw extension is not in the way.
app = None
try:
    spec = importlib.util.spec_from_loader(
        "abs_dupes", importlib.machinery.SourceFileLoader("abs_dupes", DOCKER_APP))
    app = importlib.util.module_from_spec(spec)
    sys.modules["abs_dupes"] = app
    spec.loader.exec_module(app)
    check("docker/abs_dupes.pyw imports", True)
except Exception as e:  # noqa: BLE001
    check(f"docker/abs_dupes.pyw imports ({type(e).__name__}: {e})", False)
    print("\nCannot continue without the module.")
    sys.exit(1)


# ---------------------------------------------------------------------------
section("Title normalization")
# ---------------------------------------------------------------------------
nt = app.norm_title
check("leading article dropped", nt("The Hobbit") == nt("Hobbit"))
check("accents folded", nt("Les Misérables") == nt("Les Miserables"))
check("bracketed tags dropped", nt("Dune (Unabridged)") == nt("Dune"))
check("junk words dropped", nt("Dune - Audiobook") == nt("Dune"))
check("ampersand spelled out", nt("Crime & Punishment") == nt("Crime and Punishment"))
check("punctuation and case ignored", nt("Hobbit, The!") == nt("hobbit the"))
check("different books stay different", nt("Dune") != nt("Dune Messiah"))

mt = app.main_title
check("subtitle after colon removed",
      mt("Atomic Habits: An Easy & Proven Way") == mt("Atomic Habits"))
check("subtitle after dash removed",
      mt("Atomic Habits - An Easy Way") == mt("Atomic Habits"))


# ---------------------------------------------------------------------------
section("Author normalization")
# ---------------------------------------------------------------------------
na = lambda s: app.norm_author(s)[0]     # noqa: E731
surname = lambda s: app.norm_author(s)[1]  # noqa: E731
check("initials joined regardless of spacing",
      na("J.R.R. Tolkien") == na("JRR Tolkien") == na("J R R Tolkien"))
check("suffixes dropped", na("Robert Jordan Jr.") == na("Robert Jordan"))
check("surname extracted", surname("J.R.R. Tolkien") == "tolkien")
check("different authors stay different", na("Stephen King") != na("Stephen Fry"))

check("author strings split on separators",
      app.split_authors("Neil Gaiman & Terry Pratchett") == ["Neil Gaiman", "Terry Pratchett"]
      and app.split_authors("John Smith and Jane Doe") == ["John Smith", "Jane Doe"])


# ---------------------------------------------------------------------------
section("Series and number guards (these must NOT match)")
# ---------------------------------------------------------------------------
check("digits in titles are compared",
      app.number_tokens(nt("Mistborn Book 1")) != app.number_tokens(nt("Mistborn Book 2")))
check("number words count as numbers",
      app.number_tokens(nt("Book Two")) == app.number_tokens(nt("Book 2")))
check("roman numerals count as numbers",
      app.number_tokens(nt("Part III")) == app.number_tokens(nt("Part 3")))
check("series position read from the series name",
      app.series_seq("Harry Potter #3") == "3" and app.series_seq("Harry Potter") == "")


# ---------------------------------------------------------------------------
section("Grouping")
# ---------------------------------------------------------------------------
def rec(i, title, author, duration=0, asin="", series="", lib="lib1"):
    """Build the record shape find_duplicates works on."""
    item = {
        "id": f"li_{i}", "path": f"/audiobooks/{author}/{title}", "relPath": title,
        "size": 1000 + i, "numFiles": 3, "addedAt": 1700000000000 + i, "isMissing": False,
        "isInvalid": False,
        "media": {"metadata": {"title": title, "authorName": author, "narratorName": "",
                               "seriesName": series, "asin": asin},
                  "duration": duration, "numAudioFiles": 3, "ebookFormat": None},
    }
    return app.to_record(item, {"id": lib, "name": "Audiobooks"})


OPTS = dict(app.DEFAULT_OPTS, libs=["lib1"], threshold=90)


def group_titles(records, **over):
    opts = dict(OPTS, **over)
    return [sorted(b["title"] for b in g["books"]) for g in app.find_duplicates(records, opts)]


def grouped(records, a, b, **over):
    return any(a in g and b in g for g in group_titles(records, **over))


# same ASIN, two spellings of the author
recs = [rec(1, "The Hobbit", "J.R.R. Tolkien", 40000, "B0099SNIHI"),
        rec(2, "Hobbitt, The", "JRR Tolkien", 40300, "B0099SNIHI")]
check("same ASIN groups despite different spellings",
      grouped(recs, "Hobbitt, The", "The Hobbit"))

# same title and author, no identifiers
recs = [rec(1, "The Stand", "Stephen King"), rec(2, "Stand", "Stephen King")]
check("same title and author groups", grouped(recs, "Stand", "The Stand"))

# subtitle difference
recs = [rec(1, "Atomic Habits", "James Clear"),
        rec(2, "Atomic Habits: An Easy & Proven Way", "James Clear")]
check("subtitle difference groups",
      grouped(recs, "Atomic Habits", "Atomic Habits: An Easy & Proven Way"))

# running time, useless folder name
recs = [rec(1, "Dune", "Frank Herbert", 75600), rec(2, "Track 01", "Frank Herbert", 75605)]
check("same author and running time groups", grouped(recs, "Dune", "Track 01"))

# --- and now the ones that must stay apart ---
recs = [rec(1, "Mistborn Book 1", "Brandon Sanderson", 88000),
        rec(2, "Mistborn Book 2", "Brandon Sanderson", 88000)]
check("different books in a series do NOT group, even at equal length",
      not grouped(recs, "Mistborn Book 1", "Mistborn Book 2"))

recs = [rec(1, "Harry Potter and the Chamber of Secrets", "J.K. Rowling", 32000,
            series="Harry Potter #2"),
        rec(2, "Harry Potter and the Goblet of Fire", "J.K. Rowling", 32000,
            series="Harry Potter #4")]
check("different series positions do NOT group",
      not grouped(recs, "Harry Potter and the Chamber of Secrets",
                  "Harry Potter and the Goblet of Fire"))

recs = [rec(1, "The Shining", "Stephen King", 60000),
        rec(2, "The Shining", "Stephen Fry", 60000)]
check("one surname, two different people do NOT group",
      not group_titles(recs))

recs = [rec(1, "Dune", "Frank Herbert", 75600), rec(2, "Dune Messiah", "Frank Herbert", 31000)]
check("different books by one author do NOT group",
      not grouped(recs, "Dune", "Dune Messiah"))

recs = [rec(1, "The Hobbit", "J.R.R. Tolkien", 40000),
        rec(2, "The Hobbit", "J.R.R. Tolkien", 40000, lib="lib2")]
check("cross-library pairing can be turned off",
      not group_titles(recs, cross_library=False))

# three copies collapse into one group, not three pairs
recs = [rec(1, "The Stand", "Stephen King", 170000),
        rec(2, "Stand", "Stephen King", 170000),
        rec(3, "The Stand (Unabridged)", "Stephen King", 170000)]
groups = group_titles(recs)
check("three copies form one group", len(groups) == 1 and len(groups[0]) == 3)


# ---------------------------------------------------------------------------
section("Path mapping and containment")
# ---------------------------------------------------------------------------
settings = {"path_map": "/audiobooks=/library\n/books=/other"}
check("longest matching prefix wins",
      app.to_local("/audiobooks/A/B", settings)[0] == os.path.join("/library", "A", "B"))
check("unmapped path returns nothing", app.to_local("/elsewhere/A", settings)[0] is None)
check("mapping root itself maps", app.to_local("/audiobooks", settings)[0] == "/library")

with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "library")
    os.makedirs(os.path.join(root, "Author", "Book"))
    check("a path inside the root is accepted",
          app.inside(os.path.join(root, "Author", "Book"), root))
    check("a path outside the root is refused",
          not app.inside(os.path.join(tmp, "elsewhere"), root))
    check("traversal out of the root is refused",
          not app.inside(os.path.join(root, "..", "elsewhere"), root))

for bad in ("../evil", "a/b", "", ".", "..", "con", "trailing."):
    try:
        app.check_name(bad)
        check(f"name {bad!r} refused", False)
    except app.DiskError:
        check(f"name {bad!r} refused", True)
try:
    check("ordinary name accepted", app.check_name("The Hobbit") == "The Hobbit")
except app.DiskError:
    check("ordinary name accepted", False)


# ---------------------------------------------------------------------------
section("Version consistency")
# ---------------------------------------------------------------------------
def file_version(path):
    m = re.search(r'^VERSION = "([^"]+)"', open(path, encoding="utf-8").read(), re.M)
    return m.group(1) if m else None


v = file_version(DOCKER_APP)
check("docker edition declares an X.Y.Z version", bool(v) and re.fullmatch(r"\d+\.\d+\.\d+", v))
check("windows edition agrees", file_version(WINDOWS_APP) == v)

readme = open(os.path.join(REPO_ROOT, "README.md"), encoding="utf-8").read()
check("README version badge agrees", f"version-{v}-green" in readme)

changelog = open(os.path.join(REPO_ROOT, "CHANGELOG.md"), encoding="utf-8").read()
check("CHANGELOG has a section for this version", f"## [{v}]" in changelog)


# ---------------------------------------------------------------------------
print()
if failures:
    print(f"{len(failures)} check(s) FAILED:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("All checks passed.")
