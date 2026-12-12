"""Fight counting must not touch the filesystem once per discovered log.

On a network share, Path.resolve() opens the file. With 1,815 logs that froze
the main window for over a minute on each fight-count refresh."""
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import core.run_session as rs


def _log(name, hour):
    return SimpleNamespace(path=Path("Z:/Logs") / name, timestamp=datetime(2026, 11, 27, hour))


def test_collect_does_not_resolve_every_discovered_log(monkeypatch):
    logs = [_log(f"old{i}.zevtc", 1) for i in range(500)] + [_log("new.zevtc", 20)]
    calls = []
    real = Path.resolve
    monkeypatch.setattr(Path, "resolve", lambda self, *a, **k: calls.append(self) or real(self, *a, **k))
    got = rs.collect_run_logs(logs, datetime(2026, 11, 27, 19), None,
                              [Path("Z:/Logs/new.zevtc"), Path("Z:/Logs/old3.zevtc")])
    assert [log.path.name for log in got] == ["old3.zevtc", "new.zevtc"]
    assert calls == []


def test_recorded_path_spelled_differently_matches_by_resolving_only_same_name(monkeypatch):
    logs = [_log(f"old{i}.zevtc", 1) for i in range(50)] + [_log("fight.zevtc", 1)]
    other = Path("//fileserver/GW2Logs/Logs/fight.zevtc")
    calls = []
    def fake_resolve(self, *a, **k):
        calls.append(self.name)
        return Path("//fileserver/GW2Logs/Logs") / self.name
    monkeypatch.setattr(Path, "resolve", fake_resolve)
    got = rs.collect_run_logs(logs, datetime(2026, 11, 27, 19), None, [other])
    assert [log.path for log in got] == [Path("Z:/Logs/fight.zevtc")]
    assert set(calls) == {"fight.zevtc"}


def test_record_log_dedupes_without_resolving(tmp_path, monkeypatch):
    session = rs.RunSession(tmp_path)
    session.start()
    monkeypatch.setattr(Path, "resolve", lambda self, *a, **k: (_ for _ in ()).throw(AssertionError("resolve")))
    assert session.record_log(tmp_path / "a.zevtc") is True
    session.record_log(tmp_path / "a.zevtc")
    assert len(session.recorded_logs) == 1
