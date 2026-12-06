"""Tables, confusion matrices, paired case bootstrap and deterministic case studies."""
import csv
import html
from collections import defaultdict
from pathlib import Path
import statistics
import numpy as np
from sklearn.metrics import f1_score,classification_report
from iov.schemas import LABELS,group
from .common import write,now,ROOT,read
from .learning import classification_metrics

def case_key(row):
    """A selected sample under one evidence condition; repeats are not new cases."""
    ref = row['reference']
    if 'split' in ref and 'index' in ref:
        return (ref['split'], ref['index'], row.get('condition', 'full'))
    # Lightweight in-memory traces may precede experiment reference annotation.
    if row.get('case_id'):
        return ('case_id', row['case_id'], row.get('condition', 'full'))
    raise ValueError('A comparison trace needs a selected split/index or case_id')


def scored_prediction(row):
    """A failed execution cannot receive credit for a leftover proposal/diagnosis."""
    value = row.get('diagnosis')
    return value if row.get('execution_status') == 'ok' and value in LABELS else 'execution_failed'


def scored_grouped_prediction(row):
    if row.get('execution_status') != 'ok': return 'execution_failed'
    if row.get('system') == 'threshold':
        value = row.get('grouped_diagnosis')
        return value if value in {'benign', 'malicious', 'insufficient_evidence'} else 'execution_failed'
    value = scored_prediction(row)
    return group(value) if value in LABELS else 'execution_failed'


def validate_comparison_rows(rows):
    """Reject duplicated jobs, inconsistent references and incomplete seed panels.

    Deterministic systems may use one seed while LLM systems use three. Within
    each system/condition, every selected case must have the same seed panel.
    Missing scheduled cases cannot be inferred here; runners validate their job
    plan and report generation checks saved plans separately.
    """
    seen, truth, sessions, panels = set(), {}, {}, defaultdict(lambda: defaultdict(set))
    for r in rows:
        key = case_key(r); identity = (r['system'], key, r['seed'])
        if identity in seen:
            raise ValueError(f'Duplicate trace for system/case/seed: {identity}')
        seen.add(identity)
        label = r['reference']['label']
        if label not in LABELS:
            raise ValueError(f'Unknown reference label for {key}: {label}')
        if key in truth and truth[key] != label:
            raise ValueError(f'Conflicting reference labels for {key}')
        truth[key] = label
        session = r['reference'].get('session') or key
        if key in sessions and sessions[key] != session:
            raise ValueError(f'Conflicting reference sessions for {key}')
        sessions[key] = session
        panels[(r['system'], key[2])][key].add(r['seed'])
    for (system, condition), cases in panels.items():
        expected = set().union(*cases.values())
        if any(seeds != expected for seeds in cases.values()):
            raise ValueError(f'Incomplete seed panel for {system}/{condition}; preserve or finish the original run before reporting')
    return rows

