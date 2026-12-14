import unittest
from monitor import inventory, render, summarize
from build import read

class MonitorTests(unittest.TestCase):
    def test_coverage(self):
        rows=list(inventory(render()))
        self.assertEqual({r["channel"] for r in rows},set(read("alpha")["channels"]))
        self.assertEqual(len(rows),render()["status"]["total_streams"])
        self.assertRaises(ValueError,summarize,[])

    def test_fallback(self):
        rows=[dict(channel=k,role="primary",ok=False,provider="shared") for k in ("x","y")]
        rows.append(dict(channel="x",role="backup",ok=True,provider="other"))
        result=summarize(rows)
        self.assertEqual(result["unavailable"],["y"])
        self.assertEqual(result["backup_only"],["x"])
        self.assertEqual(result["host_alerts"],["shared"])
