import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from catalogue import *


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.sample="""<div class="seed-list-item">
        <li name="title-item"><b>Taxes &amp; benefits</b></li>
        <li name="url-item"><a href="https://webarchiveweb.wayback.bac-lac.canada.ca/*/https://www.example.ca/a?x=1&amp;y=2">old page</a></li>
        <li name="lang-item">Language: FR</li>
        <li name="dept-item">Department: Example</li><hr/></div>"""

    def test_parse_and_validate(self):
        self.assertEqual(parse_collection(self.sample),[['https://www.example.ca/a?x=1&y=2','Taxes & benefits','Example','French']])
        for text in ['',self.sample[:-6],self.sample.replace('https://www.example.ca','javascript:bad'),self.sample.replace('wayback.bac-lac','wayback.example')]:
            with self.assertRaises(ValueError):parse_collection(text)
        with self.assertRaises(ValueError):parse_collection(self.sample,previous=12)

    def test_merge_same_root_keep_paths_protocol_and_metadata(self):
        data={'records':[],'collections':{key:[] for key in COLLECTIONS}}
        data['collections']['1']=[['http://EXAMPLE.ca','A','Dept','French'],['http://example.ca/report','B','','']]
        data['collections']['2']=[['http://example.ca/','C','','English'],['https://example.ca/','D','','']]
        rows=combined(data,{'stories':[]})
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['languages'],['French','English'])
        self.assertEqual(rows[0]['aliases'],['A','C'])
        self.assertEqual(len(rows[0]['groups']),2)

    def test_edition_matches_sources_and_replay_dates(self):
        web=Path(__file__).resolve().parents[1]/'web'
        data=json.loads((web/'data.json').read_text())
        picks=json.loads((web/'picks.json').read_text())
        records=combined(data,picks)
        self.assertEqual(len(records),data['count'])
        self.assertGreater(len(records),2000)
        self.assertEqual(len({identity(r['original']) for r in records}),len(records))
        self.assertTrue(any('1998-12-12' in [c['date'] for c in r['copies']] for r in records))
        picks['stories'][0]['sources'][0]['copies'][0]['date']='1900-01-01'
        with self.assertRaises(ValueError):combined(data,picks)
