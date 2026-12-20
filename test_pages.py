"""Synthetic, no real data or network."""
import sys,json,io,csv,time,unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from src.core import parse_index, filter_papers, group_by_day, export_csv


def synthetic(count):
    papers=[]
    for i in range(count):
        day=f"{i%28+1:02}"
        theme=f"topic_{i%7}"
        title=f"架空の観測記録 {i+1}"
        if i==0: title='試験, "引用"\n二行目'
        if i==1: title="=1+1"
        if i==2: title="  +1+1"
        papers.append(dict(title=title,journal=f"Journal {i%20:02}",source="Sample",
            ids=[f'pmid:{100000+i}',f'doi:10.0000/demo-{i}'],themes=[theme],
            publication_date="2026-09-01",added=False,references=[dict(
            day="2026-10-"+day,file=f"daily/{theme}/2026-10/daily_{theme}_papers_202610{day}.json",
            row=i+1,in_original=True)]))
    return json.dumps(dict(month="2026-10",papers=papers),ensure_ascii=False).encode()


def ui(raw):
    at=AppTest.from_file("app.py",default_timeout=35).run()
    at.file_uploader[0].set_value(("index.json",raw,"application/json")).run()
    assert not at.exception
    return at


class Pages(unittest.TestCase):
    def test_page_and_reset(self):
        at=ui(synthetic(41))
        at.button(key="list100000").click().run()
        at.button(key="list_page_next").click().run()
        self.assertEqual(at.number_input(key="list_page").value,2)
        self.assertEqual(at.session_state.selected,{"100000"})
        at.selectbox(key="f_t").select("topic_0").run()
        self.assertEqual(len(at.session_state.matches),6)
        at.selectbox(key="f_j").select("Journal 00").run()
        self.assertEqual(len(at.session_state.matches),1)
        next(b for b in at.button if b.label=="条件解除").click().run()
        self.assertEqual(len(at.session_state.matches),41)
        self.assertEqual(at.number_input(key="list_page").value,1)
        at.selectbox(key="size").select(20).run()
        self.assertEqual(len([b for b in at.button if b.key and b.key.startswith("list1")]),20)
        self.assertFalse(at.exception)
    def test_daily(self):
        at=ui(synthetic(37))
        at.button(key="day_page_next").click().run()
        self.assertEqual(at.number_input(key="day_page").value,2)
        self.assertEqual(at.number_input(key="list_page").value,1)
        next(b for b in at.button if b.label=="このページを選択").click().run()
        self.assertEqual(len(at.session_state.selected),10)
        at.file_uploader[0].set_value(("index.json",b"{}","application/json")).run()
        self.assertFalse(at.session_state.selected)
        self.assertNotIn("data",at.session_state)
    def test_boundary(self):
        raw=synthetic(1)
        cap=20*1024**2
        self.assertEqual(len(parse_index(raw.ljust(cap))["papers"]),1)
        with self.assertRaises(ValueError):parse_index(raw.ljust(cap+1))

if __name__=="__main__":
    raw=synthetic(50000)
    t=time.monotonic()
    data=parse_index(raw)
    a=time.monotonic()
    assert len(filter_papers(data,dict(theme="topic_0")))==7143
    assert len(group_by_day(data,{}))==28
    b=time.monotonic()
    out=export_csv(data,{x["pmid"] for x in data["papers"]})
    c=time.monotonic()
    assert sum(1 for _ in csv.reader(io.StringIO(out.decode("utf-8-sig"))))==50001
    d=time.monotonic()
    at=ui(raw)
    e=time.monotonic()
    assert len(at.session_state.matches)==50000 and "5,000" in at.number_input(key="list_page").label
    at.number_input(key="list_page").set_value(5001).run()
    assert not at.exception and at.number_input(key="list_page").value==5000
    print(dict(bytes=len(raw),read=a-t,filter_group=b-a,export=c-b,app=e-d,last_page=time.monotonic()-e))
