"""Extract conservative enemy-role signals from detailed GW2EI JSON.

Enemy outgoing healing is normally not measurable because the healing extension
is installed by squad players, not opponents.  Detailed WvW targets do expose
per-enemy damage and rotations, which support a narrower inference:

* damaging skills plus full-phase DPS can suggest DPS;
* independent positive kit/item or reference clues can suggest support intent;
* low DPS, received boons and shared utilities never establish a primary role.

Results retain source-SHA/original-index actor-fight contracts alongside legacy
team/profession context. All role confidence is categorical and uncalibrated.
Counts are actor-fight appearances, not unique players.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path


_TRAIT_CATALOG_PATH = Path(__file__).with_name("trait_evidence_catalog.json")
try:
    _TRAIT_SKILLS = json.loads(_TRAIT_CATALOG_PATH.read_text(encoding="utf-8")).get("skills", {})
except (OSError, UnicodeDecodeError, json.JSONDecodeError):
    _TRAIT_SKILLS = {}

# R6 role model: skill-ID statistics learned from squad players whose support
# output was measured, per-specialization thresholds set from held-out
# precision, and skill fingerprints from the provided guild/public builds.
# Contains skill IDs and counts only (no names, accounts or build links).
_ROLE_MODEL_PATH = Path(__file__).with_name("enemy_role_model.json")
try:
    _ROLE_MODEL = json.loads(_ROLE_MODEL_PATH.read_text(encoding="utf-8"))
except (OSError, UnicodeDecodeError, json.JSONDecodeError):
    _ROLE_MODEL = {}


_SKILL_ROLE = {
    # Elementalist / Tempest
    "Overload Water": "Support / Healing",
    '"Wash the Pain Away!"': "Support / Healing",
    "Wash the Pain Away!": "Support / Healing",
    '"Rebound!"': "Boon Support",
    "Rebound!": "Boon Support",
    '"Eye of the Storm!"': "Boon Support",
    "Eye of the Storm!": "Boon Support",
    "Sand Squall": "Boon Support",
    "Geyser": "Support / Healing",
    "Healing Rain": "Support / Healing",
    "Water Trident": "Support / Healing",
    # Druid
    "Cosmic Ray": "Support / Healing",
    "Seed of Life": "Support / Healing",
    "Lunar Impact": "Support / Healing",
    "Rejuvenating Tides": "Support / Healing",
    "Glyph of the Stars": "Support / Healing",
    "Glyph of Renewal": "Support / Healing",
    # Guardian / Firebrand
    "Mantra of Solace": "Support / Healing",
    "Bow of Truth": "Support / Healing",
    "Chapter 2: Radiant Recovery": "Support / Healing",
    "Chapter 4: Stalwart Stand": "Boon Support",
    "Chapter 3: Valiant Bulwark": "Boon Support",
    # Engineer / Scrapper
    "Med Blaster": "Support / Healing",
    "Healing Mist": "Support / Healing",
    "Reconstruction Field": "Support / Healing",
    "Purge Gyro": "Boon Support",
    "Bulwark Gyro": "Boon Support",
    "Defense Field": "Boon Support",
    # Mesmer / Chronomancer
    "Well of Eternity": "Support / Healing",
    "Signet of Inspiration": "Boon Support",
    "Well of Precognition": "Boon Support",
    "Gravity Well": "Crowd Control",
    # Necromancer / Scourge
    "Sand Cascade": "Support / Healing",
    "Nefarious Favor": "Boon Support",
    "Desert Empowerment": "Support / Healing",
    "Garish Pillar": "Crowd Control",
    # Warrior / Spellbreaker
    "Winds of Disenchantment": "Boon Strip",
    # Revenant
    "Ventari's Will": "Support / Healing",
    "Protective Solace": "Boon Support",
    "Natural Harmony": "Support / Healing",
}


def _first_dict(value):
    return value[0] if isinstance(value, list) and value and isinstance(value[0], dict) else {}


def _skill_name(skill_map, skill_id):
    value = skill_map.get(f"s{skill_id}", {})
    return value.get("name") if isinstance(value, dict) else None


def _buff_desc(buff_map, buff_id):
    value = buff_map.get(f"b{buff_id}", {})
    return value if isinstance(value, dict) else {}


def _role_terms(*values):
    """Display tags for the stats an item grants.

    "X from Y" grants X only; "Incoming ..." lines describe effects on the
    wearer, not stats; terms match whole words ("Empowered" is not Power).
    """
    text = " ".join(str(value or "").casefold() for value in values)
    text = re.sub(r"\bfrom [a-z ]+?(?=:)", "", text)
    text = re.sub(r"\bincoming [a-z ()]+:\s*[-+]?[\d.]+%?", "", text)
    rules = {
        "Healing": (r"healing power", r"outgoing healing", r"healing effectiveness"),
        "Support": (r"concentration", r"boon duration", r"condition duration removed"),
        "Condition Damage": (r"condition damage", r"expertise", r"condition duration(?! removed)"),
        "Power Damage": (r"(?<!healing )power", r"precision", r"ferocity", r"critical damage"),
        "Defense": (r"toughness", r"vitality", r"maximum health"),
    }
    return [role for role, terms in rules.items()
            if any(re.search(r"\b" + term + r"\b", text) for term in terms)]


def _consumable_rows(actor, buff_map, *, enemy=False):
    """Return exact observed consumable buffs; never infer an unobserved item."""
    ids = Counter()
    source = actor.get("buffs") if enemy else actor.get("consumables")

    def visit(value):
        if isinstance(value, list):
            for item in value:
                visit(item)
        elif isinstance(value, dict):
            buff_id = value.get("id")
            if isinstance(buff_id, int):
                desc = _buff_desc(buff_map, buff_id)
                classification = str(desc.get("classification") or "")
                if classification in {"Nourishment", "Enhancement", "Other Consumable"}:
                    ids[buff_id] += 1
            for nested in value.values():
                if isinstance(nested, (dict, list)):
                    visit(nested)

    visit(source or [])
    rows = []
    for buff_id, observations in ids.items():
        desc = _buff_desc(buff_map, buff_id)
        description = " ".join(desc.get("descriptions") or [])
        rows.append({
            "id": buff_id,
            "name": desc.get("name") or f"Buff {buff_id}",
            "classification": desc.get("classification") or "Other Consumable",
            "description": description,
            "roles": _role_terms(desc.get("name"), description),
            "observations": observations,
            "source_scope": "enemy_observed_buffs" if enemy else "player_consumables",
        })
    return sorted(rows, key=lambda row: (row["classification"], row["name"]))


def _consumable_role_signal(rows):
    food_roles = set()
    utility_roles = set()
    for row in rows:
        target = food_roles if row["classification"] == "Nourishment" else utility_roles
        target.update(row.get("roles") or [])
    aligned = sorted(food_roles & utility_roles)
    if len(aligned) != 1:
        return None
    return {
        "role": aligned[0],
        "confidence": "strong",
        "evidence": "Nourishment and Enhancement independently point to the same role",
    }


def _observed_skill_ids(actor):
    ids = set()

    def visit(value):
        if isinstance(value, list):
            for item in value:
                visit(item)
        elif isinstance(value, dict):
            if isinstance(value.get("id"), int):
                ids.add(value["id"])
            for nested in value.values():
                if isinstance(nested, (dict, list)):
                    visit(nested)

    visit(actor.get("rotation") or [])
    visit(actor.get("totalDamageDist") or [])
    return ids


def _trait_observations(actor, skill_map):
    rows = []
    for skill_id in sorted(_observed_skill_ids(actor)):
        desc = skill_map.get(f"s{skill_id}", {})
        catalog = _TRAIT_SKILLS.get(str(skill_id))
        if not isinstance(desc, dict) or not desc.get("isTraitProc") or not catalog:
            continue
        rows.append({
            **catalog,
            "observed_skill_id": skill_id,
            "observed_skill": desc.get("name") or catalog.get("evidence_skill"),
            "proof": "Elite Insights marked this observed skill as a trait proc; the official API maps the skill uniquely to one major trait.",
        })
    return rows


def _rotation_evidence(target, skill_map):
    counts = Counter()
    timed_casts = []

    def visit(value):
        if isinstance(value, list):
            for item in value:
                visit(item)
            return
        if not isinstance(value, dict):
            return
        skill_id = value.get("id")
        casts = value.get("skills")
        if skill_id is not None and isinstance(casts, list):
            name = _skill_name(skill_map, skill_id)
            if name:
                counts[name] += len(casts)
                for cast in casts:
                    if not isinstance(cast, dict):
                        continue
                    timestamp = next((
                        cast.get(key) for key in (
                            "castTime", "time", "start", "startTime"
                        ) if isinstance(cast.get(key), (int, float))
                    ), None)
                    if timestamp is not None:
                        timed_casts.append((timestamp, name))
            return
        for nested in value.values():
            if isinstance(nested, (dict, list)):
                visit(nested)

    visit(target.get("rotation") or [])
    timed_casts.sort(key=lambda item: item[0])
    links = Counter(
        f"{first[1]} → {second[1]}"
        for first, second in zip(timed_casts, timed_casts[1:])
    )
    return counts, links


def _rotation_counts(target, skill_map):
    return _rotation_evidence(target, skill_map)[0]


def _weapon_names(player):
    """Return distinct observable weapon names from current or legacy EI JSON."""
    found = []

    def visit(value):
        if isinstance(value, str):
            cleaned = value.strip()
            if cleaned and cleaned.casefold() not in {
                "unknown", "2hand", "none", "no weapon",
            }:
                found.append(cleaned)
            return
        if isinstance(value, list):
            for item in value:
                visit(item)
            return
        if isinstance(value, dict):
            for item in value.values():
                visit(item)

    visit(player.get("weaponSets") or player.get("weapons") or [])
    return set(found)


def _damage_skill_counts(target, skill_map):
    counts = Counter()
    distribution = target.get("totalDamageDist") or []
    phase = distribution[0] if distribution and isinstance(distribution[0], list) else []
    for row in phase:
        if not isinstance(row, dict):
            continue
        name = _skill_name(skill_map, row.get("id"))
        count = _observed_number(row.get("hits") if row.get("hits") is not None else row.get("connectedHits"))
        if name and (_observed_number(row.get("totalDamage")) or 0) > 0 and count is not None:
            counts[name] += count
    return counts


def _accumulate_player_skill_evidence(data, players):
    skill_map = data.get("skillMap") or {}
    buff_map = data.get("buffMap") or {}
    for player in data.get("players") or []:
        if not isinstance(player, dict):
            continue
        # Elite Insights keeps nearby friendly players in the ``players``
        # collection for WvW and marks them explicitly.  They are useful
        # combat context, but they are not valid squad-comparison rows.
        if player.get("notInSquad") or player.get("friendlyNPC"):
            continue
        name = str(player.get("name") or "").strip()
        account = str(player.get("account") or "").strip().lstrip(":")
        identity = (account or name).casefold()
        if not identity:
            continue
        casts, rotation_links = _rotation_evidence(player, skill_map)
        row = players.setdefault(identity, {
            "account": account or None,
            "names": set(),
            "professions": set(),
            "fight_appearances": 0,
            "skill_casts": Counter(),
            "weapons": set(),
            "rotation_links": Counter(),
            "consumables": {},
            "traits": {},
        })
        if name:
            row["names"].add(name)
        profession = str(player.get("profession") or "").strip()
        if profession:
            row["professions"].add(profession)
        row["fight_appearances"] += 1
        row["skill_casts"].update(casts)
        row["weapons"].update(_weapon_names(player))
        row["rotation_links"].update(rotation_links)
        for consumable in _consumable_rows(player, buff_map):
            existing = row["consumables"].setdefault(consumable["id"], {**consumable, "observations": 0})
            existing["observations"] += consumable["observations"]
        for trait in _trait_observations(player, skill_map):
            existing = row["traits"].setdefault(trait["observed_skill_id"], {**trait, "appearances": 0})
            existing["appearances"] += 1


def _finish_player_skill_evidence(players):
    return {
        "source": "detailed_gw2ei_json_player_rotations",
        "players": [
            {
                "account": row["account"],
                "names": sorted(row["names"]),
                "professions": sorted(row["professions"]),
                "fight_appearances": row["fight_appearances"],
                "skill_casts": dict(row["skill_casts"]),
                "weapons": sorted(row["weapons"]),
                "rotation_links": dict(row["rotation_links"]),
                "consumables": sorted(row["consumables"].values(), key=lambda item: (item["classification"], item["name"])),
                "consumable_role_signal": _consumable_role_signal(row["consumables"].values()),
                "traits": sorted(row["traits"].values(), key=lambda item: (item["specialization"], item["trait"])),
            }
            for row in players.values()
        ],
        "limitations": (
            "Cast counts come from player rotations. Connected and total "
            "damage-hit counts come from the combined Pull-Skills table; "
            "actual pull events and distinct enemies moved are not measured."
        ),
    }


def collect_player_skill_evidence(json_paths):
    """Aggregate squad-player skill casts from detailed EI JSON paths.

    The combined Top Stats export retains connected and total damage-hit counts
    but not cast counts. Detailed EI JSON still has each player's rotation, so
    keeping the two sources separate explains pulsing skills without pretending
    either measurement is an observed pull event.
    """
    players = {}
    for path in json_paths:
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        _accumulate_player_skill_evidence(data, players)
    return _finish_player_skill_evidence(players)


def _enemy_team(target, data):
    """Resolve a target's color from EI's teamID and WvW color mapping.

    Upstream JsonActor.cs defines TeamID=0 as unknown; JsonWvWMapData.cs
    defines RedTeamID/BlueTeamID/GreenTeamID (serialized camelCase).
    https://github.com/baaron4/GW2-Elite-Insights-Parser
    """
    team_id = target.get("teamID")
    if type(team_id) is not int or team_id <= 0:
        return None, "unknown"
    # EI serializes WvWMapData as wvWMapData. Retain the historical alias
    # used by saved fixtures, but never resolve contradictory mappings.
    mappings = [data[key] for key in ("wvWMapData", "wvwMapData") if key in data]
    resolved = []
    for mapping in mappings:
        if not isinstance(mapping, dict):
            resolved.append("unknown")
            continue
        matches = [color for color in ("red", "blue", "green")
                   if type(mapping.get(f"{color}TeamID")) is int
                   and mapping[f"{color}TeamID"] == team_id]
        resolved.append(matches[0] if len(matches) == 1 else "unknown")
    if resolved and len(set(resolved)) == 1 and resolved[0] != "unknown":
        return team_id, resolved[0]
    # Map data missing, zeroed, or contradictory for this ID: fall back to
    # the known-ID table (core.team_ids), else stay unknown.
    from core.team_ids import static_team_color
    return team_id, static_team_color(team_id) or "unknown"


def _observed_number(value):
    return value if type(value) in (int, float) and math.isfinite(value) and value >= 0 else None


def _signed_number(value):
    """EI reports pre-combat awareness as a negative firstAware; keep it."""
    return value if type(value) in (int, float) and math.isfinite(value) else None


def _team_top_damage(observation, comparison_observations):
    """Damage to our squad clearly above the team's damage-dealing median.

    Only actors with positive personal DPS and >=15 s tracking are compared, so
    idle or out-of-range enemies cannot drag the median to zero. At least four
    such comparators are required.
    """
    rules = _ROLE_MODEL.get("rules") or {}
    min_tracked = rules.get("min_tracked_ms", 15000)
    key = (observation.get("source_sha256"), observation.get("team_id"), observation.get("team"))
    if type(key[1]) is not int or key[1] <= 0:
        return False
    scores = []
    for actor in comparison_observations:
        if (actor.get("source_sha256"), actor.get("team_id"), actor.get("team")) != key:
            continue
        score, tracked = _observed_number(actor.get("actor_dps")), _observed_number(actor.get("tracked_ms"))
        if score and tracked is not None and tracked >= min_tracked:
            scores.append(score)
    score, tracked = observation.get("actor_dps"), observation.get("tracked_ms")
    return bool(len(scores) >= rules.get("team_top_min_positive", 4) and score
                and tracked is not None and tracked >= min_tracked
                and score >= rules.get("team_top_multiple", 1.25) * statistics.median(scores))


def _observed_cast_ids(row):
    """Positive cast counts keyed by EI skill ID, including EI's merged negative IDs."""
    source = row.get("cast_skill_ids")
    if source is None:  # compact replay rows key rotation by numeric identifier
        source = {key: value for key, value in (row.get("rotation") or {}).items()
                  if re.fullmatch(r"-?\d+", str(key))}
    return {int(key) for key, value in source.items() if (_observed_number(value) or 0) > 0}


