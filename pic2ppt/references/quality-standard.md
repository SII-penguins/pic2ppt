# Visual extraction quality standard

## Contents

1. Element boundary
2. Text classification
3. Crop and alpha
4. Native-source recovery
5. Required QA

## 1. Element boundary

Create one PNG for each independently positionable visual object:

- page background or meaningful background decoration;
- frame, panel, tab, banner, color block, rule, and shadow when independently layered;
- icon, bullet, badge, arrow, connector, and decorative mark;
- chart, table screenshot, photograph, diagram, or illustration treated as one semantic object;
- repeated components as separate files when they occupy separate positions.

Do not merge independent objects merely because they touch. Do not split a semantic illustration into its internal lines, labels, and marks.

## 2. Text classification

Remove and later rebuild as editable text:

- page titles and navigation labels;
- headings, body copy, captions, callouts, list text, and route labels;
- text inside ordinary layout cards, tables, and shapes when it can be reconstructed reliably.

Retain inside the PNG:

- text baked into a photograph or screenshot;
- chart axis labels, legends, equations, instrument readouts, and diagram annotations that belong to a complete illustration;
- logos and brand marks that are inherently graphical.

When classification is ambiguous, prefer editability for simple layout text and semantic integrity for complete illustrations. Record the decision in `text_inventory.json`.

## 3. Crop and alpha

- Preserve source pixel dimensions whenever possible.
- Crop to the actual visible bounding box plus only the minimum antialiasing/shadow margin.
- Keep small assets small. Never place them on a full-slide transparent canvas.
- Export RGBA PNG, including fully opaque panels, so format and stacking behavior remain consistent.
- Eliminate background color contamination with edge-aware masks. Do not threshold so aggressively that pale chart lines or glyphs disappear.
- Inspect against white, mid-gray, black, and checkerboard backgrounds.
- Reject visible halos, residual rectangles, jagged diagonals, duplicate shadows, premultiplied dark fringes, and clipped terminal pixels.
- Preserve soft source shadows and semitransparent antialiasing where they are intentional.

## 4. Native-source recovery

When a reference PPTX exists:

1. Render its candidate slide and visually confirm the match.
2. Inspect native objects before extracting from the screenshot.
3. Reuse embedded images at their native resolution.
4. Reuse editable vector shapes, tables, charts, and text when their content matches.
5. Preserve source crop and transform parameters.
6. Record `source_origin`, reference filename, slide index, and object identifier in the manifest.

Do not silently substitute a merely similar object. Do not rasterize editable native text unless it is inherent to a complete illustration.

## 5. Required QA

For every split page:

1. Verify manifest count equals PNG count.
2. Verify all PNGs are readable RGBA and dimensions match the manifest.
3. Recompose assets at recorded coordinates on a blank canvas.
4. Compare the recomposition with the source after masking layout text regions.
5. Generate contact sheets at useful scale; do not judge tiny assets only from thumbnails.
6. Generate alpha diagnostics and inspect suspicious edges at native resolution.
7. Confirm every visible source element is represented exactly once.
8. Confirm no layout copy remains outside complete illustrations.
9. Make at least one correction or explicitly record that no correction is warranted, then reverify.

