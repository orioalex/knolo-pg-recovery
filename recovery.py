"""Synthetic recovery planning only; never runs database commands."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Backup:
    name:str
    end:int
    duration:int
    verified:bool
    timeline:int
@dataclass(frozen=True)
class WAL:
    start:int
    end:int
    verified:bool
    timeline:int

def plan(backups, wal, target, timeline, incident, rpo, rto, replay_per_min=2):
    if not all(type(x) is int and x>=0 for x in (target,timeline,incident,rpo,rto,replay_per_min)) or target>incident or replay_per_min==0:
        return {"status":"invalid"}
    if incident-target>rpo:return {"status":"rpo_exceeded"}
    candidates=[]
    for b in backups:
        if not b.verified or b.timeline!=timeline or not 0<=b.end<=target or b.duration<0:continue
        cursor=b.end; chain=[]
        while cursor<target:
            options=[w for w in wal if w.verified and w.timeline==timeline and 0<=w.start<=cursor<w.end]
            if not options:break
            w=max(options,key=lambda x:(x.end,-x.start))
            cursor=w.end;chain.append((w.start,w.end))
        if cursor<target:continue
        eta=b.duration+(target-b.end+replay_per_min-1)//replay_per_min
        candidates.append((eta,-b.end,b.name,chain))
    if not candidates:return {"status":"insufficient_evidence"}
    eta,_,name,chain=min(candidates)
    return {"status":"ready_for_review" if eta<=rto else "rto_exceeded","backup":name,"wal":chain,"estimated_minutes":eta,"loss_minutes":incident-target}
