# Editable slide restoration

## Contents

1. Canvas and mapping
2. Object placement
3. Editable text
4. Native PPTX reuse
5. Shared navigation
6. Final QA

## 1. Canvas and mapping

Determine the source aspect ratio before placing objects.

- If source and target ratios match, use one uniform scale and zero or centered offsets.
- If ratios differ, default to `contain`: preserve the entire source composition, center it, and use neutral side/top margins.
- Reserve a shared navigation band only when the deck requires one. Translate the remaining page body as one group and record the offset.
- Do not use independent x/y scaling on individual assets.
- If the user authorizes adaptive reflow, reposition semantic groups while preserving each asset's aspect ratio and record every group transform.

## 2. Object placement

- Use every page asset exactly once unless a manifest explicitly marks it optional or shared.
- Preserve manifest order as the default z-order.
- Reuse shared navigation assets in addition to page assets when required.
- Use explicit contain geometry for icons with different native ratios inside a common navigation box.
- Keep bullets as visual assets when they were extracted independently; keep bullet text editable.
- Add descriptive alt text or object names where supported.

## 3. Editable text

- Rebuild layout copy as independent text boxes or editable table/chart objects.
- Preserve reading order and semantic grouping.
- Match typeface, size, weight, color, alignment, line spacing, margins, rotation, and vertical alignment.
- Use explicit line breaks only when required by the source; otherwise allow normal wrapping.
- Correct obvious OCR substitutions, broken punctuation, duplicated words, malformed symbols, and AI-generated structural errors. Keep a correction log.
- Preserve scientific symbols and Unicode characters such as `μ`, subscripts, superscripts, and mathematical operators.
- Use fonts available in both Office and WPS when possible; document fallback mappings used during local QA.
- Never use screenshots of layout text to hide OCR uncertainty.

## 4. Native PPTX reuse

Prefer targeted reuse from a visually confirmed reference slide:

- copy editable text, table, chart, group, or vector shape when it exactly matches;
- extract original embedded images rather than rendered screenshots;
- retain crop, rotation, transparency, and grouping;
- do not import an entire reference slide when only a few objects are needed;
- do not overwrite source decks.

When an imported native object conflicts with the target screenshot, the screenshot determines layout and the native object supplies clean content.

## 5. Shared navigation

Create one canonical top/side navigation group from the clearest confirmed source:

- fixed box positions and dimensions;
- fixed font faces, font sizes, colors, and spacing;
- fixed icon contain boxes and divider lines;
- fixed active/inactive styles;
- editable label text only.

Copy this group to every restored slide. Change only page-specific labels or active states. Compare adjacent pages side by side at full resolution.

## 6. Final QA

For each page and the final deck:

- render with an Office-compatible engine;
- compare source and restoration side by side;
- inspect all text at 100% and montage scale;
- run overflow and out-of-bounds checks;
- count picture objects against page manifests;
- confirm layout text remains editable;
- confirm embedded illustration text remains within its image;
- verify shared navigation geometry across slide XML or object inspection;
- open the exported `.pptx` in at least one real presentation engine;
- perform an independent visual review and a fix/reverify cycle.

