"""Recompute funnel, feedback, prioritization, experiment sizing and report."""
import csv,json,math,hashlib,html
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/"data"/name).open(encoding="utf-8") as f:return list(csv.DictReader(f))
def pct(a,b):return round(100*a/b,2) if b else None
def table(headers,rows):
    e=html.escape
    return "<table><thead><tr>"+"".join(f"<th scope='col'>{e(str(v))}</th>" for v in headers)+"</tr></thead><tbody>"+"".join("<tr>"+"".join(f"<td>{e(str(v))}</td>" for v in row)+"</tr>" for row in rows)+"</tbody></table>"
def compute():
    accounts=read("workspaces.csv");events=read("events.csv");feedback=read("feedback.csv");opps=read("opportunities.csv");stories=read("stories.csv");roadmap=read("roadmap.csv");decisions=read("decisions.csv")
    checks=[]
    def check(name,condition,details=""):
        checks.append({"name":name,"passed":bool(condition),"detail":str(details)})
    ids=[a["workspace_id"] for a in accounts];byid={a["workspace_id"]:a for a in accounts};eventmap=defaultdict(dict)
    stages=["signup","workspace_created","import_succeeded","first_exception_resolved"]
    check("240 declared unique synthetic workspace IDs",len(ids)==len(set(ids))==240)
    check("No personal fields in synthetic dataset",set(accounts[0])=={"workspace_id","segment","signup_date","observation_days","simulated"})
    check("All accounts labeled synthetic and mature for seven-day metric",all(a["simulated"]=="True" and int(a["observation_days"])>=7 for a in accounts))
    check("All events belong to known workspaces and allowed stage",all(e["workspace_id"] in byid and e["event"] in stages and 0<=int(e["days_since_signup"])<=7 for e in events))
    pairs=[(e["workspace_id"],e["event"]) for e in events]
    check("No duplicate workspace-stage events",len(pairs)==len(set(pairs)))
    for e in events:eventmap[e["workspace_id"]][e["event"]]=int(e["days_since_signup"])
    check("All workspaces have signup event at day zero",set(eventmap)==set(ids) and all(eventmap[i].get("signup")==0 for i in ids))
    check("All funnel sequences are nested and chronological",all(list(s.keys())==stages[:len(s)] and list(s.values())==sorted(s.values()) for s in eventmap.values()))
    def counts(eligible):
        eligible=list(eligible)
        return {s:sum(s in eventmap[i] for i in eligible) for s in stages}
    allcounts=counts(ids);segments={s:counts(i for i in ids if byid[i]["segment"]==s) for s in sorted(set(a["segment"] for a in accounts))}
    check("Exact declared funnel totals",list(allcounts.values())==[240,206,122,89],allcounts)
    check("Total event count reconciles stage totals",sum(allcounts.values())==len(events),len(events))
    check("Segment totals reconcile every stage",all(sum(d[s] for d in segments.values())==allcounts[s] for s in stages))
    fids=[f["feedback_id"] for f in feedback];fws=[f["workspace_id"] for f in feedback]
    check("96 unique synthetic feedback records and workspaces",len(fids)==len(set(fids))==len(set(fws))==96)
    check("Feedback references valid workspaces and matching segments",all(f["workspace_id"] in byid and f["segment"]==byid[f["workspace_id"]]["segment"] and f["simulated"]=="True" for f in feedback))
    def stage_label(i):
        s=eventmap[i];return "activated" if stages[3] in s else "import_not_activated" if stages[2] in s else "import_drop" if stages[1] in s else "not_created"
    check("Feedback stage matches funnel event evidence",all(f["stage_at_feedback"]==stage_label(f["workspace_id"]) for f in feedback))
    theme=Counter(f["theme"] for f in feedback);feedback_stage=Counter(f["stage_at_feedback"] for f in feedback)
    check("Feedback counts reconcile",sum(theme.values())==sum(feedback_stage.values())==len(feedback))
    drops={stages[i]+"_to_"+stages[i+1]:allcounts[stages[i]]-allcounts[stages[i+1]] for i in range(3)}
    reached={"O1":drops["workspace_created_to_import_succeeded"],"O2":drops["import_succeeded_to_first_exception_resolved"],"O3":drops["signup_to_workspace_created"],"O4":allcounts["first_exception_resolved"],"O5":allcounts["first_exception_resolved"]}
    scored=[]
    check("Unique opportunity IDs",len(opps)==len({o["id"] for o in opps})==5)
    for o in opps:
        r=int(o["reach"]);impact=float(o["impact"]);confidence=float(o["confidence"]);effort=float(o["effort_person_months"])
        check("Reach reconciles to disclosed cohort "+o["id"],reached[o["id"]]==r)
        check("RICE assumptions within declared scale "+o["id"],r>=0 and impact in (.25,.5,1,2,3) and 0<=confidence<=1 and effort>0)
        score=r*impact*confidence/effort
        scored.append({**o,"score":round(score,2),"stress_score":round(r*impact*max(0,confidence-.2)/(effort*1.5),2)})
    scored.sort(key=lambda o:o["score"],reverse=True)
    check("RICE selected O1 and score reconciles",scored[0]["id"]=="O1" and abs(scored[0]["score"]-67.2)<1e-8)
    check("All stories trace to opportunity and release gate",len({s["story_id"] for s in stories})==len(stories) and all(s["opportunity"] in reached and s["release_gate"] in ("G1","G2","G3") and s["acceptance"] and s["metric"] and s["event"] and s["owner"] for s in stories))
    check("All Must stories belong to chosen opportunity",all(s["opportunity"]==scored[0]["id"] for s in stories if s["priority"]=="Must"))
    check("Story event names unique",len({s["event"] for s in stories})==len(stories))
    check("Roadmap gate order and ownership",set(r["exit_gate"] for r in roadmap)=={"G0","G1","G2","G3"} and all(r["owner"] and r["dependencies"] and r["decision"] for r in roadmap))
    check("Decision register includes experiment and guardrails",len({d["decision_id"] for d in decisions})==len(decisions)==5 and all(d["rationale"] and d["tradeoff"] and d["trigger_to_revisit"] and d["status"]=="Proposed" for d in decisions))
    p0=allcounts["first_exception_resolved"]/allcounts["workspace_created"];delta=.10;p1=p0+delta;mean=(p0+p1)/2
    # Two-sided alpha .05, power .80, equal allocation, normal approximation.
    raw=(1.95996398454*math.sqrt(2*mean*(1-mean))+.84162123357*math.sqrt(p0*(1-p0)+p1*(1-p1)))**2/delta**2
    per_arm=math.ceil(raw);buffered=math.ceil(per_arm/.9)
    experiment={"eligible_baseline_numerator":89,"eligible_baseline_denominator":206,"baseline_rate":p0,"target_absolute_mde":delta,"target_rate_assumption":p1,"alpha_two_sided":.05,"power":.80,"raw_per_arm":raw,"minimum_mature_per_arm":per_arm,"enrollment_target_per_arm_with_10pct_buffer":buffered,"total_enrollment_target":2*buffered,"status":"PLANNED_NOT_RUN","observed_uplift":None}
    check("Experiment uses eligible baseline and positive MDE, no observed uplift",abs(p0-89/206)<1e-10 and 350<per_arm<450 and experiment["observed_uplift"] is None)
    return {"synthetic":True,"generated_utc":datetime.now(timezone.utc).isoformat(),"data_hashes":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/"data").glob("*.csv"))},"funnel":allcounts,"funnel_pct_eligible":{stages[i+1]:pct(allcounts[stages[i+1]],allcounts[stages[i]]) for i in range(3)},"segment_funnel":segments,"dropoff_counts":drops,"overall_activation_pct":pct(allcounts[stages[3]],allcounts[stages[0]]),"feedback_count":len(feedback),"feedback_themes":dict(theme),"feedback_stage":dict(feedback_stage),"import_drop_feedback_n":feedback_stage["import_drop"],"import_mapping_or_retry_feedback_n":theme["mapping_confusing"]+theme["retry_lost_progress"],"opportunities":scored,"experiment":experiment,"validation":{"checks":checks,"passed":sum(c["passed"] for c in checks),"total":len(checks),"gate":"PASS" if all(c["passed"] for c in checks) else "BLOCKED"}}

