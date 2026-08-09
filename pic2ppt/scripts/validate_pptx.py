#!/usr/bin/env python3
"""Perform structural checks on a final Pic2PPT PowerPoint file."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path


SLIDE_PATTERN = re.compile(r"ppt/slides/slide(\d+)\.xml")


def natural_key(path: Path):
    return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", path.name)]


def manifest_counts(project_root: Path):
    result = []
    asset_root = project_root / "素材"
    for page_dir in sorted((p for p in asset_root.glob("page_*") if p.is_dir()), key=natural_key):
        manifests = list(page_dir.glob("*_manifest.json"))
        if len(manifests) == 1:
            data = json.loads(manifests[0].read_text(encoding="utf-8"))
            result.append({"page_dir": page_dir.name, "asset_count": len(data.get("assets", []))})
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a restored PPTX structurally.")
    parser.add_argument("pptx")
    parser.add_argument("--project-root")
    parser.add_argument("--expect-slides", type=int)
    parser.add_argument("--require-editable-text", action="store_true")
    args = parser.parse_args()

    pptx_path = Path(args.pptx).expanduser().resolve()
    errors = []
    warnings = []
    slides = []
    if not pptx_path.is_file():
        errors.append(f"PPTX does not exist: {pptx_path}")
    else:
        try:
            with zipfile.ZipFile(pptx_path) as archive:
                corrupt = archive.testzip()
                if corrupt:
                    errors.append(f"Corrupt ZIP member: {corrupt}")
                names = archive.namelist()
                for required in ("[Content_Types].xml", "ppt/presentation.xml"):
                    if required not in names:
                        errors.append(f"Missing required part: {required}")
                slide_names = sorted(
                    (name for name in names if SLIDE_PATTERN.fullmatch(name)),
                    key=lambda name: int(SLIDE_PATTERN.fullmatch(name).group(1)),
                )
                for name in slide_names:
                    xml = archive.read(name).decode("utf-8", errors="replace")
                    pictures = xml.count("<p:pic>")
                    shapes = xml.count("<p:sp>")
                    text_runs = xml.count("<a:t>")
                    text_shapes = sum(1 for block in xml.split("<p:sp>")[1:] if "<a:t>" in block.split("</p:sp>", 1)[0])
                    slides.append(
                        {
                            "part": name,
                            "picture_count": pictures,
                            "shape_count": shapes,
                            "editable_text_shape_count": text_shapes,
                            "text_run_count": text_runs,
                        }
                    )
        except (OSError, zipfile.BadZipFile) as exc:
            errors.append(f"Invalid PPTX container: {exc}")

    if args.expect_slides is not None and len(slides) != args.expect_slides:
        errors.append(f"Slide count is {len(slides)}, expected {args.expect_slides}.")
    if args.require_editable_text:
        for index, slide in enumerate(slides, 1):
            if slide["editable_text_shape_count"] == 0:
                errors.append(f"Slide {index} has no editable text shapes.")

    manifests = []
    if args.project_root:
        root = Path(args.project_root).expanduser().resolve()
        manifests = manifest_counts(root)
        if manifests and len(manifests) != len(slides):
            errors.append(f"Found {len(manifests)} page manifests for {len(slides)} slides.")
        for index, (manifest, slide) in enumerate(zip(manifests, slides), 1):
            if slide["picture_count"] < manifest["asset_count"]:
                errors.append(
                    f"Slide {index} has {slide['picture_count']} pictures but manifest lists "
                    f"{manifest['asset_count']} assets."
                )
            elif slide["picture_count"] > manifest["asset_count"]:
                warnings.append(
                    f"Slide {index} contains {slide['picture_count'] - manifest['asset_count']} "
                    "additional shared/reused picture objects; verify them visually."
                )

    report = {
        "pptx": str(pptx_path),
        "slides": slides,
        "manifests": manifests,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
        "note": "Render, overflow, font, and visual checks must still be performed with an Office-compatible engine.",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

