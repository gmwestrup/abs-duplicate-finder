# Security

## What this tool can change

`abs-duplicate-finder` is read-only until you tick **Allow editing,
renaming and moving to trash** in Connection settings. With editing on,
it changes things in two different places:

**Through the Audiobookshelf API** — metadata edits, the "write
metadata into the audio files" action (which is ABS's own embed tool,
and keeps backups of the originals), item and library rescans, and
removing an item's database entry. ABS stays the source of truth.

**Directly on disk**, inside the folders your path mapping covers —
writing embedded tags with `mutagen`, overwriting `metadata.json`,
renaming and moving files and folders, and moving things to trash.

- **Nothing is deleted.** Files and folders are moved to a trash folder
  (default `.abs-dupes-trash`) inside the library root, which gets a
  `.ignore` file so Audiobookshelf does not import it. You empty it
  yourself once you are satisfied.
- **`metadata.json` is backed up** to `backups/` in the config folder
  before it is overwritten, and rejected outright if it is not valid
  JSON.
- **Paths are contained.** Every file operation resolves the real path
  and refuses anything that lands outside the mapped library folder.
  Names containing `/`, `\`, `..`, control characters, or the reserved
  Windows device names are refused.
- **Back up first.** Take a copy of your library, or at least try a
  single item, before a bulk clean-up. Writing tags rewrites the audio
  files in place.
- **Editing needs an admin token.** Metadata edits, embedding and
  rescans all fail with a read-only token, which is a reasonable way to
  run it if you only want the scan.

## Your data

Settings, scan results, dismissals and the change log are written to
the config folder — `/config` in Docker, next to the script on Windows:

- `abs_dupes_settings.json` — **contains your Audiobookshelf API
  token**
- `abs_dupes_last_scan.json` — titles, authors and paths from your
  library
- `abs_dupes_dismissed.json`
- `abs_dupes_changes.log` — one JSON line per change made

All four are listed in `.gitignore`. Check before attaching any of them
to an issue, and anonymize paths and titles if you would rather not
share them.

## Network

The app talks to one host: the Audiobookshelf server you point it at.
It sends no telemetry and contacts no other service. `ABS_VERIFY_SSL=0`
turns off certificate checking for self-signed setups — only use it on
a network you trust.

The web page itself loads a font from Google Fonts, so a browser with
no internet access falls back to a system font. Nothing about your
library is sent there.

## Don't put it on the internet

This is a single-user tool with **no login**. It runs on Flask's
development server, which is not built to face the public, and anyone
who reaches the port can read your library and — with editing on —
rename and trash your files. Keep it on your LAN or behind a VPN. If
you must expose it, put it behind a reverse proxy that requires
authentication.

## Reporting a vulnerability

Please use GitHub's private reporting: **Security → Report a
vulnerability** on this repository. Include what you found and how to
reproduce it. Please don't open a public issue for security problems.
