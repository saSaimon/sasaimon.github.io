"""Deterministic, reproducible synthetic resource-constrained delivery forecast."""
import argparse,csv,copy,json,html
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parent

def dt(s):return date.fromisoformat(s)
def dates(start,count=180):
    day=dt(start);result=[]
    while len(result)<count:
        if day.weekday()<5:result.append(day.isoformat())
        day+=timedelta(days=1)
    return result
def setup(config,change=False):
    plan=copy.deepcopy(config);tasks=plan['tasks']
    if change:
        tasks+=plan['change']['tasks']
        by={t['id']:t for t in tasks}
        for tid,extra in plan['change']['add_dependencies'].items():by[tid]['deps']+=extra
    ids={t['id'] for t in tasks}
    if len(ids)!=len(tasks):raise ValueError('Duplicate task ID')
    sprints={s['id']:s for s in plan['sprints']}
    for task in tasks:
        if task['role'] not in plan['roles'] or task['sprint'] not in sprints or type(task['effort']) is not int or task['effort']<=0:
            raise ValueError('Unknown resource, sprint, or invalid effort: '+task['id'])
        if set(task['deps'])-ids or task['id'] in task['deps']:raise ValueError('Invalid dependency: '+task['id'])
    return plan,tasks,sprints

def topo(tasks):
    by={t['id']:t for t in tasks};complete=set();order=[]
    while len(order)<len(tasks):
        ready=sorted(tid for tid,t in by.items() if tid not in complete and set(t['deps'])<=complete)
        if not ready:raise ValueError('Dependency cycle')
        for tid in ready:order.append(tid);complete.add(tid)
    return order

def dependency_cpm(tasks,sprints,calendar,target):
    """CPM is dependency-only, with sprint start floors; no resource/leave constraints."""
    by={t['id']:t for t in tasks};order=topo(tasks);idx={d:i for i,d in enumerate(calendar)}
    es={};ef={};successors=defaultdict(list)
    for tid in order:
        t=by[tid]
        es[tid]=max([idx[sprints[t['sprint']]['start']]]+[ef[d] for d in t['deps']])
        ef[tid]=es[tid]+t['effort']
        for dep in t['deps']:successors[dep].append(tid)
    finish=max(ef.values());target_finish=idx[target]+1
    # Anchor total float to own dependency-only completion; separately show deadline slack.
    ls={};lf={};target_ls={};target_lf={}
    for tid in reversed(order):
        lf[tid]=min([ls[n] for n in successors[tid]] or [finish])
        ls[tid]=lf[tid]-by[tid]['effort']
        target_lf[tid]=min([target_ls[n] for n in successors[tid]] or [target_finish])
        target_ls[tid]=target_lf[tid]-by[tid]['effort']
    critical=[tid for tid in order if ls[tid]==es[tid]]
    end=max(ef,key=lambda key:(ef[key],key));chain=[end]
    # Tight critical chain ending at dependency-only forecast, excluding artificial sprint gaps.
    cur=end
    while True:
        candidates=[d for d in by[cur]['deps'] if ef[d]==es[cur] and ls[d]==es[d]]
        if not candidates:break
        cur=sorted(candidates)[0];chain.append(cur)
    chain.reverse()
    return {'forecast':calendar[finish-1],'critical_ids':critical,'tight_critical_chain':chain,
      'target_variance_business_days':finish-target_finish,
      'tasks':{tid:{'earliest_start':calendar[es[tid]],'earliest_finish':calendar[ef[tid]-1],
          'float_days':ls[tid]-es[tid],'deadline_float_days':target_ls[tid]-es[tid]} for tid in order}}

