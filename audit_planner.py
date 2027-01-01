"""Independent finite oracle for backup choice, not a database benchmark."""
from itertools import product
from recovery import Backup,WAL,plan
import json
intervals=[(0,1),(1,2),(2,3),(0,2),(1,3),(0,3)]
cases=wrong=beats_newest=feasible=0
for flags,old_verified,new_verified,old_duration,new_duration,rto in product(product([False,True],repeat=6),[False,True],[False,True],[1,4],[1,4],[1,3,5]):
    wal=[WAL(a,b,f,1) for (a,b),f in zip(intervals,flags)]
    backups=[Backup("old",0,old_duration,old_verified,1),Backup("new",2,new_duration,new_verified,1)]
    # Independent minute-wise union test, then enumerate both eligible backups.
    options=[]
    for b in backups:
        if b.verified and all(any(f and a<=minute<z for (a,z),f in zip(intervals,flags)) for minute in range(b.end,3)):
            options.append((b.duration+sum(1 for _ in range(b.end,3,2)), -b.end,b.name))
    best=min(options) if options else None
    expected=("insufficient_evidence",None,None) if best is None else ("ready_for_review" if best[0]<=rto else "rto_exceeded",best[2],best[0])
    result=plan(backups,wal,3,1,3,0,rto)
    actual=(result["status"],result.get("backup"),result.get("estimated_minutes"))
    cases+=1;wrong+=actual!=expected
    if options:
        feasible+=1
        newest=min(options,key=lambda o:o[1])
        beats_newest+=best[0]<newest[0]
assert wrong==0
print(json.dumps(dict(cases=cases,mismatches=wrong,feasible_cases=feasible,faster_than_newest=beats_newest)))
