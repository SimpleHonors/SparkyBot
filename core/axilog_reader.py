"""Read optional timing and world coordinates from the same selected combat log.

Elite Insights remains authoritative. Never pass a projection to the combiner.
"""
from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path

from core.fight_links import digest
from core.interrupt_hits import interrupt_index, read_events, resolve_marker

PARSER_VERSION = '1.28.0'


def expand_series(row):
    if not isinstance(row,dict) or row.get('interval_ms') != 1000:
        return None
    n=row.get('len')
    if type(n) is not int or not 0 < n <= 86401:
        return None
    out=[]
    if row.get('enc')=='rle':
        for pair in row.get('data',[]):
            if not isinstance(pair,(list,tuple)) or len(pair)!=2:
                return None
            val,run=pair
            if type(run) is not int or run<1 or run>n-len(out): return None
            out.extend([val]*run)
    elif row.get('enc')=='raw':
        out=row.get('data',[])
    if len(out)!=n or any(type(x) not in (int,float) or not math.isfinite(x) or x<0 for x in out):
        return None
    return out


def timeline_lanes(native):
    # The aggregate CC series can disagree with the per-player measurements.
    # Sum exactly the observed squad set; never treat a missing lane as zero.
    by_entity=native.get('blocks',{}).get('series',{}).get('by_entity',{})
    actors=[str(p['id']) for p in native.get('entities',[]) if p.get('role')=='squad']
    if not actors or len(set(actors))!=len(actors):
        return {}
    result={}
    for key in ('strips','cc_applied'):
        lanes=[expand_series(by_entity.get(actor,{}).get(key)) for actor in actors]
        if all(lanes) and len({len(x) for x in lanes})==1:
            result[key]=[sum(v) for v in zip(*lanes)]
    return result


# EI uses a fight-relative bounding box, not a world map, on these instances.
# Use the optional raw recording only after the same digest, clock and roster gate.
WORLD_MAP_IDS = frozenset((1651, 1652, 1654, 899, 1315))


def _world_coordinates(src, item, track, data, poll):
    # No interpolation or nearest-neighbour fill, even across a single gap.
    raw = src['by_entity'][str(item['id'])]
    coords = [None] * len(track['xy'])
    previous = -1
    for t, x, y, *_ in raw['samples']:
        if type(t) is not int or t <= previous or t % poll:
            return None
        previous = t
        ix = 2 * (t // poll - track['first'])
        if ix < 0 or ix + 1 >= len(coords) or not track['start'] <= t < min(track['end'], data['durationMS']):
            continue
        if any(a <= t < b for a,b,*_ in raw.get('dc_intervals', ())):
            continue
        if not all(type(q) in (float,int) and math.isfinite(q) and abs(q) < 100000 for q in (x,y)):
            return None
        coords[ix:ix+2] = [round(x), round(y)]
    if not any(q is not None for q in coords):
        return None
    return coords


def world_ally_tracks(native, data, allies):
    """Supplement an already verified world replay, never replace squad evidence."""
    from collections import Counter
    from core.battlefield import player_spec
    poll = data['combatReplayMetaData']['pollingRate']
    src = native['blocks']['replay']['tracks']
    if data.get('mapID') not in WORLD_MAP_IDS or src.get('poll_ms') != poll:
        return {}
    actors = [e for e in native['entities'] if e.get('role') in ('friendly_player', 'squad', 'enemy_player')]
    repeated = Counter(e.get('instid') for e in actors)
    assigned = Counter(e.get('instanceID') for e in data['players'] + data['targets'])
    by_id = {e.get('instid'): e for e in actors if e.get('role') == 'friendly_player'}
    result = {}
    for i, target in enumerate(allies):
        inst = target.get('instanceID')
        if type(inst) is not int or inst <= 0 or repeated[inst] != 1 or assigned[inst] != 1:
            continue
        entity = by_id.get(inst)
        if not entity or not target.get('teamID') or entity.get('team_id') != target['teamID']:
            continue
        if player_spec(target) != (entity.get('elite_spec') or entity.get('profession')):
            continue
        try:
            replay = target.get('combatReplayData') or {}
            start = max(0, int(replay.get('start', 0)))
            track = dict(start=start, first=math.ceil(start/poll), end=int(replay.get('end') or data['durationMS']),
                         xy=[None]*(2*min(len(replay.get('positions') or []), math.ceil(data['durationMS']/poll)+2)))
            coords = _world_coordinates(src, entity, track, data, poll)
            if coords:
                result[i] = coords
        except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError, IndexError):
            continue
    return result


