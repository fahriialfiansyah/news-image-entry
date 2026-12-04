# Thursday 3 December 2026 in one image

An entry for the make.fun bounty *Sum up 3 December's world news in one image* (`news-image-20261203`).

`main.ts` (Node 22, standard library only) copies `entry.png` to `/output/entry.png`, or to `$MAKEFUN_OUTPUT_DIR`
when that is set. It needs no network and writes the same bytes on every run.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## How the image is made

`entry.png` is a one-page illustrated front page of the day's world news, rendered from the files in `render/`:

- `render/stories.json` holds the stories: every one happened, or was first reported, on Thursday 3 December 2026,
  with its outlets and a status (OFFICIAL, CONFIRMED, REPORTED or CLAIM).
- `render/scenes.py` draws each story's illustration as SVG.
- `render/worldmap.py` projects Natural Earth outlines (Robinson projection) for the locator map.
- `render/build.py` lays the page out as HTML, screenshots it at 1024 x 1024 in headless Chromium and reports any
  text that overflows its box.

```sh
WORLD_ATLAS_DIR=<dir with world-atlas land-50m.json> FONT_DIR=<dir with the fonts> \
  python3 render/build.py render/stories.json entry.png
```

The map outlines come from the `world-atlas` npm package (Natural Earth, public domain) and the fonts are Source
Serif 4 and Inter (SIL Open Font License); neither is shipped here, since the entry only copies the finished image.

The illustrations are drawn in code; they are not photographs.

## Licence

MIT, see `LICENSE`.