def _skill_model_call(spec, cast_ids):
    """Return (family, tier, reason) from the squad-trained skill model, or None."""
    model = _ROLE_MODEL.get("skill_model") or {}
    counts, classes = model.get("skill_counts") or {}, model.get("class_counts") or {}
    thresholds = (_ROLE_MODEL.get("spec_thresholds") or {}).get(spec)
    if not counts or not thresholds:
        return None
    alpha = model.get("alpha", 1.0)
    n_sup, n_dps = classes.get("support", 0), classes.get("DPS", 0)
    score, used = math.log((n_sup + 1) / (n_dps + 1)), 0
    for skill in cast_ids:
        sup, dps = counts["support"].get(str(skill)), counts["DPS"].get(str(skill))
        if sup is None and dps is None:
            continue
        used += 1
        score += math.log(((sup or 0) + alpha) / (n_sup + 2 * alpha)) - math.log(((dps or 0) + alpha) / (n_dps + 2 * alpha))
    if not used:
        return None
    for family, sign in (("support", 1), ("DPS", -1)):
        limit = thresholds.get(family)
        if limit and sign * score >= limit["threshold"]:
            tier = limit["tier"]
            reason = f"Cast the skills of a {family} {spec}"
            if len(cast_ids) < (_ROLE_MODEL.get("rules") or {}).get("min_distinct_skills_for_likely", 3) and tier == "likely":
                tier, reason = "tentative", reason + "; fewer than 3 different skills were seen"
            return family, tier, reason
    return None


