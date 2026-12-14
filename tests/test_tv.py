import unittest
from tempfile import TemporaryDirectory
from build import *
from quality import repeated, outages

NOW=datetime.fromisoformat("2026-12-14T00:00:00+00:00")


class TV(unittest.TestCase):
    def setUp(self):
        self.c=read("channels")[0]
        self.s=read("sources")[0]
        url="https://example.org/live.m3u8"
        self.s.update(authorization="authorized",status="Qualified",url=url,permission_reference="fixture",
                      infrastructure="a",identity_verified=True,onn_verified=True,last_success=NOW.isoformat(),
                      history=[dict(build=n,url=url,channel="wpvi",seconds=60,at=NOW.isoformat(),**{"pass":True})
                               for n in range(5)])

    def make(self,guides=()):
        return generate([self.c],[self.s],[],guides,NOW)[0]

    def test_lineup(self):
        channels=read("channels")
        self.assertEqual([c["number"] for c in channels],list(range(1,33)))
        self.assertEqual([sum(c["category"]==k for c in channels) for k in CATEGORIES],[4,10,10,4,3,1])
        self.assertEqual({s["channel"] for s in read("sources")},{c["id"] for c in channels})

    def test_block(self):
        for key,value in dict(authorization="unknown",onn_verified=False,identity_verified=False,
                              status="Runner-blocked",url="https://example.org/replaced",history=[]).items():
            self.assertFalse(eligible(dict(self.s,**{key:value}),[],NOW))
        self.assertFalse(eligible(self.s,[],NOW+timedelta(days=2)))
        self.s["history"][-1]["seconds"]=59
        self.assertFalse(eligible(self.s,[],NOW))

    def test_controls_and_independence(self):
        other=dict(self.s,provider="b",url="https://example.net/live")
        other["history"]=[dict(h,url=other["url"]) for h in self.s["history"]]
        pick=lambda disabled:choose(self.c,[self.s,other],disabled,NOW)
        self.assertEqual(pick([]),[self.s])
        self.assertEqual(pick([self.s["url"]]),[other])
        other["infrastructure"]="b"
        self.assertEqual(len(pick([])),2)
        self.c["enabled"]=False
        self.assertFalse(pick([]))

    def test_release(self):
        files=self.make()
        guard(files,[])
        self.assertRaises(ValueError,guard,files,["lost"])
        guard(files,["lost"],["lost"])
        files["manifest"]["id"]="x"
        self.assertRaises(ValueError,guard,files,[])
        self.c["enabled"]=False
        self.assertRaises(ValueError,guard,self.make(),[])

    def test_epg(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"guide.xml"
            g=dict(authorized=True,channel="wpvi",feed="news",xmltv_id="wpvi-news",
                   retrieved=NOW.isoformat(),file=str(path))
            path.write_text('<tv><programme channel="wpvi-news" start="20261213183000 -0500" stop="20261213193000 -0500"><title>Evening</title></programme></tv>')
            files=self.make([g])
            self.assertTrue(files["manifest"]["behaviorHints"]["epgProvider"])
            for day in ("13","14"):
                row=files["catalog/tv/channels/date=2026-12-"+day]["metasDetailed"][0]
                self.assertIn("NOW 06:30 PM EST",row["description"])
                self.assertTrue(row["behaviorHints"]["hasScheduledVideos"])
            for change in [dict(feed="affiliate"),dict(xmltv_id="national"),dict(retrieved="2026-12-01T00:00:00+00:00")]:
                self.assertFalse(self.make([dict(g,**change)])["manifest"]["behaviorHints"]["epgProvider"])
            path.write_text("broken")
            guard(self.make([g]),[])
            self.assertFalse(self.make([g])["manifest"]["behaviorHints"]["epgProvider"])

    def test_repeat_and_outage(self):
        self.assertTrue(repeated(list(range(12))*2,4,40))
        self.assertFalse(repeated(list(range(248)),4,40))
        rows=[dict(channel=i,provider="a",ok=False) for i in (1,2)]
        self.assertEqual(outages(rows),["a"])
        rows[0]["ok"]=True
        self.assertFalse(outages(rows))

    def test_history(self):
        from evidence import apply
        import hashlib
        self.s["history"]=[]
        e=dict(channel="wpvi",provider=self.s["provider"],at=NOW.isoformat(),deep=True,
               ok=True,seconds=61,build="123",fingerprint=hashlib.sha256(self.s["url"].encode()).hexdigest())
        apply([self.s],[e,e])
        self.assertEqual(len(self.s["history"]),1)
        apply([self.s],[dict(e,build="124",ok=False,at=(NOW+timedelta(hours=1)).isoformat())])
        self.assertEqual(self.s["status"],"Failed")
        self.assertFalse(eligible(self.s,[],NOW))

    def test_diagnostics_are_not_qualification(self):
        s=dict(self.s,status="Provisional",technical_review="65s decoded",history=[])
        self.assertFalse(eligible(s,[],NOW))
        from evidence import apply
        apply([s],[dict(scope="diagnostic-only",ok=True)])
        self.assertEqual(s["history"],[])

    def test_reject_unverified_transport(self):
        from unittest.mock import patch, MagicMock
        import quality
        playlist=MagicMock(url="https://example.org/master.m3u8")
        playlist.read.return_value=b"#EXTM3U\n#EXTINF:2,\na.ts\n#EXTINF:2,\nb.ts\n"
        segment=MagicMock(url="https://example.org/b.ts")
        segment.read.return_value=b"x"*1024
        def response(value):
            r=MagicMock()
            r.__enter__.return_value=value
            return r
        with patch.object(quality,"urlopen",side_effect=[response(playlist),response(segment)]):
            self.assertRaisesRegex(ValueError,"unverified native TS",quality.playlist,playlist.url,True)

    def test_highest_verified_native_variant(self):
        from quality import best_variant
        master=("#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=200,RESOLUTION=640x360\nlo.m3u8\n"
                "#EXT-X-STREAM-INF:BANDWIDTH=800,RESOLUTION=1280x720\nhi.m3u8\n")
        self.assertEqual(best_variant(master,"https://example.org/master.m3u8"),"https://example.org/hi.m3u8")
