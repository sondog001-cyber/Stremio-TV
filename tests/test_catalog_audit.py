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


class ClassificationAudit(unittest.TestCase):
    def setUp(self):
        self.channels = [dict(id="examplenews", name="Example News", enabled=True, feed="US")]

    def report(self, text, disabled=()):
        return audit(self.channels, [], disabled, [], {"fixture":text})

    def test_time_zone_variants_review_only(self):
        for variant in ("East", "West", "HDEast", "EastHD"):
            report = self.report(fixture(tvg="ExampleNews.us@"+variant))
            self.assertEqual(report["channels"][0]["distinct_entries"], 0)
            self.assertEqual(report["channels"][0]["review_only_entries"], 1)
            self.assertEqual(report["tiers"]["fixture"]["tier2"], 1)
            self.assertEqual(report["rejection_audit"]["fixture"]["time_zone_variant"], 1)

    def test_unknown_variant_visible(self):
        report = self.report(fixture(tvg="ExampleNews.us@OtherRegion"))
        self.assertEqual(report["rejection_audit"]["fixture"]["unknown_variant"], 1)
        self.assertEqual(report["channels"][0]["review_only_entries"], 1)

    def test_country_and_status_annotations(self):
        report = self.report(fixture(name="Example News (United States) (720p) [Not 24/7;Geo-blocked]", tvg=""))
        self.assertEqual(report["channels"][0]["distinct_entries"], 1)
        self.assertEqual(report["metadata_flags"], {"geo_blocked":1, "not_24_7":1})

    def test_related_brand_never_exact(self):
        report = self.report(fixture(name="Example News International", tvg="ExampleNewsInternational.us@SD"))
        self.assertEqual(report["channels"][0]["distinct_entries"], 0)
        self.assertEqual(report["channels"][0]["review_only_entries"], 1)

    def test_blocked_not_reviewed(self):
        report = self.report(fixture(tvg="ExampleNews.us@East"), disabled=[URL])
        self.assertEqual(report["channels"][0]["review_only_entries"], 0)
        self.assertEqual(report["tiers"]["fixture"]["excluded"], 1)

    def test_accounting_and_no_url(self):
        report = self.report(fixture(tvg="ExampleNews.ca"))
        self.assertEqual(sum(report["tiers"]["fixture"].values()), report["catalog_sizes"]["fixture"])
        self.assertEqual(report["rejection_audit"]["fixture"]["non_us_or_invalid_id"], 1)
        self.assertNotIn(URL, str(report))
        self.assertNotIn(sha256(URL.encode()).hexdigest(), str(report))

    def test_pinned_alpha_url_is_known(self):
        text = fixture(tvg="ExampleNews.us")
        report = audit(self.channels, [], [], [], {"fixture": text}, known_urls=[URL])
        self.assertEqual(report["channels"][0]["existing_entries"], 1)
        self.assertEqual(report["channels"][0]["unseen_entries"], 0)
        self.assertEqual(report["catalog_digests"]["fixture"], sha256(text.encode()).hexdigest())

    def test_malformed_url_does_not_hide_later_entries(self):
        bad = fixture(tvg="ExampleNews.us").replace(URL, "https://[broken")
        text = bad + fixture(tvg="ExampleNews.us").split("\n", 1)[1]
        self.assertEqual(self.report(text)["catalog_sizes"]["fixture"], 1)