def _fingerprint_call(spec, cast_ids):
    """Return (family, tier, reason) from build-only skills, 'conflict', or None."""
    prints = (_ROLE_MODEL.get("build_fingerprints") or {}).get(spec)
    if not prints:
        return None
    support, dps = cast_ids & set(prints["support"]), cast_ids & set(prints["DPS"])
    if support and dps:
        return "conflict", None, "Cast skills that appear only in support builds and skills that appear only in DPS builds"
    hits = support or dps
    if not hits:
        return None
    family = "support" if support else "DPS"
    return (family, "likely" if len(hits) >= 2 else "tentative",
            f"Cast {len(hits)} skill(s) found only in the provided {family} {spec} builds")


_STAT_RE = re.compile(r"([A-Za-z][A-Za-z ]+?)(?: from [A-Za-z ]+?)?(?: \((?:converted|Mult)\))?:\s*[+-]?[\d.]+%?")
_OFFENSIVE_STATS = {"Power", "Precision", "Ferocity", "Condition Damage", "Expertise", "Condition Duration"}
_SUPPORT_STATS = {"Concentration", "Boon Duration", "Healing Power", "Outgoing Healing Effectiveness", "Outgoing Healing"}


def _item_families(description):
    """Families of the stats an item GRANTS ("X from Y" grants X; incoming effects ignored)."""
    families = set()
    # Writs grant a stat only above a health threshold ("Power above 90% Health: +200").
    conditional = re.findall(r"\b([A-Z][A-Za-z ]+?) above \d+% Health:", description or "")
    for stat in _STAT_RE.findall(description or "") + conditional:
        stat = stat.strip()
        if stat.startswith("Incoming"):
            continue
        if stat in _OFFENSIVE_STATS:
            families.add("DPS")
        if stat in _SUPPORT_STATS:
            families.add("support")
    return families


