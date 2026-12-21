import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from publish import write,BASE,CAT
from build import read


class HostedAlpha(unittest.TestCase):
    def test_preferred_stream_order(self):
        from publish import render
        release = read("alpha")
        files = render()
        for channel, fingerprint in release["preferred_urls"].items():
            route = "stream/tv/" + release["channels"][channel]
            choices = files[route]["streams"]
            self.assertEqual(choices[0]["url"], release["urls"][fingerprint])
            self.assertTrue(choices[0]["name"].startswith("Primary"))
            self.assertTrue(all(s["name"].startswith("Backup") for s in choices[1:]))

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
            trials = {row["id"] for row in read("alpha_trials")}
            self.assertEqual(sum(row["id"] in trials for row in rows),load("status")["experimental_channels"])
            count=0
            for row in rows:
                key=row["id"]
                self.assertTrue(key.startswith("stremiotv_"))
                self.assertEqual(load("meta/tv/"+key)["meta"],row)
                if key not in trials:
                    self.assertTrue((root/row["poster"].removeprefix(BASE)).is_file())
                self.assertIn(row,load(CAT+"/genre="+row["genres"][0])["metas"])
                links=load("stream/tv/"+key)
                self.assertEqual(links,load("stream/tv/"+key+":0:0"))
                count+=len(links["streams"])
            self.assertEqual(count,load("status")["total_streams"])
