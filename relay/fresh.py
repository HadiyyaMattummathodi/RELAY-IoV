"""Untouched-test evaluation of the v3.1 systems.

Why a second selection: the 200 cases in runs/final were scored (and their results inspected) during v2, so they cannot
serve as an untouched test for v3. This module draws a DISJOINT selection from the same four test files:
  * excludes retired cases, all development sessions/telemetry, the 200 cases of the first plan, duplicate sessions/telemetry
  * ranks candidates by SHA256 of (split, index, seed) - labels are never read during selection
  * writes artifacts/data_plan_fresh.json before anything is scored and refuses to run if it later differs

    python -m relay freshtest --offline                              # deterministic systems only (CPU, minutes)
    python -m relay freshtest --seeds 1 --systems arbitrated arb_single arb_no_recheck --robustness

Pre-registered primary comparison (fixed before scoring; NO tuning is permitted after the results are seen):
  H1  arb_no_agents / arbitrated give fewer false accusations than telemetry on the same cases.
  H2  malicious recall does not fall by more than 5 percentage points relative to telemetry.
  H3  arbitrated and arb_single are not worse than arb_no_agents on macro-F1 (LLM roles do not hurt).
Results that contradict these hypotheses are reported as findings, not repaired.
"""
from collections import defaultdict
from iov.data import load_dataset
from iov.schemas import LABELS
from .common import ROOT, read, write, digest, file_hash, code_hash, now
from .data import SPLITS, development, check_data_plan
from iov.locking import exclusive

SELECTION_SEED = 20261127
PREREGISTERED = {'H1': 'arb_no_agents and arbitrated make fewer false accusations than telemetry on matched cases',
                 'H2': 'malicious recall of arbitrated/arb_no_agents is within 5 percentage points of telemetry',
                 'H3': 'arbitrated and arb_single are not worse than arb_no_agents in macro-F1',
                 'rule': 'No thresholds, prompts or aggregation rules may be changed after these results are inspected.'}
DETERMINISTIC = ['telemetry', 'arb_no_agents']
LLM_SYSTEMS = ['arbitrated', 'arb_no_recheck', 'arb_single']
V2_SYSTEMS = ['single', 'collaborative']
ROBUSTNESS = ['no_external', 'no_conditions']