def _food_call(items):
    """Food and utility must both be seen and point the same single way."""
    axes = defaultdict(set)
    for item in items:
        axis = {"Nourishment": "food", "Enhancement": "utility"}.get(item.get("classification"))
        families = _item_families(item.get("description")) if axis else set()
        if families:  # a truncated description ("Max Stack(s) 1") is no evidence
            axes[axis] |= families
    families = set().union(*axes.values()) if axes else set()
    if len(axes) >= 2 and len(families) == 1:
        family = next(iter(families))
        return family, "tentative", f"Food and utility both grant {family} stats"
    return None


def _build_hypotheses(row, references, observed):
    """Port the retained compatible-build rule, not an exclusivity claim.

    Three bar skills, two plus corroboration, or one plus both item axes are
    the historical matching thresholds. Shared weapons alone never suffice.
    """
    from datetime import date
    results = []
    for reference in references:
        clue = _detach_compact(reference)
        if clue.get("primary_role") not in {"DPS", "support"} or not clue.get("provenance") or not clue.get("reference_id"):
            raise ValueError("build hypothesis requires family, reference identity and provenance")
        bar = set(clue.get("bar_keys") or ()) & observed
        weapons = set(clue.get("weapon_keys") or ()) & observed
        traits = set(clue.get("trait_keys") or ()) & observed
        items = set(clue.get("item_keys") or ()) & observed
        food = any(f"consumable:{i.get('id')}" in items and i.get("classification") == "Nourishment" for i in row["consumables"])
        utility = any(f"consumable:{i.get('id')}" in items and i.get("classification") == "Enhancement" for i in row["consumables"])
        reason = None
        try:
            available = date.fromisoformat(clue.get("available_from") or "")
        except (TypeError, ValueError):
            available, reason = None, "missing_reference_date"
        try:
            fight_date = date.fromisoformat(row.get("date") or "")
        except (TypeError, ValueError):
            fight_date, reason = None, "missing_actor_date"
        if reason is None and available > fight_date:
            reason = "reference_after_fight"
        if clue.get("specialization") != row.get("profession"):
            reason = "specialization_mismatch"
        if clue.get("actionable") is not True:
            reason = reason or "nonactionable_reference_metadata"
        strong = len(bar) >= 3 or (len(bar) >= 2 and (food or utility or traits or len(weapons) >= 2)) or (len(bar) >= 1 and food and utility)
        clue.update(matched=bool(bar or weapons or traits or items),
                     matched_bar_keys=sorted(bar), matched_weapon_keys=sorted(weapons),
                     matched_trait_keys=sorted(traits), matched_item_keys=sorted(items),
                     admitted=bool(reason is None and strong),
                     admission_reason=reason or ("compatible_build_estimate" if strong else "insufficient_observed_build_fit"))
        clue.setdefault("coverage_status", "competitor_coverage_not_established")
        results.append(clue)
    # Retained editor/public corroboration rule: shared weapons still need a
    # second compatible bar and an overlapping positively observed bar skill.
    for clue in results:
        if clue.get("catalog_kind") != "editor" or clue["admission_reason"] != "insufficient_observed_build_fit" or len(clue["matched_weapon_keys"]) < 2:
            continue
        peers = [q for q in results if q.get("catalog_kind") == "public" and q["primary_role"] == clue["primary_role"]
                 and q["admission_reason"] in {"compatible_build_estimate", "insufficient_observed_build_fit"}
                 and len(q["matched_bar_keys"]) >= 2 and set(q["matched_bar_keys"]) & set(clue["matched_bar_keys"])]
        if peers:
            clue.update(admitted=True, admission_reason="compatible_cross_catalog_estimate",
                        corroborating_references=[q["reference_id"] for q in peers])
    return results


