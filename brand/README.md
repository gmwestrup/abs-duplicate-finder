# Brand assets

| File | Use |
|---|---|
| `logo.svg` | The mark. Use this wherever it will be shown at 32px or larger. |
| `logo-small.svg` | Simplified mark with the spine bands removed, for 24px and below. |
| `logo-512.png` … `logo-64.png` | Raster copies of the mark. |
| `favicon.ico` | Multi-size icon (16, 24, 32, 48, 64, 128, 256). Sizes up to 24 use the simplified mark. |
| `wordmark-light.png` / `wordmark-dark.png` | Mark, name and tagline, for the README header and release pages. |

The app itself carries the mark inline as a data URI, so it keeps working as a single file
with no extra downloads.

## Colors

| Role | Hex |
|---|---|
| Shelf green (background) | `#2D5A4B` |
| Paper (first copy, shelf) | `#E7EBE4` |
| Flag gold (duplicate copy) | `#D6A02A` |
| Ink | `#1B252D` |

The mark is two identical books on a shelf, with the second one flagged gold — the same
green shelf and gold flag the app uses to mark a duplicate group.

## Making the icons again

Edit `logo.svg`, then re-render the PNGs and `favicon.ico` at the sizes in the table above.
Keep the simplified mark for 24px and below: at that size the spine bands turn to mud.
