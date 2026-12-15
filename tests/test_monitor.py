import unittest
from monitor import inventory, render, summarize
from build import read

class MonitorTests(unittest.TestCase):
    def test_coverage(self):
        rows=list(inventory(render()))
        self.assertEqual({r["channel"] for r in rows},set(read("alpha")["channels"]))
        status = render()["status"]
        self.assertEqual(len(rows),status["total_streams"]-status["experimental_channels"])
        self.assertRaises(ValueError,summarize,[])

    def test_fallback(self):
        rows=[dict(channel=k,role="primary",ok=False,provider="shared") for k in ("x","y")]
        rows.append(dict(channel="x",role="backup",ok=True,provider="other"))
        result=summarize(rows)
        self.assertEqual(result["unavailable"],["y"])
        self.assertEqual(result["backup_only"],["x"])
        self.assertEqual(result["host_alerts"],["shared"])

    def test_stability_window(self):
        from trends import update,score
        history=[]
        for n in range(6):
            health=dict(mode="deep",at=str(n),results=[dict(fingerprint="first",ok=n!=2)])
            history=update(history,health,str(n),True)
        self.assertEqual(score(history,"first"),"4/5")
        self.assertEqual(score(history,"new"),"pending")
        self.assertEqual(update(history,health,"5",True),history)
        self.assertEqual(update(history,health,"manual",False),history)
        self.assertEqual(update(history,dict(health,mode="light"),"6",True),history)
        self.assertEqual(update(history,dict(health,mismatches=["manifest"]),"6",True),history)

    def test_partial_shared_failure(self):
        from monitor import host_batches
        rows=[dict(channel=k,provider="same",role="primary",ok=k=="c") for k in "abc"]
        rows.append(dict(channel="b",provider="second",role="backup",ok=True))
        self.assertEqual([len(batch) for batch in host_batches(rows)],[3,1])
        summary=summarize(rows)
        self.assertEqual(summary["shared_failures"],{"same":["a","b"]})
        self.assertEqual(summary["host_alerts"],[])
        self.assertEqual(summary["unavailable"],["a"])
        self.assertEqual(summary["backup_only"],["b"])