def normalize_enemy_appearance(observation, *, reference_clues=(), reviewed_override=None,
                               comparison_observations=()):
    """Normalize compact observations, never a supplied desired role roster.

    Reference clues are observation-bound, provenance-tagged estimates. A fixed
    reviewed decision is separate data and never erases contradictory clues.
    """
    row = _detach_compact(observation)
    source = row.get("source_sha256")
    index = row.get("target_index")
    if not isinstance(source, str) or not re.fullmatch(r"[0-9a-f]{64}", source):
        raise ValueError("appearance requires an exact lowercase source SHA-256")
    if type(index) is not int or index < 0:
        raise ValueError("appearance requires the original target-array index")
    row["appearance_id"] = f"{source}:{index}"
    for key in ("damage", "dps", "phase_ms", "active_ms", "tracked_ms", "actor_dps"):
        row[key] = _observed_number(row.get(key))
    row.setdefault("rotation", {})
    row.setdefault("damage_skills", {})
    row.setdefault("consumables", [])
    row.setdefault("traits", [])
    row.setdefault("observed_contributions", {"damage": row["damage"], "cc": None, "boon_strips": None})
    subtype, provenance, clues = {}, ["recorded_combat_observations"], []
    cast_ids = _observed_cast_ids(row)
    team_top = _team_top_damage(row, comparison_observations)
    row["team_top_damage"] = team_top
    row["relative_dps_protected"] = team_top  # legacy field name; same meaning as team_top_damage
    row["observed_distinct_skills"] = len(cast_ids)
    observed ={f"skill:{name}" for name, count in row["rotation"].items() if (_observed_number(count) or 0) > 0}
    observed.update(f"skill:{name}" for name, count in row["damage_skills"].items() if (_observed_number(count) or 0) > 0)
    observed.update(f"consumable:{item['id']}" for item in row["consumables"] if "id" in item)
    observed.update(f"trait:{item['trait_id']}" for item in row["traits"] if "trait_id" in item)
    for measurement in (row.get("actor_skill_damage") or row["observed_contributions"].get("ability_damage") or []):
        number = measurement.get("skill_id")
        if type(number) is int and number > 0 and measurement.get("actor_scope") == "own" and (_observed_number(measurement.get("damage")) or 0) > 0:
            observed.add(f"skill:{number}")
    build_clues = _build_hypotheses(row, [c for c in reference_clues if c.get("kind") == "build_hypothesis"], observed)
    clues.extend(build_clues)
    # Compatible builds remain secondary hypotheses, not primary-family votes.
    # Missing competitor coverage never establishes an exclusive observed clue.
    for clue in build_clues:
        clue["role_use"] = "secondary_hypothesis_only"
        clue["hypothesis_confidence"] = "uncalibrated"
    exclusive = set()
    seen_clues = set()
    for clue in reference_clues:
        if clue.get("kind") == "build_hypothesis":
            continue
        key, family = clue.get("observation_key"), clue.get("primary_role")
        if family not in {"DPS", "support"} or not clue.get("provenance") or not clue.get("basis"):
            raise ValueError("reference clue requires family, provenance and basis")
        identity = (key, family, clue["provenance"])
        if identity in seen_clues:
            continue
        seen_clues.add(identity)
        matched = key in observed
        clues.append({**_detach_compact(clue), "matched": matched})
        if matched and clue.get("exclusive") is True:
            exclusive.add(family)
            subtype[family] = clue.get("role_subtype") or subtype.get(family)
            if clue["provenance"] not in provenance:
                provenance.append(clue["provenance"])
    # Order of evidence (R6): validated build fingerprints and the squad-trained
    # skill model; then team-top damage; then food+utility. Disagreement between
    # the first two, or between support skills and tentative team-top damage,
    # leaves the role Unknown.
    spec = row.get("profession")
    print_call, skill_call = _fingerprint_call(spec, cast_ids), _skill_model_call(spec, cast_ids)
    family, tier, basis, conflicted = "Unknown", None, [], False
    if print_call and print_call[0] == "conflict":
        conflicted = True
        basis.append("Conflicting: " + print_call[2])
    elif print_call and skill_call and print_call[0] != skill_call[0]:
        conflicted = True
        basis.append(f"Conflicting: the build skills point to {print_call[0]}, the overall skill pattern points to {skill_call[0]}")
    elif print_call or skill_call:
        family, tier, reason = print_call or skill_call
        basis.append(reason)
        if print_call and skill_call:
            tier = "likely"
            basis.append(skill_call[2])
    if exclusive:
        if len(exclusive) > 1 or (family != "Unknown" and family not in exclusive):
            family, tier, conflicted = "Unknown", None, True
            basis.append("Conflicting: an exclusive reference clue disagrees")
        elif family == "Unknown" and not conflicted:
            family, tier = next(iter(exclusive)), "tentative"
            basis.append("Matched an exclusive reference clue")
    if team_top and family == "support":
        if tier == "likely":
            tier = "tentative"
            basis.append("Also dealt team-top damage, so the support estimate is only tentative")
        else:
            family, tier, conflicted = "Unknown", None, True
            basis.append("Conflicting: support skills, but team-top damage")
    if family == "Unknown" and not conflicted and team_top:
        family, tier = "DPS", "tentative"
        basis.append("Among the top damage dealers on its team (at least 1.25x the team median)")
    if family == "Unknown" and not conflicted:
        food = _food_call(row["consumables"])
        if food:
            family, tier, reason = food
            basis.append(reason)
    if family == "Unknown" and not conflicted:
        no_data = not cast_ids and not row.get("actor_dps") and not row["consumables"]
        basis.append("No combat data was recorded for this enemy" if no_data
                     else "Observed, but the recorded evidence does not point to a role")
    status = "ESTIMATED" if family != "Unknown" else "UNRESOLVED"
    if reviewed_override is not None:
        family = reviewed_override.get("primary_role")
        if family not in {"DPS", "support", "Unknown"} or not reviewed_override.get("provenance") or not reviewed_override.get("basis"):
            raise ValueError("reviewed override requires family, provenance and basis")
        subtype[family] = reviewed_override.get("role_subtype")
        provenance.append(reviewed_override["provenance"])
        basis.append(reviewed_override["basis"])
        status, tier = "RETAINED_NOT_VALIDATED", "reviewed"
    row.update({
        "primary_role": family, "role_subtype": subtype.get(family) if family != "Unknown" else None,
        "role_confidence": (tier or "tentative") if family != "Unknown" else "unresolved",
        "estimate_status": status, "decision_basis": basis,
        "decision_provenance": provenance, "reference_clues": clues,
    })
    return row