def render(result):
    r=result;f=r["funnel"];stages=list(f);p=r["experiment"];score=r["opportunities"];valid=r["validation"]
    funnel="".join(f"<div class='stage'><div><strong>{html.escape(s.replace('_',' ').title())}</strong><span>{n}/{f['signup']} · {pct(n,f['signup']):.1f}%</span></div><div class='track'><span style='width:{pct(n,f['signup'])}%'></span></div></div>" for s,n in f.items())
    segrows=[[s,*v.values(),f"{pct(v['first_exception_resolved'],v['signup']):.1f}%"] for s,v in r["segment_funnel"].items()]
    opprows=[[o["id"],o["opportunity"],o["reach"],o["impact"],o["confidence"],o["effort_person_months"],o["score"],o["stress_score"]] for o in score]
    feedbackrows=[[k.replace("_"," "),n,f"{pct(n,r['feedback_count']):.1f}%"] for k,n in sorted(r["feedback_themes"].items(),key=lambda x:-x[1])]
    css="""*{box-sizing:border-box}body{margin:0;background:#f6f7f5;color:#1c3030;font:16px/1.6 system-ui,sans-serif}main{max-width:1050px;margin:auto;padding:36px 24px}header{margin-bottom:32px;border-bottom:1px solid #c7d6cd;padding-bottom:24px}h1{font-size:clamp(32px,6vw,54px);line-height:1.08;margin:10px 0 16px;letter-spacing:-1.4px}h2{font-size:25px;line-height:1.25;margin-top:0}h3{font-size:17px}p{max-width:76ch}a{color:#14544c}nav{display:flex;gap:14px;flex-wrap:wrap;font-size:14px}section{background:white;padding:24px;margin:18px 0;border:1px solid #d0d8d1;border-radius:8px}.tag{font:700 12px system-ui;letter-spacing:.07em;text-transform:uppercase;background:#e1ece4;color:#245b40;padding:5px 8px;border-radius:4px}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.metrics div{padding:15px;background:#eff4f0}.metrics strong{font-size:26px;display:block}.stage{margin:15px 0}.stage>div:first-child{display:flex;justify-content:space-between;gap:8px}.track{height:10px;background:#e3e9e5;border-radius:6px;overflow:hidden}.track span{display:block;height:100%;background:#33786e}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;text-align:left}td,th{padding:9px;border-bottom:1px solid #dce3dd;vertical-align:top}th{background:#e8eeeb;white-space:nowrap}ul{padding-left:22px}.note{border-left:4px solid #bf8b36;background:#fff7e9;padding:12px 16px}footer{font-size:13px}"""
    doc=f"""<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>FleetDesk | Product discovery work sample</title><style>{css}</style><main><header><span class='tag'>Independent synthetic work sample · not company evidence</span><h1>Help dispatch teams reach their first useful outcome.</h1><p>FleetDesk, a fictional B2B mobility operations SaaS. Product discovery, prioritization and an experiment-ready MVP for guided CSV import.</p><nav><a href='#discovery'>Discovery</a><a href='#priority'>Prioritization</a><a href='#delivery'>Delivery</a><a href='#measurement'>Measurement</a><a href='#downloads'>Artifacts</a></nav></header>
<section id='discovery'><h2>Where activation stalls</h2><div class='metrics'><div><strong>{f['signup']}</strong>Synthetic cohorts, one workspace each</div><div><strong>{f['workspace_created']}</strong>Workspace created</div><div><strong>{r['overall_activation_pct']:.1f}%</strong>Activated in seven days</div><div><strong>{r['dropoff_counts']['workspace_created_to_import_succeeded']}</strong>Lost before import completion</div></div>{funnel}<p>Of 206 created workspaces, 122 import successfully ({pct(122,206):.1f}%). 89 of those 122 complete the first exception ({pct(89,122):.1f}%). The largest absolute loss is before import success: 84/206 (40.8%).</p><div class='scroll'>{table(['Segment','Signups','Created','Import success','Activated','Signup → activation'],segrows)}</div><h3>Fictional qualitative feedback</h3><p>40 of 48 feedback records from import dropouts describe mapping or retry friction. This purposefully stratified fictional set is directional, not representative of a real population.</p><div class='scroll'>{table(['Theme','Records','Share of 96 feedback records'],feedbackrows)}</div></section>
<section id='priority'><h2>Prioritize guided mapping and retry</h2><p>RICE = Reach × Impact × Confidence ÷ Effort. Reach is derived from cohort counts, impact and confidence are explicit hypotheses, and effort is a person-month estimate. Stress score assumes confidence minus 20 points and effort +50% for each opportunity. No observed business impact is implied.</p><div class='scroll'>{table(['ID','Opportunity','Reach','Impact','Confidence','Effort','RICE','Stress'],opprows)}</div><p>Chosen MVP: preview required-column mapping, actionable row errors, safe retry, durable success state and role-based access. Defer layout and exports; do not bundle later activation walkthrough into this experiment.</p></section>
<section id='delivery'><h2>Delivery and decision gates</h2><p>Product, design, engineering, data, QA, security and support collaborate on a phased plan. G0 approved scope; G1 functional/integrity/security; G2 instrumentation and support readiness; G3 mature experiment outcome.</p><div class='scroll'>{table(['Phase','Window','Owner','Exit gate'],[[v['phase'],v['window'],v['owner'],v['exit_gate']] for v in read('roadmap.csv')])}</div><p class='note'>This is a planning demonstration. No actual stakeholder approvals, interviews, customer rollout or release have occurred.</p></section>
<section id='measurement'><h2>Pre-register the experiment</h2><div class='metrics'><div><strong>{100*p['baseline_rate']:.1f}%</strong>Simulated eligible baseline: 89/206</div><div><strong>+10 pp</strong>Assumed minimum detectable effect</div><div><strong>{p['minimum_mature_per_arm']}</strong>Minimum mature workspaces per arm</div><div><strong>{p['total_enrollment_target']}</strong>Total enrolment with 10% buffer</div></div><p>Primary: first exception resolved within seven days among randomized created workspaces (intention to treat). Secondary: import success. Guardrails: cross-tenant access, duplicate records, durable commit reliability and support contacts. Two-sided α=.05, 80% power, fixed sample. No observed uplift: experiment not run.</p><p><a href='docs/experiment-plan.md'>Read the pre-registered measurement and rollout plan</a></p></section>
<section id='downloads'><h2>Review the work</h2><p>Actual artifact validation: <strong>{valid['passed']}/{valid['total']} checks passed</strong>. Reproduce from synthetic source locally with Python standard library only.</p><ul><li><a href='docs/PRD.md'>Product requirements and acceptance criteria (Markdown)</a></li><li><a href='docs/discovery-brief.md'>Problem framing and evidence caveats</a></li><li><a href='data/stories.csv' download>User stories / acceptance (CSV)</a></li><li><a href='data/opportunities.csv' download>Prioritization assumptions (CSV)</a></li><li><a href='data/roadmap.csv' download>Roadmap and owners (CSV)</a></li><li><a href='data/decisions.csv' download>Decision register (CSV)</a></li><li><a href='data/workspaces.csv' download>Workspace cohort</a> · <a href='data/events.csv' download>Funnel events</a> · <a href='data/feedback.csv' download>Feedback</a></li><li><a href='evidence/analysis.json'>Calculated results and checks (JSON)</a> · <a href='README.md'>Reproduction instructions</a></li></ul></section><footer>Fictional deterministic data. This is neither a production case study nor a claim of observed product outcomes.</footer></main></html>"""
    (ROOT/"index.html").write_text(doc,encoding="utf-8")
def main():
    r=compute();(ROOT/"evidence"/"analysis.json").write_text(json.dumps(r,indent=2)+"\n")
    with (ROOT/"evidence"/"rice-results.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(r["opportunities"][0]));w.writeheader();w.writerows(r["opportunities"])
    render(r);print(json.dumps({"funnel":r["funnel"],"feedback_n":r["feedback_count"],"top_rice":r["opportunities"][0],"experiment":r["experiment"],"validation":r["validation"]},indent=2))
    return 0 if r["validation"]["gate"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
