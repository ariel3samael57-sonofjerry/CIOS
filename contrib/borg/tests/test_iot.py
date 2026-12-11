"""Borg IoT tests: CLI execution and scheduler lifecycle (offline)."""
import pytest

from borg.__main__ import main
from borg.iot import scheduler
from borg.iot.scheduler import Scheduler, Task


def test_cli_runs_borg_file(tmp_path, capsys):
    f = tmp_path / "hello.borg"
    f.write_text("print('Hello')")
    assert main([str(f)]) == 0
    assert capsys.readouterr().out.strip() == "Hello"


def test_cli_arithmetic(tmp_path, capsys):
    f = tmp_path / "math.borg"
    f.write_text("print(2 + 3 * 4)")
    assert main([str(f)]) == 0
    assert capsys.readouterr().out.strip() == "14"


def test_cli_help_exits_zero(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    assert "usage" in capsys.readouterr().out.lower()


def test_cli_missing_file_nonzero(tmp_path, capsys):
    assert main([str(tmp_path / "nope.borg")]) == 1
    assert "cannot read" in capsys.readouterr().err


def test_cli_syntax_error_nonzero(tmp_path, capsys):
    f = tmp_path / "bad.borg"
    f.write_text("print('unclosed")
    assert main([str(f)]) == 1
    assert capsys.readouterr().err.strip()


def test_scheduler_records_lifecycle(monkeypatch):
    order = []
    real_start, real_end = scheduler.on_task_start, scheduler.on_task_end
    monkeypatch.setattr(scheduler, "on_task_start", lambda t: (order.append("start"), real_start(t)))
    monkeypatch.setattr(scheduler, "on_task_end", lambda t: (order.append("end"), real_end(t)))
    seen = []
    s = Scheduler()
    task = s.register("read", lambda: seen.append(1))
    s.run_task(task)
    assert seen == [1]
    assert order == ["start", "end"]
    assert task.state == "done" and task.error is None and task.runs == 1
    assert task.started_at is not None and task.ended_at >= task.started_at


def test_scheduler_failing_task_records_error():
    s = Scheduler()
    def boom():
        raise RuntimeError("sensor offline")
    task = s.register("boom", boom)
    s.run_task(task)  # must not raise
    assert task.state == "failed"
    assert isinstance(task.error, RuntimeError)
    assert task.ended_at is not None and task.ended_at >= task.started_at


def test_scheduler_run_due_respects_interval():
    s = Scheduler()
    calls = []
    t = s.register("tick", lambda: calls.append(1), interval=100.0)
    assert s.run_due(now=t.next_due) == [t]
    assert s.run_due(now=t.next_due - 1) == []
    assert calls == [1]
