"""Render a permanent, script-free route to each selected archive record."""
from html import escape as e
from urllib.parse import urlencode
from catalogue import COLLECTIONS, REPLAY, collection_url

BASE='https://coolcode.ca/gc-domain-graveyard/'

def a(url, text):
    return '<a href="'+e(url)+'" referrerpolicy="no-referrer">'+e(text)+'</a>'

def tour(picks):
    articles=[]
    nav=[]
    for story in picks['stories']:
        slug=story['id']
        nav.append('<li>'+a('#'+slug,story['title'])+'</li>')
        parts=[]
        for source in story['sources']:
            url=source['original']
            links=[]
            if url in picks.get('library',{}):
                copy=picks['library'][url]
                links.append('<li>'+a(copy['url'],copy['date']+' · Canadian library copy')+'</li>')
            for copy in source['copies']:
                api='https://archive.org/wayback/available?'+urlencode({'url':url,'timestamp':copy['requested']})
                links.append('<li>'+a(copy['url'],copy['date']+' · Wayback copy')+' '+a(api,'Index record')+'</li>')
            parts.append('<h3>'+e(source['label'])+'</h3><p class="wrap address">'+e(url)+'</p><ul class="dates">'+''.join(links)+'</ul>'+a(REPLAY+'*/'+url,'See the Canadian archive calendar'))
        articles.append('<article id="'+slug+'"><h2>'+e(story['title'])+'</h2><p>'+e(story['note'])+'</p>'+''.join(parts)+
                        '<p class="return">'+a('../?story='+slug,'Explore these addresses')+' · '+a('#list','Back to the list')+'</p></article>')
    return f'''<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Canadian websites through time, from the 1998 portal to Vancouver 2010 · GC Domain Graveyard</title>
<meta name="description" content="Visit dated copies of Canada’s old homepage, tax and passport sites, Olympic pages and public inquiries. Compare original addresses and capture dates.">
<link rel="canonical" href="{BASE}then/"><link rel="stylesheet" href="../style.css?v=2">
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head>
<body data-tool-id="gc-domain-graveyard"><header><nav><a href="../">← GC Domain Graveyard</a><a href="https://coolcode.ca/">CoolCode</a></nav>
<div class="head"><small>Canadian web history · A guided visit</small><h1>What did Canada’s websites look like?</h1>
<p>Pick a date to open a saved page. Compare the addresses and try finding the same service in different years.</p></div></header>
<main class="tour"><section class="sheet" id="list"><h2>Choose a visit</h2><ol>{''.join(nav)}</ol>
<p class="fine">We checked Internet Archive index records on {e(picks['reviewed'])}. Each date is the capture returned for a sample request. The host can include or omit www, and the replay can redirect. Images and links may be missing. The Canadian library calendar can be empty or rate-limited. Try the other archive if one is unavailable.</p>
<p class="fine">Use current official sites for services. Never enter personal information in an archived page. Archive links open external sites.</p></section>
{''.join(articles)}
<section class="sheet"><h2>Browse the source catalogues</h2><ul>{''.join('<li>'+a(collection_url(k),v)+'</li>' for k,v in COLLECTIONS.items())}</ul></section></main>
<footer><a href="../">Search all addresses</a> · By Jeffrey Dyer</footer></body></html>'''

def sitemap():
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+x+'</loc></url>' for x in ('','then/'))+'</urlset>\n'
