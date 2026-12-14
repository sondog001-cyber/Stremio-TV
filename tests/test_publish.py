import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from publish import write,BASE,CAT


class HostedAlpha(unittest.TestCase):
    def test_routes(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            write(root)
            def load(path):
                return json.loads((root/(path+".json")).read_text())
            self.assertEqual(load("manifest")["id"],"com.stremiotv.philly")
            rows=load(CAT)["metas"]
            self.assertEqual(rows,load(CAT+"/skip=0")["metas"])
            self.assertEqual(len(rows),load("status")["channels"])
            count=0
            for row in rows:
                key=row["id"]
                self.assertTrue(key.startswith("stremiotv_"))
                self.assertEqual(load("meta/tv/"+key)["meta"],row)
                if key != "stremiotv_hgtv_direct_test":
                    self.assertTrue((root/row["poster"].removeprefix(BASE)).is_file())
                self.assertIn(row,load(CAT+"/genre="+row["genres"][0])["metas"])
                links=load("stream/tv/"+key)
                self.assertEqual(links,load("stream/tv/"+key+":0:0"))
                count+=len(links["streams"])
            self.assertEqual(count,load("status")["total_streams"])
