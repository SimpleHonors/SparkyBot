"""R6 enemy-role rules: one test per fixed defect or new rule."""
from core import enemy_role_evidence as E
from core.enemy_intel import _canonical_role_fights

SHA = "a" * 64


def actor(index, dps, *, spec="Reaper", casts=None, tracked=60000, consumables=None, team_id=5):
    return {"source_sha256": SHA, "target_index": index, "profession": spec, "team": "red",
            "team_id": team_id, "actor_dps": dps, "tracked_ms": tracked, "damage": dps * 60,
            "dps": dps, "cast_skill_ids": casts or {}, "consumables": consumables or []}


def normalize(row, group):
    return E.normalize_enemy_appearance(row, comparison_observations=group)


def test_zero_heavy_team_does_not_make_near_zero_damage_dps():
    group = [actor(i, 0) for i in range(6)] + [actor(6, 1, spec="Druid"), actor(7, 300), actor(8, 320)]
    assert E._team_top_damage(group[6], group) is False
    assert normalize(group[6], group)["primary_role"] == "Unknown"


def test_team_top_damage_needs_four_damage_dealers_and_1_25x_median():
    group = [actor(0, 100), actor(1, 100), actor(2, 100), actor(3, 130)]
    assert E._team_top_damage(group[3], group) is True
    assert E._team_top_damage(group[3], group[1:]) is False  # only three dealt damage
    assert E._team_top_damage(actor(4, 120), group + [actor(4, 120)]) is False


def test_team_top_damage_alone_is_only_tentative_dps():
    group = [actor(0, 100), actor(1, 100), actor(2, 100), actor(3, 400)]
    row = normalize(group[3], group)
    assert (row["primary_role"], row["role_confidence"]) == ("DPS", "tentative")


def test_conversion_text_counts_only_the_granted_stat():
    assert E._item_families("Concentration from Precision:  +3% Concentration from Healing Power:  +6%") == {"support"}
    assert E._item_families("Power from Precision:  +3% Power from Ferocity:  +6%") == {"DPS"}
    assert E._item_families("Incoming Condition Duration:  -20%") == set()


def test_food_needs_both_food_and_utility_pointing_one_way():
    food = {"classification": "Nourishment", "description": "Concentration (converted):  +100"}
    utility = {"classification": "Enhancement", "description": "Concentration from Vitality:  +3%"}
    assert E._food_call([food]) is None
    assert E._food_call([food, utility])[0] == "support"
    mixed = {"classification": "Enhancement", "description": "Power from Precision:  +3%"}
    assert E._food_call([food, mixed]) is None


def test_build_fingerprint_conflict_stays_unknown():
    prints = E._ROLE_MODEL["build_fingerprints"]["Tempest"]
    casts = {str(prints["support"][0]): 1, str(prints["DPS"][0]): 1}
    row = normalize(actor(0, 50, spec="Tempest", casts=casts), [])
    assert row["primary_role"] == "Unknown"
    assert row["decision_basis"][0].startswith("Conflicting")


def test_likely_support_with_team_top_damage_is_downgraded_not_flipped():
    prints = E._ROLE_MODEL["build_fingerprints"]["Tempest"]
    casts = {str(i): 1 for i in prints["support"][:2]}
    group = [actor(i, 100) for i in range(4)]
    target = actor(9, 500, spec="Tempest", casts=casts)
    row = normalize(target, group + [target])
    assert row["primary_role"] == "support"
    assert row["role_confidence"] == "tentative"


def test_no_data_and_unclear_unknowns_are_labelled_differently():
    assert "No combat data" in normalize(actor(0, 0), [])["decision_basis"][-1]
    assert "does not point" in normalize(actor(0, 40, casts={"-2": 3}), [])["decision_basis"][-1]


def test_merged_negative_skill_ids_are_observed():
    assert E._observed_cast_ids({"cast_skill_ids": {"-22": 2, "5518": 0}}) == {-22}
    assert E._observed_cast_ids({"rotation": {"-22": 1, "Name": 4}}) == {-22}


