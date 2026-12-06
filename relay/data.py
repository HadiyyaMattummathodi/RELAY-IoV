"""Fixed development partitions and fresh test selection, without outcome peeking."""
from collections import Counter
from iov.locking import exclusive
from pathlib import Path
from iov.data import load_dataset
from .common import ROOT, read, write, digest, file_hash, code_hash, now

SPLITS=['medium_test_sft.jsonl','hard_stress_test_sft.jsonl','case_heldout_test_sft.jsonl','easy_test_sft.jsonl']

def development(folder=None):
    folder=Path(folder or ROOT/'monitoring-dataset')
    train,tt=load_dataset(folder/'medium_train_sft.jsonl')
    val,vt=load_dataset(folder/'medium_validation_sft.jsonl')
    val_sessions={t.session for t in vt}
    keep=[i for i,t in enumerate(tt) if t.session not in val_sessions]
    return [train[i] for i in keep],[tt[i] for i in keep],val,vt,{
        'original_training_n':len(train),'training_n':len(keep),'purged_training_n':len(train)-len(keep),
        'validation_n':len(val),'training_sha256':file_hash(folder/'medium_train_sft.jsonl'),
        'validation_sha256':file_hash(folder/'medium_validation_sft.jsonl')}

def prepare(folder=None, per_split=50):
    if isinstance(per_split, bool) or not isinstance(per_split, int) or not 10<=per_split<=200: raise ValueError('Use 10–200 fresh cases per split, chosen before final scoring.')
    folder=Path(folder or ROOT/'monitoring-dataset'); output=ROOT/'artifacts/data_plan.json'
    train,tt,val,vt,counts=development(folder)
    retired=read(ROOT/'provenance/retired_test_indices.json')
    # Selection uses identifiers and telemetry hashes only; labels never rank cases.
    blocked_sessions={t.session for t in tt+vt}
    blocked_hashes={c.case_id for c in train+val}
    loaded={name:load_dataset(folder/name) for name in SPLITS}
    retired_sessions={loaded[name][1][i].session for name,indices in retired.items() for i in indices}
    retired_hashes={loaded[name][0][i].case_id for name,indices in retired.items() for i in indices}
    blocked_sessions.update(retired_sessions);blocked_hashes.update(retired_hashes)
    plan={'schema_version':2,'created_at':now(),'selection_seed':20261123,'per_split':per_split,
          'development':counts,'test_selection':'SHA256 index order; exclude retired cases, development sessions, duplicate sessions and duplicate telemetry',
          'retired_original_test_cases':sum(map(len,retired.values())),'splits':{}}
    selected_sessions=set(); selected_hashes=set()
    for name in SPLITS:
        cases,targets=loaded[name]
        eligible=[i for i in range(len(cases)) if i not in retired[name] and targets[i].session not in blocked_sessions|retired_sessions
                  and cases[i].case_id not in blocked_hashes]
        selected=[]
        for i in sorted(eligible,key=lambda n:digest([name,n,plan['selection_seed']])):
            if targets[i].session in selected_sessions or cases[i].case_id in selected_hashes:continue
            selected.append(i);selected_sessions.add(targets[i].session);selected_hashes.add(cases[i].case_id)
            if len(selected)==per_split:break
        if len(selected)<per_split: raise ValueError('Not enough disjoint fresh cases in '+name)
        plan['splits'][name]={'sha256':file_hash(folder/name),'total':len(cases),'eligible_before_cross_test_dedup':len(eligible),'indices':sorted(selected)}
    with exclusive(output.with_name(output.name + '.lock')):
        if output.exists():
            old=read(output);check_data_plan(old,folder)
            comparable=lambda p:{k:v for k,v in p.items() if k not in {'created_at','plan_id'}}
            if comparable(old)!=comparable(plan): raise ValueError('A different data plan already exists. Preserve it; use a separate project copy for a new experiment.')
            return old
        plan['plan_id']=digest(plan)[:16];write(output,plan);return plan

def check_data_plan(plan,folder=None):
    folder=Path(folder or ROOT/'monitoring-dataset')
    if digest({k:v for k,v in plan.items() if k!='plan_id'})[:16]!=plan['plan_id']:raise ValueError('Data-plan checksum changed')
    for name,spec in plan['splits'].items():
        if file_hash(folder/name)!=spec['sha256']:raise ValueError('Dataset changed: '+name)
