from pathlib import Path

import pytest

from obsidian_frontmatter_checker.core import (
    FrontmatterError,
    update_frontmatter_checks,
    update_note_file,
)


def test_update_frontmatter_checks_marks_matching_items_by_name_case_insensitive():
    note = """---
checks:
  - name: TOOK VITAMINS
    checked: false
  - name: TOOK CREATINE
    checked: false
  - name: READ
    checked: false
---
# Daily note
"""

    updated, summary = update_frontmatter_checks(note, ["took vitamins", "TOOK CREATINE"])

    assert "name: TOOK VITAMINS\n    checked: true" in updated
    assert "name: TOOK CREATINE\n    checked: true" in updated
    assert "name: READ\n    checked: false" in updated
    assert summary == {
        "updated": ["TOOK VITAMINS", "TOOK CREATINE"],
        "already_checked": [],
        "missing": [],
    }


def test_update_frontmatter_checks_accepts_plain_mapping_booleans():
    note = """---
TOOK VITAMINS: false
TOOK CREATINE: false
---
Body
"""

    updated, summary = update_frontmatter_checks(note, ["TOOK VITAMINS"])

    assert "TOOK VITAMINS: true" in updated
    assert "TOOK CREATINE: false" in updated
    assert summary["updated"] == ["TOOK VITAMINS"]


def test_update_frontmatter_checks_reports_already_checked_and_missing_without_creating_keys():
    note = """---
checks:
  - name: TOOK VITAMINS
    checked: true
---
Body
"""

    updated, summary = update_frontmatter_checks(note, ["TOOK VITAMINS", "TOOK CREATINE"])

    assert updated == note
    assert summary == {
        "updated": [],
        "already_checked": ["TOOK VITAMINS"],
        "missing": ["TOOK CREATINE"],
    }


def test_update_frontmatter_checks_rejects_notes_without_frontmatter():
    with pytest.raises(FrontmatterError, match="frontmatter"):
        update_frontmatter_checks("# No front matter\n", ["TOOK VITAMINS"])


def test_update_note_file_writes_changes_to_disk(tmp_path: Path):
    note_path = tmp_path / "daily.md"
    note_path.write_text("""---
checks:
  - name: TOOK VITAMINS
    checked: false
---
Body
""", encoding="utf-8")

    summary = update_note_file(note_path, ["TOOK VITAMINS"])

    assert summary["updated"] == ["TOOK VITAMINS"]
    assert "checked: true" in note_path.read_text(encoding="utf-8")
