from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import yaml


class FrontmatterError(ValueError):
    """Raised when a note cannot be updated safely."""


class _IndentedDumper(yaml.SafeDumper):
    def increase_indent(self, flow: bool = False, indentless: bool = False):
        return super().increase_indent(flow, False)


def _normalize(value: str) -> str:
    return " ".join(value.strip().casefold().split())


def _split_frontmatter(note: str) -> tuple[dict[str, Any], str]:
    if not note.startswith("---\n"):
        raise FrontmatterError("note does not start with YAML frontmatter")

    end_marker = note.find("\n---", 4)
    if end_marker == -1:
        raise FrontmatterError("note frontmatter is missing a closing --- marker")

    raw_yaml = note[4:end_marker]
    body_start = end_marker + len("\n---")
    body = note[body_start:]

    try:
        frontmatter = yaml.safe_load(raw_yaml) or {}
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"invalid YAML frontmatter: {exc}") from exc

    if not isinstance(frontmatter, dict):
        raise FrontmatterError("frontmatter must be a YAML mapping")

    return frontmatter, body


def _dump_note(frontmatter: dict[str, Any], body: str) -> str:
    dumped = yaml.dump(
        frontmatter,
        Dumper=_IndentedDumper,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
    ).strip()
    return f"---\n{dumped}\n---{body}"


def _mark_list_items(items: list[Any], wanted: dict[str, str], seen: set[str]) -> tuple[list[str], list[str], bool]:
    updated: list[str] = []
    already_checked: list[str] = []
    changed = False

    for item in items:
        if not isinstance(item, dict) or "name" not in item:
            continue
        display_name = str(item["name"])
        key = _normalize(display_name)
        if key not in wanted:
            continue

        seen.add(key)
        if bool(item.get("checked", False)):
            already_checked.append(display_name)
            continue

        item["checked"] = True
        updated.append(display_name)
        changed = True

    return updated, already_checked, changed


def _mark_mapping_booleans(frontmatter: dict[str, Any], wanted: dict[str, str], seen: set[str]) -> tuple[list[str], list[str], bool]:
    updated: list[str] = []
    already_checked: list[str] = []
    changed = False

    for key, value in frontmatter.items():
        if not isinstance(value, bool):
            continue
        normalized_key = _normalize(str(key))
        if normalized_key not in wanted:
            continue

        seen.add(normalized_key)
        if value:
            already_checked.append(str(key))
            continue

        frontmatter[key] = True
        updated.append(str(key))
        changed = True

    return updated, already_checked, changed


def update_frontmatter_checks(note: str, names: Iterable[str]) -> tuple[str, dict[str, list[str]]]:
    """Mark named frontmatter checklist items as checked.

    Supports either:
    - top-level boolean keys, e.g. ``TOOK VITAMINS: false``
    - list entries with ``name`` and ``checked`` fields under any top-level list,
      commonly ``checks`` or ``habits``.
    """
    requested = [name for name in names if name and name.strip()]
    wanted = {_normalize(name): name for name in requested}
    if not wanted:
        raise FrontmatterError("at least one item name is required")

    frontmatter, body = _split_frontmatter(note)
    seen: set[str] = set()
    updated: list[str] = []
    already_checked: list[str] = []
    changed = False

    mapping_updated, mapping_already, mapping_changed = _mark_mapping_booleans(frontmatter, wanted, seen)
    updated.extend(mapping_updated)
    already_checked.extend(mapping_already)
    changed = changed or mapping_changed

    for value in frontmatter.values():
        if isinstance(value, list):
            list_updated, list_already, list_changed = _mark_list_items(value, wanted, seen)
            updated.extend(list_updated)
            already_checked.extend(list_already)
            changed = changed or list_changed

    missing = [original for normalized, original in wanted.items() if normalized not in seen]
    summary = {
        "updated": updated,
        "already_checked": already_checked,
        "missing": missing,
    }

    if not changed:
        return note, summary
    return _dump_note(frontmatter, body), summary


def update_note_file(path: str | Path, names: Iterable[str]) -> dict[str, list[str]]:
    note_path = Path(path).expanduser()
    if not note_path.exists():
        raise FrontmatterError(f"note file does not exist: {note_path}")
    if not note_path.is_file():
        raise FrontmatterError(f"path is not a file: {note_path}")

    original = note_path.read_text(encoding="utf-8")
    updated, summary = update_frontmatter_checks(original, names)
    if updated != original:
        note_path.write_text(updated, encoding="utf-8")
    return summary