def _accumulate_enemy_role_evidence(data, actors):
    """Collect compact observations without assigning identity or roles."""
    skill_map, buff_map = data.get("skillMap") or {}, data.get("buffMap") or {}
    phase = _first_dict(data.get("phases"))
    start, end = _observed_number(phase.get("start")), _observed_number(phase.get("end"))
    phase_ms = end - start if start is not None and end is not None and end > start else None
    friendly_ids = {p.get("instanceID") for p in data.get("players") or []
                    if isinstance(p, dict) and type(p.get("instanceID")) is int and p["instanceID"] > 0}
    seen = set()
    for index, target in enumerate(data.get("targets") or []):
        if not isinstance(target, dict) or target.get("enemyPlayer") is not True:
            continue
        instance = target.get("instanceID")
        if type(instance) is int and instance > 0:
            if instance in friendly_ids or instance in seen:
                continue
            seen.add(instance)
        match = re.fullmatch(r"([A-Za-z][A-Za-z ]*) pl-(\d+)", str(target.get("name") or ""))
        profession = target.get("profession") or (match[1] if match and str(instance) == match[2] else "Unknown")
        dps_row = _first_dict(target.get("dpsAll"))
        team_id, team = _enemy_team(target, data)
        stats = _first_dict(target.get("statsAll"))
        casts = _rotation_counts(target, skill_map)
        cast_ids = Counter()
        for entry in target.get("rotation") or []:
            if isinstance(entry, dict) and type(entry.get("id")) is int and isinstance(entry.get("skills"), list):
                cast_ids[str(entry["id"])] += len(entry["skills"])
        # Own ability damage is observed ability use, not invented hit telemetry.
        distribution = target.get("totalDamageDist") or []
        distribution = distribution[0] if distribution and isinstance(distribution[0], list) else []
        ability_damage = [
            {"skill_id": entry["id"], "damage": entry["totalDamage"], "actor_scope": "own",
             "provenance": "ei_target_own_totalDamageDist"}
            for entry in distribution if isinstance(entry, dict)
            and type(entry.get("id")) is int and entry["id"] > 0
            and (_observed_number(entry.get("totalDamage")) or 0) > 0
            and not any((skill_map.get(f"s{entry['id']}") or {}).get(flag)
                        for flag in ("isAutoAttack", "isTraitProc", "isGearProc"))
        ]
        active = target.get("activeTimes") or []
        first, last = _signed_number(target.get("firstAware")), _observed_number(target.get("lastAware"))
        tracked_ms = (max(0, min(end, last) - max(start, first))
                      if phase_ms is not None and first is not None and last is not None and last >= first else None)
        row = {
            "target_index": index,
            "profession": profession, "team_id": team_id, "team": team,
            "time_end": _detach_compact(data.get("timeEnd")), "phase_ms": phase_ms,
            "active_ms": _observed_number(active[0]) if active else None,
            "tracked_ms": tracked_ms,
            "actor_dps": _observed_number(dps_row.get("actorDps")),
            "dps": _observed_number(dps_row.get("dps")),
            "damage": _observed_number(dps_row.get("damage")),
            "rotation": dict(casts), "cast_skill_ids": dict(cast_ids), "damage_skills": dict(_damage_skill_counts(target, skill_map)),
            "consumables": _consumable_rows(target, buff_map, enemy=True),
            "traits": _trait_observations(target, skill_map),
            "observed_contributions": {
                "ability_damage": ability_damage,
                "damage": _observed_number(dps_row.get("damage")),
                "boon_strips": _observed_number(stats.get("boonStrips")),
                "cc": _observed_number(stats.get("appliedCrowdControl")),
                "signature_casts": {role: (sum(count for name, count in casts.items() if _SKILL_ROLE.get(name) == role)
                                          if target.get("rotation") is not None else None)
                                    for role in sorted(set(_SKILL_ROLE.values()))},
            },
        }
        actors.append(row)


def collect_enemy_appearances(data, source_sha256):
    """Retain every eligible actor, including short and missing-output rows."""
    observations = []
    _accumulate_enemy_role_evidence(data, observations)
    observations = [{**row, "source_sha256": source_sha256} for row in observations]
    return [normalize_enemy_appearance(row, comparison_observations=observations) for row in observations]


