<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/wordmark-dark.png">
  <img src="brand/wordmark-light.png" alt="ABS Duplicate Finder" width="760">
</picture>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Version](https://img.shields.io/badge/version-2.1.2-green)
![Status](https://img.shields.io/badge/status-stable-brightgreen)

Find, compare and clean up duplicate audiobooks in
[Audiobookshelf](https://www.audiobookshelf.org/).

It reads your ABS book libraries through the API, groups the items that
look like copies of each other, and shows them side by side with the
fields that differ picked out. From any item you can then fix its ABS
metadata, its embedded audio tags and its `metadata.json`, and rename,
move or trash its files and folder.

One Python file. The same file runs on Windows (double-click) and in
Docker.

![Connect, scan, review, clean up](assets/workflow.svg)

## What it catches

- **Same ASIN or ISBN** — the strongest signal, and the one that finds
  copies filed under two different spellings of the author.
- **Same title and author** after normalizing — accents, a leading
  "The", bracketed tags like `(Unabridged)`, and initial spacing, so
  `J.R.R. Tolkien` and `JRR Tolkien` are one person.
- **Same title, different subtitle** — `Atomic Habits` against
  `Atomic Habits: An Easy & Proven Way…`.
- **Similar titles within one author** — fuzzy matching with an
  adjustable threshold, blocked on the author's surname so it never
  compares every book against every other book.
- **Same author and running time** — catches copies whose folders are
  named something useless like `Track 01`. The weakest signal, so these
  are worth a closer look.

Two guards keep series apart: titles whose **numbers** differ
(`Book 1` against `Book 2`) are never paired, and neither are items at
different **positions in the same series**.

![A duplicate group, as the app shows it](assets/duplicate-group.svg)

## What you can do about them

Everything below is off until you turn editing on in Connection
settings.

| Edit | How it is done | Afterwards |
|---|---|---|
| ABS metadata (title, authors, narrators, series, genres, year, ASIN, ISBN, description) | Audiobookshelf API | ABS updates its database, and rewrites `metadata.json` if "Store metadata with item" is on |
| Write metadata, cover and chapters into the audio files | ABS's own embed tool | ABS keeps backups of the originals |
| Embedded tags, directly | `mutagen`, across every audio file in the item | Item rescan |
| `metadata.json` | Written to disk after a JSON check; previous copy saved to `backups/` | Item rescan |
| Rename or move a folder | On disk, inside the mapped library folder only | Library rescan |
| Rename or trash a file | On disk | Item rescan |
| Trash a whole item | Folder moved to trash, item removed from ABS | Dropped from the duplicate list |

## Install

### Docker

```bash
docker run -d --name abs-dupes -p 5057:5057 \
  -v /path/to/abs-dupes/config:/config \
  -v /path/to/your/audiobooks:/library \
  -e PATH_MAP=/audiobooks=/library \
  ghcr.io/gmwestrup/abs-duplicate-finder:latest
```

Or use [`docker/docker-compose.yml`](docker/docker-compose.yml):

```bash
cd docker
docker compose up -d
```

Using Portainer? Paste
[`docker/portainer-stack.yml`](docker/portainer-stack.yml) into
**Stacks → Add stack → Web editor**, and see
[docs/PORTAINER.md](docs/PORTAINER.md) for the step-by-step version.

Then open `http://your-server:5057`.

### Windows

1. Install [Python 3.10+](https://www.python.org/downloads/), ticking
   **Add Python to PATH**.
2. Run `windows/install_windows.bat` once.
3. Double-click `windows/abs_dupes.pyw`. Your browser opens at
   `http://127.0.0.1:5057`.

Settings are saved next to the script.

## Connecting

| Setting | What to enter |
|---|---|
| Server address | The URL you open ABS at, including the port and any sub-path. From Docker use the host's IP, not `localhost`. |
| API token | ABS → Settings → API Keys. An **admin** user's token is needed for editing, rescans and embedding. |
| Path mapping | Only needed for file editing. One per line: `<folder as ABS shows it>=<same folder as this app sees it>` |

Path mapping examples:

```
/audiobooks=/library                      # Docker, library mounted at /library
/audiobooks=Z:\Audiobooks                 # Windows, mapped drive
/audiobooks=\\server\share\Audiobooks     # Windows, network path
```

The left side is the path **Audiobookshelf** reports, not a host path.
The settings page tells you whether each mapped folder was found.

## Configuration

| Environment variable | Default | Purpose |
|---|---|---|
| `ABS_URL` | | Pre-fills the server address |
| `ABS_TOKEN` | | Pre-fills the API token |
| `ABS_VERIFY_SSL` | `1` | Set `0` for self-signed certificates |
| `ABS_EDITING` | `0` | Set `1` to allow editing |
| `PATH_MAP` | | Path mappings, separated by `;` |
| `TRASH_DIR` | `.abs-dupes-trash` | Trash folder name inside each library root |
| `PORT` | `5057` | Web port |

Values saved in the web UI take priority over environment variables.

## Safety

- **Scanning never writes.** Editing stays off until you turn it on.
- **Nothing is deleted.** Trash is a folder inside the library root
  holding a `.ignore` file, so Audiobookshelf skips it. Empty it
  yourself when you are satisfied.
- Every path is checked to stay inside the mapped library folder, and
  names containing `/`, `..` or characters Windows rejects are refused.
- Every change is appended to `abs_dupes_changes.log` as one JSON line.
- Editing forms carry a per-run token, so another web page cannot
  trigger changes.
- Your API token is stored in `abs_dupes_settings.json`, which
  `.gitignore` excludes.

See [SECURITY.md](SECURITY.md) for what the tool changes and how to
reduce the risk.

## How the matching works

1. Every item is reduced to a comparison key: the title lowercased and
   stripped of accents, punctuation, a leading article and junk words
   like `unabridged`; the author with initials joined (`J.R.R.` and
   `JRR` collapse to `jrr`).
2. Exact keys are bucketed — same ASIN, same ISBN, same title and
   author. A bucket that grows unreasonably large is treated as a junk
   value rather than a pile of duplicates and skipped.
3. Fuzzy comparison runs only **within an author's surname block**, so
   the work stays close to linear on a big library. `rapidfuzz` is used
   when present; otherwise it falls back to the standard library's
   `difflib`, which is slower but needs nothing installed.
4. Running-time matches allow about 0.05% drift — roughly 18 seconds on
   a ten-hour book.
5. Matches are merged with a union-find pass, so three copies of one
   book form one group rather than three pairs.

## Contributing and security

- [CONTRIBUTING.md](CONTRIBUTING.md) — what is most useful to send, and
  the invariants a change must not break.
- [SECURITY.md](SECURITY.md) — what the tool can change, and how to
  report a vulnerability.

## Changelog and releases

- [CHANGELOG.md](CHANGELOG.md) — what changed in each version.
- [RELEASING.md](RELEASING.md) — how a release is cut.

## License

MIT. See [LICENSE](LICENSE).
