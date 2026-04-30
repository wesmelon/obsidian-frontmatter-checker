from fastapi.testclient import TestClient

from obsidian_frontmatter_checker.api import app


def test_post_update_marks_requested_names_in_file(tmp_path):
    note_path = tmp_path / "daily.md"
    note_path.write_text("""---
checks:
  - name: TOOK VITAMINS
    checked: false
---
Body
""", encoding="utf-8")

    client = TestClient(app)
    response = client.post("/update", json={"path": str(note_path), "names": ["TOOK VITAMINS"]})

    assert response.status_code == 200
    assert response.json() == {
        "updated": ["TOOK VITAMINS"],
        "already_checked": [],
        "missing": [],
    }
    assert "checked: true" in note_path.read_text(encoding="utf-8")


def test_post_update_returns_400_for_bad_frontmatter(tmp_path):
    note_path = tmp_path / "daily.md"
    note_path.write_text("No frontmatter", encoding="utf-8")

    client = TestClient(app)
    response = client.post("/update", json={"path": str(note_path), "names": ["TOOK VITAMINS"]})

    assert response.status_code == 400
    assert "frontmatter" in response.json()["detail"]