def schedule(config,change=False):
    plan,tasks,sprints=setup(config,change);order=topo(tasks)
    by={t['id']:t for t in tasks};calendar=dates(plan['start']);idx={d:i for i,d in enumerate(calendar)}
    slots=defaultdict(int);assign={};done=set()
    def allocate(task):
        earliest=max([idx[sprints[task['sprint']]['start']]]+[assign[d]['end_index'] for d in task['deps']])
        available=[];role=task['role'];capacity=plan['roles'][role]
        for i in range(earliest,len(calendar)):
            d=calendar[i]
            if d in capacity['unavailable'] or slots[(role,d)]>=capacity['units_per_day']:continue
            available.append(i)
            if len(available)==task['effort']:return available
        raise ValueError('Forecast horizon exhausted')
    while len(done)<len(tasks):
        ready=[tid for tid in order if tid not in done and set(by[tid]['deps'])<=done]
        candidates=[(allocate(by[tid]),tid) for tid in ready]
        # Earliest feasible first, then sprint/task order for stable tie-breaking.
        chosen,tid=min(candidates,key=lambda item:(item[0][0],by[item[1]]['sprint'],item[1]))
        t=by[tid];workdays=[calendar[i] for i in chosen]
        for d in workdays:slots[(t['role'],d)]+=1
        assign[tid]={**t,'planned_start':workdays[0],'planned_finish':workdays[-1],
                 'workdays':workdays,'end_index':chosen[-1]+1}
        done.add(tid)
    cpm=dependency_cpm(tasks,sprints,calendar,plan['target_release'])
    forecast=assign['D28']['planned_finish'];target=plan['target_release'];variance=idx[forecast]-idx[target]
    output=[]
    windows=list(plan['sprints'])
    if variance>0:
        windows.append({'id':'OVERFLOW','name':'Uncommitted forecast beyond S3','start':calendar[idx[target]+1],'end':forecast})
    for window in windows:
        days=[d for d in calendar if window['start']<=d<=window['end']]
        for role,cap in plan['roles'].items():
            capacity=sum(cap['units_per_day'] for d in days if d not in cap['unavailable'])
            demand=sum(t['effort'] for t in tasks if t['sprint']==window['id'] and t['role']==role)
            scheduled=sum(slots[(role,d)] for d in days)
            targeted_in_window=sum(1 for r in assign.values() if r['role']==role and r['sprint']==window['id'] for d in r['workdays'] if d in days)
            output.append({'sprint':window['id'],'role':role,'capacity_pd':capacity,'targeted_effort_pd':demand,
              'scheduled_pd':scheduled,'targeted_effort_in_window_pd':targeted_in_window,
              'inbound_other_sprints_pd':scheduled-targeted_in_window,
              'unallocated_capacity_pd':capacity-scheduled,
              'target_demand_overage_pd':max(0,demand-capacity),'spillover_outside_target_pd':demand-targeted_in_window})
    milestones=[{**m,'forecast':assign[m['task']]['planned_finish'],'variance_business_days':idx[assign[m['task']]['planned_finish']]-idx[m['target']]} for m in plan['milestones']]
    rows=[]
    for tid in order:
        r=assign[tid].copy();r.pop('end_index')
        r.update(cpm['tasks'][tid]);r['critical_dependency_only']=tid in cpm['critical_ids']
        r['assigned_sprint']=next((s['id'] for s in windows if s['start']<=r['planned_finish']<=s['end']),'OVERFLOW')
        rows.append(r)
    return {'scenario':'CR-01 proposed change simulation' if change else 'Baseline planned forecast',
      'status':'SIMULATED / UNAPPROVED' if change else 'ILLUSTRATIVE BASELINE / NOT EXECUTED',
      'release_forecast':forecast,'target_release':target,'variance_business_days':variance,
      'total_effort_pd':sum(t['effort'] for t in tasks),'task_count':len(tasks),
      'calendar_windows':windows,'capacity':output,'tasks':rows,'milestones':milestones,
      'dependency_cpm':cpm,'assumptions':plan['unavailability_note'],
      'actual_throughput':None,'actual_completion':None}

