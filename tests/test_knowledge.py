from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import knowledge

class DocParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag=="a" and "href" in attrs:
            self.links.append(attrs["href"])

class TestKnowledge(unittest.TestCase):
    def test_data(self):
        for name in ("taxes","aid","improvements"):
            data=knowledge.data_file(name)
            date.fromisoformat(data["reviewed"])
            if name=="taxes":
                for region in data["regions"]:
                    bands=region["bands"]
                    self.assertIsNone(bands[-1][0])
                    limits=[b[0] for b in bands[:-1]]
                    self.assertEqual(limits,sorted(set(limits)))
                    self.assertTrue(all(0<b[1]<=100 for b in bands))
                    self.assertTrue(region["source"].startswith("https://"))
            elif name=="aid":
                ids=[e["id"] for e in data["entries"]]
                self.assertEqual(len(ids),len(set(ids)))
                for e in data["entries"]:
                    self.assertIn(e["fit"],("potential","no","check"))
                    self.assertTrue(e["source"].startswith("https://"))
            else:
                for e in data["entries"]:
                    if e["min"] is not None:
                        self.assertTrue(0<=e["min"]<=e["max"])
                    else:
                        self.assertIsNone(e["max"])
    def test_all_generated_links(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            knowledge.build_knowledge(out)
            pages={}
            for path in out.glob("*.html"):
                parser=DocParser()
                parser.feed(path.read_text())
                pages[path.name]=parser
            self.assertEqual(len(pages),sum(len(group[1]) for group in knowledge.GROUPS.values()))
            for page,parser in pages.items():
                for link in parser.links:
                    parts=urlsplit(link)
                    if parts.scheme or parts.path=="./":
                        continue
                    target=parts.path or page
                    self.assertIn(target,pages, f"{page}: {link}")
                    if parts.fragment:
                        self.assertIn(parts.fragment,pages[target].ids,f"{page}: {link}")

if __name__=="__main__":
    unittest.main()
