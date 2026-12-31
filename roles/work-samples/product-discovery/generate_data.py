"""Generate a reproducible fictional SaaS onboarding cohort; no personal data."""
import csv,random
from pathlib import Path
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parent
SEED=20270101
def write(name,fields,rows):
    with (ROOT/"data"/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def generate():
    rng=random.Random(SEED);accounts=[];events=[]
    # Each tuple declares fictional cohort sizes and nested week-one funnel targets.
    groups=[("small",120,96,60,42),("mid",84,76,46,35),("large",36,34,16,12)]
    serial=0
    for segment,n,created,connected,activated in groups:
        ranks=list(range(n));rng.shuffle(ranks)
        for rank in ranks:
            serial+=1;aid=f"W{serial:03d}";start=date(2026,11,1)+timedelta(days=rng.randrange(28))
            account={"workspace_id":aid,"segment":segment,"signup_date":start.isoformat(),"observation_days":14,"simulated":True}
            accounts.append(account)
            stages=[("signup",0)]
            if rank<created:stages.append(("workspace_created",0))
            if rank<connected:stages.append(("import_succeeded",rng.randint(1,3)))
            if rank<activated:stages.append(("first_exception_resolved",rng.randint(4,7)))
            for stage,day in stages:events.append({"workspace_id":aid,"event":stage,"days_since_signup":day})
    # Purposefully stratified feedback; not random survey and never infer population prevalence.
    by_id={x["workspace_id"]:x for x in accounts};by_stage={a["workspace_id"]:set() for a in accounts}
    for row in events:by_stage[row["workspace_id"]].add(row["event"])
    import_drop=[a for a,s in by_stage.items() if "workspace_created" in s and "import_succeeded" not in s]
    activated=[a for a,s in by_stage.items() if "first_exception_resolved" in s]
    import_ok_not_active=[a for a,s in by_stage.items() if "import_succeeded" in s and "first_exception_resolved" not in s]
    not_created=[a for a,s in by_stage.items() if "workspace_created" not in s]
    for cohort in (import_drop,activated,import_ok_not_active,not_created):rng.shuffle(cohort)
    feedback=[]
    themes={
      "mapping_confusing":"I cannot tell which CSV column matches the dispatch field.",
      "retry_lost_progress":"A row fails, then I have to start the upload from scratch.",
      "permissions_unclear":"I cannot tell who can connect the feed or edit an import.",
      "training_needed":"I want a short example of what a resolved exception looks like.",
      "dashboard_layout":"I want to reorder columns before starting the daily queue.",
      "report_export":"I need a weekly exception export for my internal report.",
      "positive":"I could resolve the first exception without asking another person.",
      "create_friction":"I was not sure what information was required to create a workspace."
    }
    def add(ids,theme,count,offset,stage):
        for a in ids[offset:offset+count]:
            feedback.append({"feedback_id":f"F{len(feedback)+1:03d}","workspace_id":a,"segment":by_id[a]["segment"],"stage_at_feedback":stage,"theme":theme,"synthetic_quote":themes[theme],"simulated":True})
    add(import_drop,"mapping_confusing",26,0,"import_drop");add(import_drop,"retry_lost_progress",14,26,"import_drop");add(import_drop,"permissions_unclear",8,40,"import_drop")
    add(activated,"positive",18,0,"activated");add(activated,"dashboard_layout",6,18,"activated");add(activated,"report_export",4,24,"activated")
    add(import_ok_not_active,"training_needed",12,0,"import_not_activated");add(import_ok_not_active,"permissions_unclear",4,12,"import_not_activated")
    add(not_created,"create_friction",4,0,"not_created")
    write("workspaces.csv",list(accounts[0]),accounts)
    write("events.csv",list(events[0]),events)
    write("feedback.csv",list(feedback[0]),feedback)
if __name__=="__main__":generate()
