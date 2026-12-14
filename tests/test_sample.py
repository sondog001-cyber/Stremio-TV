from hashlib import sha256
import unittest
from sample import assemble
from timing import timing


class TestSample(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(timing([]),{})
        self.assertEqual(timing([(2,1),(3,2),(8,3)]),
            dict(first_progress_s=2,progress_span_s=6,longest_gap_s=5))

    def test_trial_separation(self):
        url="https://example.org/news.m3u8"
        sig=sha256(url.encode()).hexdigest()
        record=dict(channel="kyw",scope="diagnostic-only",stage="complete",ok=True,
                    seconds=65,wall=69,code=0,freeze=False,host="example.org",fingerprint=sig)
        files=assemble([record,record],{sig:url})
        self.assertNotEqual(files["manifest.json"]["id"],"com.stremiotv.philly")
        self.assertEqual(len(files["stream/tv/stvtrial_kyw.json"]["streams"]),1)
        for change in ({"freeze":True},{"wall":91},{"seconds":59},{"ok":False},{"stage":"playlist"}):
            self.assertRaises(ValueError,assemble,[dict(record,**change)],{sig:url})
        self.assertRaises(ValueError,assemble,[record],{sig:url+"?test"})

    def test_retired_url_across_lists(self):
        from build import stopped
        from unittest.mock import patch
        from hashlib import sha256
        url="https://example.org/archive.m3u8"
        with patch("build.retired",return_value={sha256(url.encode()).hexdigest()}):
            self.assertTrue(stopped(url,[]))
            self.assertFalse(stopped(url+"2",[]))