def world_tracks(native, data, players, foes, tracks):
    """One coordinate space per fight. Refuse ambiguous or missing actor joins."""
    if data.get('mapID') not in WORLD_MAP_IDS:
        return None
    try:
        poll = data['combatReplayMetaData']['pollingRate']
        src = native['blocks']['replay']['tracks']
        if type(poll) is not int or not 20 <= poll <= 3000 or src['poll_ms'] != poll:
            return None
        by_inst = {}
        for entity in native['entities']:
            if entity.get('role') not in ('squad', 'enemy_player'):
                continue
            inst = entity['instid']
            if type(inst) is not int or inst <= 0 or inst in by_inst:
                return None
            by_inst[inst] = entity
        selected = players + foes
        if len(selected) != len(tracks):
            return None
        used = set()
        result = []
        for i, (actor, track) in enumerate(zip(selected, tracks)):
            inst = actor['instanceID']
            if type(inst) is not int or inst in used:
                return None
            used.add(inst)
            item = by_inst[inst]
            if item['role'] != ('squad' if i < len(players) else 'enemy_player'):
                return None
            if not actor.get('teamID') or actor['teamID'] != item.get('team_id'):
                return None
            if i < len(players):
                account = str(actor.get('account') or '').strip().lstrip(':').casefold()
                other = str(item.get('account') or '').strip().lstrip(':').casefold()
                if not account or account != other or item['subgroup'] != actor['group']:
                    return None
            coords = _world_coordinates(src, item, track, data, poll)
            if coords is None:
                return None
            result.append(coords)
        return result or None
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError, IndexError):
        return None


def cast_sources(native, data, hits):
    """Match one cast on one uniquely identified actor, after validating the log.

    A positive ID identifies a marker; -1 means a tie. Zero means a cut-short cast with
    no interrupt hit. A missing key is deliberately *not* a cancellation.
    """
    from collections import Counter
    from core.battlefield import player_spec
    if native.get('axilog', {}).get('version') != PARSER_VERSION:
        return {}
    rotations = (native.get('blocks', {}).get('rotation') or {}).get('by_entity') or {}
    skills = (native.get('catalogs') or {}).get('skills') or {}
    entities = [p for p in native.get('entities', [])
                if p.get('role') in ('squad', 'friendly_player', 'enemy_player')]
    entries = data.get('players', []) + data.get('targets', [])
    counts = Counter(p.get('instid') for p in entities)
    ids = Counter(p.get('id') for p in entities)
    expected = Counter(p.get('instanceID') for p in entries)
    lookup = {p.get('instid'):p for p in entities}
    def account(p):
        return str(p.get('account') or '').strip().lstrip(':').casefold()
    matched = {}; ambiguous = set()
    for actor in entries:
        inst = actor.get('instanceID')
        if (type(inst) is not int or inst <= 0 or counts[inst] != 1 or expected[inst] != 1
                or actor.get('friendlyNPC') or actor.get('isFake')):
            continue
        p = lookup[inst]
        if (not actor.get('teamID') or actor['teamID'] != p.get('team_id') or ids[p.get('id')] != 1
                or player_spec(actor) == 'Unknown' or player_spec(actor) != (p.get('elite_spec') or p.get('profession'))):
            continue
        if actor.get('enemyPlayer') is True:
            if p['role'] != 'enemy_player':
                continue
        elif (actor.get('notInSquad') is not False or p['role'] != 'squad'
              or not account(actor) or account(actor) != account(p) or not actor.get('group')
              or actor.get('group') != p.get('subgroup')):
            continue
        seen = set()
        for cast in rotations.get(str(p['id']), {}).get('casts', []):
            skill, start, span = (cast.get(k) for k in ('skill_id','cast_time_ms','duration_ms'))
            if not all(type(x) is int for x in (skill, start, span)) or span <= 0:
                continue
            key = (inst, skill, start, span)
            if key in seen:
                ambiguous.add(key)
            seen.add(key)
            if cast.get('time_gained_ms') != -span:
                continue
            by = cast.get('interrupted_by', 0)
            if 'interrupted_by' in cast and (type(by) is not int or by <= 0):
                continue
            by = resolve_marker(hits, p, start + span, by)
            if by is None:
                continue
            source = (skills.get(str(by)) or {}).get('name') if by > 0 else None
            matched[key] = (by, str(source)[:84] if source else None)
    return {k:v for k,v in matched.items() if k not in ambiguous}


