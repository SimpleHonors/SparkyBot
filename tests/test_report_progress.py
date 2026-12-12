"""Report progress moves only on real events, never backwards, without big jumps."""
from core.raid_report_progress import SCALE, ReportProgress


def events(fights=24, cached=24, ai=False):
    yield "plan", cached, fights
    for i in range(1, fights - cached + 1):
        yield "parse", i, fights - cached
    yield "collect", 0, fights
    for i in range(1, fights + 1):
        yield "collect", i, fights
    yield "resolve", 0, 1
    yield "resolve", 1, 1
    yield "combine", 0, 1
    for permille in range(5, 1000, 5):
        yield "combine", permille, 1000
    yield "combine", 1, 1
    yield "augment", 0, 1
    yield "augment", 1, 1
    yield "polish", 0, 1
    yield "view", 0, 1
    yield "evidence", 1, 1
    yield "outcomes", 1, 1
    if ai:
        yield "analysis", 0, 1
        yield "analysis", 1, 1
    yield "render", 0, 1
    yield "view", 1, 1
    yield "bake", 1, 1


def run(**kw):
    model = ReportProgress(kw.get("fights", 24), kw.get("ai", False), 0.0)
    return [model.update(*event, now=float(i)) for i, event in enumerate(events(**kw))], model


def test_cached_run_without_ai_has_no_jump_over_five_percent():
    values, _ = run()
    assert values == sorted(values) and values[-1] == SCALE
    assert max(b - a for a, b in zip(values, values[1:])) <= SCALE * 0.05


def test_uncached_fights_get_their_share_and_every_fight_moves_the_bar():
    values, _ = run(cached=0)
    assert values == sorted(values) and values[-1] == SCALE
    parse_values = values[1:25]
    assert len(set(parse_values)) == 24


def test_ai_wait_is_its_own_share_and_bar_holds_while_waiting():
    model = ReportProgress(24, True, 0.0)
    for event in events(ai=True):
        value = model.update(*event, now=0.0)
        if event == ("analysis", 0, 1):
            break
    before = model.value
    model.message(45.0)  # time passing alone never moves the bar
    assert model.value == before < SCALE


def test_message_shows_detail_and_clocks():
    model = ReportProgress(24, False, 100.0)
    model.update("collect", 5, 24, 110.0)
    text = model.message(135.0)
    assert "Preparing fight 5 of 24" in text
    assert "Step time 0:25" in text and "Total 0:35" in text
    model.update("combine", 580, 1000, 140.0)
    assert "58% of fight data read" in model.message(141.0)


def test_unknown_stage_is_ignored():
    model = ReportProgress(3, False, 0.0)
    model.update("collect", 1, 3, 0.0)
    assert model.update("mystery", 1, 1, 0.0) == model.value


def test_combiner_progress_runner_returns_output_and_honours_timeout(tmp_path):
    import subprocess
    import sys
    import pytest
    from core.combiner_manager import CombinerManager
    (tmp_path / "a.json").write_text("{}")
    seen = []
    done = CombinerManager._run_with_read_progress(
        [sys.executable, "-c", "import time,sys; time.sleep(1.2); print('ok'); print('e', file=sys.stderr)"],
        {"capture_output": True, "text": True, "timeout": 30, "cwd": str(tmp_path)},
        tmp_path, seen.append)
    assert (done.returncode, done.stdout.strip(), done.stderr.strip()) == (0, "ok", "e")
    assert all(0.0 <= f <= 1.0 for f in seen)
    with pytest.raises(subprocess.TimeoutExpired):
        CombinerManager._run_with_read_progress(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            {"timeout": 1}, tmp_path, seen.append)
