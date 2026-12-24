import gzip
import json
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import build
from pending_geo import pending


def read(key):
    return json.loads(gzip.decompress((ROOT/'data/atlas'/(key+'.json.gz')).read_bytes()))


class AtlasTests(unittest.TestCase):
    def test_towns(self):
        towns,municipal = read('towns'),read('municipal')
        self.assertEqual({t[6] for t in towns},set(municipal))
        self.assertEqual({c[:2] for c in municipal},set('16 19 22 26 28 31 42 44 50'.split()))
        self.assertGreater(len(municipal),2000)
        self.assertTrue(any(t[3]=='Aragosa' and municipal[t[6]][0]=='Mandayona' for t in towns))
        for name,*stats in municipal.values():
            self.assertEqual(len(stats),3)
            self.assertTrue(all(x is None or 0<=x<=100 for x in stats))

    def test_grid(self):
        m,c = read('mask'),read('climate')
        self.assertEqual(len(m['codes']),m['w']*m['h'])
        self.assertEqual(len(c['cells']),c['w']*c['h'])
        self.assertEqual((m['west'],m['north']),(c['west'],c['north']))
        self.assertEqual((m['w'],m['h']),(5*c['w'],5*c['h']))
        for cell in filter(None,c['cells']):
            temp,rain,heat,frost,solar,balance = cell
            self.assertTrue(-150<temp<300 and 0<rain<6000 and balance<=rain)
            self.assertTrue(0<=heat<=366 and 0<=frost<=366 and 0<solar<3000)

    def test_chunks(self):
        with TemporaryDirectory() as d:
            build.build_atlas(Path(d))
            atlas = Path(d)/'geo/atlas'
            meta = json.loads((atlas/'index.json').read_text())
            n = 0
            for file in meta['files']:
                rows = json.loads((atlas/(file+'.json')).read_text())
                for k,lat,lon,name in rows:
                    self.assertEqual(file,f"{meta['groups'][k]}-{int(lat//1)}-{int(lon//1)}")
                    if k in ('vet','pharmacy','tools','garage'): self.assertFalse(name)
                n+=len(rows)
            self.assertEqual(n,len(read('points')))
            self.assertFalse((atlas/'water0.json').exists())

    def test_incremental(self):
        with TemporaryDirectory() as d:
            loc = dict(municipality='A',lat=41,lon=-2)
            geo = Path(d)
            place = dict(name='A',lat=41,lon=-2,iso='a.json')
            self.assertEqual(len(pending([loc,loc],[place],geo)),1)
            (geo/'a.json').touch()
            self.assertFalse(pending([loc],[place],geo))
            self.assertTrue(pending([dict(loc,lat=42)],[place],geo))
            self.assertTrue(pending([dict(loc,municipality='B')],[place],geo))
