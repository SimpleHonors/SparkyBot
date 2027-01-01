"""Bounded EVTC v1 input and exact recipient-side interruption witnesses.

This index is ephemeral. Never include addresses or raw events in either report.
"""
import struct
import zipfile


def read_events(path):
    if path.suffix.lower()=='.zevtc':
        with zipfile.ZipFile(path) as z:
            if len(z.infolist())!=1 or z.infolist()[0].file_size>256*1024**2:raise ValueError('Invalid EVTC archive')
            stream=z.read(z.infolist()[0])
    elif path.stat().st_size<=256*1024**2:stream=path.read_bytes()
    else:raise ValueError('EVTC file too large')
    if len(stream)<24 or stream[:4]!=b'EVTC' or stream[12]!=1:raise ValueError('Unsupported EVTC schema')
    agents=20+96*struct.unpack_from('<I',stream,16)[0]
    if agents+4>len(stream):raise ValueError('Incomplete agency table')
    events=agents+4+68*struct.unpack_from('<I',stream,agents)[0]
    if events>len(stream) or (len(stream)-events)%64:raise ValueError('Incomplete event table')
    return stream,agents,events


def interrupt_index(stage, native):
    """Index interrupt strikes on one already decoded byte buffer, by actor and ms."""
    data, _, offset = stage
    origin = native['encounter']['log_start_ms']
    if type(origin) is not int or (len(data) - offset) % 64:
        raise ValueError('Invalid interrupt event clock or alignment')
    hits = {}
    for player in native['entities']:
        address, inst = player.get('agent_addr'), player.get('instid')
        if type(address) is int and address > 0 and type(inst) is int and inst > 0:
            hits[address, inst] = {}
    fields = struct.Struct('<Q8xQ12xI2xH')
    for pos in range(offset, len(data), 64):
        if (data[pos+50] != 5 or data[pos+49] or data[pos+51]
                or data[pos+52] or data[pos+56]):
            continue
        when, address, skill, inst = fields.unpack_from(data, pos)
        actor = hits.get((address, inst))
        if actor is not None:
            actor.setdefault(when - origin, set()).add(skill)
    return hits


def resolve_marker(index, actor, end, cause):
    """Return a skill, -1 for tied skills, 0 for no hit, or None if unverified.

    Only confirm an AxiLog result. A different closest strike never substitutes
    for the parser's result, and order cannot select between equidistant IDs.
    """
    if index is None or type(end) is not int or type(cause) is not int or cause < 0:
        return None
    hits = index.get((actor.get('agent_addr'), actor.get('instid')))
    if hits is None:
        return None
    if not hits:
        return None if cause else 0
    for gap in range(11):
        ids = hits.get(end - gap, set()) | hits.get(end + gap, set())
        if ids:
            if not cause or cause not in ids:
                return None
            return cause if len(ids) == 1 else -1
    return None if cause else 0