def prepare_fresh(per_split=50, extra=150, folder=None):
    from pathlib import Path
    if isinstance(per_split, bool) or not isinstance(per_split, int) or per_split < 1:
        raise ValueError('per_split must be a positive integer')
    if isinstance(extra, bool) or not isinstance(extra, int) or extra < 0:
        raise ValueError('extra must be a nonnegative integer')
    folder = Path(folder or ROOT / 'monitoring-dataset'); output = ROOT / 'artifacts/data_plan_fresh.json'
    first = read(ROOT / 'artifacts/data_plan.json'); check_data_plan(first, folder)
    retired = read(ROOT / 'provenance/retired_test_indices.json')
    train, tt, val, vt, counts = development(folder)
    loaded = {name: load_dataset(folder / name) for name in SPLITS}
    used = {name: set(retired[name]) | set(first['splits'][name]['indices']) for name in SPLITS}
    blocked_sessions = {t.session for t in tt + vt}; blocked_hashes = {c.case_id for c in train + val}
    for name in SPLITS:
        blocked_sessions |= {loaded[name][1][i].session for i in used[name]}; blocked_hashes |= {loaded[name][0][i].case_id for i in used[name]}
    plan = {'schema_version': 1, 'created_at': now(), 'selection_seed': SELECTION_SEED, 'per_split_llm': per_split, 'per_split_extra_deterministic': extra,
            'excludes': 'retired cases, the 200 cases of artifacts/data_plan.json, development sessions/telemetry, duplicates; labels never read',
            'preregistered': PREREGISTERED, 'code_at_selection': code_hash(), 'splits': {}}
    picked_sessions, picked_hashes = set(), set()
    for name in SPLITS:
        cases, targets = loaded[name]; chosen = []
        eligible = [i for i in range(len(cases)) if i not in used[name] and targets[i].session not in blocked_sessions and cases[i].case_id not in blocked_hashes]
        for i in sorted(eligible, key=lambda n: digest([name, n, SELECTION_SEED])):
            if targets[i].session in picked_sessions or cases[i].case_id in picked_hashes: continue
            chosen.append(i); picked_sessions.add(targets[i].session); picked_hashes.add(cases[i].case_id)
            if len(chosen) == per_split + extra: break
        if len(chosen) < per_split + extra: raise ValueError(f'Not enough disjoint cases in {name}: {len(chosen)} < {per_split + extra}; lower --extra')
        plan['splits'][name] = {'sha256': file_hash(folder / name), 'total': len(cases), 'eligible': len(eligible),
                                'llm_indices': sorted(chosen[:per_split]), 'extra_indices': sorted(chosen[per_split:])}
    with exclusive(output.with_name(output.name + '.lock')):
        if output.exists():
            old = read(output); check_data_plan(old, folder)
            comparable = lambda p: {k: v for k, v in p.items() if k not in {'created_at', 'plan_id', 'code_at_selection'}}
            if comparable(old) != comparable(plan):
                raise ValueError('A different fresh-test plan already exists; preserve it (use a separate project copy for a new experiment).')
            return old
        # Do not give an already exposed test selection a new creation time or ID.
        prior = [p for p in (ROOT / 'runs').glob('fresh_test_*/plan*.json') if read(p).get('stage') == 'fresh_test']
        if prior:
            raise ValueError('Historical fresh-test runs exist but artifacts/data_plan_fresh.json is missing. Restore that exact original selection file; do not recreate an untouched-test claim.')
        plan['plan_id'] = digest(plan)[:16]; write(output, plan); return plan


def _safe_metrics(rows):
    from .report import metrics
    try: return metrics(rows)
    except Exception as exc: return {'error': str(exc)}


def _brief(m):
    if 'error' in m: return m
    return {k: m[k] for k in ['six_class_macro_f1', 'grouped_macro_f1', 'false_accusations', 'malicious_detection', 'coverage', 'uncertain_fraction',
                              'failure_rate', 'recheck_fraction', 'distinct_cases', 'runtime_seconds', 'model_calls', 'output_tokens']}


def summarize_fresh(traces, plan):
    from .revised import summarize, paired_vs_baseline, collapse_report, rule_effectiveness, recheck_effectiveness
    llm_idx = {(n, i) for n, s in plan['splits'].items() for i in s['llm_indices']}
    extra_idx = {(n, i) for n, s in plan['splits'].items() for i in s['extra_indices']}
    key = lambda t: (t['reference']['split'], t['reference']['index'])
    full = [t for t in traces if t['condition'] == 'full']
    matched = [t for t in full if key(t) in llm_idx]
    expansion = [t for t in full if key(t) in llm_idx | extra_idx and t['system'] in DETERMINISTIC]
    out = {'plan_id': plan.get('plan_id'), 'preregistered': plan['preregistered'], 'matched_sample': {}, 'by_split': {}, 'deterministic_expansion': {}, 'robustness': {}}
    if matched:
        s = summarize(matched, len(matched)); out['matched_sample'] = {'summary': s}
        for name in plan['splits']:
            rows = [t for t in matched if t['reference']['split'] == name]
            out['by_split'][name] = {sysn: _brief(_safe_metrics([t for t in rows if t['system'] == sysn])) for sysn in sorted({t['system'] for t in rows})}
    if expansion:
        out['deterministic_expansion'] = {'cases_per_system': len({key(t) for t in expansion}),
            'systems': {sysn: _brief(_safe_metrics([t for t in expansion if t['system'] == sysn])) for sysn in DETERMINISTIC},
            'paired_vs_telemetry': paired_vs_baseline(expansion),
            'by_split': {name: {sysn: _brief(_safe_metrics([t for t in expansion if t['system'] == sysn and t['reference']['split'] == name])) for sysn in DETERMINISTIC} for name in plan['splits']},
            'rules': rule_effectiveness(expansion)}
    for cond in ROBUSTNESS:
        rows = [t for t in traces if t['condition'] == cond]
        if rows:
            out['robustness'][cond] = {sysn: {'runs': len(rs), 'failed': sum(t['execution_status'] != 'ok' for t in rs),
                                              'uncertain_fraction': sum(t.get('diagnosis') == LABELS[5] for t in rs) / len(rs)}
                                       for sysn in sorted({t['system'] for t in rows}) for rs in [[t for t in rows if t['system'] == sysn]]}
    return out


