import unittest
from recovery import Backup,WAL,plan
class TestRecovery(unittest.TestCase):
    def test_scenarios(self):
        b=Backup("base",60,10,True,1); w=WAL(60,100,True,1)
        for label,bs,ws,t,tl,i,rpo,rto,status,name in [
          ("complete",[b],[w],100,1,105,5,30,"ready_for_review","base"),
          ("gap",[b],[WAL(61,100,True,1)],100,1,105,5,30,"insufficient_evidence",None),
          ("corrupt WAL",[b],[WAL(60,100,False,1)],100,1,105,5,30,"insufficient_evidence",None),
          ("wrong timeline",[b],[WAL(60,100,True,2)],100,1,105,5,30,"insufficient_evidence",None),
          ("unverified backup",[Backup("bad",60,10,False,1)],[w],100,1,105,5,30,"insufficient_evidence",None),
          ("RPO",[b],[w],100,1,106,5,30,"rpo_exceeded",None),
          ("RTO",[b],[w],100,1,105,5,29,"rto_exceeded","base"),
          ("backup exact target",[b],[],60,1,60,0,10,"ready_for_review","base"),
          ("overlapping WAL",[b],[WAL(60,85,True,1),WAL(70,100,True,1)],100,1,105,5,30,"ready_for_review","base"),
          ("faster old backup",[b,Backup("new",90,40,True,1)],[w],100,1,105,5,30,"ready_for_review","base"),
          ("newer faster",[b,Backup("new",90,5,True,1)],[w],100,1,105,5,30,"ready_for_review","new"),
          ("future target",[b],[w],110,1,105,5,30,"invalid",None),
        ]:
            with self.subTest(label=label):
                result=plan(bs,ws,t,tl,i,rpo,rto)
                self.assertEqual(result["status"],status)
                self.assertEqual(result.get("backup"),name)
    def test_exhaustive_wal_coverage(self):
        from itertools import product
        # Independent oracle: each discrete minute must be covered.
        segments=[(0,1),(1,2),(2,3),(0,2),(1,3),(0,3)]
        for flags in product([False,True],repeat=6):
            wal=[WAL(a,b,f,1) for (a,b),f in zip(segments,flags)]
            expected=all(any(w.verified and w.start<=i<w.end for w in wal) for i in range(3))
            actual=plan([Backup("b",0,1,True,1)],wal,3,1,3,0,10)
            self.assertEqual(actual["status"]=="ready_for_review",expected)
if __name__=="__main__":unittest.main()
