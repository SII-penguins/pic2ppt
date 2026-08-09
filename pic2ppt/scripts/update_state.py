#!/usr/bin/env python3
"""Enforce Pic2PPT's split-then-restore, one-page-at-a-time state machine."""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path


PAGE_STAGES = {"split", "restore"}
ALL_STAGES = PAGE_STAGES | {"finalize"}


def now():
    return datetime.now(timezone.utc).isoformat()


def state_path(root: Path):
    return root / "还原" / "pic2ppt_state.json"


def load(root: Path):
    path = state_path(root)
    if not path.exists():
        raise SystemExit(f"State does not exist. Run init first: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save(root: Path, state):
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def event(state, action, **details):
    state.setdefault("history", []).append({"at": now(), "action": action, **details})
    state["updated_at"] = now()


def require_current(state, stage, page):
    if state["stage"] != stage:
        raise SystemExit(f"Expected stage {state['stage']!r}, not {stage!r}.")
    if stage in PAGE_STAGES and state["next_page"] != page:
        raise SystemExit(f"Expected page {state['next_page']}, not {page}.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage Pic2PPT page-gated state.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("project_root")
    init_parser.add_argument("--total-pages", type=int, required=True)

    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("project_root")

    for command in ("begin", "complete", "fail"):
        action = subparsers.add_parser(command)
        action.add_argument("project_root")
        action.add_argument("--stage", choices=sorted(ALL_STAGES), required=True)
        action.add_argument("--page", type=int)
        if command == "fail":
            action.add_argument("--message", required=True)

    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()

    if args.command == "init":
        if args.total_pages < 1:
            raise SystemExit("--total-pages must be positive.")
        path = state_path(root)
        if path.exists():
            existing = load(root)
            if existing.get("total_pages") != args.total_pages:
                raise SystemExit("Existing state has a different page count; do not overwrite it silently.")
            print(json.dumps(existing, ensure_ascii=False, indent=2))
            return 0
        state = {
            "schema_version": 1,
            "total_pages": args.total_pages,
            "stage": "split",
            "next_page": 1,
            "in_progress": None,
            "pages": {"split": {}, "restore": {}},
            "created_at": now(),
            "updated_at": now(),
            "history": [],
        }
        event(state, "init", total_pages=args.total_pages)
        save(root, state)
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0

    state = load(root)
    if args.command == "status":
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0

    stage = args.stage
    page = args.page
    if stage in PAGE_STAGES and page is None:
        raise SystemExit(f"--page is required for stage {stage}.")
    if stage == "finalize" and page is not None:
        raise SystemExit("--page is not allowed for finalization.")
    require_current(state, stage, page)

    if args.command == "begin":
        if state.get("in_progress") is not None:
            raise SystemExit(f"Another action is already in progress: {state['in_progress']}")
        state["in_progress"] = {"stage": stage, "page": page, "started_at": now()}
        if stage in PAGE_STAGES:
            state["pages"][stage][str(page)] = {"status": "in_progress", "started_at": now()}
        event(state, "begin", stage=stage, page=page)

    elif args.command == "fail":
        current = state.get("in_progress")
        if not current or current.get("stage") != stage or current.get("page") != page:
            raise SystemExit("The failed action does not match the in-progress action.")
        if stage in PAGE_STAGES:
            state["pages"][stage][str(page)] = {"status": "failed", "message": args.message, "failed_at": now()}
        state["in_progress"] = None
        event(state, "fail", stage=stage, page=page, message=args.message)

    elif args.command == "complete":
        current = state.get("in_progress")
        if not current or current.get("stage") != stage or current.get("page") != page:
            raise SystemExit("The completed action does not match the in-progress action.")
        if stage in PAGE_STAGES:
            state["pages"][stage][str(page)] = {"status": "done", "completed_at": now()}
            if page < state["total_pages"]:
                state["next_page"] = page + 1
            elif stage == "split":
                state["stage"] = "restore"
                state["next_page"] = 1
            else:
                state["stage"] = "finalize"
                state["next_page"] = None
        else:
            state["stage"] = "complete"
            state["next_page"] = None
        state["in_progress"] = None
        event(state, "complete", stage=stage, page=page)

    save(root, state)
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