def markdown_fresh(S):
    L = ['# Fresh untouched-test results (pre-registered, no tuning allowed)', '', f"Plan {S['plan_id']}. " + ' '.join(f'{k}: {v}' for k, v in S['preregistered'].items()), '']
    def row(name, m):
        if 'error' in m: return f'| {name} | error | | | | |'
        fa, md = m['false_accusations'], m['malicious_detection']
        f1 = m['six_class_macro_f1']; return f"| {name} | {'-' if f1 is None else round(f1, 4)} | {fa['numerator']}/{fa['denominator']} | {md['numerator']}/{md['denominator']} | {m['coverage']:.3f} | {m['recheck_fraction']:.1%} |"
    head = ['| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |', '|---|---|---|---|---|---|']
    if S['matched_sample']:
        m = S['matched_sample']['summary']
        L += ['## A. Matched sample (all systems on the same fresh cases; counts are runs = cases x seeds)'] + head
        L += [row(k, v) for k, v in m['systems'].items()]
        L += ['', '### Matched-case comparison vs telemetry (seeds averaged, 95% bootstrap CI)']
        for k, v in m['paired_vs_telemetry'].items():
            L.append(f'- {k}: ' + '; '.join(f"{nm}: {d['mean_difference_vs_telemetry']:+.3f} (CI {d['ci95'][0]:+.3f}..{d['ci95'][1]:+.3f}; better {d['cases_better']}, worse {d['cases_worse']})"
                                            for nm, d in v.items() if isinstance(d, dict) and 'ci95' in d) + f"; failed-run fraction {v['failed_run_fraction']:.3f}")
        L += ['', f"Failed runs: {m['failed_runs'] or 'none'}", '', '### Per test split']
        for name, systems in S['by_split'].items():
            L += ['', f'**{name}**'] + head + [row(k, v) for k, v in systems.items()]
        L += ['', '### Recheck effectiveness'] + [f'- {k}: {v}' for k, v in m['recheck_effectiveness'].items()]
        L += ['', '### Arbitration rule outcomes'] + [f'- {k}: {v}' for k, v in m['rule_effectiveness'].items()]
        L += ['', '### Specialist verdict diversity'] + [f"- {r}: most common {c['most_common_verdict']} = {c['most_common_share']}; collapsed={c['collapsed']}" for r, c in m['collapse_check'].items()]
    ex = S['deterministic_expansion']
    if ex:
        L += ['', f"## B. Deterministic expansion ({ex['cases_per_system']} fresh cases, no LLM)"] + head + [row(k, v) for k, v in ex['systems'].items()]
        L += ['', '### Matched-case comparison vs telemetry']
        for k, v in ex['paired_vs_telemetry'].items():
            L.append(f'- {k}: ' + '; '.join(f"{nm}: {d['mean_difference_vs_telemetry']:+.3f} (CI {d['ci95'][0]:+.3f}..{d['ci95'][1]:+.3f}; better {d['cases_better']}, worse {d['cases_worse']})"
                                            for nm, d in v.items() if isinstance(d, dict) and 'ci95' in d))
        for name, systems in ex['by_split'].items():
            L += ['', f'**{name}**'] + head + [row(k, v) for k, v in systems.items()]
        L += ['', '### Rule outcomes'] + [f'- {k}: {v}' for k, v in ex['rules'].items()]
    if S['robustness']:
        L += ['', '## C. Evidence availability (whole evidence family removed)']
        for cond, systems in S['robustness'].items():
            L += [f'- {cond}: ' + '; '.join(f"{k}: {v['runs']} runs, {v['failed']} failed, {v['uncertain_fraction']:.0%} abstained" for k, v in systems.items())]
    return '\n'.join(L)


