"""Verify crawlable portfolio pages without claiming ranking or indexing."""
import json
import re
import struct
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
SITE="https://sasaimon.github.io/"
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.canonical=None;self.meta={};self.ids=[];self.links=[];self.title="";self.h1=0;self.jsonld=[];self.state=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if "href" in a:self.links.append(a["href"])
        if "src" in a:self.links.append(a["src"])
        if tag=="meta":
            k=a.get("name") or a.get("property")
            if k:self.meta[k]=a.get("content","")
        if tag=="link" and a.get("rel")=="canonical":self.canonical=a.get("href")
        if tag=="h1":self.h1+=1
        if tag=="title":self.state="title"
        if tag=="script" and a.get("type")=="application/ld+json":self.state="json"
    def handle_data(self,data):
        if self.state=="title":self.title+=data
        if self.state=="json":self.jsonld.append(data)
    def handle_endtag(self,tag):
        if tag=="title" or (tag=="script" and self.state=="json"):self.state=None
def load(f):
    p=Page();p.feed(f.read_text(encoding="utf-8"));return p
pages={f:load(f) for f in ROOT.rglob("*.html") if ".git" not in f.parts}
indexable={f:p for f,p in pages.items() if "noindex" not in p.meta.get("robots","")}
assert indexable
urls=[]
for f,p in indexable.items():
    assert p.canonical and p.canonical.startswith(SITE),(f,"canonical")
    assert p.title.strip() and p.meta.get("description"),(f,"title description")
    assert p.h1==1,(f,"h1",p.h1)
    assert p.meta.get("og:url")==p.canonical,(f,"og url")
    assert p.meta.get("og:title")==p.title,(f,"og title")
    assert p.meta.get("og:image")==SITE+"assets/social-preview.png",(f,"og image")
    assert p.meta.get("twitter:card")=="summary_large_image",(f,"social card")
    schema=json.loads("".join(p.jsonld))
    assert schema["@context"]=="https://schema.org"
    entities={v["@type"]:v for v in schema["@graph"]}
    assert entities["Person"]["name"]=="Sadiqul Alam Saimon"
    if f==ROOT/"index.html":assert entities["ProfilePage"]["mainEntity"]["@id"]==SITE+"#person"
    else:assert entities["WebPage"]["url"]==p.canonical
    urls.append(p.canonical)
    assert len(p.ids)==len(set(p.ids)),(f,"duplicate ids")
assert len(urls)==len(set(urls)),"duplicate canonical"
x=ET.parse(ROOT/"sitemap.xml").getroot()
listed=[e.text for e in x.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
assert set(listed)==set(urls)
assert SITE+"sitemap.xml" in (ROOT/"robots.txt").read_text()
assert len({p.title for p in indexable.values()})==len(indexable),"duplicate titles"
for f,p in pages.items():
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or href.startswith("//"):continue
        dest=(f.parent/u.path).resolve() if u.path else f
        if dest.is_dir():dest=dest/"index.html"
        assert dest.exists(),(f.relative_to(ROOT),href)
        if u.fragment and dest.suffix==".html":
            assert u.fragment in pages.get(dest,load(dest)).ids,(f.relative_to(ROOT),href)
# PNG dimensions directly from header (no image library).
png=(ROOT/"assets/social-preview.png").read_bytes()
assert png[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",png[16:24])==(1200,630)
print(json.dumps({"status":"PASS","indexable_pages":len(indexable),"canonical_urls":len(set(urls)),"sitemap_entries":len(listed),"noindex_evidence_pages":len(pages)-len(indexable),"all_internal_links":"PASS","profile_jsonld":"PASS","unique_titles":"PASS","social_preview":"1200x630","ranking_or_indexing_claim":"None"},indent=2))
