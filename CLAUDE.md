# CLAUDE.md

Guidance for Claude (and anyone else) working on this repository. Read `docs/HANDOFF.md` too: it has the project status, the backlog and the test recipe.

## What this is

Atelier Photo Imposer: a browser tool that takes a batch of photos, crops each to a print size (5 × 7 in by default), turns prints to suit each photo's orientation, imposes them on a press sheet (SRA3 by default) with gutters, margins, bleed and crop marks, and downloads a print-ready PDF.

It is the photo sibling of [skittle-brau/atelier-imposer](https://github.com/skittle-brau/atelier-imposer), which imposes PDFs. Both share the same look, CSS tokens, control-binding pattern and single-file structure; keep them consistent.

## Shape of the code

- **Everything is in `index.html`**: CSS, markup and one inline script. No build step, no package.json, no framework. Open the file in a browser to run it.
- The only dependency is **pdf-lib 1.17.1** from cdnjs (`PDFLib` global). Fonts come from Google Fonts. Nothing else loads from the network, and photos never leave the browser.
- Script sections are marked with `// ---------- name ----------` comments: affine maths, photo geometry, layout, reading photos, PDF output, controls, update / render, photo tray, crop editor, download, presets, misc UI.

### Key state

- `st`: settings, persisted to `localStorage["photoimposer.settings"]`. Defaults in `DEF`. Lengths are stored in **PDF points** (1/72 in) and converted for display by `fmt()` and the `data-len` inputs.
- `S.photos`: the batch. Each photo is `{ id, name, file, kind: "jpeg"|"png"|"other", exif, w, h, thumb, qty, rot, fit, orient, zoom, cx, cy }`. `w`/`h` are the browser-oriented (EXIF already applied) pixel size; `rot` is the user's extra rotation in degrees clockwise; `fit` is `null` to follow `st.fit`; `cx`/`cy`/`zoom` describe the crop. Photos are not persisted.
- `S.plan`: the output of `makePlan()`: layout `L`, `sheets` (an array per sheet of the photo in each cell, or `null`), warnings and counts.

### Control binding

Inputs carry `data-k="settingName"`; `data-len` marks a length in the current unit, `data-int` an integer. `readControl` / `writeControls` / `onChange` handle them generically. `data-show="key=value|key2!=value&…"` hides elements conditionally (`applyShows`). Add new settings the same way rather than wiring listeners by hand.

### Geometry (the part to be careful with)

- All sheet geometry is in PDF space: points, origin bottom-left, y up. The canvas preview flips once at the end (`toCv`).
- Affine matrices are `[a, b, c, d, e, f]` in the PDF/canvas convention. `mul(m, n)` applies `n` first; `chain(A, B, C)` applies A, then B, then C.
- A photo is drawn with one matrix built as: **source unit square → rotated photo** (`EXIF_M[orient]` then `userRotM(rot)`), **→ print space** (`rectM(pl.win, pl.dst)` from `placement()`), **→ sheet** (`cellM()`, which turns the print 90° anticlockwise, top to the left, when its slot is the other way round), **→ canvas** (preview only).
- The **same** `placement()` / `cellM()` / `markSegs()` feed both the canvas preview and the PDF, so they always agree. Never special-case one side.
- In the preview, thumbnails are already EXIF-oriented by the browser, so the preview chain starts at `userRotM`. In the PDF, original JPEG bytes are not oriented, so the chain starts at `EXIF_M`.
- `layout()` tries both sheet orientations and both slot orientations, plus (with `st.mix`) a main grid with a strip of opposite-orientation slots beside or below it. It returns `L.blocks` (one or two grids), `L.cells` (each with its own bleed `ext`, clipped to half the gap to any neighbour) and `L.bbox`.

### PDF output

- Original-pixels mode: JPEGs are embedded byte for byte as DCTDecode XObjects by `jpegXObject()`, built by hand rather than with `embedJpg`, so the embedded ICC profile and the Adobe CMYK Decode array are kept. Cropping is done with a clip path. `pdfReady()` decides which JPEGs can pass through; PNGs use `embedPng`; anything else is decoded by the browser and re-encoded as a quality-0.97 JPEG.
- Resample mode: each crop is drawn to a canvas at `st.ppi` (never upsampled) and stored as a quality-0.93 JPEG.
- Each photo is embedded once and drawn with `concatTransformationMatrix` + `drawObject`, however many copies there are.

## Conventions

- Keep it a single static file. If something truly needs splitting out, discuss it first.
- Match the existing style: compact functions, double quotes, semicolons, short comments only where the reason is not obvious.
- Lengths in points internally; units only at the UI edge.
- UI copy is plain and sentence case. Keep the colour tokens on `:root` with the dark-mode overrides, and keep the 860 px (phone) and 1240 px (tray moves under the sheet) breakpoints working with no sideways scroll.
- Commits use conventional prefixes (`feat:`, `fix:`, `docs:`).

## Checking a change

There is no automated test suite. After changing geometry or PDF output, run the harness in `tests/` as described in `docs/HANDOFF.md`: it generates test photos, drives the page with Playwright, rasterises the PDF with `pdftoppm` and diffs it against the preview canvas. At minimum, load sample photos in a browser, open the crop editor and download a PDF.
