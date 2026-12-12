from core.fight_report import FightReport


def _report(map_data=None):
    data = {"players": [], "targets": []}
    if map_data is not None:
        data["wvWMapData"] = map_data
    return FightReport(data)


def test_ei_map_data_decides_color():
    r = _report({"redTeamID": 2780, "blueTeamID": 433, "greenTeamID": 708})
    assert r._map_team_id(2780) == "Red"
    assert r._map_team_id(708) == "Green"
    assert r._map_team_id(433) == "Blue"


def test_unknown_id_resolved_from_map_data():
    r = _report({"redTeamID": 9001, "blueTeamID": 433, "greenTeamID": 2780})
    assert r._map_team_id(9001) == "Red"


def test_december_2026_ids_without_map_data():
    r = _report()
    assert r._map_team_id(708) == "Red"
    assert r._map_team_id(2780) == "Green"
    assert r._map_team_id(433) == "Blue"


def test_zero_in_map_data_is_ignored():
    r = _report({"redTeamID": 708, "blueTeamID": 0, "greenTeamID": 2780})
    assert r._map_team_id(0) == "Enemy"


def test_ambiguous_map_data_falls_back_to_static():
    r = _report({"redTeamID": 708, "blueTeamID": 708, "greenTeamID": 2780})
    assert r._map_team_id(708) == "Red"


def test_mzfightreporter_458_ids_without_map_data():
    r = _report()
    assert [r._map_team_id(i) for i in (887, 2552, 2778, 1283)] == ["Red", "Red", "Green", "Blue"]


from core.enemy_role_evidence import _enemy_team


def test_raid_map_data_wins():
    data = {"wvWMapData": {"redTeamID": 433, "blueTeamID": 708, "greenTeamID": 2780}}
    assert _enemy_team({"teamID": 433}, data) == (433, "red")


def test_raid_zeroed_map_entry_falls_back():
    # December 8, 2026: EI wrote blueTeamID 0 for one fight.
    data = {"wvWMapData": {"redTeamID": 708, "blueTeamID": 0, "greenTeamID": 2780}}
    assert _enemy_team({"teamID": 433}, data) == (433, "blue")


def test_raid_no_map_data_falls_back():
    assert _enemy_team({"teamID": 708}, {}) == (708, "red")
    assert _enemy_team({"teamID": 2778}, {"wvWMapData": None}) == (2778, "green")


def test_raid_unknown_stays_unknown():
    assert _enemy_team({"teamID": 0}, {}) == (None, "unknown")
    assert _enemy_team({"teamID": 9001}, {}) == (9001, "unknown")


def test_raid_transport_keeps_fallback_color(tmp_path):
    import json
    from core.raid_report import _stage_combiner_json
    src, dst = tmp_path / "in.json", tmp_path / "out.json"
    src.write_text(json.dumps({
        "wvWMapData": {"redTeamID": 708, "blueTeamID": 0, "greenTeamID": 2780},
        "targets": [{"teamID": 433}, {"teamID": 708}], "players": [{"teamID": 2780}]}))
    _stage_combiner_json(src, dst)
    out = json.loads(dst.read_text())
    assert [t["teamID"] for t in out["targets"]] == [432, 705]
    assert out["players"][0]["teamID"] == 2739
