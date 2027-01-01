"""Reconcile public sample IDs, status, source digest and evidence categories."""
from pathlib import Path
import argparse,csv,hashlib,io,json,subprocess
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.samples=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "data-design-id" in a:self.samples.append((a["data-design-id"],a["data-design-status"]))
        if tag=="a":self.links.append(a.get("href",""))
def main():
    parser=argparse.ArgumentParser();parser.add_argument("public_source",type=Path);args=parser.parse_args()
    d=json.loads((ROOT/"assets/professional-case-samples.json").read_text())
    related=json.loads((ROOT/"assets/professional-related-evidence.json").read_text())
    assert set(related)==set(d["case_studies"])
    output=[]
    for slug,sample in d["case_studies"].items():
        raw=subprocess.check_output(["git","-C",str(args.public_source.resolve()),"show",d["source_commit"]+":"+sample["source_path"]])
        assert hashlib.sha256(raw).hexdigest()==sample["sha256"]
        actual=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        mirror=[{"id":r["Test ID"],"scenario":r["Scenario"],"steps":r["Precondition / steps"],"expected":r["Expected result"],"priority":r["Priority"],"status":r["Status"]} for r in actual]
        assert mirror==sample["rows"] and all(r["status"]=="NOT RUN" for r in mirror)
        page=Page();page.feed((ROOT/"projects"/(slug+".html")).read_text())
        assert len(page.samples)==len(mirror) and set(page.samples)=={(r["id"],"NOT RUN") for r in mirror}
        assert d["source_repository"]+"/blob/"+d["source_commit"]+"/"+sample["source_path"] in page.links
        assert all(r[1] in page.links for r in related[slug])
        output.append({"case_study":slug,"design_examples":len(mirror),"executed":0,"status":"NOT RUN","sha256":sample["sha256"],"related_independent_proof_links":len(related[slug]),"source_matches":True})
    turing=Page();turing.feed((ROOT/"projects/turing.html").read_text());assert not turing.samples
    print(json.dumps({"scope":"Already-public reconstructed conceptual sample cases, NOT RUN. Independent runnable proof links are separate systems; no employer execution or additional automated case coverage is inferred.","source_commit":d["source_commit"],"professional_case_studies":len(output),"unexecuted_design_examples":sum(x["design_examples"] for x in output),"related_proof_link_placements":sum(x["related_independent_proof_links"] for x in output),"turing_has_no_fabricated_cases":True,"status":"PASS","cases":output},indent=2))
if __name__=="__main__":main()