def metrics(rows):
    if not rows: raise ValueError('No traces to score')
    target=[r['reference']['label'] for r in rows]
    pred=[scored_prediction(r) for r in rows]
    binary=all(r['system']=='threshold' for r in rows)
    m=classification_metrics(target,pred)
    m['six_class_accuracy']=sum(t==p for t,p in zip(target,pred))/len(rows)
    gt=[group(t) for t in target]
    gp=[scored_grouped_prediction(r) for r in rows]
    gp=[p or 'execution_failed' for p in gp]
    if binary:
        m['six_class_macro_f1']=None;m['six_class_accuracy']=None;m['per_class']=None;m['confusion_matrix']=None;m['quality_on_valid_outputs']=None
    m['grouped_macro_f1']=f1_score(gt,gp,labels=['benign','malicious','insufficient_evidence'],average='macro',zero_division=0)
    m['grouped_accuracy']=sum(t==p for t,p in zip(gt,gp))/len(rows)
    m['grouped_per_class']=classification_report(gt,gp,labels=['benign','malicious','insufficient_evidence'],output_dict=True,zero_division=0)
    m['grouped_row_labels']=['benign','malicious','insufficient_evidence']
    m['grouped_column_labels']=m['grouped_row_labels']+['execution_failed']
    m['grouped_confusion_matrix']=[[sum(t==a and p==b for t,p in zip(gt,gp)) for b in m['grouped_column_labels']] for a in m['grouped_row_labels']]
    benign=gt.count('benign');attack=gt.count('malicious')
    fp=sum(a=='benign' and b=='malicious' for a,b in zip(gt,gp));tp=sum(a=='malicious' and b=='malicious' for a,b in zip(gt,gp))
    m['false_accusations']={'numerator':fp,'denominator':benign,'rate':fp/benign if benign else None}
    m['malicious_detection']={'numerator':tp,'denominator':attack,'recall':tp/attack if attack else None}
    m['coverage']=sum(p in {'benign','malicious'} for p in gp)/len(gp)
    m['uncertain_fraction']=gp.count('insufficient_evidence')/len(gp)
    decided=[i for i,p in enumerate(gp) if p in {'benign','malicious'}]
    m['quality_on_decided_cases']={'n':len(decided),
        'grouped_accuracy':sum(gt[i]==gp[i] for i in decided)/len(decided) if decided else None,
        'grouped_macro_f1':f1_score([gt[i] for i in decided],[gp[i] for i in decided],labels=['benign','malicious','insufficient_evidence'],average='macro',zero_division=0) if decided else None,
        'six_class_macro_f1':f1_score([target[i] for i in decided],[pred[i] for i in decided],labels=LABELS,average='macro',zero_division=0) if decided and not binary else None,
        'definition':'Conditional on a substantive prediction; six/grouped fixed label sets retained, including the abstention reference class. Interpret alongside coverage.'}
    m['model_api_cost_usd']=0
    m['failure_rate']=gp.count('execution_failed')/len(rows)
    m['runs']=len(rows)
    m['failed_runs']=gp.count('execution_failed')
    m['distinct_cases']=len({(r['reference']['split'],r['reference']['index']) for r in rows})
    for key in ['runtime_seconds','model_calls','tool_calls','input_tokens','output_tokens','repairs']:
        values=[r.get(key,0) for r in rows];m[key]={'total':sum(values),'mean':statistics.mean(values),'p95':float(np.percentile(values,95))}
    m['recheck_fraction']=sum(r.get('recheck_used',False) for r in rows)/len(rows)
    by_seed=defaultdict(list)
    for r in rows:by_seed[r['seed']].append(r)
    scores=[f1_score([r['reference']['label'] for r in rs],[scored_prediction(r) for r in rs],labels=LABELS,average='macro',zero_division=0) for rs in by_seed.values()]
    m['seed_macro_f1']={'scores':dict(zip(map(str,by_seed),scores)),'mean':statistics.mean(scores),'sample_sd':statistics.stdev(scores) if len(scores)>1 else None} if not binary else None
    return m

def paired_bootstrap(rows,a,b,repetitions=1000):
    """Paired case bootstrap; each case has equal weight after averaging seeds."""
    if 'threshold' in {a,b}: return None  # Binary rule has no six-class prediction.
    rows=[r for r in rows if r['system'] in {a,b}]
    validate_comparison_rows(rows)
    if len({r.get('condition','full') for r in rows})>1:
        raise ValueError('Compare evidence conditions separately')
    if repetitions < 100: raise ValueError('Use at least 100 bootstrap repetitions')
    def matrices(system):
        result={}
        for r in rows:
            if r['system']!=system:continue
            key=case_key(r);matrix=result.setdefault(key,np.zeros((6,7),dtype=float))
            truth=LABELS.index(r['reference']['label']);prediction=scored_prediction(r)
            matrix[truth,LABELS.index(prediction) if prediction in LABELS else 6]+=1
        for key,matrix in result.items(): result[key]=matrix/matrix.sum()
        return result
    aa,bb=matrices(a),matrices(b);keys=sorted(set(aa)&set(bb))
    if not keys:return None
    session_for={case_key(r):r['reference'].get('session') or case_key(r) for r in rows}
    clusters=defaultdict(list)
    for key in keys:clusters[session_for[key]].append(key)
    A=np.stack([sum((aa[k] for k in group),start=np.zeros((6,7))) for group in clusters.values()])
    B=np.stack([sum((bb[k] for k in group),start=np.zeros((6,7))) for group in clusters.values()])
    rng=np.random.default_rng(2026)
    def f1(M):
        tp=np.diag(M[:,:6]);den=M.sum(1)+M[:,:6].sum(0)
        return float(np.divide(2*tp,den,out=np.zeros(6),where=den!=0).mean())
    differences=[]
    for _ in range(repetitions):
        ix=rng.integers(0,len(clusters),len(clusters));differences.append(f1(A[ix].sum(0))-f1(B[ix].sum(0)))
    return {'a':a,'b':b,'distinct_cases':len(keys),'distinct_sessions':len(clusters),
            'bootstrap_unit':'session' if len(clusters)<len(keys) else 'case (one per session)',
            'unmatched_cases_a':len(set(aa)-set(bb)),'unmatched_cases_b':len(set(bb)-set(aa)),
            'macro_f1_difference':f1(A.sum(0))-f1(B.sum(0)),
            'case_bootstrap_95_percentile_interval':np.percentile(differences,[2.5,97.5]).tolist(),
            'replicates':repetitions,'caution':'All cases from a selected session and all their seeds are resampled together. Generator-level dependence remains unknown; not a causal test of multi-agent reasoning.'}

