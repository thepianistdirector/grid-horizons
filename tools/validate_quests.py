#!/usr/bin/env python3
"""Validate tanduna/quests.json schema and repository scope bounds."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = REPO_ROOT / "tanduna" / "quests.json"
ALLOWED_DIFFICULTIES = {"starter", "intermediate", "advanced"}
ALLOWED_MILESTONES = {"M1", "M2", "M3", "M4", "M5", "M6"}
REQUIRED_FIELDS = {
    "id",
    "title",
    "objective",
    "acceptance_criteria",
    "scope_paths",
    "test_command",
    "expected_deliverable",
    "difficulty",
    "milestone",
    "labels",
}
QUEST_ID_RE = re.compile(r"^GH-Q\d{2}$")


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read JSON from {path}: {exc}"]

    if not isinstance(data, dict):
        return ["root document must be a JSON object"]
    if data.get("project") != "grid-horizons":
        errors.append("project must be 'grid-horizons'")
    if data.get("schema") != "tanduna.quests/v1":
        errors.append("schema must be 'tanduna.quests/v1'")

    quests = data.get("quests")
    if not isinstance(quests, list) or not (6 <= len(quests) <= 12):
        errors.append("quests must be a list of 6 to 12 quests")
        return errors

    seen_ids: set[str] = set()
    for idx, quest in enumerate(quests):
        if not isinstance(quest, dict):
            errors.append(f"quests[{idx}] must be an object")
            continue
        missing = sorted(REQUIRED_FIELDS - set(quest.keys()))
        if missing:
            errors.append(f"quests[{idx}] missing required fields: {', '.join(missing)}")
            continue

        qid = quest["id"]
        if not isinstance(qid, str) or not QUEST_ID_RE.match(qid):
            errors.append(f"quests[{idx}] invalid quest id: {qid!r}")
        elif qid in seen_ids:
            errors.append(f"duplicate quest id: {qid}")
        else:
            seen_ids.add(qid)

        for field in ("title", "objective", "test_command", "expected_deliverable"):
            val = quest[field]
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{qid}: {field} must be non-empty text")

        criteria = quest["acceptance_criteria"]
        if (
            not isinstance(criteria, list)
            or not criteria
            or not all(isinstance(c, str) and c.strip() for c in criteria)
        ):
            errors.append(f"{qid}: acceptance_criteria must be a non-empty list of strings")

        scope_paths = quest["scope_paths"]
        if (
            not isinstance(scope_paths, list)
            or not scope_paths
            or not all(isinstance(p, str) and p.strip() for p in scope_paths)
        ):
            errors.append(f"{qid}: scope_paths must be a non-empty list of repo-relative paths")
        else:
            for sp in scope_paths:
                p = Path(sp)
                if p.is_absolute() or ".." in p.parts or sp.strip() in {".", ""}:
                    errors.append(f"{qid}: scope path escapes repository: {sp!r}")

        difficulty = quest["difficulty"]
        if not isinstance(difficulty, str) or difficulty not in ALLOWED_DIFFICULTIES:
            errors.append(f"{qid}: invalid difficulty {difficulty!r}")
        milestone = quest["milestone"]
        if not isinstance(milestone, str) or milestone not in ALLOWED_MILESTONES:
            errors.append(f"{qid}: invalid milestone {milestone!r}")

        labels = quest["labels"]
        if (
            not isinstance(labels, list)
            or "quest" not in labels
            or not all(isinstance(lb, str) and lb.strip() for lb in labels)
        ):
            errors.append(f"{qid}: labels must be a string list including 'quest'")

    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    target = Path(args[0]) if args else DEFAULT_PATH
    errors = validate_file(target)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"FAIL: {len(errors)} quest validation error(s)", file=sys.stderr)
        return 1
    data = json.loads(target.read_text(encoding="utf-8"))
    print(f"PASS: {len(data['quests'])} Tanduna quests validated in {target.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
