#!/usr/bin/env python3
"""Validate one Pic2PPT page directory against its extraction manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED_FIELDS = {
    "order",
    "file",
    "section",
    "kind",
    "x_px",
    "y_px",
    "width_px",
    "height_px",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate extracted page assets.")
    parser.add_argument("page_dir")
    parser.add_argument("--manifest")
    args = parser.parse_args()

    page_dir = Path(args.page_dir).expanduser().resolve()
    manifest_path = Path(args.manifest).expanduser().resolve() if args.manifest else None
    if manifest_path is None:
        matches = sorted(page_dir.glob("*_manifest.json"))
        if len(matches) != 1:
            raise SystemExit(f"Expected exactly one *_manifest.json in {page_dir}, found {len(matches)}.")
        manifest_path = matches[0]

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    source_w = manifest.get("source_width_px")
    source_h = manifest.get("source_height_px")
    errors = []
    warnings = []
    seen_orders = set()
    seen_files = set()

    try:
        from PIL import Image
    except Exception:
        Image = None
        warnings.append("Pillow is unavailable; PNG mode, size, and alpha checks were skipped.")

    for index, asset in enumerate(assets, 1):
        missing = REQUIRED_FIELDS - set(asset)
        if missing:
            errors.append(f"Asset {index} is missing fields: {sorted(missing)}")
            continue
        order = asset["order"]
        filename = asset["file"]
        if order in seen_orders:
            errors.append(f"Duplicate order: {order}")
        if filename in seen_files:
            errors.append(f"Duplicate filename: {filename}")
        seen_orders.add(order)
        seen_files.add(filename)

        if asset["width_px"] <= 0 or asset["height_px"] <= 0:
            errors.append(f"Non-positive size: {filename}")
        if asset["x_px"] < 0 or asset["y_px"] < 0:
            errors.append(f"Negative source coordinate: {filename}")
        if source_w is not None and asset["x_px"] + asset["width_px"] > source_w:
            errors.append(f"Asset exceeds source width: {filename}")
        if source_h is not None and asset["y_px"] + asset["height_px"] > source_h:
            errors.append(f"Asset exceeds source height: {filename}")

        path = page_dir / filename
        if not path.is_file():
            errors.append(f"Missing PNG: {filename}")
            continue
        if path.suffix.casefold() != ".png":
            errors.append(f"Asset is not PNG: {filename}")
            continue

        if Image is not None:
            try:
                with Image.open(path) as image:
                    if image.mode != "RGBA":
                        errors.append(f"PNG is not RGBA: {filename} ({image.mode})")
                    if image.size != (asset["width_px"], asset["height_px"]):
                        errors.append(
                            f"PNG size mismatch: {filename} is {image.size}, manifest says "
                            f"{asset['width_px']}x{asset['height_px']}"
                        )
                    if "A" in image.mode:
                        bbox = image.getchannel("A").getbbox()
                        if bbox is None:
                            errors.append(f"PNG is fully transparent: {filename}")
                        elif asset["kind"] not in {"background", "panel", "frame"}:
                            left, top, right, bottom = bbox
                            padding = (left, top, image.width - right, image.height - bottom)
                            allowed = max(4, round(max(image.size) * 0.05))
                            if max(padding) > allowed:
                                warnings.append(f"Large transparent padding {padding}: {filename}")
            except Exception as exc:
                errors.append(f"Unreadable PNG {filename}: {exc}")

    actual_pngs = {path.name for path in page_dir.glob("*.png")}
    unlisted = sorted(actual_pngs - seen_files)
    if unlisted:
        warnings.append(f"Unlisted PNG files: {unlisted}")

    report = {
        "page_dir": str(page_dir),
        "manifest": str(manifest_path),
        "asset_count": len(assets),
        "png_count": len(actual_pngs),
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