def validate(report,config):
    plan,tasks,sprints=setup(config,report['status'].startswith('SIMULATED'))
    expected={t['id']:t for t in tasks};assigned={r['id']:r for r in report['tasks']}
    assert expected.keys()==assigned.keys()
    usage=defaultdict(int)
    for r in report['tasks']:
        assert len(r['workdays'])==r['effort']==expected[r['id']]['effort']
        assert r['planned_start']==min(r['workdays']) and r['planned_finish']==max(r['workdays'])
        assert r['planned_start']>=sprints[r['sprint']]['start']
        for dep in r['deps']:assert assigned[dep]['planned_finish']<r['planned_start'], (dep,r['id'])
        for day in r['workdays']:
            assert dt(day).weekday()<5
            cap=plan['roles'][r['role']]
            assert day not in cap['unavailable']
            usage[(r['role'],day)]+=1
            assert usage[(r['role'],day)]<=cap['units_per_day']
    assert sum(x['scheduled_pd'] for x in report['capacity'])==report['total_effort_pd']==sum(len(r['workdays']) for r in report['tasks'])
    for line in report['capacity']:
        assert line['scheduled_pd']<=line['capacity_pd']
        assert line['unallocated_capacity_pd']==line['capacity_pd']-line['scheduled_pd']
        assert line['target_demand_overage_pd']==max(0,line['targeted_effort_pd']-line['capacity_pd'])
        assert line['targeted_effort_in_window_pd']+line['inbound_other_sprints_pd']==line['scheduled_pd']
        assert line['targeted_effort_in_window_pd']+line['spillover_outside_target_pd']==line['targeted_effort_pd']
    assert report['release_forecast']==assigned['D28']['planned_finish']
    assert all(m['forecast']==assigned[m['task']]['planned_finish'] for m in report['milestones'])
    assert report['actual_completion'] is None and report['actual_throughput'] is None
    return True

def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader()
        for row in rows:writer.writerow({k:'; '.join(map(str,v)) if isinstance(v,list) else v for k,v in row.items()})
def read_csv(name):
    with (ROOT/'data'/name).open(encoding='utf-8') as f:return list(csv.DictReader(f))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',default='output');args=parser.parse_args()
    cfg=json.loads((ROOT/'data/plan.json').read_text());out=(ROOT/args.out).resolve();out.mkdir(parents=True,exist_ok=True)
    baseline=schedule(cfg);change=schedule(cfg,True);validate(baseline,cfg);validate(change,cfg)
    result={'project':cfg['project'],'provenance':cfg['provenance'],'calendar':cfg['calendar'],'baseline':baseline,'change':change,
           'change_request':cfg['change'],'raid':read_csv('raid.csv'),'readiness':read_csv('readiness.csv'),'decisions':read_csv('decisions.csv')}
    (out/'forecast.json').write_text(json.dumps(result,indent=2)+'\n')
    for key,report in [('baseline',baseline),('change',change)]:
        for name in ['tasks','capacity','milestones']:write_csv(out/f'{key}-{name}.csv',report[name])
    # small change-impact table compares actual computed baseline and simulated forecast.
    old={t['id']:t for t in baseline['tasks']}
    impact=[{'id':r['id'],'title':r['title'],'baseline_finish':old[r['id']]['planned_finish'] if r['id'] in old else '',
       'simulated_finish':r['planned_finish'],'status':'Added scope' if r['id'] not in old else 'Forecast shifted' if r['planned_finish']!=old[r['id']]['planned_finish'] else 'Unchanged'}
       for r in change['tasks']]
    write_csv(out/'change-impact.csv',impact)
    print(json.dumps({k:{'tasks':v['task_count'],'effort_pd':v['total_effort_pd'],'release_forecast':v['release_forecast'],
                         'variance_business_days':v['variance_business_days'],'critical_chain':v['dependency_cpm']['tight_critical_chain']}
                     for k,v in [('baseline',baseline),('change',change)]},indent=2))
    from dashboard import render
    render(result,out)
if __name__=='__main__':main()