STYLE='''body{font:16px/1.6 system-ui,sans-serif;background:#f3f6f5;color:#18333d;margin:0}main{max-width:1180px;margin:auto;padding:40px 30px}h1{font-size:36px;line-height:1.2}h2{margin-top:40px}small,.muted{color:#526c76}table{width:100%;border-collapse:collapse;background:white;margin:20px 0}th,td{text-align:left;padding:12px;border-bottom:1px solid #dbe5e5}th{background:#e7efee}section,.card{background:white;padding:22px;border:1px solid #dbe5e5;border-radius:10px;margin:18px 0}img{max-width:100%}code,pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#007f8b}.badge{font-size:12px;letter-spacing:1px;font-weight:700;color:#007f8b}.warn{background:#fff5db;padding:18px;border-left:4px solid #c08725}'''

def report(rows,folder,scope,expected=None):
    # Notebook backends may be unavailable inside the isolated subprocess venv.
    import os
    os.environ['MPLBACKEND']='Agg'
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    if not rows:raise ValueError('No traces to report')
    validate_comparison_rows(rows)
    groups=defaultdict(list)
    for r in rows:groups[(r['system'],r['condition'])].append(r)
    summary={s+'|'+c:metrics(rs) for (s,c),rs in sorted(groups.items())}
    full=[r for r in rows if r['condition']=='full']
    paired=[x for a,b in [('collaborative','single'),('collaborative','no_recheck'),('collaborative','telemetry'),('adapted','unadapted')]
            if (x:=paired_bootstrap(full,a,b)) is not None]
    result={'scope':scope,'created_at':now(),'expected':expected,'completed':len(rows),'complete':expected is None or expected==len(rows),'metrics':summary,'paired_comparisons':paired}
    write(folder/'metrics.json',result)
    fields=['split','index','sample_id','session','system','seed','condition','reference','prediction','grouped_prediction','status','runtime_seconds','model_calls','tool_calls','input_tokens','output_tokens','recheck_used','error']
    with (folder/'predictions.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for r in sorted(rows,key=lambda r:(r['reference']['split'],r['reference']['index'],r['system'],r['seed'],r['condition'])):
            ref=r['reference'];writer.writerow({'split':ref['split'],'index':ref['index'],'sample_id':ref['sample_id'],'session':ref['session'],
                'system':r['system'],'seed':r['seed'],'condition':r['condition'],'reference':ref['label'],'prediction':r.get('diagnosis'),
                'grouped_prediction':r.get('grouped_diagnosis'),'status':r['execution_status'],**{k:r.get(k,0) for k in ['runtime_seconds','model_calls','tool_calls','input_tokens','output_tokens','recheck_used','error']}})
    E=html.escape
    def fmt(x):return '—' if x is None else f'{x:.3f}'
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RELAY experiment report</title><style>'+STYLE+'</style><main>',
        '<div class="badge">RELAY / EVIDENCE LAB</div><h1>'+E(scope)+'</h1>',
        f'<p>{len(rows)} completed traces. Failed executions remain in all scheduled-run denominators. Repeats share cases and are not independent samples.</p>',
        '<div class="warn">Synthetic dataset: results measure agreement with its supplied labels. They do not establish real-world attack detection or causal proof of malicious intent. The hybrid’s class comes from a supervised diagnostic component; agents control evidence inspection.</div>',
        '<h2>Performance and cost</h2><table><tr><th>System / condition</th><th>Cases / runs</th><th>6-class F1</th><th>Grouped F1</th><th>Attack recall</th><th>False accusations</th><th>Coverage</th><th>Failed</th><th>Mean seconds</th></tr>']
    for key,m in summary.items():
        fp=m['false_accusations'];tp=m['malicious_detection']
        parts.append(f'<tr><td>{E(key)}</td><td>{m["distinct_cases"]} / {m["n"]}</td><td>{fmt(m["six_class_macro_f1"])}</td><td>{fmt(m["grouped_macro_f1"])}</td><td>{tp["numerator"]}/{tp["denominator"]}</td><td>{fp["numerator"]}/{fp["denominator"]}</td><td>{fmt(m["coverage"])}</td><td>{fmt(m["failure_rate"])}</td><td>{m["runtime_seconds"]["mean"]:.2f}</td></tr>')
    parts.append('</table><p>The threshold rule predicts grouped labels only; six-class F1 is deliberately omitted. Coverage is the fraction of all scheduled runs giving a substantive benign or malicious decision; uncertainty and execution failure are separate.</p>')
    parts.append('<h2>Repeated runs and paired comparisons</h2><p>JSON includes each seed’s F1 and sample standard deviation. Intervals below resample distinct cases, preserving their paired systems and seeds.</p>')
    parts.append('<pre>'+E(__import__('json').dumps(paired,indent=2))+'</pre>')
    for (system,condition),rs in sorted(groups.items()):
        if condition!='full':continue
        m=summary[system+'|'+condition];binary=system=='threshold'
        matrix=m['grouped_confusion_matrix'] if binary else m['confusion_matrix']
        short=['Normal','Link loss','Congestion','Blackhole','Selective','Uncertain'] if not binary else ['Benign','Malicious','Uncertain']
        fig,ax=plt.subplots(figsize=(8.5,5.5));ax.imshow(matrix,cmap='Blues');ax.set_xticks(range(len(short)+1),short+['Failed'],rotation=35,ha='right');ax.set_yticks(range(len(short)),short)
        ax.set_xlabel('Predicted');ax.set_ylabel('Reference');ax.set_title(system+' — all repeats')
        for i,row in enumerate(matrix):
            for j,value in enumerate(row):ax.text(j,i,str(value),ha='center',va='center',color='#15343e')
        fig.tight_layout();fig.savefig(folder/(system+'_confusion.png'),dpi=160);plt.close(fig)
        parts.append('<h2>'+E(system)+'</h2><img src="'+system+'_confusion.png" alt="Confusion matrix">')
        per=m['grouped_per_class'] if binary else m['per_class'];labels=m['grouped_row_labels'] if binary else LABELS
        parts.append('<table><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1</th><th>Support</th></tr>')
        for label in labels:
            q=per[label];parts.append(f'<tr><td>{E(label)}</td><td>{q["precision"]:.3f}</td><td>{q["recall"]:.3f}</td><td>{q["f1-score"]:.3f}</td><td>{int(q["support"])}</td></tr>')
        parts.append('</table>')
    # Each split is its own domain-shift result, not hidden inside one easy-weighted mean.
    bysplit={}
    for split in sorted({r['reference']['split'] for r in full}):
        bysplit[split]={s:metrics([r for r in full if r['reference']['split']==split and r['system']==s]) for s in sorted({r['system'] for r in full}) if any(r['reference']['split']==split and r['system']==s for r in full)}
    write(folder/'per_split_metrics.json',bysplit)
    parts.append('<h2>Case studies</h2><p>Deterministic selection: first matching collaborative trace by split/index/seed. These examples illustrate behavior; they do not replace the aggregate results.</p>')
    ordered=sorted([r for r in full if r['system']=='collaborative'],key=lambda r:(r['reference']['split'],r['reference']['index'],r['seed']))
    criteria=[('Correct malicious diagnosis',lambda r:r['reference']['label'].startswith('malicious_') and r.get('diagnosis')==r['reference']['label']),
              ('Benign reference',lambda r:r['reference']['label'].startswith('honest_')),
              ('Incorrect or uncertain',lambda r:r.get('diagnosis')!=r['reference']['label'] or r.get('diagnosis')==LABELS[-1])]
    selected=[]
    for title,fn in criteria:
        case=next((r for r in ordered if fn(r)),None)
        if not case:parts.append('<p>'+E(title)+': no matching trace in this evaluated subset.</p>');continue
        selected.append(case);parts.append('<section><h3>'+E(title)+'</h3><p>'+E(case['reference']['sample_id'])+' · prediction '+E(str(case.get('diagnosis')))+' · reference '+E(case['reference']['label'])+'</p>')
        parts.extend('<p>'+E(f['text'])+'</p>' for f in case.get('facts',[]))
        parts.append('<details><summary>Full auditable trace (interpretations are model-generated)</summary><pre>'+E(__import__('json').dumps(case,indent=2))+'</pre></details></section>')
    write(folder/'case_studies.json',selected)
    parts.append('<h2>Files for your report</h2><p><a href="predictions.csv">Every prediction and failure</a> · <a href="metrics.json">Metrics and uncertainty</a> · <a href="per_split_metrics.json">Separate test-domain results</a> · <a href="case_studies.json">Case traces</a></p><p>Mean/p95 time includes model loading and queueing under the recorded worker configuration. A100 timings are not laptop timings. A laptop deployment check is a separate measurement.</p></main></html>')
    (folder/'report.html').write_text(''.join(parts),encoding='utf-8')
    return result
