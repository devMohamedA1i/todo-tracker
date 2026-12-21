import subprocess
from datetime import date

from dev_todo_tracker.core import _blame_age


def test_git_blame_uses_double_dash_separator(monkeypatch):
    seen = {}

    def fake_run(cmd, **kwargs):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, 0, stdout="author-time 1700000000\n", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    _blame_age("/tmp/repo", "--evil-flag.py", 1, date(2024, 1, 1))
    cmd = seen["cmd"]
    assert "--" in cmd
    assert cmd[cmd.index("--") + 1] == "--evil-flag.py"
