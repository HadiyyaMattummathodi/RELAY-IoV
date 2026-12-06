"""Validation first, immutable final protocol, exact resume, all failures retained."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import shutil
import time
import re
from iov.data import load_dataset,masked
from iov.schemas import LABELS
from iov.locking import exclusive
from .common import ROOT,read,write,digest,file_hash,code_hash,environment,now
from .data import prepare,check_data_plan,development
from .learning import DiagnosticTool,classification_metrics
from .client import Client
from .workflow import Runner

AGENT_SYSTEMS=['single','collaborative','no_recheck']
BASELINES=['threshold','telemetry','telemetry_detail','unadapted','adapted']

def config():return read(ROOT/'config.json')

def identity(cfg):
    client=Client(cfg)
    return {'base':client.identity(),'adapted':client.identity(cfg['ft_model']),
            'code':code_hash(),'learned_artifact':file_hash(ROOT/'artifacts/learned/manifest.json')}

def validate_run_options(cfg, workers=1, seeds=None, tag=None):
    """Validate before any model request or output write; return distinct selected seeds."""
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError('workers must be a positive integer')
    configured = cfg.get('seeds')
    if not isinstance(configured, list) or not configured or any(isinstance(s, bool) or not isinstance(s, int) for s in configured):
        raise ValueError('config.seeds must be a nonempty list of integers')
    if len(set(configured)) != len(configured):
        raise ValueError('config.seeds must be distinct; duplicates are not repeated independent trials')
    if seeds is not None and (isinstance(seeds, bool) or not isinstance(seeds, int) or not 1 <= seeds <= len(configured)):
        raise ValueError(f'seeds must be between 1 and {len(configured)} (the configured seed count)')
    if tag is not None and (not isinstance(tag, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', tag)):
        raise ValueError('tag must be 1–80 letters, digits, underscores, dots or hyphens, starting with a letter or digit')
    return configured[:seeds] if seeds is not None else list(configured)


def evaluation_identity(cfg, backend, use_llm):
    """Freeze actual required models, learned weights and runtime, not merely their names."""
    from .common import verify_artifact
    learned = ROOT / 'artifacts/learned'
    verify_artifact(learned)
    result = {'learned_artifact': file_hash(learned / 'manifest.json'), 'environment': environment()}
    if not use_llm and backend != 'telemetry':
        raise ValueError('Offline evaluation requires the telemetry backend; adapted classification requires Ollama')
    if use_llm:
        client = Client(cfg)
        result['base_model'] = client.identity()
        if not result['base_model'].get('digest'):
            raise ValueError('Ollama did not supply the base model digest; evaluation identity cannot be frozen')
        if backend == 'adapted':
            result['adapted_model'] = client.identity(cfg['ft_model'])
            if not result['adapted_model'].get('digest'):
                raise ValueError('Ollama did not supply the adapted model digest; evaluation identity cannot be frozen')
    return result


def guarded_plan(folder,value,name='plan.json'):
    folder=Path(folder);file=folder/name
    if Path(name).name != name or name in {'', '.', '..'}:
        raise ValueError('Plan name must be a filename')
    # The check and creation are one transaction, including competing processes.
    with exclusive(folder / (name + '.lock')):
        if file.exists():
            if read(file)!=value:raise ValueError('Cannot mix runs with changed source, data, model, settings or hardware: '+str(file))
        else:write(file,value)
    return digest(value)

def persist_file(path,persist):
    if persist:
        dest=Path(persist)/path.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True)
        tmp=dest.with_name(dest.name+'.tmp');shutil.copy2(path,tmp);tmp.replace(dest)

def execute_jobs(jobs,folder,cfg,backend='telemetry',workers=1,persist=None,context=None):
    """Run each scheduled identity exactly once; labels join only AFTER inference.

    Existing failures are retained. Changed inputs, targets, settings or cache bytes
    cannot silently reuse results. The lock covers the resume scan as well as writes.
    """
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError('workers must be a positive integer')
    jobs = list(jobs)
    identifiers = [tuple(job[2:]) for job in jobs]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError('Duplicate scheduled job (split, index, system, seed, condition)')
    folder=Path(folder)
    context=context or digest({'config':cfg,'backend':backend,'code':code_hash()})
    def reference(job):
        c,t,split,index,system,seed,condition=job
        return {'label':t.label,'sample_id':t.sample_id,'session':t.session,'split':split,'index':index}
    def input_hash(job):
        c=job[0]
        return digest({'case_id':c.case_id, 'window':c.window, 'sources':c.sources,
                       'warnings':list(c.warnings), 'condition':job[6]})
    with exclusive(folder.parent/(folder.name+'.lock')):
        folder.mkdir(parents=True,exist_ok=True)
        done=[];pending=[]
        for job in jobs:
            c,t,split,index,system,seed,condition=job
            key=digest([context,split,index,system,seed,condition])[:24];file=folder/(key+'.json')
            if file.exists():
                trace=read(file)
                if trace.get('context')!=context or trace.get('job')!=[split,index,system,seed,condition]:
                    raise ValueError('Cached trace identity mismatch')
                if trace.get('trace_sha256')!=digest({k:v for k,v in trace.items() if k!='trace_sha256'}):
                    raise ValueError('Cached trace checksum mismatch')
                if trace.get('reference') != reference(job):
                    raise ValueError('Cached trace reference changed')
                if 'input_sha256' in trace:
                    if trace['input_sha256'] != input_hash(job): raise ValueError('Cached trace input changed')
                elif trace.get('case_id') != c.case_id:
                    raise ValueError('Cached trace case changed')
                if (trace.get('system'),trace.get('seed'),trace.get('condition')) != (system,seed,condition):
                    raise ValueError('Cached trace result identity mismatch')
                done.append(trace)
            else:pending.append((job,file))
        started=time.perf_counter();completed=0
        try: display=folder.relative_to(ROOT)
        except ValueError: display=folder
        print(f'{display}: {len(done)} saved, {len(pending)} remaining.',flush=True)
        tool=DiagnosticTool() if pending else None
        def work(item):
            job,file=item;c,t,split,index,system,seed,condition=job
            runner=Runner(cfg,tool,Client(cfg),backend)
            trace=runner.run(masked(c,condition),system,seed)
            if (trace.get('system'),trace.get('seed'),trace.get('condition')) != (system,seed,condition):
                raise ValueError('Workflow returned a different job identity')
            trace.update(context=context,job=[split,index,system,seed,condition],
                         reference=reference(job),input_sha256=input_hash(job))
            trace['trace_sha256']=digest(trace);write(file,trace);persist_file(file,persist)
            return trace
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures=[pool.submit(work,item) for item in pending]
            try:
                for future in as_completed(futures):
                    trace=future.result();done.append(trace);completed+=1
                    if completed%10==0 or completed==len(pending):
                        rate=completed/(time.perf_counter()-started)
                        print(f'  {len(done)}/{len(jobs)} complete; about {(len(pending)-completed)/max(rate,1e-9)/60:.1f} min remaining at current throughput.',flush=True)
            except BaseException:
                for future in futures:future.cancel()
                raise
        if len(done) != len(jobs) or len({tuple(t['job']) for t in done}) != len(jobs):
            raise RuntimeError('Evaluation completeness check failed: every scheduled job must have one trace')
        # Deterministic ordering makes summaries reproducible after an interrupted run.
        by_job={tuple(t['job']):t for t in done}
        return [by_job[identity] for identity in identifiers]

def validation(workers=1,persist=None):
    cfg=config();ident=identity(cfg);Client(cfg).probe()
    _,_,cases,targets,counts=development();folder=ROOT/'runs/validation'
    protocol={'stage':'quantized_validation','config':cfg,'identity':ident,'data':counts,'workers':workers}
    ctx=guarded_plan(folder,protocol);persist_file(folder/'plan.json',persist)
    jobs=[(c,t,'medium_validation_sft.jsonl',i,system,2026,'full') for i,(c,t) in enumerate(zip(cases,targets)) for system in ['adapted','unadapted']]
    traces=execute_jobs(jobs,folder/'traces',cfg,workers=workers,persist=persist,context=ctx)
    # Validate the detailed adapted prompt too: agent rechecks use this exact representation.
    detail_folder=folder/'adapted_detail';detail_folder.mkdir(exist_ok=True)
    client=Client(cfg);detail=[]
    def detail_one(i):
        f=detail_folder/(f'{i:04d}.json')
        if f.exists():
            r=read(f)
            if r.get('context')!=ctx:raise ValueError('Detailed validation context changed')
            if r.get('trace_sha256')!=digest({k:v for k,v in r.items() if k!='trace_sha256'}):raise ValueError('Detailed validation trace checksum mismatch')
            return r
        try:r,u=Client(cfg).classify(cases[i],True,True)
        except Exception as exc:r={'diagnosis':None,'error':str(exc)};u={}
        r={'context':ctx,'index':i,'prediction':r.get('diagnosis') or 'execution_failed','reference':targets[i].label,'usage':u,'result':r}
        r['trace_sha256']=digest(r)
        write(f,r);persist_file(f,persist);return r
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n,r in enumerate(pool.map(detail_one,range(len(cases))),1):
            detail.append(r)
            if n%100==0:print(f'Adapted detail validation: {n}/{len(cases)}',flush=True)
    results={s:classification_metrics([t['reference']['label'] for t in traces if t['system']==s],
                                     [t['diagnosis'] or 'execution_failed' for t in traces if t['system']==s]) for s in ['adapted','unadapted']}
    results['adapted_detail']=classification_metrics([r['reference'] for r in detail],[r['prediction'] for r in detail])
    learned=read(ROOT/'artifacts/learned/selection.json')
    for view in ['summary','detail']:results['telemetry_'+view]=learned[view]['metrics']
    ft=results['adapted'];ftd=results['adapted_detail'];baseline=results['telemetry_summary']
    eligible=all(m['failure_rate']<=.005 and m['false_accusations']['rate']<=.05 for m in [ft,ftd])
    # Do not replace a fast, strong component for a tiny apparent validation improvement.
    backend='adapted' if eligible and ft['six_class_macro_f1']>=baseline['six_class_macro_f1']+.005 and ftd['six_class_macro_f1']>=results['telemetry_detail']['six_class_macro_f1']-.005 else 'telemetry'
    policy={'backend':backend,'rule':'Adapted must beat summary telemetry macro F1 by >=0.005; detail must be within 0.005; both FPR<=0.05 and failures<=0.005.',
            'validation_context':ctx,'results':results,'identity':ident,'created_at':now(),
            'interpretation':'Validation-selected hybrid. Training labels fit components; no reference label reaches live agents.'}
    bf16=ROOT/'artifacts/sft/best_bf16_validation.json'
    if bf16.exists():
        b=read(bf16)['metrics'];policy['quantization_check']={v:{'bf16_macro_f1':b[v]['six_class_macro_f1'],
           'q4_macro_f1':results['adapted' if v=='summary' else 'adapted_detail']['six_class_macro_f1'],
           'difference':results['adapted' if v=='summary' else 'adapted_detail']['six_class_macro_f1']-b[v]['six_class_macro_f1']} for v in ['summary','detail']}
    policy_path=ROOT/'artifacts/policy.json'
    if policy_path.exists():
        existing=read(policy_path)
        if {k:v for k,v in existing.items() if k!='created_at'}!={k:v for k,v in policy.items() if k!='created_at'}:raise ValueError('Cannot change an existing validation policy; preserve this experiment and use a separate project directory.')
        policy=existing
    else:write(policy_path,policy)
    persist_file(policy_path,persist)
    # Fixed class-balanced validation pilot, explicitly not an estimate of natural prevalence.
    indices=[]
    for label in LABELS:
        group=[i for i,t in enumerate(targets) if t.label==label]
        indices.extend(sorted(group,key=lambda i:digest(['pilot',i]))[:cfg['validation_cases_per_class']])
    pilot_plan={**protocol,'stage':'agent_validation_pilot','policy':digest(policy),'indices':sorted(indices)}
    pilot_ctx=guarded_plan(folder,pilot_plan,'pilot_plan.json');persist_file(folder/'pilot_plan.json',persist)
    jobs=[(cases[i],targets[i],'medium_validation_sft.jsonl',i,s,42,'full') for i in sorted(indices) for s in AGENT_SYSTEMS]
    pilot=execute_jobs(jobs,folder/'pilot',cfg,backend,workers,persist,pilot_ctx)
    failures=sum(t['execution_status']!='ok' for t in pilot)
    per_system={s:classification_metrics([t['reference']['label'] for t in pilot if t['system']==s],
                       [t['diagnosis'] or 'execution_failed' for t in pilot if t['system']==s]) for s in AGENT_SYSTEMS}
    seconds=sum(t['runtime_seconds'] for t in pilot)/max(len(pilot),1)
    gate={'passed':failures/len(pilot)<=.02 and per_system['collaborative']['six_class_macro_f1']>=.75,
          'failures':failures,'n':len(pilot),'per_system':per_system,'mean_case_seconds':seconds,
          'scope':'Small class-balanced validation pilot; validates execution and checks for gross regressions, not final performance.',
          'policy_sha256':file_hash(policy_path),'pilot_context':pilot_ctx}
    write(folder/'gate.json',gate);persist_file(folder/'gate.json',persist)
    from .report import report
    report(pilot,folder/'pilot_report',scope='VALIDATION PILOT — not final results')
    print(f'Backend selected: {backend}. Pilot gate: {"PASS" if gate["passed"] else "STOP"}.',flush=True)
    if not gate['passed']:raise RuntimeError('Validation gate did not pass. Final test remains unopened. Inspect runs/validation/pilot_report/report.html and failure traces; do not repeatedly tune on final tests.')
    return gate

def final(workers=1,persist=None):
    cfg=config();plan=prepare(per_split=cfg['cases_per_split']);check_data_plan(plan)
    policy=read(ROOT/'artifacts/policy.json');gate=read(ROOT/'runs/validation/gate.json')
    if not gate['passed'] or gate['policy_sha256']!=file_hash(ROOT/'artifacts/policy.json'):raise ValueError('A passing current validation gate is required')
    ident=identity(cfg)
    if ident!=policy['identity']:raise ValueError('Model/code identity changed after validation. Preserve prior experiment; do not combine incompatible results.')
    folder=ROOT/'runs/final'
    frozen={'schema_version':2,'config':cfg,'data_plan':plan,'policy_sha256':file_hash(ROOT/'artifacts/policy.json'),
        'identity':ident,'environment':environment(),'workers':workers,'systems':BASELINES+AGENT_SYSTEMS,
        'seeds':cfg['seeds'],'unit_of_analysis':'Distinct case; repeated stochastic runs are clustered by case.'}
    ctx=guarded_plan(folder,frozen,'frozen_plan.json');persist_file(folder/'frozen_plan.json',persist)
    jobs=[]
    for name,spec in plan['splits'].items():
        cases,targets=load_dataset(ROOT/'monitoring-dataset'/name)
        for i in spec['indices']:
            for system in BASELINES+AGENT_SYSTEMS:
                seeds=cfg['seeds'] if system in AGENT_SYSTEMS else [2026]
                jobs.extend((cases[i],targets[i],name,i,system,seed,'full') for seed in seeds)
        if cfg['run_robustness']:
            for i in spec['indices'][:10]:
                for condition in ['no_external','no_conditions']:
                    for system in ['telemetry','collaborative']:
                        seeds=cfg['seeds'] if system=='collaborative' else [2026]
                        jobs.extend((cases[i],targets[i],name,i,system,seed,condition) for seed in seeds)
    print(f'Frozen final: {sum(len(s["indices"]) for s in plan["splits"].values())} distinct cases; {len(jobs)} scheduled runs. Existing completed traces are reused, including failures.',flush=True)
    traces=execute_jobs(jobs,folder/'traces',cfg,policy['backend'],workers,persist,ctx)
    from .report import report
    report(traces,folder/'report',scope='FROZEN FINAL TEST',expected=len(jobs))
    write(folder/'completed.json',{'context':ctx,'expected':len(jobs),'actual':len(traces),'completed_at':now(),
          'failures':sum(t['execution_status']!='ok' for t in traces)})
    if persist:
        shutil.copytree(folder/'report',Path(persist)/'runs/final/report',dirs_exist_ok=True);persist_file(folder/'completed.json',persist)
    print('Final experiment complete. Open runs/final/report/report.html. Failed executions remain counted.',flush=True)