def test_zero_enemy_detailed_fight_keeps_its_source_row():
    other = "b" * 64
    evidence = {"role_contract_version": 1, "source_fights": [{"source_sha256": SHA, "time_end": None},
                                                             {"source_sha256": other, "time_end": None}],
                "appearances": [{**actor(0, 10), "appearance_id": f"{SHA}:0", "time_end": None}]}
    fights = _canonical_role_fights(evidence)
    assert {f["source_sha256"] for f in fights} == {SHA, other}
    assert next(f for f in fights if f["source_sha256"] == other)["teams"] == []


def test_role_model_file_has_no_identity_or_links():
    text = E._ROLE_MODEL_PATH.read_text(encoding="utf-8")
    assert "http" not in text and "account" not in text.casefold()


def test_display_stat_tags_use_granted_stats_and_whole_words():
    assert E._role_terms("Concentration from Precision:  +3% Concentration from Healing Power:  +6%") == ["Support"]
    assert E._role_terms("Incoming Condition Duration:  -20%") == []
    assert "Power Damage" not in E._role_terms("Empowered", "+50 Vitality")
    assert E._role_terms("Condition Duration Removed:  +10%") == ["Support"]


def test_truncated_item_does_not_count_as_food_or_utility():
    food = {"classification": "Nourishment", "description": "Max Stack(s) 1"}
    utility = {"classification": "Enhancement", "description": "Concentration from Vitality:  +3%"}
    assert E._food_call([food, utility]) is None


def test_truncated_description_is_restored_from_another_fight():
    full = "Max Stack(s) 1 Concentration (converted):  +70 Healing Power (converted):  +100"
    utility = {"id": 2, "classification": "Enhancement", "name": "u", "description": "Concentration from Vitality:  +3%"}
    def unknown(items):
        app = {"primary_role": "Unknown", "decision_basis": ["Observed, but the recorded evidence does not point to a role"],
               "consumables": items}
        return {"consumables": items, "appearance": app}
    truncated = unknown([{"id": 1, "classification": "Nourishment", "name": "f", "description": "Max Stack(s) 1"}, dict(utility)])
    donor = unknown([{"id": 1, "classification": "Nourishment", "name": "f", "description": full}])
    E._restore_truncated_item_descriptions([truncated, donor])
    assert truncated["appearance"]["primary_role"] == "support"
    assert truncated["appearance"]["role_confidence"] == "tentative"


def test_null_hits_fall_back_to_connected_hits():
    data_map = {"s5": {"name": "Skill"}}
    target = {"totalDamageDist": [[{"id": 5, "hits": None, "connectedHits": 3, "totalDamage": 10}]]}
    assert E._damage_skill_counts(target, data_map) == {"Skill": 3}


def test_negative_first_aware_counts_from_phase_start():
    assert E._signed_number(-500) == -500 and E._observed_number(-500) is None


def test_profession_summary_reports_appearance_estimates_not_low_damage_rule():
    rows = [{"profession": "Firebrand", "active_ms": 60000, "damage": 100, "dps": d, "rotation": {}, "damage_skills": {},
             "consumables": [], "traits": [],
             "appearance": {"primary_role": "support", "role_confidence": "likely"}} for d in (1, 900)]
    summary = E._summarize_enemy_role_evidence(rows)["professions"]["Firebrand"]
    assert summary["roles"] == [{"role": "support", "level": "Likely", "appearances": 2,
                                 "evidence": "2 of 2 appearances",
                                 "source_scope": "per_appearance_estimates"}]
    assert "low_damage_appearances" not in summary


def test_groups_of_five_are_labelled_display_only():
    from core.enemy_intel import estimate_enemy_subgroups
    parties, _, confidence = estimate_enemy_subgroups([], 2, appearances=[])
    assert all(p["evidence"] == "display_grouping" for p in parties)
    assert "display only" in confidence["basis"]


def test_writ_threshold_stats_count_as_granted():
    assert E._item_families("Max Stack(s) 1 Power above 90% Health:  +200 Experience From Kills:  +10%") == {"DPS"}
    assert E._item_families("Toughness (converted):  +70 Vitality (converted):  +100") == set()
