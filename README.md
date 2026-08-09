# Pic2PPT

**English** | [简体中文](README_zh-CN.md)

Turn slide images into a fully editable PowerPoint deck with one short prompt.

```mermaid
flowchart LR
    A["Slide images / PDF / reference PPTX"] --> B["Automatic persistent Goal"]
    B --> C["Split one page per turn"]
    C --> D["Restore one page per turn"]
    D --> E["Assemble, render and validate"]
```

## One-line usage

Attach the slide images and enter:

```text
Use $pic2ppt to restore these images as an editable PowerPoint deck
```

This sentence activates the complete execution contract. Pic2PPT automatically:

- discovers attachments, staged images, PDFs, and optional reference PPTX files;
- creates a standard project structure;
- creates or resumes one persistent Goal;
- processes exactly one page in one stage per Goal turn;
- splits every page first, restores every page next, and then assembles and validates the deck;
- advances through Goal continuations without requiring repeated "continue" prompts.

## Core capabilities

- **Element-level extraction:** Separate graphics, color blocks, icons, connectors, frames, charts, photos, and complete illustrations.
- **Clean transparent PNGs:** Tight native-size crops with preserved antialiasing and intentional shadows, plus halo and alpha diagnostics.
- **Editable layout text:** Remove layout copy from visual assets and rebuild it as independent editable text boxes.
- **Semantic integrity:** Preserve text that inherently belongs to screenshots, photos, charts, and complete illustrations.
- **Native PPTX recovery:** Reuse higher-quality images, vectors, tables, charts, and text from a matching reference deck.
- **Consistent navigation:** Reuse one canonical top/side navigation group across the restored deck.
- **Auditable geometry:** Record pixel, normalized, and PowerPoint-inch coordinates in JSON and CSV manifests.
- **Full QA:** Text-free recomposition, contact sheets, alpha diagnostics, overflow checks, asset counts, real-office rendering, and independent visual review.

## Workflow

```text
Ingest sources
  → split page_001 ... page_N
  → restore page_001 ... page_N
  → assemble final PPTX
  → structural, font, render, and visual QA
```

Default project layout:

```text
<project_root>/
├── 源/      # slide images, PDFs, optional reference PPTX
├── 素材/    # per-page PNG assets, coordinates, and text inventories
├── 还原/    # per-page restorations, QA, and the final PPTX
└── work/    # intermediate renders and diagnostics
```

## Installation

```bash
git clone https://github.com/SII-penguins/pic2ppt.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt"
cp -R pic2ppt/pic2ppt/. "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt/"
```

Start a new Codex task, attach the source images, and use the one-line prompt above.

## Requirements and limitations

- A Codex environment with Skills and Goals support is required.
- Office, WPS, or LibreOffice is recommended for real presentation rendering and validation.
- If only a low-resolution screenshot is available and no reference PPTX exists, completely illegible text or missing detail cannot be recovered reliably. Pic2PPT records uncertainty instead of inventing content.
- The skill package contains no personal names, private project names, or user-specific absolute paths.

---

Maintainer: [SII-penguins](https://github.com/SII-penguins)

