"""Dependency-free, deterministic static release gate."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
import xml.etree.ElementTree as ET, json, re, subprocess
R=Path(__file__).resolve().parents[1]
BASE="https://gafraz.com/"
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.tags=[];self.feed(text)
    def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
    def handle_startendtag(self,t,a):self.handle_starttag(t,a)
    def all(self,tag):return [a for t,a in self.tags if t==tag]
def variants(p):return [p,p/'index.html',p.with_suffix('.html')] if p.is_dir() or not p.suffix else [p]
pages={p:Page(p.read_text()) for p in R.rglob('index.html') if not any(x in p.parts for x in ('.git','dist'))}
err=[];links=0;imgs=0;canonical=set();ext=set()
for p,d in sorted(pages.items()):
    rel=str(p.relative_to(R)).replace('index.html','');url=BASE+rel; canonical.add(url)
    def assert_(test,msg):
        if not test:err.append(str(p.relative_to(R))+': '+msg)
    assert_(len(d.all('h1'))==1,'not exactly one H1')
    assert_(len(d.all('title'))==1,'missing title')
    assert_([a.get('href') for a in d.all('link') if a.get('rel')=='canonical']==[url],'canonical mismatch')
    assert_(any(a.get('name')=='description' and a.get('content') for a in d.all('meta')),'missing description')
    assert_(not any(a.get('name')=='robots' and 'noindex' in a.get('content','') for a in d.all('meta')),'unintended noindex')
    assert_(any(a.get('id')=='main' for t,a in d.tags),'missing main ID')
    assert_([a.get('lang') for a in d.all('html')]==['en'],'missing language')
    ids=[a['id'] for _,a in d.tags if 'id' in a];assert_(len(ids)==len(set(ids)), 'duplicate IDs')
    for a in d.all('img'):
        imgs+=1;assert_('alt' in a and a.get('width') and a.get('height'),'image missing alt or dimensions')
    for t,a in d.tags:
        for attr in ('href','src'):
            if not a.get(attr) or t in ('use',):continue
            val=a[attr];u=urlsplit(urljoin(url,val));full=u.geturl()
            if u.scheme not in ('http','https'):continue
            if u.netloc!='gafraz.com':
                ext.add(full)
                assert_(t not in ('script','img','iframe','link'),'remote resource: '+full)
                assert_(not u.query,'unexpected external query: '+full)
                continue
            links+=1
            target=R/unquote(u.path.lstrip('/'))
            if target.is_dir():target=target/'index.html'
            assert_(target.is_file(),'missing '+str(u.path))
            if u.fragment and target in pages:
                assert_(any(a.get('id')==u.fragment for _,a in pages[target].tags),'missing fragment '+full)
    for t,a in d.tags:
        assert_(not (t=='iframe' or (t=='form' and a.get('action'))),'unexpected iframe or remote form')
    for a in d.all('label'):
        if a.get('for'):assert_(a['for'] in ids,'broken label')
    assert_(not re.search(r'googletagmanager|google-analytics|clarity\.ms|connect\.facebook|affiliate_id|[?&]aff_id=|localStorage|sessionStorage',p.read_text(),re.I),'tracking/storage marker')
root=ET.parse(R/'sitemap.xml').getroot()
sitemap={x.text for x in root.findall('{*}url/{*}loc')}
if sitemap!=canonical:err.append('sitemap mismatch '+str(sitemap^canonical))
if 'Sitemap: '+BASE+'sitemap.xml' not in (R/'robots.txt').read_text():err.append('missing robots sitemap')
home=(R/'index.html').read_text()
for token in ['gafraz-community_1.0.0.b2_amd64.deb','gafraz-1.0.0b2-linux-x86_64.tar.gz','37ad8d353eeaf4517a207aa9d1b4af433bc4c8c6f42a4ff1bee3ae03275a1d28','9481153b37e7d3123148a9d1b01bb026901ca593ee697c4337a7322512edac84']:
    if token not in home:err.append('Release invariant missing '+token)
print(json.dumps({'pages':len(pages),'sitemap_urls':len(sitemap),'internal_hrefs_and_sources':links,'image_elements':imgs,'external_link_targets':sorted(ext),'errors':err},indent=2))
raise SystemExit(bool(err))
