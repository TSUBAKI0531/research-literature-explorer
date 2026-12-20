"""Synthetic edge cases, scored separately from AT01-15."""
import json,io,csv,unittest
from pathlib import Path
from src.core import parse_index,filter_papers,export_csv

class Extra(unittest.TestCase):
    def setUp(self):
        self.x=json.loads(Path("example.json").read_bytes())
        self.parse()
        self.a=self.x["papers"][0]
    def parse(self):
        return parse_index(json.dumps(self.x).encode())
    def first(self):
        return next(csv.DictReader(io.StringIO(export_csv(self.parse(),{"1001"}).decode("utf-8-sig"))))
    def test01(self):
        self.a["ids"].append("pmid:9999")
        with self.assertRaises(ValueError):self.parse()
    def test02(self):
        self.a["references"][0]["file"]=self.a["references"][0]["file"].replace("daily/","backup/")
        with self.assertRaises(ValueError):self.parse()
    def test03(self):
        r=self.a["references"][0]
        self.a["references"].append(dict(r,day="2026-10-06",file=r["file"].replace("1002.json","1006.json")))
        self.assertEqual([p["pmid"] for p in filter_papers(self.parse(),dict(theme="cart",start_date="2026-10-06",end_date="2026-10-06"))],["1001"])
    def test04(self):
        self.a["ids"]+=["doi:10.0000/demo-c","doi:10.0000/demo-a"]
        self.assertEqual(self.first()["doi"],"10.0000/demo-a|10.0000/demo-c")
    def test05(self):
        self.a["title"]="  =1+1"
        self.assertEqual(self.first()["title"],"'  =1+1")