def matched_series(raw, expected_hash, data, *, on_recording=None, on_casts=None):
    """Optional timing overlay for a detailed EI record; never approximate a join."""
    try:
        import axilog
        path = Path(raw)
        if not expected_hash or digest(path) != expected_hash:
            return {}
        want_world = on_recording is not None and data.get('mapID') in WORLD_MAP_IDS
        options = {'timeseries': True}
        if want_world:
            options['replay'] = True
        stage = None
        if on_casts is not None:
            import zipfile, zlib
            try:
                stage = read_events(path)
            except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, EOFError, zlib.error):
                # An unsupported raw event table cannot supply cast evidence.
                # Keep the pre-existing independent lane and map checks below.
                pass
        if stage is not None:
            native = axilog.parse_bytes(stage[0], rotation=True, **options)
        else:
            native = axilog.parse_file(str(path), **options)
        enc = native['encounter']
        if (native['axilog'].get('version') != PARSER_VERSION or enc.get('kind')!='wvw'
                or not data.get('mapID') or data['mapID'] != enc.get('map_id')
                or not data.get('durationMS') or data['durationMS']!=enc.get('duration_ms')):
            return {}
        stamp = str(data.get('timeStartStd') or data.get('timeStart') or '')
        start = datetime.fromisoformat(stamp.replace(' -','-').replace(' +','+'))
        if start.tzinfo is None or start.timestamp()!=enc.get('started_at_unix'):
            return {}
        # Per-actor casts have their own exact one-to-one gate. Unmatched players
        # cannot provide an outcome or qualify the aggregate or map branches below.
        if digest(path) != expected_hash:
            return {}
        if stage is not None:
            try:
                sources = cast_sources(native, data, interrupt_index(stage, native))
            except (LookupError, TypeError, ValueError, AttributeError, ArithmeticError):
                sources = {}
            if sources:
                on_casts(sources)
        def identity(p,key):
            return str(p.get('account') or '').strip().lstrip(':').casefold(), p.get(key)
        left = [identity(p,'group') for p in data.get('players',[])
                if p.get('notInSquad') is False and not p.get('isFake') and not p.get('friendlyNPC')]
        right = [identity(p,'subgroup') for p in native.get('entities',[]) if p.get('role')=='squad']
        if (not left or len({a for a,g in left})!=len(left) or len(right)!=len(left)
                or not all(a and g for a,g in left) or set(left)!=set(right) or digest(path)!=expected_hash):
            return {}
        lanes=timeline_lanes(native)
        # If totals exist in both formats, suppress a disagreeing event series.
        for key,block,stat in [('cc_applied','statsAll','appliedCrowdControl'),('strips','support','boonStrips')]:
            totals=[(p.get(block) or [{}])[0].get(stat) for p in data.get('players',[])
                    if p.get('notInSquad') is False and not p.get('isFake') and not p.get('friendlyNPC')]
            if (key in lanes and all(type(x) in (int,float) for x in totals)
                    and sum(lanes[key]) != sum(totals)):
                del lanes[key]
        if want_world:
            on_recording(native)  # internal only; no account or entity keys in output
        return lanes
    except (ImportError, OSError, ValueError, LookupError, TypeError, AttributeError, ArithmeticError, RuntimeError):
        return {}
