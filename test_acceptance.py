import json,io,csv,unittest,copy
from pathlib import Path
from src.core import *
from streamlit.testing.v1 import AppTest

example=Path('example.json').read_bytes()
def encode(x):
    return json.dumps(x).encode()
def read_csv(b):
    assert b.startswith(b'\xef\xbb\xbf')
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def upload(at,raw):
    at.file_uploader[0].set_value(('index.json',raw,'application/json')).run()
    assert not at.exception
    return at
class Test(unittest.TestCase):
    def setUp(self):
        self.x=json.loads(example)
        self.a,self.b=self.x['papers']
        self.data=parse_index(example)
    def test01(self):
        rows=read_csv(export_csv(self.data,{'1001'}))
        assert len(rows)==2 and all(r['title']==self.a['title'] for r in rows)
        assert ','.join(rows[0])=='month,pmid,doi,title,journal,publication_date,source,added,themes,theme,day,file,row,in_original'
    def test11(self):
        with self.assertRaises(ValueError): parse_index(b'{')
        for k,v in [('row',0),('row',True),('day','2026-10-32'),('day','2026-09-01')]:
            d=copy.deepcopy(self.x)
            d['papers'][0]['references'][0][k]=v
            with self.assertRaises(ValueError): parse_index(encode(d))
        for k,v in [('ids',self.b['ids']),('references',[])]:
            d=copy.deepcopy(self.x)
            d['papers'][0][k]=v
            with self.assertRaises(ValueError): parse_index(encode(d))
    def test12(self):
        r=self.a['references'][0]
        f=r['file']
        for v in ['/'+f,'../'+f,f.replace('cart','other'),f.replace('1002','1003')]:
            r['file']=v
            with self.assertRaises(ValueError): parse_index(encode(self.x))
    def test13(self):
        for t in ['=1+1','\t=2','<b>demo</b>']:
            self.a['title']=t
            d=parse_index(encode(self.x))
            assert read_csv(export_csv(d,{'1001'}))[0]['title']==(t if t.startswith('<') else "'"+t)
    def test15(self):
        old=copy.deepcopy(self.data)
        assert export_csv(self.data,{'1001','1002'})==export_csv(self.data,{'1002','1001'})
        assert self.data==old
    def ui(self):
        return upload(AppTest.from_file('app.py',default_timeout=15).run(),example)
    def test02(self):
        at=self.ui()
        assert not at.get('download_button')
        at.button(key='list1001').click().run()
        next(b for b in at.button if b.label=='全解除').click().run()
        assert not at.exception and not at.session_state.selected and not at.get('download_button')
    def test03(self):
        at=self.ui()
        at.button(key='list1001').click().run()
        at.text_input(key='f_q').set_value('Beta').run()
        assert at.session_state.selected=={'1001'} and any('非表示 1 件 ｜ CSV 2 行' in t.value for t in at.text)
        assert at.get('download_button')
    def test04(self):
        assert [(k,[p['pmid'] for p in v]) for k,v in group_by_day(self.data,{}).items()]==[('2026-10-02',['1001']),('2026-10-05',['1002'])]
    def move(self,r):
        return dict(r,day='2026-10-06',file=r['file'][:-7]+'06.json')
    def test05(self):
        self.a['references'].append(self.move(self.a['references'][0]))
        d=parse_index(encode(self.x))
        assert len(group_by_day(d,{}))==3 and len(read_csv(export_csv(d,{'1001'})))==3
        at=upload(self.ui(),encode(self.x))
        at.button(key='2026-10-061001').click().run()
        assert at.button(key='list1001').label==at.button(key='2026-10-021001').label=='解除'
    def test06(self):
        f=dict(q=' ALPHA ',journal='Journal A',theme='cart',start_date='2026-10-02',end_date='2026-10-02')
        assert len(filter_papers(self.data,f))==1 and not filter_papers(self.data,dict(f,q='nomatch'))
    def test07(self):
        self.a['references'][1]=self.move(self.a['references'][1])
        assert not filter_papers(parse_index(encode(self.x)),dict(theme='cart',start_date='2026-10-06'))
    def test08(self):
        at=self.ui()
        at.checkbox[0].check().run()
        at.button(key='detaillist1001').click().run()
        assert not at.exception and len([t for t in at.text if 'daily/' in t.value])==2 and len([b for b in at.button if b.label=='選択'])==2
    def test09(self):
        self.b['references'].append(self.move(self.b['references'][0]))
        assert [p['pmid'] for p in filter_papers(parse_index(encode(self.x)),dict(cross_only=True))]==['1001']
    def test10(self):
        at=upload(self.ui(),encode(dict(month='2026-10',papers=[])))
        assert not at.get('download_button') and '0 / 0' in at.info[0].value
    def test14(self):
        for raw in [example+b' ',b'{']:
            at=self.ui()
            at.button(key='list1001').click().run()
            at.button(key='detaillist1001').click().run()
            at.text_input(key='f_q').set_value('Alpha').run()
            upload(at,raw)
            assert not at.session_state.selected and not at.get('download_button') and 'focus' not in at.session_state
            if raw==b'{': assert at.error
            else: assert not at.text_input(key='f_q').value
