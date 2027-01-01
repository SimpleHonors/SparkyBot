"""Offline replay cartography. Map artwork is loaded from the application bundle."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
import math


# Accept only known combat labels. In EI, target names encode the spec and instance ID.
SPECS = frozenset("""Amalgam Antiquary Berserker Bladesworn Catalyst Chronomancer Conduit Daredevil Deadeye Dragonhunter Druid Elementalist Engineer Evoker Firebrand Galeshot Guardian Harbinger Herald Holosmith Luminary Mechanist Mesmer Mirage Necromancer Paragon Ranger Reaper Renegade Revenant Ritualist Scourge Scrapper Soulbeast Specter Spellbreaker Tempest Thief Troubadour Untamed Vindicator Virtuoso Warrior Weaver Willbender""".split())


def player_spec(actor):
    explicit = actor.get('profession')
    if explicit:
        return explicit if isinstance(explicit, str) and explicit in SPECS else 'Unknown'
    instance = actor.get('instanceID')
    if type(instance) is int and instance > 0 and actor.get('enemyPlayer') is True:
        label, sep, number = str(actor.get('name') or '').partition(' pl-')
        if sep and number == str(instance) and label in SPECS:
            return label
    return 'Unknown'


def outside_squad(players, squad):
    """Only recorded, non-squad friendlies. A party number is not evidence of another squad."""
    teams = {p['teamID'] for p in squad if type(p.get('teamID')) is int and p['teamID'] > 0}
    if len(teams) > 1:
        return []
    return [p for p in players if isinstance(p, dict) and p.get('notInSquad') is True
            and not any(p.get(k) for k in ('friendlyNPC', 'isFake', 'enemyPlayer', 'isNPC'))
            and (not teams or (type(p.get('teamID')) is int and p['teamID'] in teams))]


def _maps():
    # The bot loads this module from core/, Analyst from the application root.
    here = Path(__file__).resolve().parent
    return (here.parent / 'assets' if here.name == 'core' else here) / 'maps'


def license_link(atlas):
    """Keep applicable map terms with the portable file, outside report content."""
    if not atlas:
        return ''
    from urllib.parse import quote

    here = Path(__file__).resolve().parent
    root = here.parent if here.name == 'core' else here
    document = (root / 'THIRD_PARTY_LICENSES' / 'Battlefields.md').read_text(encoding='utf-8')
    notice = next(p for p in document.split('\n\n') if p.startswith('Guild Wars Games ©'))
    if any(str(key) in {'1651', '1652', '1654'} for key in atlas):
        _, sep, terms = document.partition('\n\nMIT License\n')
        if not sep or not terms.strip():
            raise ValueError('Missing historical map-data license')
        notice += sep + terms
    return '<link rel="license" type="text/plain" href="data:text/plain;charset=utf-8,' + quote(notice, safe='') + '">'


def script():
    js = (_maps() / 'battlefield.js').read_text(encoding='utf-8')
    if '</script' in js.lower():
        raise ValueError('Invalid replay resource')
    return js


def _coordinates(entry, dims=None, *, world=False, inverted=False):
    """Affine conversion of stored sample numbers to terrain pixel coordinates."""
    x0, top = entry['origin']
    units = entry['units']
    if world:
        return 1 / units, -1 / units, -x0 / units, top / units
    if not entry.get('ei') or list(dims or ()) != entry['ei'][:2]:
        return None  # EI's generic per-fight bounding box is not a world map.
    width, height, move_x, move_y = entry['ei']
    w, h = entry['size']
    return (w / (width * 10), h / (height * (-10 if inverted else 10)),
            move_x / units, -move_y / units)


def _area_weights(tracks, project):
    # Use positions already in the report. No map service sees the selected area.
    # One vote per occupied cell per trace sample; emphasize tag/squad positions.
    ax, ay, bx, by = project
    result = Counter()
    for points, weight in tracks:
        hop = max(1, len(points) // 160) * 2
        for j in range(0, len(points)-1, hop):
            x, y = points[j:j+2]
            if x is None or y is None:
                continue
            if not all(type(v) in (int, float) and -1e9 < v < 1e9 for v in (x, y)):
                continue
            key = (math.floor((x*ax+bx)/256), math.floor((y*ay+by)/256))
            result[key] += weight
    return result


def _rank_cells(weights):
    ranked = Counter()
    for (x,y), weight in weights.items():
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                ranked[f'{x+dx},{y+dy}'] += weight * (12 if not (dx or dy) else 2 if not (dx and dy) else 1)
    return ranked


def atlas(rows, *, analyst=False, budget=1850000):
    """Embed only used maps and high-detail cells. Never embed remote URLs.

    Budget is binary image bytes, not the size of the HTML or its attachment.
    All mapped fights get full-map coverage before extra detail is allocated.
    """
    resource = _maps()
    catalog = json.loads((resource/'catalog.json').read_bytes())
    out = {}; owners = {}; density = {}
    for row in rows:
        key = str(row.get('zone' if analyst else 'map'))
        entry = catalog.get(key)
        if not entry:continue
        if analyst:
            clip = row.get('replay') or {}
            use_ei = row.get('squad_source')=='EI'
            project = _coordinates(entry,clip.get('dims'),world=not use_ei,inverted=True)
            tracks = ((t[2], 2 if t[0]==1 else 1) for t in clip.get('dots',()) if t[0]!=2)
        else:
            project = _coordinates(entry,row.get('dims'),world=row.get('space')=='world')
            tracks = ((t.get('xy',[]), 5 if t.get('tag') else 2 if t.get('squad') else 1) for t in row.get('tracks',()) if not t.get('ally'))
        if not project:continue
        plate = entry['plate']
        owner = owners.setdefault(plate,key)
        out[key] = dict(entry, art=owner)
        if plate in ('38','95','96','1099'):
            density.setdefault(plate,Counter()).update(_area_weights(tracks,project))
    candidates = []; rooms = {}
    for plate, owner in owners.items():
        # plate comes from the bundled catalogue, never from a combat log.
        package = json.loads((resource/(plate+'.json')).read_bytes())
        if package['size'] != out[owner]['size']:raise ValueError('Invalid map dimensions')
        rooms[plate] = package
    total = sum(len(r['base'])*3//4 for r in rooms.values())
    left = budget
    for plate, owner in owners.items():
        pack = rooms[plate]; layer = 'base' if total <= budget else 'lite'
        out[owner].update(base=pack[layer], detail={})
        left -= len(pack[layer])*3//4
        # Reserve one busy high-resolution tile per battlefield before a
        # frequently visited battlefield can consume the shared allowance.
        ranked = _rank_cells(density.get(plate, {}))
        cells = sorted((count, cell) for cell, count in ranked.items() if cell in pack['detail'])
        for i, (count, cell) in enumerate(reversed(cells)):
            candidates.append((i == 0, count, owner, cell, pack['detail'][cell]))
    for _, _, owner, cell, chip in sorted(candidates, reverse=True):
        size=len(chip[-1])*3//4
        if size<=left:
            out[owner]['detail'][cell] = chip
            left-=size
    return out