def freshtest(workers=1, offline=False, seeds=None, systems=None, per_split=50, extra=150, robustness=False, with_v2=False, tag='v3_1'):
    from pathlib import Path
    from .client import Client
    from .experiments import execute_jobs, guarded_plan, config, validate_run_options, evaluation_identity
    cfg = config(); seed_list = validate_run_options(cfg, workers, seeds, tag)
    backend = read(ROOT / 'artifacts/policy.json')['backend']
    known = LLM_SYSTEMS + V2_SYSTEMS
    if systems and set(systems) - set(known): raise SystemExit('Unknown system(s). Choose from ' + ', '.join(known))
    chosen = [] if offline else list(dict.fromkeys(list(LLM_SYSTEMS if systems is None else systems) + (V2_SYSTEMS if with_v2 else [])))
    plan = prepare_fresh(per_split, extra)
    if not offline: Client(cfg).probe()
    runtime_identity = evaluation_identity(cfg, backend, use_llm=not offline)
    folder = ROOT / f'runs/fresh_test_{tag}'
    ident = {'stage': 'fresh_test', 'tag': tag, 'config': cfg, 'backend': backend, 'fresh_plan': plan['plan_id'], 'systems': DETERMINISTIC + chosen,
             'seeds': seed_list, 'robustness': robustness, 'code': code_hash(), 'workers': workers,
             'runtime_identity': runtime_identity, 'fresh_selection': plan}
    try: ctx = guarded_plan(folder, ident, 'plan_offline.json' if offline else 'plan.json')
    except ValueError: raise SystemExit(f'{folder} already holds a run with different code or settings. Use a new --tag.')
    data = {n: load_dataset(ROOT / 'monitoring-dataset' / n) for n in SPLITS}; jobs = []
    for n, s in plan['splits'].items():
        cases, targets = data[n]
        for i in s['llm_indices']:
            for sysn in DETERMINISTIC + chosen:
                for seed in (seed_list if sysn in known else [2026]): jobs.append((cases[i], targets[i], n, i, sysn, seed, 'full'))
            if robustness:
                for cond in ROBUSTNESS:
                    for sysn in DETERMINISTIC + [x for x in chosen if x == 'arbitrated']: jobs.append((cases[i], targets[i], n, i, sysn, seed_list[0] if sysn in known else 2026, cond))
        for i in s['extra_indices']:
            for sysn in DETERMINISTIC: jobs.append((cases[i], targets[i], n, i, sysn, 2026, 'full'))
    traces = execute_jobs(jobs, folder / ('traces_offline' if offline else 'traces'), cfg, backend, workers, None, ctx)
    S = summarize_fresh(traces, plan); suffix = '_offline' if offline else ''
    S['execution'] = {'scheduled_runs': len(jobs), 'completed_runs': len(traces),
                      'failed_runs': sum(t.get('execution_status') != 'ok' for t in traces),
                      'complete': len(traces) == len(jobs)}
    write(folder / f'summary{suffix}.json', S); text = markdown_fresh(S); (folder / f'summary{suffix}.md').write_text(text, encoding='utf-8')
    print(text); print('\nWrote', folder / f'summary{suffix}.md')
    return S
