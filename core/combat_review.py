"""Fight evidence for the portable session report.

Only stateless per-document extraction happens in the background. Session-wide
comparisons are recomputed from the selected fights every time. Internal member
IDs and the original file paths never enter the portable review section.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from itertools import combinations
from statistics import fmean, median

from core import battlefield
from core.fight_outcomes import _is_squad, _intervals, _states, _stacks_at, death_starts, state_count
from core.enemy_role_evidence import _enemy_team


BOONS={'stab':1122,'aegis':743,'dist':10243,'prot':717}


def _number(x):
    return x if type(x) in (float,int) and math.isfinite(x) and x>=0 else None


def _rows(x):
    return x if isinstance(x,list) else []


def _phase(x):
    return x[0] if isinstance(x,list) and x else None


def _n0(x,key):
    return _number((x or {}).get(key)) if isinstance(x,dict) else None


def _series(cumulative,n):
    x=_phase(cumulative)
    if not isinstance(x,list) or len(x)<n+1 or not n or x[0]!=0: return None
    if any(_number(v) is None for v in x[:n+1]):return None
    d=[b-a for a,b in zip(x[:n],x[1:n+1])]
    return d if min(d)>=0 else None


def _pool(series):
    values=list(series)
    if not values or any(x is None for x in values):return None
    return [sum(v) for v in zip(*values)]


def _offense(p,targets,n):
    lanes=_rows(p.get('targetDamage1S'))
    if not targets or len(lanes)<=max(targets):return None
    return _pool(_series(lanes[i],n) for i in targets)


def _peak(series,width=3):
    if not series or len(series)<width:return None
    total=sum(series[:width]);best=total;at=0
    for i in range(width,len(series)):
        total+=series[i]-series[i-width]
        if total>best:best=total;at=i-width+1
    return (at,best) if best>0 else None


def _recoveries(actor,duration):
    """Inferred recovery: a down ended, with no death/disconnect or log cutoff."""
    replay=actor.get('combatReplayData') or {}
    end=min(_number(replay.get('end')) or duration,duration)
    stopped=_intervals(actor,'dead')+_intervals(actor,'dc')
    return [b for a,b in _intervals(actor,'down') if 0<=a<b<end-200
            and not any(c<=b+200 and d>=b-200 for c,d in stopped)]


def _events(rows,key,ms):
    if not rows or not all(isinstance((p.get('combatReplayData') or {}).get(key),list) for p in rows):return None
    if key == 'dead':
        return sorted(a for p in rows for a in death_starts(p) if 0 <= a < ms)
    return sorted(a for p in rows for a,_ in _intervals(p,key) if 0<=a<ms)


def _track(actor, label, friendly, skills, catalog, duration, poll, *, effects=None, cast_sources=None):
    replay=actor.get('combatReplayData') or {}
    start=int(_number(replay.get('start')) or 0); stop=int(_number(replay.get('end')) or duration)
    pts=_rows(replay.get('positions'))
    coords=[]
    # Missing samples stay missing. Never drag a marker through an unobserved gap.
    for point in pts[:math.ceil(duration/poll)+2]:
        if (isinstance(point,(tuple,list)) and len(point)>=2 and
                all(type(v) in (float,int) and math.isfinite(v) and abs(v)<1e6 for v in point[:2])):
            coords.extend((round(point[0]*10),round(point[1]*10)))
        else:coords.extend((None,None))
    casts=[];stops=[]
    if friendly or _eligible_dps(actor):
        for item in _rows(actor.get('rotation')):
            skill=item.get('id')
            if type(skill)!=int:continue
            desc=skills.get('s'+str(skill),{})
            if not friendly and not desc.get('name'):continue
            if desc.get('isTraitProc') or desc.get('isGearProc') or desc.get('isNotAccurate'):continue
            for cast in _rows(item.get('skills')):
                t=_n0(cast,'castTime'); span=_n0(cast,'duration')
                if t is None or t>=duration or (friendly and span is None):continue
                # An observed instant event does not establish an enemy cast duration.
                length = int(span) if span or friendly else None
                casts.append([int(t),length,skill])
                # Only a cast cut short before firing: a negative adjustment alone
                # or a zero-duration instant action is not sufficient evidence.
                if (type(t) is int and type(span) is int and span>0 and t+span<=duration
                        and type(cast.get('timeGained')) is int and cast['timeGained']==-span):
                    key = (actor.get('instanceID'),skill,t,span)
                    by,name = (cast_sources or {}).get(key,(None,None))
                    if by and name:
                        catalog.setdefault(str(by),name)
                    stops.append([t+span,t,skill,by])
                catalog[str(skill)]=str(desc.get('name') or f'Skill {skill}')[:84]
    # Duplicate event keys cannot be uniquely assigned to a native animation.
    if stops:
        identities=Counter(tuple(v[:3]) for v in stops)
        for event in stops:
            if identities[tuple(event[:3])]!=1:event[3]=None
    hp=[]
    for sample in _rows(actor.get('healthPercents')):
        if isinstance(sample,list) and len(sample)>=2 and all(_number(x) is not None for x in sample[:2]):
            hp.append([int(sample[0]),round(sample[1],1)])
    return {'label':label,'spec':str(actor.get('profession') or 'Unknown')[:46],
            'squad':friendly,'tag':bool(friendly and actor.get('hasCommanderTag')),
            'first':math.ceil(start/poll),'start':start,'end':stop,'xy':coords,
            'down':_intervals(actor,'down'),'dead':_intervals(actor,'dead'),'dc':_intervals(actor,'dc'),
            **({'stops':sorted(stops,key=lambda v:v[:3])} if stops else {}),
            'casts':sorted(casts, key=lambda c:(c[0],c[1] or 0,c[2])),'hp':hp if friendly else [],'effects':effects or {}}


def _coverage(actors,t,key):
    if t is None:return None
    eligible=[]
    for p in actors:
        replay=p.get('combatReplayData') or {}
        states=_states(p,BOONS[key])
        if not states or states[0][0]>t or not (replay.get('start',0)<=t<replay.get('end',0)):continue
        if any(a<=t<b for k in ('down','dead','dc') for a,b in _intervals(p,k)):continue
        eligible.append(int(_stacks_at(states,t)>0))
    return [sum(eligible),len(eligible)] if eligible else None


def _eligible_dps(x):
    return bool(isinstance(x,dict) and x.get('enemyPlayer') is True and not x.get('isFake'))


def extract(data, *, recording=None, cast_sources=None):
    """Compact measured frames; no per-fight model calls or network requests."""
    ms=_number(data.get('durationMS')); ms=int(ms or 0)
    if not 1000<=ms<=86400000: return None
    n=ms//1000
    p_all=_rows(data.get('players')); enemies=_rows(data.get('targets'))
    squad=[(i,p) for i,p in enumerate(p_all) if _is_squad(p) and p.get('notInSquad') is False]
    players=[p for i,p in squad]; targets=[i for i,t in enumerate(enemies) if _eligible_dps(t)]
    foes=[enemies[i] for i in targets]
    if not players or not foes:return None
    meta=data.get('combatReplayMetaData') or {}; poll=int(_number(meta.get('pollingRate')) or 300)
    if not 20<=poll<=3000:poll=300
    dims=_rows(meta.get('sizes'))
    if len(dims)!=2 or not all(type(x) in (float,int) and 0<x<=10000 for x in dims):dims=[]
    teams=Counter(_enemy_team(t,data)[1] for t in foes)
    # The external Overview counts unique accounts, not character appearances.
    # Retain every track and skill but keep ambiguous characters out of party matching.
    accounts=[p.get('account') for p in players]
    squad_size=len(set(accounts)) if all(isinstance(s,str) and s for s in accounts) else len(players)
    all_friendly=squad_size+sum(1 for p in p_all if p.get('notInSquad') and not p.get('friendlyNPC') and not p.get('isFake'))
    largest=max((teams.get(c,0) for c in ['red','blue','green']),default=0)
    skillmap=data.get('skillMap') or {}; catalog={};tracks=[];members=[]; support=[]
    senders={str(s) for ext in _rows(data.get('usedExtensions')) if ext.get('name')=='Healing Stats' for s in _rows(ext.get('runningExtension'))}
    names=Counter(p.get('name') for p in p_all)
    keys=Counter(str(p.get('account') or '').strip().lstrip(':').casefold() for p in players)
    for index,p in squad:
        label=str(p.get('name') or p.get('profession') or 'Member')[:64]
        spec=str(p.get('profession') or '').strip()
        key=str(p.get('account') or '').strip().lstrip(':').casefold()
        if not key or keys[key]!=1 or not spec: key=None
        group=p.get('group') if type(p.get('group')) is int and p['group']>0 else None
        off=_offense(p,targets,n); defense=_phase(p.get('defenses')) or {}
        sup=_phase(p.get('support')) or {}
        effects={k:_states(p,b) for k,b in BOONS.items()}
        tracks.append(_track(p,label,True,skillmap,catalog,ms,poll,effects=effects,cast_sources=cast_sources))
        member={'key':key,'group':group,'spec':spec,'off':off,'name':label,
                'dn':_n0(defense,'downCount'),'dead':_n0(defense,'deadCount'),
                'cleanses':_n0(sup,'condiCleanse'),'strips':_n0(sup,'boonStrips'),
                'cc':_n0(_phase(p.get('statsAll')),'appliedCrowdControl')}
        members.append(member)
        if p.get('name') in senders and names[p['name']]==1:
            ext=p.get('extHealingStats') or {}; by_target=_rows(ext.get('alliedHealing1S'))
            if len(by_target)==len(p_all):
                for j,other in squad:
                    if j==index:continue
                    recover=_recoveries(other,ms)
                    if not recover:continue
                    heals=_series(by_target[j],n)
                    if not heals:continue
                    for when in recover:
                        start=max(0,int(when//1000)-3); end=int(when//1000)
                        value=sum(heals[start:end])
                        if value: support.append([when,label,value])
    for t in foes:
        spec=battlefield.player_spec(t)
        tr=_track(t,spec,False,skillmap,catalog,ms,poll,cast_sources=cast_sources)
        tr['spec']=spec;tr['team']=_enemy_team(t,data)[1];tracks.append(tr)
    # Generic EI crops carry no absolute origin. Use only exact recording joins,
    # and never combine relative pixels and world units in one frame.
    world=None
    if recording is not None:
        from core.axilog_reader import world_tracks
        world=world_tracks(recording,data,players,foes,tracks)
        if world:
            for track,xy in zip(tracks,world):
                track['xy']=xy
    # Map-only overlays. No ally enters the squad's party, skill, cast or damage series.
    allies = battlefield.outside_squad(p_all, players)
    projected = None
    if world and allies:
        from core.axilog_reader import world_ally_tracks
        projected = world_ally_tracks(recording, data, allies)
    for i, other in enumerate(allies):
        tr = _track(other, f'Ally {i+1}', False, skillmap, catalog, ms, poll)
        tr.update(ally=True, spec=battlefield.player_spec(other))
        if world:
            # Do not plot fight-relative samples on an absolute map.
            positions = projected.get(i)
            if not positions:
                continue
            tr['xy'] = positions
        if any(x is not None for x in tr['xy']):
            tracks.append(tr)
    incoming=_pool(_series(p.get('damageTaken1S'),n) for p in players)
    outgoing=_pool(m['off'] for m in members)
    down=_events(players,'down',ms); enemy_down=_events(foes,'down',ms)
    dead=_events(players,'dead',ms); enemy_dead=_events(foes,'dead',ms)
    def first_side(a,b):
        if a is None or b is None or not (a or b):return None
        left=a[0] if a else math.inf; right=b[0] if b else math.inf
        return 'squad' if left<right else 'enemy' if right<left else 'tie'
    spike=_peak(incoming,1);window=_peak(incoming);peak_ms=1000*spike[0] if spike else None
    tick=peak_ms+500 if peak_ms is not None else None
    result=None
    if enemy_dead is not None and all(m['dead'] is not None for m in members):
        total_dead = sum(state_count(p, 'dead') for p in foes)
        diff=total_dead-sum(m['dead'] for m in members)
        result='win' if diff>0 else 'loss' if diff<0 else 'even' if total_dead else 'none'
    def state_end(rows):
        if any(_events(rows,k,ms) is None for k in ('down','dead')):return None
        return sorted(t for p in rows for t in _recoveries(p,ms))
    return {'end':data.get('timeEnd') or data.get('timeEndStd'),'start':data.get('timeStart') or data.get('timeStartStd'),
            'zone':str(data.get('fightName') or 'WvW').removeprefix('Detailed WvW - ')[:75],
            'map':data.get('mapID'),'ms':ms,'squad':squad_size,'squad_slots':len(players),'enemy':len(foes),'friendly':all_friendly,
            'largest':largest if largest else None,'result':result,'out':outgoing,'in':incoming,
            'downs':down,'deaths':dead,'recoveries':state_end(players),'enemy_downs':enemy_down,
            'enemy_deaths':enemy_dead,'enemy_recoveries':state_end(foes),'first':first_side(down,enemy_down),
            'first_death':first_side(dead,enemy_dead),'peak_in_ms':peak_ms,'burst_ms':1000*window[0] if window else None,
            'coverage':{key:_coverage(players,tick,key) for key in BOONS},
            **({'space':'world'} if world else {}),
            'tracks':tracks,'poll':poll,'dims':dims,'skills':catalog,'members':members,'support':support,
            'cc':_lane(data,'cc_applied',n),'strips':_lane(data,'strips',n)}


def _lane(data,key,n):
    lane=(data.get('sparkyLanes') or {}).get(key)
    if isinstance(lane,list) and len(lane) in (n,n+1) and all(_number(x) is not None for x in lane):return lane[:n]
    return None


def _group_profile(items, ids):
    """Rates: five member-minutes per minute. The rest is matched within each fight."""
    totals=defaultdict(float); opponents=defaultdict(float); exposure=defaultdict(float)
    for f,group,other in items:
        if not other:continue
        for stat in ('dn','dead','cleanses','strips','cc'):
            vals=[x[stat] for x in group+other]
            if None in vals: continue
            totals[stat]+=sum(vals[:len(group)])
            opponents[stat]+=sum(vals[len(group):])*len(group)/len(other)
            exposure[stat]+=len(group)*f['ms']/60000
        # Both groups are measured in the same squad-wide damage window.
        burst=_peak(f.get('out'))
        if burst and all(m.get('off') is not None for m in group+other):
            at=burst[0]
            def total(xs):return sum(sum(p['off'][at:at+3]) for p in xs)
            totals['burst']+=total(group)
            opponents['burst']+=total(other)*len(group)/len(other)
            exposure['burst']+=len(group)*3
    values={}
    for stat,den in exposure.items():
        scale=10 if stat in ('dead','dn') else 1
        values[stat]=[round(v[stat]*scale/den,3) for v in (totals,opponents)]+[round(den,3)]
    dates={str(f.get('start') or f['end'])[:10] for f,g,o in items}
    return {'fights':len(items),'ids':ids,'days':len(dates),'pm':round(sum(f['ms']*len(g) for f,g,o in items)/60000,2),
            'outnumbered':sum(_odds(f)=='out' for f,g,o in items),
            'known_odds':sum(_odds(f) is not None for f,g,o in items),'metrics':values}


def _odds(f):
    if not f.get('largest') or not f.get('friendly'):return None
    ratio=f['largest']/f['friendly']
    return 'out' if ratio>=1.25 else 'edge' if ratio<=0.8 else 'close'


def synergy(frames):
    """No guessed parties. Match account + spec, never the party number or character name."""
    uses=defaultdict(list);rows={};partial=unknown=known=0; covered=set(); seen=set()
    for rank,f in enumerate(frames,1):
        if not f or f['squad']<5:continue
        ix=f.get('index',rank)
        if ix in seen:continue
        seen.add(ix);rows[ix]=f
        parties=defaultdict(list)
        for p in f['members']:
            if p['group']:parties[p['group']].append(p)
        for group in parties.values():
            if len(group)!=5:partial+=1;continue
            if not all(p['key'] and p['spec'] for p in group) or len({p['key'] for p in group})!=5:
                unknown+=1;continue
            key=tuple(sorted((p['key'],p['spec']) for p in group))
            others=[m for m in f['members'] if m['group']!=group[0]['group']]
            uses[key].append((ix,group,others));known+=1;covered.add(ix)
    # Rank by evidence volume and first appearance. Ties retain source group order.
    order=sorted(uses,key=lambda k:(-len(uses[k]),uses[k][0][0]))
    labels={k:'Lineup '+str(n) for n,k in enumerate(order,1)}
    common=[];cores=defaultdict(list); repeats=set()
    def profile(key,core=None):
        cells=uses[key]; ids=[ix for ix,g,o in cells]
        group=[(rows[ix],g,o) for ix,g,o in cells]
        row=_group_profile(group,ids)
        row.update(label=labels[key],specs=sorted(s for a,s in key))
        if core:
            fifth=next(s for a,s in key if (a,s) not in core)
            sub=[(f,[p for p in g if (p['key'],p['spec']) in core],o) for f,g,o in group]
            row.update(fifth=fifth,core=_group_profile(sub,ids)['metrics'])
        return row
    for key in order:
        if len(uses[key])<2: continue
        row=profile(key);common.append(row);repeats.update(row['ids'])
        if len(uses[key])>=3:
            for core in combinations(key,4):cores[core].append(key)
    swaps=[]
    for core,choices in cores.items():
        for a,b in combinations(choices,2):
            if len({p[0] for p in a+b})!=6:continue
            swaps.append({'specs':sorted(s for _,s in core),'sides':[profile(a,core),profile(b,core)]})
    swaps.sort(key=lambda x:-min(y['fights'] for y in x['sides']))
    # Count each qualifying member once per fight, even when two recurring groups share the fight.
    recurring_keys={k for k in order if len(uses[k])>=2}
    repeated=defaultdict(set)
    for k in recurring_keys:
        for ix,g,_ in uses[k]:repeated[ix].update(m['key'] for m in g)
    paired=[];ids=[]
    for ix,group in sorted(repeated.items()):
        f=rows[ix];chosen=[p for p in f['members'] if p['key'] in group];rest=[p for p in f['members'] if p['key'] not in group]
        if len(rest)>=3:
            paired.append((f,chosen,rest));ids.append(ix)
    return {'lineups':len(order),'covered':len(covered),'appearances':known,'incomplete':partial,'unresolved':unknown,
            'repeat_fights':len(repeats),'squad':_group_profile(paired,ids),'recurring':common,'swaps':swaps}


def _plays(frames):
    candidates=defaultdict(list)
    for f in frames:
        index=f['index']; best=_peak(f.get('out'))
        if best:
            offset,value=best
            candidates['Squad burst'].append((value,index,1000*offset,
                f'{value:,.0f} damage to enemy players in three seconds.'))
        for p in f['members']:
            m=_peak(p.get('off'))
            if m:candidates['Offense'].append((m[1],index,m[0]*1000,
                          f"{p['name']} dealt {m[1]:,.0f} damage to enemy players in three seconds."))
        for when,name,value in f['support']:
            if when<3000:continue
            at=(when//1000-3)*1000
            candidates['Support'].append((value,index,int(at),
                f'{name} logged {value:,.0f} healing to one teammate in the three full seconds before their recorded recovery.'))
        if f.get('cc') and f.get('strips'):
            windows=[]
            for t in range(len(f['cc'])-2):
                a,b=sum(f['cc'][t:t+3]),sum(f['strips'][t:t+3])
                if a and b:windows.append((a,b,t))
            if windows:
                cc,strip,at=max(windows,key=lambda q:(q[0],q[1]))
                candidates['Control'].append((cc,index,at*1000,f'{cc:,} CC events and {strip:,} strips in the same three seconds.'))
    result=[]
    for key,rows in candidates.items():
        value,index,ms,text=max(rows,key=lambda row:row[0])
        result.append({'category':key,'ms':ms,'index':index,'text':text})
    return result


def _exchange(f):
    """Highest three full seconds of incoming damage, not a commanded push."""
    t=f.get('burst_ms'); left=None if t is None else t//1000
    if left is None:return None
    e={'ms':t}
    for key in ('out','in','cc','strips'):
        lane=f.get(key); e[key]=sum(lane[left:left+3]) if lane else None
    for key in ('downs','enemy_downs','deaths','enemy_deaths','recoveries','enemy_recoveries'):
        l=f.get(key)
        e[key]=sum(t+3000<=x<t+8000 for x in l) if l is not None and t+8000<=f['ms'] else None
    return e


def _comparison(frames):
    """Pair by squad size and observed single-side odds; no outcome-dependent matching."""
    wins=[f for f in frames if f['result']=='win' and _odds(f) and f['exchange']]
    losses=[f for f in frames if f['result']=='loss' and _odds(f) and f['exchange']]
    pairs=[]; claimed=set()
    def difference(a,b,key):return abs(a[key]-b[key])/max(a[key],b[key])
    potentials=[]
    for win in wins:
        for loss in losses:
            if _odds(win)!=_odds(loss):continue
            delta=[difference(win,loss,k) for k in ('squad','friendly','largest')]
            if max(delta)>.25:continue
            potentials.append((sum(delta),win,loss))
    for score,a,b in sorted(potentials,key=lambda x:x[0]):
        if a['index'] in claimed or b['index'] in claimed:continue
        claimed.update((a['index'],b['index']));pairs.append((a,b))
    def row(key,fn):
        values=[(fn(a),fn(b)) for a,b in pairs]
        values=[v for v in values if None not in v]
        if not values:return None
        return {'metric':key,'win':round(fmean(a for a,b in values),3),'loss':round(fmean(b for a,b in values),3),
                'n':len(values),'higher':sum(a>b for a,b in values),'lower':sum(a<b for a,b in values)}
    def stab(f):
        cov=f['coverage']['stab']
        return cov[0]*100/cov[1] if cov and cov[1]>=f['squad']*.7 else None
    def per_member(f,k):
        n=f['exchange'][k]; return n/f['squad'] if n is not None else None
    metrics=[row('Stability at peak hit (%)',stab),
             row('Squad downs in the next 5s',lambda f:f['exchange']['downs']),
             row('Enemy downs in the next 5s',lambda f:f['exchange']['enemy_downs']),
             row('Our side down first (%)',lambda f:100*int(f['first']=='squad') if f['first'] in ('squad','enemy') else None)]
    for key,name in [('out','Damage out'),('in','Damage in'),('cc','CC events'),('strips','Strips')]:
        metrics.append(row(name+' / squad member',lambda f:per_member(f,key)))
    return {'pairs':[[a['index'],b['index']] for a,b in pairs],'metrics':[m for m in metrics if m],
            'wins':sum(f['result']=='win' for f in frames),'losses':sum(f['result']=='loss' for f in frames)}


def _compatible(frame,row):
    for k in ('squad','enemy'):
        if isinstance(row.get(k),int) and row[k]!=frame[k]:return False
    m=re.fullmatch(r'(?:(\d+)h\s*)?(?:(\d+)m\s*)?(\d+)s\s*(\d+)ms',str(row.get('duration') or ''))
    if m:
        h,mi,s,ms=(int(z or 0) for z in m.groups())
        if ((h*60+mi)*60+s)*1000+ms!=frame['ms']:return False
    return True


def assemble(frames,model):
    from core.sparky_wall import _time_key
    frames=[f for f in frames if f and _time_key(f.get('end'))]
    by_time=defaultdict(list)
    for f in frames:by_time[_time_key(f['end'])].append(f)
    rows=model.get('fights') or []
    clock=Counter(_time_key(x.get('time_label')) for x in rows)
    seen=Counter(x.get('index') for x in rows)
    chosen=[]
    for row in rows:
        key=_time_key(row.get('time_label'));index=row.get('index')
        if (not key or clock[key]!=1 or len(by_time[key])!=1 or type(index)!=int
                or index<1 or seen[index]!=1):continue
        f=by_time[key][0]
        if not _compatible(f,row):continue
        chosen.append(dict(f,index=index,exchange=_exchange(f),odds=_odds(f)))
    # Bind map art only to the exact fights selected by the report. It is
    # separate from the AI inputs, Classic, and the mutable preparation cache.
    atlas=battlefield.atlas(chosen)
    return {'version':1,'fights':[{k:v for k,v in f.items() if k not in ('members','support')} for f in chosen],
            'plays':_plays(chosen),'synergy':synergy(chosen),'comparison':_comparison(chosen),
            'atlas':atlas}
