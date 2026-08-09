---
name: pic2ppt
description: Convert slide screenshots, attached images, rendered presentation pages, PDFs, or reference PPTX files into a fully editable PowerPoint deck. An explicit `$pic2ppt` conversion request—including the minimal prompt “把这些图片还原为可编辑 PPT”—is an explicit request to automatically discover inputs, create or resume one persistent goal, process exactly one page per goal turn, split every visual element into tightly cropped transparent PNGs, rebuild layout text as editable objects, reuse native PPTX assets, keep shared navigation consistent, assemble the final Office/WPS-compatible deck, and run full QA without requiring the long specification.
---

# Pic2PPT

Turn presentation images into editable slides through a persistent, page-gated workflow. Preserve source visuals, rebuild layout text as editable objects, and keep every extraction and restoration decision auditable.

## Zero-configuration invocation contract

Treat any explicit `$pic2ppt` request to convert one or more images into an editable PPT as the user's explicit authorization to execute the complete default workflow and create a persistent goal. The sentence below is sufficient by itself:

```text
使用 $pic2ppt，把这些图片还原为可编辑 PPT
```

For this minimal invocation:

1. Discover attached, referenced, or clearly staged source images and any optional PPTX/PDF reference files.
2. Infer or create the project root without asking when there is one safe choice.
3. Inventory pages, create or resume one goal, initialize the state machine, and immediately split page 1 in the same turn.
4. On automatic goal continuations, process the exact next page and stage. Do not require the user to type “continue”.
5. Process exactly one page in one stage per turn: split all pages first, then restore all pages, then assemble and validate.
6. Apply the full-fidelity rules in this skill and its references. Never downgrade the work because the prompt is short.

Ask a question only when no source image can be found, multiple project roots are equally plausible, or reference-slide mapping is materially ambiguous. Do not ask the user to restate the long requirements.

## Required reading

Read these files completely at the indicated stage:

- Always read [references/workflow.md](references/workflow.md) before taking project actions.
- Before splitting a page, read [references/quality-standard.md](references/quality-standard.md).
- Before writing manifests or validating assets, read [references/manifest-schema.md](references/manifest-schema.md).
- Before restoring a page or assembling the deck, read [references/restoration.md](references/restoration.md).
- When inspecting, creating, or editing PPTX files, also load the environment's PowerPoint/presentation skill and follow its rendering and validation requirements.

Set `PIC2PPT_SKILL_DIR` to the directory containing this `SKILL.md`. Resolve every bundled script from that directory; do not assume the project working directory is the skill directory.

## Initialize the project

1. Resolve `<project_root>` in this order:
   - use an explicit user path;
   - if supplied files already share a parent directory named `源`, use its parent;
   - if the current workspace contains `源`, use the current workspace;
   - otherwise create a collision-free `<workspace>/pic2ppt-project` directory and copy, never move, supplied files into its `源/` directory in user-given order.
2. Treat attached/referenced images as primary pages. Treat attached PPTX/PDF files as reference libraries unless there are no primary images.
3. Never embed the user's path or document names in this skill.
4. Use this generic project structure:

   ```text
   <project_root>/
   ├── 源/      # slide images, optional source PPTX/PDF, reference files
   ├── 素材/    # one subdirectory per split page
   ├── 还原/    # one subdirectory per restored page, QA, final deck
   └── work/    # disposable intermediate renders and diagnostics
   ```

5. Run:

   ```bash
   python "$PIC2PPT_SKILL_DIR/scripts/init_project.py" "<project_root>"
   python "$PIC2PPT_SKILL_DIR/scripts/inventory_sources.py" "<project_root>"
   ```

6. Derive the number and natural order of pages from `还原/source_inventory.json`. If image order and PPTX page correspondence are ambiguous, ask one concise question before editing.

## Track the whole job as one goal

- Treat an explicit `$pic2ppt` conversion invocation as an explicit goal request. After inventory determines `<N>`, call `get_goal`; create one goal from the template in `references/workflow.md` when no unfinished goal exists. Do not set a token budget unless the user supplies one.
- If an unfinished goal already tracks the same Pic2PPT project, resume it. If an unrelated unfinished goal exists, do not replace it; report the conflict and wait for user direction.
- Make the goal cover intake, every split page, every restored page, final assembly, and QA. Do not create a second goal for individual pages.
- Initialize `还原/pic2ppt_state.json` with:

  ```bash
  python "$PIC2PPT_SKILL_DIR/scripts/update_state.py" init "<project_root>" --total-pages <N>
  ```