def _summarize_enemy_role_evidence(actors):
    meaningful = [row["dps"] for row in actors if row["active_ms"] >= 15_000 and row["damage"] > 0]
    median_dps = statistics.median(meaningful) if meaningful else 0.0
    upper_count = max(1, math.ceil(len(meaningful) / 3))
    damage_reference = statistics.median(sorted(meaningful, reverse=True)[:upper_count]) if meaningful else 0.0
    by_profession = defaultdict(list)
    for actor in actors:
        by_profession[actor["profession"]].append(actor)

    professions = {}
    for profession, rows in by_profession.items():
        profession_meaningful = [
            row["dps"] for row in rows
            if row["active_ms"] >= 15_000 and row["damage"] > 0
        ]
        baseline_ready = len(profession_meaningful) >= 2
        profession_upper_count = max(1, math.ceil(len(profession_meaningful) / 3))
        profession_reference = (
            statistics.median(
                sorted(profession_meaningful, reverse=True)[:profession_upper_count]
            )
            if profession_meaningful else 0.0
        )
        role_votes = Counter()
        skill_totals = Counter()
        meaningful_rows = 0
        consumable_totals = {}
        trait_totals = {}
        for row in rows:
            if row["active_ms"] < 15_000:
                continue
            meaningful_rows += 1
            for skill, casts in row["rotation"].items():
                if _SKILL_ROLE.get(skill):
                    skill_totals[skill] += casts
            appearance = row.get("appearance") or {}
            role_votes[(appearance.get("primary_role") or "Unknown",
                        appearance.get("role_confidence") or "unresolved")] += 1
            for consumable in row["consumables"]:
                existing = consumable_totals.setdefault(consumable["id"], {**consumable, "actor_appearances": 0, "observations": 0})
                existing["actor_appearances"] += 1
                existing["observations"] += consumable["observations"]
            seen_traits = set()
            for trait in row["traits"]:
                trait_id = trait["trait_id"]
                existing = trait_totals.setdefault(trait_id, {
                    **trait, "actor_appearances": 0, "observed_skill_ids": set(),
                })
                existing["observed_skill_ids"].add(trait["observed_skill_id"])
                if trait_id not in seen_traits:
                    existing["actor_appearances"] += 1
                    seen_traits.add(trait_id)
        # Summary of the per-appearance estimates only; no profession-level rule.
        signals = [{
            "role": role, "level": {"likely": "Likely", "tentative": "Tentative",
                                    "reviewed": "Reviewed"}.get(tier, "Not estimated"),
            "appearances": votes,
            "evidence": f"{votes} of {meaningful_rows} appearances",  # counts appearances tracked >= 15 s
            "source_scope": "per_appearance_estimates",
        } for (role, tier), votes in sorted(role_votes.items(), key=lambda kv: (-kv[1], kv[0]))]
        professions[profession] = {
            "actor_appearances": len(rows),
            "meaningful_appearances": meaningful_rows,
            "trait_eligible_appearances": meaningful_rows,
            "median_dps": round(statistics.median([row["dps"] for row in rows]), 2),
            "profession_average_dps": round(statistics.mean(profession_meaningful), 2)
            if profession_meaningful else 0,
            "profession_damage_reference_dps": round(profession_reference, 2),
            "profession_baseline_status": "observed" if baseline_ready else "insufficient_sample",
            "skills": dict(skill_totals),
            "roles": signals,
            "consumables": sorted(consumable_totals.values(), key=lambda item: (item["classification"], item["name"])),
            "traits": sorted(trait_totals.values(), key=lambda item: (item["specialization"], item["trait"])),
        }
        for trait in professions[profession]["traits"]:
            trait["observed_skill_ids"] = sorted(trait["observed_skill_ids"])
            trait["eligible_actor_appearances"] = meaningful_rows
            trait["observed_percent"] = round(100 * trait["actor_appearances"] / meaningful_rows, 2)
    return {
        "source": "detailed_gw2ei_json",
        "enemy_actor_appearances": len(actors),
        "session_enemy_median_dps": round(median_dps, 2),
        "session_enemy_damage_reference_dps": round(damage_reference, 2),
        "professions": dict(professions),
        "limitations": (
            "Enemy healing totals are not measured. Profession-level signals are context, not actor labels. "
            "Primary roles use per-appearance positive observations and remain uncalibrated estimates. "
            "Unknown is retained when evidence is missing or contradictory."
        ),
    }


def _finish_enemy_role_evidence(actors):
    result = _summarize_enemy_role_evidence(actors)
    result["appearances"] = [row["appearance"] for row in actors]
    result["role_contract_version"] = 1
    by_team = defaultdict(list)
    for actor in actors:
        by_team[actor.get("team") or "unknown"].append(actor)
    result["teams"] = {
        team: {
            **_summarize_enemy_role_evidence(rows),
            "team": team,
            "team_ids": sorted({row["team_id"] for row in rows if row.get("team_id")}),
            "source_scope": "night_team" if team != "unknown" else "night_unknown_team",
        }
        for team, rows in sorted(by_team.items())
    }
    result["unknown_team_actor_appearances"] = len(by_team.get("unknown", []))
    result["trait_measurement"] = {
        "unit": "actor_fight_appearances",
        "minimum_active_ms": 15000,
        "denominator": "same team and profession appearances with at least 15 seconds active time",
        "limitations": "Observed proc percentages are not exact equip prevalence. Non-procs are unknown, not unequipped. Repeated players count once per fight.",
    }
    return result


def build_enemy_appearance_evidence(observations, *, reference_clues=None, reviewed_overrides=None):
    """Compact replay through the real normalizer and composition/model seam.

    Optional dictionaries are keyed by appearance_id. The runtime never reads
    them from disk or imports a historical classifier / desired-role CSV.
    """
    actors, by_source, seen = [], defaultdict(list), set()
    observations = list(observations)
    for observation in observations:
        identity = f"{observation.get('source_sha256')}:{observation.get('target_index')}"
        row = normalize_enemy_appearance(
            observation, reference_clues=(reference_clues or {}).get(identity, ()),
            reviewed_override=(reviewed_overrides or {}).get(identity),
            comparison_observations=observations,
        )
        if row["appearance_id"] in seen:
            raise ValueError("duplicate appearance identity in compact replay")
        seen.add(row["appearance_id"])
        actors.append({**row, "appearance": row, "dps": row["dps"] or 0,
                       "damage": row["damage"] or 0, "active_ms": row["active_ms"] or 0})
        by_source[row["source_sha256"]].append(row)
    result = _finish_enemy_role_evidence(actors)
    result["composition_fights"] = []
    for source, rows in by_source.items():
        teams = defaultdict(list)
        for row in rows:
            teams[row.get("team") or "unknown"].append(row)
        result["composition_fights"].append({
            "source_sha256": source, "time_end": rows[0].get("time_end"),
            "teams": [{"color": color, "counts": dict(Counter(a["profession"] for a in group)),
                       "team_ids": sorted({a["team_id"] for a in group if a.get("team_id") is not None}),
                       "appearances": group} for color, group in sorted(teams.items())],
        })
    result["timestamp_fights"] = [{"time_end": rows[0].get("time_end")} for rows in by_source.values()]
    result["source_fights"] = [{"source_sha256": source, "time_end": rows[0].get("time_end")}
                               for source, rows in by_source.items()]
    return result


