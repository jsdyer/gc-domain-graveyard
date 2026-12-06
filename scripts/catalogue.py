"""Read the public LAC collection lists, retain their provenance and join exact addresses."""
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime
import json
import re

ROOT_URL = 'https://webarchiveweb.bac-lac.canada.ca/'
REPLAY = 'https://webarchiveweb.wayback.bac-lac.canada.ca/'
COLLECTIONS = {
    '1': 'Government of Canada',
    '39': 'Commissions and inquiries',
    '47': 'Vancouver 2010',
    '2': 'COVID-19',
    '3': 'Truth and Reconciliation',
}

def collection_url(key):
    return ROOT_URL + 'en/collection/' + key + '/'

def identity(url):
    p = urlsplit(url)
    if (p.scheme not in ('http', 'https') or not p.hostname or p.username is not None
            or any(c.isspace() for c in url) or '\\' in url):
        raise ValueError(f'Unexpected public archive address {url!r}')
    return urlunsplit((p.scheme, p.netloc.lower(), p.path or '/', p.query, p.fragment))

class Seeds(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.field = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'div' and 'seed-list-item' in a.get('class','').split():
            self.row = {}
        if self.row is None:
            return
        if tag == 'li':
            self.field = a.get('name','').removesuffix('-item')
            self.row[self.field] = ''
        if tag == 'a' and self.field == 'url':
            self.row['calendar'] = a.get('href','')

    def handle_data(self, text):
        if self.row is not None and self.field:
            self.row[self.field] += text

    def handle_endtag(self, tag):
        if tag == 'li':
            self.field = None
        if tag != 'div' or self.row is None:
            return
        r = {k:' '.join(v.split()) for k,v in self.row.items()}
        if not r.get('title') or not r.get('calendar','').startswith(REPLAY+'*/'):
            raise ValueError('Incomplete LAC collection entry')
        original = r['calendar'].removeprefix(REPLAY+'*/')
        identity(original)
        lang = r.get('lang','').removeprefix('Language: ')
        self.rows.append([original,r['title'],r.get('dept','').removeprefix('Department: '),
                          {'EN':'English','FR':'French'}.get(lang,lang)])
        self.row = None

def parse_collection(text, previous=0):
    parser = Seeds()
    parser.feed(text)
    parser.close()
    if parser.row is not None or len(parser.rows)<max(1, previous*.85):
        raise ValueError('Incomplete LAC collection or large drop. Review before replacing.')
    return parser.rows

def combined(data, picks):
    by_url = {}
    for key,label in COLLECTIONS.items():
        for address,title,dept,lang in data['collections'][key]:
            row = by_url.setdefault(identity(address),dict(original=address,host=urlsplit(address).hostname,
                title=title,groups=[],languages=[],departments=[],aliases=[],years={},copies=[],
                response={'label':'No live check'}))
            for field,values in [('groups',[label]),('languages',lang.split(', ')),('departments',[dept]),('aliases',[title])]:
                for value in values:
                    if value and value not in row[field]: row[field].append(value)
    for featured in data['records']:
        key = identity(featured['original'])
        row = by_url.setdefault(key,dict(groups=[],languages=[],departments=[],aliases=[],copies=[]))
        row.update(featured)
        row['groups'].insert(0,featured['group'])
        if not row['lac'].startswith(REPLAY+'web/'):raise ValueError('Unexpected featured archive')
        for year in row['years'].values():
            if not year['url'].startswith('https://web.archive.org/web/'):raise ValueError('Unexpected timeline archive')
    for url,copy in picks.get('library',{}).items():
        if not copy['url'].startswith(REPLAY+'web/') or copy['url'].split('/',5)[5]!=url:
            raise ValueError('Unexpected library copy')
        if datetime.strptime(copy['url'].split('/')[4],'%Y%m%d%H%M%S').date().isoformat()!=copy['date']:
            raise ValueError('Library capture date mismatch')
        by_url[identity(url)]['libraryCopy']=copy
    for story in picks['stories']:
        if not re.fullmatch('[a-z0-9-]+',story['id']):raise ValueError('Bad story slug')
        for source in story['sources']:
            row = by_url[identity(source['original'])]
            row['story'] = story['id']
            row['aliases'].extend([story['title'],story['note'],source['label']])
            for copy in source['copies']:
                if not re.fullmatch(r'https://(?:web\.archive\.org|webarchiveweb\.wayback\.bac-lac\.canada\.ca)/web/\d{14}/https?://.+',copy['url']):
                    raise ValueError('Unexpected replay')
                stamp=copy['url'].split('/')[4]
                if copy['date']!=datetime.strptime(stamp,'%Y%m%d%H%M%S').date().isoformat():
                    raise ValueError('Capture date differs from replay')
                row['copies'].append(copy)
    return sorted(by_url.values(),key=lambda r:(not r['copies'],not (r.get('lac') or r.get('libraryCopy')),r['title'].casefold()))

def write_data(path, data, picks):
    data['count']=len(combined(data,picks))
    # Keep one short line per source record so monthly diffs remain reviewable.
    groups=data.pop('collections')
    text=json.dumps(data,indent=2,ensure_ascii=False)[:-2]+',\n  "collections": {\n'
    text+=',\n'.join('    '+json.dumps(k)+': [\n      '+',\n      '.join(
        json.dumps(row,ensure_ascii=False) for row in rows)+'\n    ]' for k,rows in groups.items())+'\n  }\n}\n'
    data['collections']=groups
    tmp=path.with_suffix('.tmp')
    tmp.write_text(text,encoding='utf-8')
    tmp.replace(path)
