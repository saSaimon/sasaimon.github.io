"""Snapshot only already-public reconstructed test samples from qa-career-evidence."""
from pathlib import Path
import argparse,csv,hashlib,io,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    args=parser.parse_args()
    source=args.source.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(source),*args])
    sha=git("rev-parse","HEAD").decode().strip()
    assert not git("status","--porcelain"),"Source must be an unchanged public checkout"
    samples={}
    for path in sorted(git("ls-tree","-r","--name-only",sha).decode().splitlines()):
        if not path.startswith("case-studies/") or not path.endswith("/test-cases.csv"):continue
        raw=git("show",sha+":"+path)
        slug=Path(path).parent.name
        rows=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        assert rows and all(r["Status"]=="NOT RUN" and r["Test ID"].startswith("DEMO-") for r in rows),slug
        assert len({r["Test ID"] for r in rows})==len(rows),slug
        samples[slug]={"source_path":path,"sha256":hashlib.sha256(raw).hexdigest(),"rows":[{"id":r["Test ID"],"scenario":r["Scenario"],"steps":r["Precondition / steps"],"expected":r["Expected result"],"priority":r["Priority"],"status":r["Status"]} for r in rows]}
    out={"scope":"Public reconstructed test design, not historical employer tests and not executed. Separate independent demos have their own evidence and are not proof of employer-system execution.","source_repository":"https://github.com/saSaimon/qa-career-evidence","source_commit":sha,"case_studies":samples}
    (ROOT/"assets/professional-case-samples.json").write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n")
    print("Sampled",sum(len(x["rows"]) for x in samples.values()),"non-executed examples for",len(samples),"professional case studies at",sha)
if __name__=="__main__":main()
