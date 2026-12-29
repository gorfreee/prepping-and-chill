import copy
import datetime as dt
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import build

class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.policy=build.load(build.ROOT/"data/policy.json")
        self.p=build.load(build.ROOT/"data/properties/idealista-32686907.json")
        # The live catalogue fixture is refreshed during discovery.
        self.before=dt.date.fromisoformat(self.p["last_reviewed"])
    def test_build(self):
        with TemporaryDirectory() as d:
            build.build(Path(d),max(dt.date(2026,12,25),dt.date.today()))
            catalog=build.load(Path(d)/"catalog.json")
            self.assertTrue(catalog["properties"])
            for p in catalog["properties"]:
                if p["status"] not in {"withdrawn", "rejected"}:
                    self.assertTrue(any(build.complete_gallery(g) for g in p["photo_galleries"]), p["reference"])
            refs=[p["reference"] for p in catalog["properties"]]
            self.assertEqual(len(set(refs)),len(refs))
            self.assertEqual(next(p["reference"] for p in catalog["properties"] if p["id"]=="idealista-109068117"),"PC-001")
            self.assertEqual(len([p for p in catalog["properties"] if p["id"]=="idealista-110599216"]),1)
    def test_missing_data_range(self):
        p=copy.deepcopy(self.p);p["facts"]={k:None for k in p["facts"]}
        e=build.score(p,self.policy,self.before)
        self.assertEqual((e["minimum"],e["maximum"],e["coverage"]),(0,100,0))
    def test_price_gate(self):
        p=copy.deepcopy(self.p);p["facts"]["price_eur"]=200001
        self.assertEqual(build.score(p,self.policy,self.before)["phase"],"rejected")
    def test_recreation_gate(self):
        p=copy.deepcopy(self.p);p["facts"]["dwelling"]="recreation_building"
        self.assertEqual(build.score(p,self.policy,self.before)["phase"],"alert")
    def test_alerts_are_specific_and_follow_existing_gate(self):
        cases=[
            ({"dwelling":"recreation_building"},["Construcción de recreo"]),
            ({"dwelling":"land_only"},["Solo terreno"]),
            ({"dwelling":"major_renovation"},["Reforma mayor"]),
            ({"land_m2":499},["Parcela inferior a 500 m²"]),
            ({"water":"none"},["Sin abastecimiento anunciado"]),
            ({"dwelling":"major_renovation","land_m2":499,"water":"none"},
             ["Reforma mayor","Parcela inferior a 500 m²","Sin abastecimiento anunciado"]),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                p=copy.deepcopy(self.p);p["facts"].update(changes)
                e=build.score(p,self.policy,self.before)
                self.assertEqual(e["phase"],"alert")
                self.assertEqual(e["alerts"],expected)
                p["facts"]["price_eur"]=self.policy["max_price_eur"]+1
                self.assertEqual(build.score(p,self.policy,self.before)["phase"],"rejected")
        p=copy.deepcopy(self.p);p["facts"].update(land_m2=500,water=None,dwelling=None)
        e=build.score(p,self.policy,self.before)
        self.assertEqual(e["phase"],"pending")
        self.assertEqual(e["alerts"],[])
    def test_withdrawn_overrides_alert(self):
        p=copy.deepcopy(self.p);p["facts"]["dwelling"]="major_renovation";p["status"]="withdrawn"
        self.assertEqual(build.score(p,self.policy,self.before)["phase"],"archived")
    def test_stale(self):
        self.assertEqual(build.score(self.p,self.policy,self.before+dt.timedelta(days=self.policy["stale_after_days"]+1))["availability"],"stale")
    def test_duplicate_listing(self):
        ids=set();urls=set();external=set();path=Path(self.p["id"]+".json")
        refs=set()
        build.validate(self.p,path,self.before,ids,urls,external,refs)
        p=copy.deepcopy(self.p);p["id"]="new-listing";p["reference"]="PC-999999"
        with self.assertRaisesRegex(ValueError,"duplicate listing"):
            build.validate(p,Path("new-listing.json"),self.before,ids,urls,external,refs)
    def test_duplicate_reference(self):
        p=copy.deepcopy(self.p);p["id"]="new-listing"
        with self.assertRaisesRegex(ValueError,"duplicate property reference"):
            build.validate(p,Path("new-listing.json"),self.before,set(),set(),set(),{p["reference"]})
    def test_reference_required_and_valid(self):
        for invalid in (None, "PC-000", "PC-1", "idealista-1"):
            p=copy.deepcopy(self.p)
            if invalid is None: del p["reference"]
            else: p["reference"]=invalid
            with self.assertRaisesRegex(ValueError,"reference"):
                build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())
    def test_unknown_evidence_not_allowed(self):
        p=copy.deepcopy(self.p);p["facts"]["price_eur"]=None
        with self.assertRaisesRegex(ValueError,"evidence keys"):
            build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())
    def test_legal_requires_document(self):
        p=copy.deepcopy(self.p);p["facts"]["legal_status"]="verified_residential";p["evidence"]["legal_status"]={"source":"listing","note":"advertiser"}
        with self.assertRaisesRegex(ValueError,"documentary evidence"):
            build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())

    def test_gallery_status_required_even_when_unavailable(self):
        p=copy.deepcopy(self.p)
        p["photo_galleries"]=[]
        def validate():
            build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())
        with self.assertRaisesRegex(ValueError,"explicit photo gallery status"):
            validate()
        p["photo_galleries"]=[{"source":"listing","checked_at":"2026-12-24",
            "status":"unverified","count":None,"count_kind":"photos","images":[]}]
        with self.assertRaisesRegex(ValueError,"complete authorised photo gallery"):
            validate()
        # Historical withdrawn records may retain their history without images.
        p["status"]="withdrawn"
        p["status_history"][-1]["status"]="withdrawn"
        validate()

    def test_gallery_completeness(self):
        p=copy.deepcopy(self.p)
        gallery={"source":"listing","checked_at":self.before.isoformat(),"status":"embedded",
                 "count":2,"count_kind":"photos","images":[{"url":"https://cdn.example.com/photo.jpg"}],
                 "authorization":"Permission recorded"}
        p["photo_galleries"]=[gallery]
        def validate():
            build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())
        for count in (None,2):
            gallery["count"]=count
            with self.assertRaisesRegex(ValueError,"complete authorised photo gallery"):
                validate()
        gallery["count"]=1
        validate()  # A genuinely single-photo listing is valid.
        gallery["count"]=2
        alternate=copy.deepcopy(next(s for s in p["sources"] if s["id"]=="listing"))
        alternate.update(id="other",url="https://example.com/listing/123",external_id="123",provider="Other")
        p["sources"].append(alternate)
        p["photo_galleries"].append({**copy.deepcopy(gallery),"source":"other","count":1})
        with self.assertRaisesRegex(ValueError,"every embedded gallery must be complete"):
            validate()
        # A complete primary gallery is sufficient when a different listing
        # cannot be verified; don't expose the secondary as a partial carousel.
        gallery.update(status="unverified",images=[])
        del gallery["authorization"]
        validate()
        p["photo_galleries"][-1]["count"]=3
        with self.assertRaisesRegex(ValueError,"complete authorised photo gallery"):
            validate()

    def test_gallery_validation(self):
        p=copy.deepcopy(self.p)
        gallery={"source":"listing","checked_at":self.before.isoformat(),"status":"embedded",
                 "count":1,"count_kind":"photos","images":[{"url":"https://cdn.example.com/photo.jpg"}],
                 "authorization":"Permission recorded"}
        p["photo_galleries"]=[gallery]
        def validate():
            build.validate(p,Path(p["id"]+".json"),self.before,set(),set(),set(),set())
        validate()
        gallery["count"]=0
        with self.assertRaisesRegex(ValueError,"count smaller"):
            validate()
        gallery["count"]=1
        gallery["images"][0]["url"]="https://127.0.0.1/image.jpg"
        with self.assertRaisesRegex(ValueError,"public HTTPS image"):
            validate()
        gallery["images"][0]["url"]="https://cdn.example.com/photo.jpg"
        gallery["source"]="missing"
        with self.assertRaisesRegex(ValueError,"individual listing"):
            validate()
        gallery["source"]="listing"
        del gallery["authorization"]
        with self.assertRaisesRegex(ValueError,"authorization"):
            validate()
