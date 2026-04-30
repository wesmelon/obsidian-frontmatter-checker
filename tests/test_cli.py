from obsidian_frontmatter_checker.cli import main


def test_cli_updates_file_and_prints_summary(tmp_path, capsys):
    note_path = tmp_path / "daily.md"
    note_path.write_text("""---
TOOK VITAMINS: false
---
Body
""", encoding="utf-8")

    exit_code = main([str(note_path), "TOOK VITAMINS"])

    assert exit_code == 0
    assert "TOOK VITAMINS" in capsys.readouterr().out
    assert "TOOK VITAMINS: true" in note_path.read_text(encoding="utf-8")