- At the start of every turn, read both the active goal and the state file.
- Process exactly one page in one stage per turn. Never split or restore page `N+1` in the same turn, even when time remains.
- Split all pages before restoring page 1 unless the user explicitly changes the order.
- Use the state script to reject skipped pages:

  ```bash
  python "$PIC2PPT_SKILL_DIR/scripts/update_state.py" begin "<project_root>" --stage split --page <N>
  python "$PIC2PPT_SKILL_DIR/scripts/update_state.py" complete "<project_root>" --stage split --page <N>
  ```

- Keep the goal active between page turns. Mark it complete only after the final PPTX and all QA gates pass.
- On the initial invocation, continue from intake directly into `split page 1`; do not stop after creating the inventory and state files unless blocked.

## Split one page

1. Render or open only the current page at original resolution.
2. Classify every component: background, frame, panel, color block, icon, bullet, connector, chart, photo, complete illustration, or native graphic.
3. Remove layout copy from visual assets. Preserve text that is inherently part of a chart, screenshot, photograph, logo, or complete illustration.
4. Keep a complete illustration intact; do not recursively split its internal marks.
5. Prefer exact native objects from a corresponding source PPTX when the screenshot is blurry or incomplete. Use the PPTX as an asset library, not as an excuse to skip the page audit.
6. Export every component as an individual RGBA PNG with a tight native-size crop and clean alpha edges. Do not enlarge tiny assets to a page-sized canvas.
7. Record source-pixel, normalized, and restoration coordinates in both JSON and CSV manifests.
8. Recompose the page from the PNGs without layout text, generate contact sheets and alpha diagnostics, then run:

   ```bash
   python "$PIC2PPT_SKILL_DIR/scripts/validate_assets.py" "<project_root>/素材/page_###"
   ```

9. Perform a visual fix-and-reverify cycle before completing the page state.

## Restore one page

1. Put every current-page PNG back using the recorded mapping. Preserve each asset's aspect ratio.
2. Rebuild layout copy as independent editable text boxes. Correct obvious OCR or AI-generated structural errors without changing the intended meaning; record corrections.
3. Reuse native editable shapes, tables, charts, icons, and text from the corresponding source PPTX when they are clearer and semantically equivalent.
4. Copy a single shared top/side navigation group across pages, then change only its editable labels. Keep its position, box size, typeface, font size, color, and spacing identical.
5. If source ratios differ, use a documented contain/letterbox mapping by default. Adapt group layout only when authorized; never distort individual assets.
6. Save the per-page PPTX or build artifact under `还原/page_###/`, render it, and compare it with the source page and adjacent restored pages.
7. Perform a visual fix-and-reverify cycle before completing the page state.

## Assemble and validate

1. Merge restored pages in natural order into `还原/final/`.
2. Keep all rebuilt text editable; do not flatten slides into background images.
3. Render the final deck in a real office engine and inspect every page at full size and as a montage.
4. Run:

   ```bash
   python "$PIC2PPT_SKILL_DIR/scripts/validate_pptx.py" "<final.pptx>" --project-root "<project_root>" --expect-slides <N>
   ```

5. Verify Office/WPS-compatible `.pptx`, slide count, page order, image counts, editable text, overflow, font fallback, and shared-navigation consistency.
6. Use an independent visual QA pass for complex decks. Fix every mandatory issue and reverify.
7. Complete the goal only when all pages, manifests, renders, and the final deck are present and validated.

## Privacy and fidelity rules

- Keep this skill generic. Never add personal names, organization names, confidential titles, or user-specific absolute paths to skill files, examples, or metadata.
- Do not invent missing visual content. Recover from native sources when possible; otherwise flag uncertainty.
- Do not delete or overwrite source material. Preserve unrelated user files and existing changes.
- Treat coordinate manifests and state files as deliverables, not temporary notes.
