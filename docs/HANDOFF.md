# Handoff notes

Where the project stands and how to pick it up in a new session. Architecture and conventions are in `CLAUDE.md` at the repository root.

## Status

- **v1 is merged into `main`**: [skittle-brau/atelier-photo-imposer#1](https://github.com/skittle-brau/atelier-photo-imposer/pull/1).
- Everything in the README's feature list works and was checked end to end (see "Testing" below).
- No open bugs are known.

### The original brief

> Upload a large batch of photos; crop them to 5×7 in by default, with other common sizes and a custom size; rotate them to suit the image ratio; set gutters and margins; set the output sheet (common ISO sizes plus SRA3); automatic imposition; quantities per photo; optional bleed (3 mm default); download a high-quality PDF to print.

All of that is done. The user's previous workflow was cropping each photo by hand, then placing them in InDesign or Bridge and exporting a PDF. This tool replaces that.

### Decisions made, and why

| Decision | Reason |
| --- | --- |
| Single static `index.html`, pdf-lib from cdnjs | Same as the sibling atelier-imposer; nothing to install or build |
| JPEGs embedded byte for byte, cropped by clipping | No recompression; best print quality. Costs file size, so there is a Resample mode |
| Hand-built DCTDecode XObjects instead of pdf-lib's `embedJpg` | Keeps the embedded ICC profile and inverted Adobe CMYK |
| One print size per job | Keeps imposition to grids. Mixed sizes would need real bin packing |
| Mixed-orientation layouts limited to a main grid plus one strip | Always guillotine-cuttable and easy to explain in the cut chart |
| Bleed taken from the photo, clipped to half the gap to a neighbour | A gutter of twice the bleed gives full bleed everywhere; smaller gutters stay clean |
| Prints turned 90° anticlockwise (top to the left) when the slot is the other way round | One consistent rule; marked by the preview |
| Defaults: 5×7 in, SRA3, 3 mm bleed, 6 mm gutters, 10 mm margins, mm units | From the brief; 6 mm gutter = 2 × bleed |
| Photos held in memory only, with 480 px thumbnails | Big batches stay light; originals are re-read from the `File` when building the PDF |

### Known limits

- HEIC only opens where the browser can decode it (Safari). Elsewhere, export to JPEG.
- Photos are lost on reload. Settings and saved setups persist.
- A PNG's own EXIF orientation or ICC profile is ignored (rare for photos).
- Very large batches in original-pixels mode make a PDF as large as the photos combined, all built in memory.
- Non-JPEG formats are re-encoded as JPEG at quality 0.97 in original-pixels mode.

## Ideas for next steps

Nothing here was requested yet. Check with the user before starting any of it.

- Mixed print sizes in one job (for example 5×7 and 4×6 together), which needs a packing algorithm
- Remember photos between sessions (IndexedDB)
- Drag to reorder photos; group copies of one photo together or spread them across sheets
- Optional white border or caption under each print
- Double-sided output (backs with a logo or text)
- Split very large jobs into several PDFs
- Pinch-to-zoom in the crop editor on touch screens
- An "apply this crop to all photos" option, for example for top-aligned crops

## Testing

There is no automated test suite, but `tests/` has a tested harness that checks the PDF against the on-screen preview pixel by pixel.

- `tests/make_photos.py`: makes 7 test photos (EXIF orientations 3, 6 and 8, an sRGB ICC profile, CMYK, PNG, WebP, a progressive JPEG). A red bar marks each photo's visual top and a blue bar its visual left, so a wrong rotation is obvious.
- `tests/check.js`: loads the page in headless Chromium with Playwright, adds the photos, optionally runs some JavaScript in the page first, and saves each sheet's preview, a screenshot and the built PDF.
- `tests/diff.py`: rasterises the PDF with `pdftoppm` and compares each page with its preview.

Needs Python with Pillow, Node with Playwright, poppler-utils (`pdftoppm`, `pdfimages`) and a local copy of pdf-lib 1.17.1. The page loads pdf-lib from cdnjs, which the harness redirects to the local copy. Run from the repository root:

```bash
mkdir -p /tmp/api/photos /tmp/api/out /tmp/api/lib
```

```bash
python3 tests/make_photos.py /tmp/api/photos
```

```bash
(cd /tmp/api/lib && npm pack pdf-lib@1.17.1 && tar xzf pdf-lib-1.17.1.tgz)
```

```bash
node tests/check.js . /tmp/api/photos /tmp/api/out /tmp/api/lib/package/dist/pdf-lib.min.js "S.photos[0].zoom = 2; S.photos[1].fit = 'fit'"
```

```bash
python3 tests/diff.py /tmp/api/out
```

A good result is a mean difference of about 2.5 or less, with roughly 1% or less of pixels off by more than 60 (mixed layouts have more edges, so they score a little higher). That difference is anti-aliasing along edges and marks. Also look at `/tmp/api/out/pdf-1.png`: every red bar should be at the top of its print, or at the left of a turned print.

`pdfimages -list /tmp/api/out/out.pdf` should list the JPEGs at their original pixel size, with `icc` for the profiled one and `cmyk` for the CMYK one.

The optional last argument to `check.js` is JavaScript run in the page before building. Scenarios worth covering after geometry changes:

```text
S.photos[0].zoom = 2; S.photos[0].cx = 0.3; S.photos[0].cy = 0.7; S.photos[2].rot = 90; S.photos[3].orient = 'landscape'
st.print = '4x6'; st.printW = 4 * 72; st.printH = 6 * 72; st.sheet = 'a3'; st.sheetW = 297 * MM; st.sheetH = 420 * MM
st.gx = 0; st.gy = 0
st.image = 'resample'; st.ppi = 150
st.grid = 'manual'; st.cols = 3; st.rows = 2; st.cellOrient = 'landscape'
```

The second one gives a mixed layout (5 × 4×6 on A3: a 1×2 portrait grid plus a 1×3 landscape strip).

For UI changes, also check the crop editor (drag, wheel zoom, arrow keys, `[` and `]` to step through photos) and that the page has no horizontal scroll at 1500, 1100 and 390 px wide, in both light and dark mode.
