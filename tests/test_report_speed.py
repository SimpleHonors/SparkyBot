"""Speed changes must not change report content."""
import json
from core import sparky_wall
from core.raid_report import _ReportPreparation


class _Store:
    def entries(self, ids):
        return [{'fight': i} for i in ids]


def _doc(i):
    return {'timeStart': f'2026-11-19 21:0{i}:00 -06:00', 'timeEnd': f'2026-11-19 21:0{i}:59 -06:00',
            'durationMS': 60000 + i, 'triggerID': 1, 'mapID': 38,
            'fightName': 'Detailed WvW - Eternal Battlegrounds', 'players': [], 'targets': []}


def test_wall_from_staged_keys_matches_rereading_files(tmp_path):
    paths = []
    for i in range(3):
        p = tmp_path / f'f{i}.json'; p.write_text(json.dumps(_doc(i)), encoding='utf-8'); paths.append(p)
    prep = _ReportPreparation()
    for p in paths:
        prep.stage(p, tmp_path / ('staged-' + p.name))
    reread = sparky_wall.report_tiddler(paths, enabled=True, store=_Store())
    reused = sparky_wall.report_tiddler(paths, enabled=True, store=_Store(), fight_keys=prep.wall_keys)
    assert reused == reread
    assert len(json.loads(reused['text'])['fights']) == 3


def test_wall_ignores_keys_that_do_not_match_the_paths(tmp_path):
    p = tmp_path / 'f.json'; p.write_text(json.dumps(_doc(1)), encoding='utf-8')
    expected = sparky_wall.report_tiddler([p], enabled=True, store=_Store())
    assert sparky_wall.report_tiddler([p], enabled=True, store=_Store(), fight_keys=[]) == expected


def test_combiner_skips_the_historical_database_update(tmp_path):
    # Historical leaderboards were dropped on purpose (2026-11-19); tonight's
    # High-Scores tab comes from the selected fights and is unaffected.
    from core.combiner_manager import _COMBINER_CONFIG_TEMPLATE
    assert 'db_update = false' in _COMBINER_CONFIG_TEMPLATE
