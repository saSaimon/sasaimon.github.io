"""Read-only audit of unique public GitHub portfolio source/evidence links.
Uses gh's currently selected login; set GH_TOKEN for the authorized profile.
Never outputs credentials or unpublished content.
"""
import json,re,subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);v=a.get('href','');u=urlparse(v)
  if u.hostname=='github.com' and (u.path.lower().startswith('/sasaimon/') or u.path.lower()=='/sasaimon'):self.links.add(v.split('#')[0].split('?')[0].rstrip('/'))
def api(path):
 x=subprocess.run(['gh','api',path],capture_output=True,text=True)
 if x.returncode:return None
 return json.loads(x.stdout)
def main():
 urls=set()
 for f in ROOT.rglob('*.html'):
  if '.git' in f.parts:continue
  p=Links();p.feed(f.read_text(encoding='utf-8'));urls|=p.links
 repos={};trees={};runs={};rows=[]
 for url in sorted(urls):
  parts=[unquote(x) for x in urlparse(url).path.strip('/').split('/')];owner=parts[0];reason='';ok=False
  if len(parts)==1:
   u=api('users/'+owner);ok=bool(u and u.get('login','').lower()=='sasaimon');reason='Public profile lookup'
  else:
   repo=parts[1];key=repo.lower();full=f'{owner}/{repo}'
   if key not in repos:repos[key]=api('repos/'+full)
   meta=repos[key]
   if not meta or meta.get('private'):reason='Repository not publicly verified'
   elif len(parts)==2 or parts[2:]==['actions']:ok=True;reason='Public repository'
   elif len(parts)>=4 and parts[2] in ('tree','blob'):
    ref=parts[3];file='/'.join(parts[4:]);tk=(key,ref)
    if tk not in trees:trees[tk]=api(f'repos/{full}/git/trees/{ref}?recursive=1')
    t=trees[tk];ok=bool(t and not t.get('truncated') and (not file or any(x['path']==file for x in t.get('tree',[]))));reason='Exact public Git tree path'
   elif len(parts)==4 and parts[2]=='commit':
    ref=parts[3];c=api(f'repos/{full}/commits/{ref}');ok=bool(c and c.get('sha','').startswith(ref));reason='Exact public Git commit'
   elif len(parts)>=5 and parts[2:4]==['actions','runs']:
    rid=parts[4];rk=(key,rid)
    if rk not in runs:runs[rk]=api(f'repos/{full}/actions/runs/{rid}')
    ok=bool(runs[rk] and str(runs[rk].get('id'))==rid);reason='Exact public Actions run'
   elif len(parts)>=5 and parts[2:4]==['actions','workflows']:
    f=parts[4];tk=(key,meta['default_branch'])
    if tk not in trees:trees[tk]=api(f'repos/{full}/git/trees/{meta["default_branch"]}?recursive=1')
    t=trees[tk];ok=bool(t and any(x['path']=='.github/workflows/'+f for x in t.get('tree',[])));reason='Workflow source file'
   else:reason='Unsupported link shape; manual review'
  rows.append({'url':url,'status':'PASS' if ok else 'REVIEW','method':reason})
 failures=[r for r in rows if r['status']!='PASS'];print(json.dumps({'scope':'public personal GitHub source/evidence URL audit','unique_urls':len(rows),'verified':len(rows)-len(failures),'review':len(failures),'review_links':failures,'results':rows},indent=2))
 return 1 if failures else 0
if __name__=='__main__':raise SystemExit(main())
