"""Controlled re-validation of the v3 systems on DEVELOPMENT (validation) data only.

    python -m relay revalidate --offline            # no GPU/LLM: classifier + deterministic arbitration
    python -m relay revalidate --per-class 20       # full comparison (needs Ollama running, as for `validate`)
    python -m relay revalidate --per-class 40 --seeds 1 --systems arbitrated arb_single arb_no_recheck   # faster, v3 systems only

Never touches runs/final or the frozen test plan. Writes runs/revised_validation_<tag>/{traces,summary.json,summary.md}
(a new folder per tag; the v3.0 results in runs/revised_validation are left untouched).
Policy constants (arbitration margins) were chosen on this validation split, so its numbers are optimistic;
use a fresh test selection (docs/V3_CHANGES.md, step 4) before claiming generalisation.
"""
from collections import Counter, defaultdict
from iov.schemas import LABELS, UNCERTAIN, group
from .common import ROOT, read, write, digest, code_hash

OLD_AGENT = ['single', 'collaborative']
NEW_AGENT = ['arbitrated', 'arb_no_recheck', 'arb_single']
DETERMINISTIC = ['telemetry', 'arb_no_agents']
EXPERIMENTAL = ['reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents']
OPTIONAL_DETERMINISTIC = ['threshold', 'telemetry_detail']


def _ok(t): return t.get('execution_status') == 'ok'


def collapse_report(traces, threshold=0.9):
    """Describe saved structured verdicts, separately by system and in aggregate.

    The presence of a verified claim record defines an observation. This avoids
    silently excluding newer workflow names or combined single-reviewer claims.
    Several seeds are several claim records, not additional distinct cases.
    Diversity is descriptive: neither a varied nor an accepted verdict proves
    independent reasoning, because the options are constrained by measurements.
    """
    from .report import case_key
    out = {}
    for role, key in [('forwarding', 'forwarding'), ('network', 'network')]:
        observed = [t for t in traces if isinstance((t.get('claims') or {}).get(key), dict)
                    and 'claimed' in t['claims'][key] and 'accepted' in t['claims'][key]]
        def describe(rows):
            by_label = defaultdict(Counter)
            for t in rows: by_label[t['reference']['label']][t['claims'][key]['claimed']] += 1
            identified = []
            for t in rows:
                try: identified.append(case_key(t))
                except ValueError: pass  # A lightweight claim-only check has no case identity.
            total = Counter()
            for counts in by_label.values(): total.update(counts)
            n = sum(total.values())
            top, top_n = total.most_common(1)[0] if total else (None, 0)
            return {'claimed_by_true_class': {k: dict(v) for k, v in sorted(by_label.items())},
                    'verdict_counts': dict(total), 'most_common_verdict': top,
                    'most_common_share': top_n / n if n else None,
                    'collapsed': bool(n and len(by_label) >= 3 and top_n / n >= threshold),
                    'claim_records': n, 'distinct_cases': len(set(identified)) if len(identified) == len(rows) else None,
                    'assessment': 'observed' if n else 'not_observed',
                    'rejected_claims': sum(not t['claims'][key]['accepted'] for t in rows),
                    'rejected_claim_rate': sum(not t['claims'][key]['accepted'] for t in rows) / n if n else None}
        out[role] = describe(observed)
        out[role]['by_system'] = {s: describe([t for t in observed if t['system'] == s])
                                  for s in sorted({t['system'] for t in observed})}
        out[role]['interpretation'] = 'Final structured claim records; repeat seeds are not independent cases. Acceptance measures compliance with constrained evidence checks.'
    return out


def execution_diagnostics(traces):
    """Expose repairs and rejected audit claims without hiding terminal failures."""
    from .report import case_key
    out = {}
    for system in sorted({t['system'] for t in traces}):
        rows = [t for t in traces if t['system'] == system]
        errors = Counter()
        audits = []
        agent_counts = Counter()
        for t in rows:
            audit = (t.get('claims') or {}).get('audit')
            if isinstance(audit, dict): audits.append(audit)
            for event in t.get('events', []):
                if event.get('kind') == 'validation_error':
                    errors[event.get('output', {}).get('error', 'unspecified validation error')] += 1
                if event.get('kind') == 'agent': agent_counts[event.get('name', 'unknown')] += 1
        repaired = [t for t in rows if t.get('repairs', 0)]
        out[system] = {'runs': len(rows), 'distinct_cases': len({case_key(t) for t in rows}),
                       'repair_attempts': sum(t.get('repairs', 0) for t in rows),
                       'runs_requiring_repair': len(repaired),
                       'repair_run_fraction': len(repaired) / len(rows),
                       'repaired_successes': sum(_ok(t) for t in repaired),
                       'failed_runs': sum(not _ok(t) for t in rows),
                       'validation_errors': dict(errors), 'agent_events': dict(agent_counts),
                       'audit_records': len(audits),
                       'rejected_audit_claims': sum(not a.get('claim_accepted', True) for a in audits),
                       'verified_material_audit_issues': sum(bool(a.get('material_issue')) for a in audits)}
    return out


