import json
from datetime import date

from dev_todo_tracker import scan_repo
from dev_todo_tracker.cli import main


def test_scan_tags_owners_expiry(tmp_path):
    (tmp_path / "a.py").write_text(
        "# TODO(ada): refactor parser before 2020-01-01\n"
        "# FIXME: broken edge case\n"
        "x = 1  # TODO: future work by 2999-01-01\n"
    )
    report = scan_repo(tmp_path, today=date(2026, 1, 1))
    assert report["total"] == 3
    assert report["by_tag"] == {"TODO": 2, "FIXME": 1}
    assert report["expired"] and report["expired"][0]["owner"] == "ada"


def test_cli(tmp_path, capsys):
    (tmp_path / "a.py").write_text("# TODO(team): ship it before 2020-01-01\n")
    assert main([str(tmp_path), "--format", "json", "--fail-on-expired"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 1
