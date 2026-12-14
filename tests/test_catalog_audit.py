import unittest
from hashlib import sha256
from catalog_audit import audit, entries

URL = "https://example.org/live.m3u8"
OTHER = "https://example.net/live.m3u8"
def fixture(url=URL, name="Example News", tvg="ExampleNews.us"):
    return '#EXTM3U\n#EXTINF:-1 tvg-id="'+tvg+'" tvg-name="'+name+'",Example\n'+url+'\n'

class CatalogAudit(unittest.TestCase):
    def setUp(self):
        self.channels = [dict(id="examplenews", name="Example News", enabled=True),
                         dict(id="hidden", name="Hidden", enabled=False)]
    def run_audit(self, catalogs, sources=(), disabled=(), retired=()):
        return audit(self.channels, sources, disabled, retired, catalogs)["channels"][0]
    def test_dedup_and_existing(self):
        row = self.run_audit({"A":fixture(), "B":fixture()}, [{"url":URL}])
        self.assertEqual(row["distinct_entries"], 1)
        self.assertEqual(row["existing_entries"], 1)
        self.assertEqual(row["unseen_entries"], 0)
        self.assertEqual(row["catalogs"], {"A":1,"B":1})
    def test_block_and_country(self):
        self.assertEqual(self.run_audit({"A":fixture()}, disabled=[URL])["distinct_entries"],0)
        self.assertEqual(self.run_audit({"A":fixture()}, retired=[sha256(URL.encode()).hexdigest()])["distinct_entries"],0)
        self.assertEqual(self.run_audit({"A":fixture(tvg="ExampleNews.ca")})["distinct_entries"],0)
    def test_no_fuzzy_match(self):
        self.assertEqual(self.run_audit({"A":fixture(name="Example News Extra",tvg="Extra.us")})["distinct_entries"],0)
    def test_new_and_no_urls(self):
        row = self.run_audit({"A":fixture(OTHER)})
        self.assertEqual(row["unseen_entries"],1)
        self.assertNotIn(OTHER,str(row))
    def test_invalid(self):
        with self.assertRaises(ValueError):
            list(entries("<html>bad</html>"))
    def test_quoted_comma(self):
        text = '#EXTM3U\n#EXTINF:-1 group-title="News, Local",Example News\n'+URL+'\n'
        self.assertEqual(list(entries(text))[0][1],"Example News")


class IdentityAliases(unittest.TestCase):
    def setUp(self):
        self.channels = [
            dict(id="wtxf", name="FOX 29 Philadelphia (WTXF)", enabled=True, feed="news"),
            dict(id="kyw", name="CBS News Philadelphia (KYW)", enabled=True, feed="news"),
            dict(id="examplenews", name="Example News", enabled=True, feed="US"),
        ]

    def rows(self, text):
        return {r["channel"]:r for r in audit(self.channels, [], [], [], {"fixture":text})["channels"]}

    def test_quality_suffix_and_country(self):
        self.assertEqual(self.rows(fixture(tvg="ExampleNews.us@SD"))["examplenews"]["distinct_entries"],1)
        self.assertEqual(self.rows(fixture(tvg="ExampleNews.ca@SD"))["examplenews"]["distinct_entries"],0)
        self.assertEqual(self.rows(fixture(tvg="ExampleNews.us@OtherRegion"))["examplenews"]["distinct_entries"],0)

    def test_explicit_local_news(self):
        row = self.rows(fixture(name="CBSN Philadelphia",tvg="CBSNPhiladelphia.us@HD"))["kyw"]
        self.assertEqual(row["distinct_entries"],1)

    def test_affiliate_separate(self):
        row = self.rows(fixture(name="Fox (WTXF-TV)",tvg="Fox.us@WTXFTV"))["wtxf"]
        self.assertEqual(row["distinct_entries"],0)
        self.assertEqual(row["affiliate_only_catalogs"],["fixture"])

    def test_bare_call_sign_is_not_news(self):
        row = self.rows(fixture(name="KYW",tvg="KYW.us"))["kyw"]
        self.assertEqual(row["distinct_entries"],0)

    def test_technical_suffix(self):
        row = self.rows(fixture(name="CBS News Philadelphia (1080p)",tvg=""))["kyw"]
        self.assertEqual(row["distinct_entries"],1)

    def test_conflicting_identity(self):
        row = self.rows(fixture(name="CBS News Philadelphia",tvg="ExampleNews.us@SD"))
        self.assertEqual(row["kyw"]["distinct_entries"],0)
        self.assertEqual(row["examplenews"]["distinct_entries"],0)