def rule_effectiveness(traces):
    """Post-hoc (labels used for scoring only). A rule is credited as 'sole' only when it was the only rule that fired,
    otherwise 'shared' (v3.0 double-counted overlapping rules). Counts are RUNS: a case repeated over 3 seeds counts 3 times."""
    res = defaultdict(lambda: Counter())
    for t in traces:
        a = t.get('arbitration')
        if not a or not _ok(t) or not a['overridden']: continue
        ref = t['reference']['label']
        for r in a['rules_fired']:
            orig_group, ref_group = group(a['original_diagnosis']), group(ref)
            if orig_group == 'malicious' and ref_group != 'malicious': outcome = 'prevented_false_or_unsupported_accusation'
            elif orig_group == 'malicious' and ref_group == 'malicious': outcome = 'lost_true_detection'
            elif a['original_diagnosis'] != ref: outcome = 'abstained_on_wrong_label'
            else: outcome = 'abstained_on_correct_label'
            res[(t['system'], r['code'])][outcome + ('' if r.get('sole_cause', True) else '_shared_with_other_rule')] += 1
    return {f'{s}:{c}': dict(v) for (s, c), v in sorted(res.items())}


def recheck_effectiveness(traces):
    """Observed recheck outcomes; absent instrumentation is unknown, never zero.

    Counts refer to runs. Distinct-case counts are supplied separately. A failed
    recheck stays in the scheduled denominator and cannot become a success.
    """
    from .report import case_key
    out = {}
    for system in sorted({t['system'] for t in traces}):
        rows = [t for t in traces if t['system'] == system]
        inspected = [t for t in rows if t.get('recheck_used', False)]
        outcomes, missing = [], []
        for t in inspected:
            found = [e.get('output', {}) for e in t.get('events', [])
                     if e.get('kind') == 'decision' and e.get('name') == 'recheck_outcome']
            valid = [o for o in found if {'before', 'after', 'changed'} <= set(o)]
            if len(valid) == 1 and _ok(t): outcomes.append((t, valid[0]))
            else: missing.append(t)
        fixed = sum(o['changed'] and o['before'] != t['reference']['label'] and o['after'] == t['reference']['label'] for t, o in outcomes)
        harmed = sum(o['changed'] and o['before'] == t['reference']['label'] and o['after'] != t['reference']['label'] for t, o in outcomes)
        status = 'not_used' if not inspected else 'complete' if not missing else 'partial' if outcomes else 'not_recorded'
        out[system] = {'runs': len(rows), 'distinct_cases': len({case_key(t) for t in rows}),
                       'rechecked_runs': len(inspected), 'rechecked_distinct_cases': len({case_key(t) for t in inspected}),
                       'recheck_fraction': len(inspected) / len(rows),
                       'instrumentation': status, 'instrumented_runs': len(outcomes), 'unobserved_outcome_runs': len(missing),
                       'label_changed_by_recheck': sum(o['changed'] for _, o in outcomes) if not missing else None,
                       'corrected': fixed if not missing else None, 'made_worse': harmed if not missing else None,
                       'observed_outcomes_only': {'label_changed': sum(o['changed'] for _, o in outcomes), 'corrected': fixed, 'made_worse': harmed},
                       'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
    return out


def _case_scores(rows, ref_key=None):
    """Per-case outcomes; all repeats, including failed runs, stay in denominators."""
    from .report import case_key, scored_prediction, scored_grouped_prediction, validate_comparison_rows
    validate_comparison_rows(rows)
    by = defaultdict(list)
    for t in rows: by[case_key(t)].append(t)
    out = {}
    for cid, ts in by.items():
        y = ts[0]['reference']['label']
        ps = [scored_prediction(t) for t in ts]
        groups = [scored_grouped_prediction(t) for t in ts]
        sessions = {t['reference'].get('session') or cid for t in ts}
        if len(sessions) != 1: raise ValueError('Conflicting session identities for one selected case')
        out[cid] = {'label': y, 'n': len(ts), 'session': next(iter(sessions)),
                    'correct': None if all(t['system'] == 'threshold' for t in ts) else sum(p == y for p in ps) / len(ts),
                    'grouped_correct': sum(p == group(y) for p in groups) / len(ts),
                    'false_accusation': groups.count('malicious') / len(ts) if group(y) == 'benign' else None,
                    'detected': groups.count('malicious') / len(ts) if group(y) == 'malicious' else None,
                    'failed': groups.count('execution_failed') / len(ts)}
    return out


def paired_vs_baseline(traces, baseline='telemetry', resamples=2000):
    """Matched-case differences against the baseline with a case-level bootstrap 95% interval (seed 0)."""
    import random
    from .report import paired_bootstrap, validate_comparison_rows
    validate_comparison_rows(traces)
    if len({t.get('condition', 'full') for t in traces}) > 1: raise ValueError('Compare evidence conditions separately')
    if resamples < 100: raise ValueError('Use at least 100 bootstrap repetitions')
    systems = sorted({t['system'] for t in traces}); base = _case_scores([t for t in traces if t['system'] == baseline])
    out = {}
    for s in systems:
        if s == baseline: continue
        sc = _case_scores([t for t in traces if t['system'] == s]); ids = sorted(set(sc) & set(base))
        row = {'matched_cases': len(ids), 'baseline_only_cases': len(set(base)-set(sc)), 'system_only_cases': len(set(sc)-set(base)),
               'comparison_scope': 'Intersection of selected cases; seeds averaged within each case; no unmatched case contributes.',
               'failure_caution': 'A failed run produces no accusation and no successful detection; judge false-accusation changes alongside failure rate, recall and coverage.'}
        for cid in ids:
            if sc[cid]['label'] != base[cid]['label']: raise ValueError('Conflicting reference labels in paired comparison')
            if sc[cid]['session'] != base[cid]['session']: raise ValueError('Conflicting reference sessions in paired comparison')
        row['distinct_sessions'] = len({sc[i]['session'] for i in ids})
        row['bootstrap_unit'] = 'session' if row['distinct_sessions'] < len(ids) else 'case (one per session)'
        for key, nm in [('correct', 'six_class_accuracy'), ('grouped_correct', 'grouped_accuracy'), ('false_accusation', 'false_accusation_rate'), ('detected', 'malicious_recall')]:
            keep = [i for i in ids if sc[i][key] is not None and base[i][key] is not None]
            if not keep: continue
            d = [sc[i][key] - base[i][key] for i in keep]; rnd = random.Random(0)
            grouped = defaultdict(list)
            for i, delta in zip(keep, d): grouped[sc[i]['session']].append(delta)
            units = [(sum(values), len(values)) for values in grouped.values()]
            boots = []
            for _ in range(resamples):
                selected = [rnd.choice(units) for _ in units]
                boots.append(sum(v for v, n in selected) / sum(n for v, n in selected))
            boots.sort()
            row[nm] = {'cases': len(keep), 'mean_difference_vs_' + baseline: sum(d) / len(d), 'ci95': [boots[int(.025 * resamples)], boots[int(.975 * resamples) - 1]],
                       'cases_better': sum(x < 0 for x in d) if key == 'false_accusation' else sum(x > 0 for x in d), 'cases_worse': sum(x > 0 for x in d) if key == 'false_accusation' else sum(x < 0 for x in d)}
        row['failed_run_fraction'] = sum(not _ok(t) for t in traces if t['system'] == s) / max(sum(t['system'] == s for t in traces), 1)
        f1 = paired_bootstrap(traces, s, baseline, resamples)
        if f1:
            row['six_class_macro_f1'] = {'cases': f1['distinct_cases'], 'mean_difference_vs_' + baseline: f1['macro_f1_difference'],
                                        'ci95': f1['case_bootstrap_95_percentile_interval'], 'cases_better': None, 'cases_worse': None,
                                        'note': 'Macro-F1 is nonlinear; better/worse per-case counts do not apply.'}
        out[s] = row
    return out


def seed_stability(traces):
    from .report import case_key, scored_prediction, scored_grouped_prediction
    out = {}
    for system in sorted({t['system'] for t in traces}):
        by = defaultdict(list)
        for t in traces:
            if t['system'] == system: by[case_key(t)].append(t)
        repeated = {cid: rows for cid, rows in by.items() if len({r['seed'] for r in rows}) >= 2}
        eligible = {cid: rows for cid, rows in repeated.items() if all(_ok(r) for r in rows)}
        identical = sum(len({scored_grouped_prediction(r) if system == 'threshold' else scored_prediction(r) for r in rows}) == 1 for rows in eligible.values())
        seed_panels = [set(r['seed'] for r in rows) for rows in by.values()]
        complete = not seed_panels or all(p == seed_panels[0] for p in seed_panels)
        out[system] = {'cases': len(by), 'cases_with_multiple_seeds': len(repeated),
                       'cases_with_multiple_successful_seeds': len(eligible),
                       'cases_with_identical_label_across_seeds': identical if eligible else None,
                       'cases_with_label_variation': len(eligible)-identical if eligible else None,
                       'cases_with_failed_runs': sum(any(not _ok(r) for r in rows) for rows in by.values()),
                       'complete_seed_panels': complete, 'label_space': 'grouped' if system == 'threshold' else 'six_class',
                       'assessment': 'not_tested_single_seed' if not repeated else 'incomplete_or_failed' if not complete or len(eligible) != len(by) else 'observed_stable' if identical == len(eligible) else 'observed_variation'}
    return out


def summarize(traces, expected=None):
    from .report import metrics, validate_comparison_rows
    validate_comparison_rows(traces)
    out = {'systems': {}, 'collapse_check': collapse_report(traces), 'rule_effectiveness': rule_effectiveness(traces),
           'execution_diagnostics': execution_diagnostics(traces),
           'recheck_effectiveness': recheck_effectiveness(traces), 'paired_vs_telemetry': paired_vs_baseline(traces),
           'seed_stability': seed_stability(traces), 'scheduled_runs': expected, 'completed_runs': len(traces), 'complete': expected is not None and expected == len(traces),
           'failed_runs': dict(Counter(t['system'] for t in traces if not _ok(t))),
           'sample_note': 'Counts are RUNS (distinct cases x seeds). LLM systems use several seeds, deterministic systems one. Use paired_vs_telemetry (per-case) for comparisons.'}
    for system in sorted({t['system'] for t in traces}):
        rows = [t for t in traces if t['system'] == system]
        m = metrics(rows)
        out['systems'][system] = {k: m[k] for k in ['n', 'six_class_macro_f1', 'six_class_accuracy', 'grouped_macro_f1', 'grouped_accuracy', 'false_accusations', 'malicious_detection', 'coverage',
                                                    'uncertain_fraction', 'failure_rate', 'recheck_fraction', 'runtime_seconds', 'model_calls', 'tool_calls',
                                                    'seed_macro_f1', 'confusion_matrix', 'row_labels', 'column_labels', 'distinct_cases',
                                                    'input_tokens', 'output_tokens', 'repairs', 'failed_runs']}
        out['systems'][system]['rejected_claim_rate'] = sum(bool(t.get('specialist_claim_rejected')) for t in rows) / len(rows)
    return out


def markdown(s):
    lines = ['| system | six-class macro-F1 | grouped macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |', '|---|---|---|---|---|---|---|---|---|']
    for name, m in s['systems'].items():
        fa, md = m['false_accusations'], m['malicious_detection']
        f1 = 'N/A (grouped rule)' if m['six_class_macro_f1'] is None else round(m['six_class_macro_f1'], 4)
        lines.append(f"| {name} | {f1} | {m['grouped_macro_f1']:.4f} | {fa['numerator']}/{fa['denominator']} | "
                     f"{md['numerator']}/{md['denominator']} | {m['coverage']:.3f} | {m['recheck_fraction']:.1%} | {m['runtime_seconds']['mean']:.2f} | {m['model_calls']['mean']:.1f} |")
    lines += ['', '**Specialist verdict diversity (Issue 1 regression check)**']
    for role, c in s['collapse_check'].items():
        rate = 'not observed' if c['rejected_claim_rate'] is None else f"{c['rejected_claim_rate']:.3f}"
        lines.append(f"- {role}: most common verdict {c['most_common_verdict']} = {c['most_common_share']}; collapsed={c['collapsed']}; rejected-claim rate={rate}")
    lines += ['', f"**Failed runs**: {s['failed_runs'] or 'none'}", '', '**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)'] + [f'- {k}: {v}' for k, v in s['seed_stability'].items()]
    lines += ['', '**Response repairs** (attempts and successful recoveries are separate)']
    for system, d in s.get('execution_diagnostics', {}).items():
        lines.append(f"- {system}: {d['repair_attempts']} repair attempts in {d['runs_requiring_repair']}/{d['runs']} runs; {d['repaired_successes']} repaired successes; {d['failed_runs']} terminal failures.")
    lines += ['', '**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)']
    for k, v in s['paired_vs_telemetry'].items():
        parts = [f"{nm}: {d['mean_difference_vs_telemetry']:+.3f} (CI {d['ci95'][0]:+.3f}..{d['ci95'][1]:+.3f}; better {d['cases_better']}, worse {d['cases_worse']})" for nm, d in v.items() if isinstance(d, dict) and 'ci95' in d]
        lines.append(f"- {k}: " + '; '.join(parts) + f"; failed-run fraction {v['failed_run_fraction']:.3f}")
    lines += ['', '**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**'] + [f'- {k}: {v}' for k, v in s['rule_effectiveness'].items()]
    lines += ['', '**Recheck effectiveness**'] + [f'- {k}: {v}' for k, v in s['recheck_effectiveness'].items()]
    return '\n'.join(lines)


def revalidate(workers=1, per_class=20, offline=False, seeds=None, systems=None, tag='v3_4_validation'):
    """Writes to runs/revised_validation_<tag>/ so earlier results are never mixed with changed code."""
    from .data import development
    from .client import Client
    from .experiments import execute_jobs, guarded_plan, config, validate_run_options, evaluation_identity
    cfg = config(); policy = read(ROOT / 'artifacts/policy.json'); backend = policy['backend']
    _, _, cases, targets, counts = development(); folder = ROOT / f'runs/revised_validation_{tag}'
    seed_list = validate_run_options(cfg, workers=workers, seeds=seeds, tag=tag)
    if not isinstance(per_class, int) or isinstance(per_class, bool) or per_class < 1: raise ValueError('--per-class must be a positive integer')
    # Class-balanced, label-free-order selection (hash of index), as in the v2 pilot.
    idx = []
    for label in LABELS:
        g = [i for i, t in enumerate(targets) if t.label == label]
        if len(g) < per_class: raise ValueError(f'Only {len(g)} validation cases are available for {label}; reduce --per-class')
        idx += sorted(g, key=lambda i: digest(['revalidate', i]))[:per_class]
    defaults = EXPERIMENTAL + OPTIONAL_DETERMINISTIC
    known = OLD_AGENT + NEW_AGENT + EXPERIMENTAL + OPTIONAL_DETERMINISTIC + DETERMINISTIC
    chosen = list(dict.fromkeys(x for x in (systems or defaults) if x in known))
    if systems and set(systems) - set(known): raise SystemExit('Unknown system(s): ' + ', '.join(sorted(set(systems) - set(known))) + '. Choose from ' + ', '.join(known))
    optional_cpu = set(OPTIONAL_DETERMINISTIC + DETERMINISTIC + ['reviewed_no_agents'])
    # Legacy requests retain their original implicit control. Current workflows
    # use only the telemetry control, avoiding an unrequested historical policy.
    legacy = any(s in OLD_AGENT + NEW_AGENT + ['arb_no_agents'] for s in chosen)
    baseline = DETERMINISTIC if legacy else ['telemetry']
    run_systems = list(dict.fromkeys(baseline + ([s for s in chosen if s in optional_cpu] if offline else chosen)))
    if not offline: Client(cfg).probe()
    plan = {'stage': 'revised_validation', 'tag': tag, 'config': cfg, 'backend': backend, 'data': counts, 'indices': sorted(idx),
            'systems': run_systems, 'seeds': seed_list, 'code': code_hash(), 'selection': 'class-balanced, SHA256 order, validation split only', 'workers': workers,
            'runtime_identity': evaluation_identity(cfg, backend, use_llm=not offline)}
    try: ctx = guarded_plan(folder, plan, 'plan_offline.json' if offline else 'plan.json')
    except ValueError:
        raise SystemExit(f'{folder} already holds a run with different code or settings. Re-run with a new name, e.g.  --tag {tag}_b  '
                         '(an identical command resumes the unfinished run instead).')
    jobs = []
    for i in sorted(idx):
        for s in run_systems:
            for seed in (seed_list if s in known and s not in optional_cpu else [2026]):
                jobs.append((cases[i], targets[i], 'medium_validation_sft.jsonl', i, s, seed, 'full'))
    traces = execute_jobs(jobs, folder / ('traces_offline' if offline else 'traces'), cfg, backend, workers, None, ctx)
    out = summarize(traces, len(jobs)); write(folder / ('summary_offline.json' if offline else 'summary.json'), out)
    (folder / ('summary_offline.md' if offline else 'summary.md')).write_text(markdown(out), encoding='utf-8')
    print(markdown(out)); print('\nWrote', folder / ('summary_offline.md' if offline else 'summary.md'))
    return out
