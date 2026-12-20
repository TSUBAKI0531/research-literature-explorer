import csv
import io
import json
import unittest
from datetime import date
from unittest.mock import patch

from src.core import parse_index, export_csv
from test_pages import synthetic, ui


class ReviewTests(unittest.TestCase):
    def test_duplicate_keys(self):
        raw = synthetic(41)
        for item in [raw[:-1]+b',"papers":[]}', raw.replace(b'"row":', b'"row":1,"row":',1)]:
            with self.assertRaisesRegex(ValueError, "キー重複"):
                parse_index(item)

    def test_bom(self):
        self.assertEqual(parse_index(b'\xef\xbb\xbf'+synthetic(2)), parse_index(synthetic(2)))

    def test_ids(self):
        for ident in ['pmid:0','pmid:0100000','doi:', 'doi:a|b','doi:a b']:
            obj = json.loads(synthetic(1))
            obj['papers'][0]['ids'][int(ident.startswith('doi:'))] = ident
            with self.subTest(ident=ident), self.assertRaisesRegex(ValueError, 'papers'):
                parse_index(json.dumps(obj).encode())

    def test_controls(self):
        for char in ['\x1b','\u202e','\u2066']:
            obj = json.loads(synthetic(1))
            obj['papers'][0]['journal'] += char
            with self.assertRaises(ValueError):
                parse_index(json.dumps(obj).encode())

    def test_csv_fields(self):
        for field in ['title','journal','publication_date','source','doi']:
            for value in ['@x','-2','  +1+1','\rabc','\nabc','\tx','＝x','＋x','－x','＠x','=x']:
                if field=='doi' and any(c.isspace() for c in value):
                    continue
                obj = json.loads(synthetic(1))
                p = obj['papers'][0]
                if field=='doi':
                    p['ids'][1] = 'doi:'+value
                else:
                    p[field] = value
                data = parse_index(json.dumps(obj).encode())
                content = export_csv(data, {'100000'}).decode('utf-8-sig')
                row = next(csv.DictReader(io.StringIO(content,newline='')))
                self.assertEqual(row[field], "'"+value)

    def test_range(self):
        a = ui(synthetic(12))
        self.assertEqual((a.date_input[0].proto.min,a.date_input[0].proto.max),('2026-10-01','2026-10-31'))
        a.button(key='list100000').click().run()
        a.button(key='detaillist100000').click().run()
        a.date_input(key='f_a').set_value(date(2026,10,12)).run()
        a.date_input(key='f_b').set_value(date(2026,10,1)).run()
        self.assertTrue(a.warning)
        self.assertFalse(a.get('download_button'))
        self.assertEqual(a.session_state.focus,'100000')
        self.assertTrue(any('選択 1 件' in t.value for t in a.text))
        a.date_input(key='f_b').set_value(date(2026,10,12)).run()
        self.assertTrue(a.get('download_button'))
        self.assertEqual(len(a.session_state.matches),1)
        self.assertFalse(a.exception)

    def test_day_split(self):
        a = ui(synthetic(84))
        a.button(key='day_page_next').click().run()
        self.assertTrue(any('続き' in t.value for t in a.text))
        a.button(key='day_select').click().run()
        self.assertEqual(a.session_state.selected,{p['pmid'] for _,p in a.session_state.daily[10:20]})
        a.session_state['day_page']=100
        a.run()
        self.assertEqual(a.number_input(key='day_page').value,9)
        self.assertFalse(a.exception)

    def test_cache_and_switch(self):
        with patch('src.core.export_csv', wraps=export_csv) as export:
            a = ui(synthetic(12))
            a.button(key='list100000').click().run()
            a.button(key='list_page_next').click().run()
            self.assertEqual(export.call_count,1)
            a.button(key='list100010').click().run()
            self.assertEqual(export.call_count,2)
            self.assertEqual(a.session_state.csv_cache[1],export_csv(a.session_state.data,a.session_state.selected))
            a.file_uploader[0].set_value(('index.json',synthetic(3),'application/json')).run()
            self.assertNotIn('csv_cache',a.session_state)
            self.assertFalse(a.exception)

    def test_invalid_switch(self):
        a = ui(synthetic(3))
        a.button(key='list100000').click().run()
        a.file_uploader[0].set_value(('index.json',synthetic(41)[:-1]+b',"papers":[]}', 'application/json')).run()
        self.assertTrue(a.error)
        self.assertFalse(a.session_state.selected)
        self.assertNotIn('csv_cache',a.session_state)
        self.assertFalse(a.get('download_button'))
