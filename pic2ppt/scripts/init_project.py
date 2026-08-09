#!/usr/bin/env python3
"""Create the generic Pic2PPT project tree without overwriting user files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DIRECTORIES = (
    "源",
    "素材",
    "还原",
    "还原/qa",
    "还原/final",
    "work",
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a Pic2PPT project.")
    parser.add_argument("project_root", help="Project root directory")
    parser.add_argument("--target-ratio", default="16:9")
    args = parser.parse_args()

    root = Path(args.project_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    created = []
    for relative in DIRECTORIES:
        directory = root / relative
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            created.append(relative)

    config_path = root / "还原" / "pic2ppt_project.json"
    if not config_path.exists():
        config = {
            "schema_version": 1,
            "project_root": ".",
            "source_dir": "源",
            "asset_dir": "素材",
            "restore_dir": "还原",
            "work_dir": "work",
            "target_ratio": args.target_ratio,
            "page_directory_pattern": "page_###",
        }
        config_path.write_text(
            json.dumps(config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        created.append("还原/pic2ppt_project.json")

    print(json.dumps({"project_root": str(root), "created": created}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