def collect_enemy_role_evidence(json_paths):
    """Return profession-level role signals from detailed EI JSON paths.

    Bad/missing/non-detailed files are ignored. The function is deliberately
    pure and makes no network calls.
    """
    return collect_report_evidence(json_paths)[0]


def _detach_compact(value):
    """Detach only extracted output values, never copy the full EI tree.

    EI metadata is normally scalar, but standalone collectors historically
    also preserve JSON containers in those fields. Keep their values without
    letting an unusual field keep an original input subtree alive.
    """
    if isinstance(value, dict):
        return {key: _detach_compact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_detach_compact(item) for item in value]
    return value


class _ReportEvidenceAccumulator:
    """Compact native evidence; never retain the original EI document."""

    def __init__(self):
        self.performance_rows = []
        self.actors = []
        self.players = {}
        self.composition = []
        self.timestamp_fights = []
        self.source_hashes = set()
        self.source_fights = []

    def feed(self, data, path):
        from core.enemy_performance import extract
        source_sha256 = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        if source_sha256 in self.source_hashes:
            return
        self.source_hashes.add(source_sha256)
        time_end = _detach_compact(data.get("timeEnd"))
        self.timestamp_fights.append({"time_end": time_end})
        self.source_fights.append({"source_sha256": source_sha256, "time_end": time_end})
        fight_actors = []
        self.performance_rows.extend(_detach_compact(extract(data, str(path))))
        for appearance in collect_enemy_appearances(data, source_sha256):
            fight_actors.append({
                **appearance, "appearance": appearance,
                "dps": appearance["dps"] or 0, "damage": appearance["damage"] or 0,
                # Preserve the inherited aggregate eligibility fallback only;
                # the appearance contract itself retains missing active time.
                "active_ms": appearance["active_ms"] if appearance["active_ms"] is not None else int(data.get("durationMS") or 0),
            })
        fight_actors = _detach_compact(fight_actors)
        self.actors.extend(fight_actors)
        # Preserve zero-enemy detailed fights too: stale captions must not win.
        # Join with Overview by EI's literal end clock, never input list order.
        if data.get("timeEnd") and isinstance(data.get("targets"), list):
            teams = defaultdict(list)
            for actor in fight_actors:
                teams[actor["team"]].append(actor)
            self.composition.append({
                "time_end": time_end,
                "teams": [{
                    "color": color,
                    "team_ids": sorted({r["team_id"] for r in rows if r["team_id"] is not None}),
                    "counts": dict(Counter(r["profession"] for r in rows)),
                    "appearances": [r["appearance"] for r in rows],
                } for color, rows in sorted(teams.items())],
            })
        _accumulate_player_skill_evidence(data, self.players)

    def finish(self):
        from core.enemy_performance import summarize
        _restore_truncated_item_descriptions(self.actors)
        enemy = _finish_enemy_role_evidence(self.actors)
        enemy["composition_fights"] = self.composition
        enemy["timestamp_fights"] = self.timestamp_fights
        enemy["source_fights"] = self.source_fights
        enemy["performance"] = summarize(self.performance_rows)
        return enemy, _finish_player_skill_evidence(self.players)


def _restore_truncated_item_descriptions(actors):
    """EI sometimes writes a consumable's description as only "Max Stack(s) 1".

    Use the fullest description of the same item ID seen elsewhere in the
    selected fights, then retry only the food fallback for unconflicted
    Unknowns; every other decision is unchanged.
    """
    best = {}
    for actor in actors:
        for item in actor.get("consumables") or []:
            if _item_families(item.get("description")) and len(item["description"]) > len(best.get(item["id"], "")):
                best[item["id"]] = item["description"]
    for actor in actors:
        appearance = actor.get("appearance") or {}
        lists = [actor.get("consumables") or []]
        if appearance.get("consumables") is not actor.get("consumables"):
            lists.append(appearance.get("consumables") or [])
        changed = False
        for items in lists:
            for item in items:
                full = best.get(item.get("id"))
                if full and not _item_families(item.get("description")):
                    item["description"] = full
                    item["roles"] = _role_terms(item.get("name"), full)
                    changed = True
        basis = appearance.get("decision_basis") or []
        if (changed and appearance.get("primary_role") == "Unknown"
                and not any(str(b).startswith("Conflicting") for b in basis)):
            food = _food_call(appearance.get("consumables") or [])
            if food:
                update = {"primary_role": food[0], "role_confidence": food[1], "estimate_status": "ESTIMATED",
                          "decision_basis": [food[2] + " (description restored from another fight)"]}
                appearance.update(update)
                actor.update(update)


def collect_report_evidence(json_paths):
    """Collect enemy and squad evidence while decoding each fight once."""
    accumulator = _ReportEvidenceAccumulator()
    seen_paths = set()
    for path in json_paths:
        path = Path(path).resolve()
        if path in seen_paths:
            continue
        seen_paths.add(path)
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        accumulator.feed(data, path)
    return accumulator.finish()
