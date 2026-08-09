# Page-gated workflow

## Contents

1. Project intake
2. Goal objective template
3. Turn protocol
4. State transitions
5. Source matching
6. Deliverables

## 1. Project intake

The minimal explicit invocation `使用 $pic2ppt，把这些图片还原为可编辑 PPT` activates the complete workflow, including automatic goal creation or resumption. Do not require the user to supply the long-form specification.

Resolve the project root deterministically:

1. Use an explicit user path.
2. If supplied files are already in one `源/` directory, use its parent.
3. If the current workspace contains `源/`, use the workspace.
4. Otherwise create `<workspace>/pic2ppt-project`; if it exists and is unrelated, append the smallest unused numeric suffix.
5. Copy supplied files into the new `源/` directory without moving or overwriting originals. Preserve user-supplied page order using stable `slide_###` names when filenames do not encode order.

Resolve these values before page work:

- `project_root`
- ordered page-image list
- optional source PPTX/PDF list
- target slide ratio, defaulting to 16:9 only when the user does not specify
- preferred output language and fonts
- page-to-reference-slide mapping when it is not one-to-one

Treat supplied images as primary pages and PPTX/PDF files as reference libraries unless there are no primary images. Natural-sort page files. Ignore hidden files and intermediate renders. Never infer a page match solely from similar filenames when multiple PPTX files exist.

## 2. Goal objective template

Use this template whenever the user explicitly invokes `$pic2ppt` for an image-to-editable-PPT conversion. That invocation is the explicit goal request:

```text
Convert every ordered source page in <project_root>/源 into a fully editable PowerPoint deck. First split pages 1..<N>, exactly one page per turn, into individual tightly cropped RGBA PNG elements with clean transparency, preserved embedded illustration text, removed layout copy, and complete coordinate manifests under <project_root>/素材/page_###. After every page passes recomposition and alpha QA, restore pages 1..<N>, exactly one page per turn, using every PNG at its recorded position, editable text boxes, optional native assets from corresponding reference PPTX slides, and identical shared navigation. Finally assemble an Office/WPS-compatible PPTX under <project_root>/还原/final and complete only after structural, render, overflow, font, asset-count, and independent visual QA pass.
```

Keep source-specific titles and names out of the reusable skill. They may appear only in the user's project goal and project outputs.

## 3. Turn protocol

On the first invocation:

1. Resolve or create the project root.
2. Initialize the project and inventory sources.
3. Create or resume the single project goal.
4. Initialize the page state.
5. Read the split-quality and manifest references.
6. Begin and finish `split page 1`, including its fix-and-reverify QA cycle.
7. Yield after page 1; let the goal continuation start the next page automatically.

On every continuation turn:

1. Read the active goal if available.
2. Read `还原/pic2ppt_state.json`.
3. Confirm the state allows exactly one action: `split page N`, `restore page N`, or `finalize`.
4. Announce the current page and stage in commentary.
5. Mark the action `in_progress` with `update_state.py begin`.

During the turn:

- Work only on the current page.
- Use the current page's source image and corresponding reference slide.
- Do not pre-build the next page's extraction or restoration artifacts.
- Diagnostic reads of other pages are allowed only to verify shared style or locate a reference asset.

At the end of the turn:

1. Finish current-page QA.
2. Mark the action complete.
3. Report asset counts, text decisions, QA evidence, and next state.
4. Yield. Do not start the next page or ask the user to type “continue”.

If blocked, record a failure message and leave `next_page` unchanged. Do not skip ahead.

## 4. State transitions

```text
intake -> split(1) -> ... -> split(N)
       -> restore(1) -> ... -> restore(N)
       -> finalize -> complete
```

The state script enforces:

- all split pages complete before restoration;
- strictly increasing page order;
- one in-progress action at a time;
- finalization only after all restored pages complete.

## 5. Source matching

Use reference PPTX content in this priority order:

1. Exact corresponding slide confirmed by index or visual match.
2. Shared master/navigation object confirmed across adjacent slides.
3. Reusable icon, table, chart, or vector from another confirmed slide.
4. Raster extraction from the rendered page.
5. Manual vector reconstruction only when sources cannot supply a clean asset.

Never copy unrelated source-slide text simply because the geometry is similar.

## 6. Deliverables

Each split page must contain:

- one PNG per visual element;
- `page_###_manifest.json`;
- `page_###_coordinates.csv`;
- `page_###_text_inventory.json`;
- a text-free recomposition render;
- contact sheets and alpha diagnostics under `work/` or `还原/qa/`.

Each restored page must contain:

- a page-level PPTX or reproducible build source;
- a full-slide render;
- a text inventory/correction log;
- QA results.

The final deliverable must contain:

- the combined editable PPTX;
- a restoration-layout specification;
- full-deck renders or montage;
- validation results.
