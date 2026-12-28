# Contributing

Thanks for looking at this. The matching rules in
`abs-duplicate-finder` have been shaped by real, messy audiobook
libraries, and that is the most valuable kind of contribution it can
get.

## The single most useful thing you can do

Open an issue with **a real (anonymized) pair of items the tool gets
wrong**. Concretely:

1. Both titles and authors exactly as Audiobookshelf shows them —
   change private details if you must, but keep the *shape*: initials,
   punctuation, accents, subtitles, bracketed tags, series numbering
2. The running time and ASIN or ISBN of each, if you have them
3. What the tool did — grouped them, missed them, named the wrong
   match reason
4. What it should have done

A pair that must **not** be grouped is just as useful as one that
should have been. Both go straight into the smoke test.

## Code contributions

- The whole tool is one file, kept byte-identical in `docker/` and
  `windows/`. **Edit `docker/abs_dupes.pyw`, then copy it over
  `windows/abs_dupes.pyw`** — the smoke test fails if they drift.
- The matching logic worth knowing: `norm_title` and `main_title`
  (title normalization), `norm_author` (initial joining, surname
  extraction), `number_tokens` and `series_seq` (the guards that keep
  series entries apart), `similarity`, `find_duplicates` (bucketing,
  surname blocking, union-find merging) and `describe_group`.
- Add a test for any matching change in `tests/test_smoke.py`. It uses
  plain asserts, so no extra tooling is needed:

  ```
  pip install -r requirements.txt
  python tests/test_smoke.py
  ```

  Matching fixes that "obviously work" have a habit of regressing an
  earlier case, so please include the pair that was wrong **and** a
  pair that must still not be grouped.
- Run `python -m py_compile docker/abs_dupes.pyw` before opening a PR.
  CI runs this plus the smoke test on Python 3.10 and 3.12.
- Add a line under `## [Unreleased]` in `CHANGELOG.md`. Don't bump the
  version in a PR; releases are cut by the maintainer (see
  [RELEASING.md](RELEASING.md)).

## Hard invariants

A contribution must not break any of these.

- **Scanning never writes.** The scan path makes `GET` requests only.
- **Editing is opt-in.** Every editing route refuses to run unless the
  `editing` setting is on, and that default is off.
- **Nothing is deleted.** Removal means moving into the trash folder
  inside the library root. No `os.remove`, no `shutil.rmtree` on
  library content.
- **Paths stay inside the mapping.** Every file operation goes through
  the containment check against the mapped root, and user-supplied
  names go through the name check. Don't add a path that skips either.
- **The editions stay byte-identical.** One file, copied, not two files
  that drift.
- **Series entries stay apart.** Items whose titles carry different
  numbers, or different positions in the same series, must never be
  paired by the fuzzy matcher.
- **`metadata.json` is validated and backed up** before it is written.
- **The config folder holds the only state.** The tool must keep
  working when it starts with an empty config folder.

## What NOT to send

- Anything that makes editing on by default, or that lets an editing
  route run without the setting.
- Hard deletes, "empty the trash automatically", or anything that
  removes files outside the trash folder.
- Auto-merging or auto-trashing based on a match. Every destructive
  action is a human decision; the tool's job is to show the evidence.
- Matching changes that drop the number and series guards to catch more
  duplicates. A false positive here costs someone an audiobook.
- A login page or an "expose to the internet" mode. This is a LAN tool;
  see [SECURITY.md](SECURITY.md).
- Real library data, personal paths, IP addresses or usernames in the
  diff.

## Questions and ideas

Open an issue. For a feature idea, a short description of the real
clean-up problem it would solve is more useful than a spec. This
project grows from actual library pain, not speculative features.
