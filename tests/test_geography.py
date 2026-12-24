"""Contract checks for the optional static map data, without GIS packages or HTTP."""
import datetime
import gzip
import json
from pathlib import Path
import unittest

GEO = Path(__file__).resolve().parents[1] / "site" / "geo"


class Geography(unittest.TestCase):
    def setUp(self):
        data = json.loads((GEO/"places.json").read_text())
        datetime.date.fromisoformat(data["updated"])
        self.places = data["places"]
        self.assertTrue(self.places)

    def test_summary(self):
        keys = set()
        for p in self.places:
            key = p["name"], p["lat"], p["lon"]
            self.assertNotIn(key, keys)
            keys.add(key)
            self.assertGreaterEqual(p["relief"], p["rise"])
            self.assertGreaterEqual(p["rise"], 0)
            for k in ("four","five","fiber"):
                if k in p:
                    self.assertTrue(0 <= p[k] <= 100)
            for k in ("heat","frost"):
                self.assertTrue(0 <= p[k] <= 366)
            for route in [p["madrid"], *p["trips"].values()]:
                if route:
                    self.assertGreater(route[0], 0)
                    self.assertGreaterEqual(route[1], 0)

    def test_isochrones(self):
        for p in self.places:
            self.assertRegex(p["iso"], r"^iso-[0-9.\-]+\.json$")
            file = GEO/p["iso"]
            self.assertLess(file.stat().st_size, 250000)
            rings = json.loads(file.read_text())
            self.assertEqual(set(rings), {"15","30","45","60"})
            for shape in rings.values():
                self.assertIn(shape["type"], ("Polygon","MultiPolygon"))
                polygons = shape["coordinates"] if shape["type"]=="MultiPolygon" else [shape["coordinates"]]
                self.assertTrue(polygons)
                for polygon in polygons:
                    for ring in polygon:
                        self.assertGreaterEqual(len(ring),4)
                        self.assertEqual(ring[0],ring[-1])
                        self.assertTrue(all(-15<lon<8 and 32<lat<48 for lon,lat in ring))

    def test_services(self):
        atlas = GEO.parents[1]/"data"/"atlas"
        points = [p for key in ("points","towns")
                  for p in json.loads(gzip.decompress((atlas/(key+".json.gz")).read_bytes()))]
        self.assertTrue(points)
        for kind,lat,lon,name,*metadata in points:
            self.assertTrue(35<lat<45 and -11<lon<5)
            if kind=="town":
                self.assertIn(metadata[0],range(5))
                self.assertIsInstance(metadata[1],list)
            else:
                self.assertFalse(metadata)
            if kind in ("vet","pharmacy","tools","garage"):
                self.assertEqual(name,"")
