#!/usr/bin/env python3
"""Inventory slide images and optional PPTX/PDF reference sources."""

from __future__ import annotations

import argparse
import json
import re
import struct
import zipfile
from pathlib import Path


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}


def natural_key(value: str):
    return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", value)]


def image_size(path: Path):
    try:
        from PIL import Image

        with Image.open(path) as image:
            return list(image.size)
    except Exception:
        pass

    try:
        with path.open("rb") as handle:
            header = handle.read(24)
        if header.startswith(b"\x89PNG\r\n\x1a\n"):
            return list(struct.unpack(">II", header[16:24]))
    except Exception:
        pass
    return None


def pptx_slide_count(path: Path):
    try:
        with zipfile.ZipFile(path) as archive:
            return sum(
                1
                for name in archive.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
            )
    except (OSError, zipfile.BadZipFile):
        return None


def pdf_page_count(path: Path):
    try:
        from pypdf import PdfReader

        return len(PdfReader(str(path)).pages)
    except Exception:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory a Pic2PPT source directory.")
    parser.add_argument("project_root")
    args = parser.parse_args()

    root = Path(args.project_root).expanduser().resolve()
    source_dir = root / "源"
    restore_dir = root / "还原"
    if not source_dir.is_dir():
        raise SystemExit(f"Missing source directory: {source_dir}")
    restore_dir.mkdir(parents=True, exist_ok=True)

    files = sorted((p for p in source_dir.iterdir() if p.is_file() and not p.name.startswith(".")), key=lambda p: natural_key(p.name))
    images = []
    presentations = []
    pdfs = []
    other = []
    for path in files:
        relative = str(path.relative_to(root))
        suffix = path.suffix.casefold()
        if suffix in IMAGE_EXTENSIONS:
            images.append({"file": relative, "size_px": image_size(path)})
        elif suffix == ".pptx":
            presentations.append({"file": relative, "slide_count": pptx_slide_count(path)})
        elif suffix == ".pdf":
            pdfs.append({"file": relative, "page_count": pdf_page_count(path)})
        else:
            other.append({"file": relative})

    if images:
        primary_type = "images"
        page_count = len(images)
        ordered_pages = [item["file"] for item in images]
    elif pdfs and len(pdfs) == 1 and pdfs[0]["page_count"] is not None:
        primary_type = "pdf"
        page_count = pdfs[0]["page_count"]
        ordered_pages = [f"{pdfs[0]['file']}#page={index}" for index in range(1, page_count + 1)]
    elif presentations and len(presentations) == 1 and presentations[0]["slide_count"] is not None:
        primary_type = "pptx"
        page_count = presentations[0]["slide_count"]
        ordered_pages = [f"{presentations[0]['file']}#slide={index}" for index in range(1, page_count + 1)]
    else:
        primary_type = None
        page_count = 0
        ordered_pages = []

    warnings = []
    if not files:
        warnings.append("The source directory is empty.")
    if not images and len(presentations) + len(pdfs) > 1:
        warnings.append("Multiple possible primary documents exist; confirm the page source before processing.")
    if any(item.get("size_px") is None for item in images):
        warnings.append("One or more image dimensions could not be read.")

    inventory = {
        "schema_version": 1,
        "source_dir": "源",
        "primary_type": primary_type,
        "page_count": page_count,
        "ordered_pages": ordered_pages,
        "images": images,
        "presentations": presentations,
        "pdfs": pdfs,
        "other_files": other,
        "warnings": warnings,
    }
    output = restore_dir / "source_inventory.json"
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), **inventory}, ensure_ascii=False))
    return 0 if page_count else 2


if __name__ == "__main__":
    raise SystemExit(main())

