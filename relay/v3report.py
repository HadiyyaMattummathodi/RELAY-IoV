"""Report material generated from saved traces (no model calls, no paid services).

    python -m relay v3report --folder runs/revised_validation_v3_1_full

Writes corrected reports under reports/v3_4_audit/<source run>, preserving source experiments.
Primary comparisons use identical case cohorts and all recorded seeds; intervals resample distinct cases.
Single-seed runs cannot establish seed stability. Lowest-seed traces are used only for case illustrations.
Ground-truth labels appear only as post-hoc scoring information and are labelled as such.
"""
import glob
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from iov.schemas import LABELS, group
from .common import ROOT

SHORT = {'honest_normal': 'normal', 'honest_link_degradation': 'link-degr', 'honest_congestion_full_queue': 'congestion', 'malicious_blackhole': 'blackhole',
         'malicious_selective_forwarding': 'selective', 'uncertain_needs_more_evidence': 'uncertain'}
AGAINST_MALICE = ('not malicious', 'no malicious', 'ruling out malicious', 'rather than malicious', 'no evidence of malicious', 'not indicative of malicious', 'no evidence of congestion or malicious', 'not malicious activity')
ROLES = [('Forwarding specialist', 'forwarding counters, external delivery reports, RSSI', 'forwarding_stance (permitted options only) + one-sentence interpretation'),
         ('Network specialist', 'queue, RSSI, route-change and mobility evidence', 'benign_explanation (permitted options only) + one-sentence interpretation'),
         ('Evidence auditor', 'all evidence plus both specialist reviews', 'issue (none/missing/stale/conflicting/unsupported_cause), verified against the data'),
         ('Coordinator', 'verified findings, proposal and margin, recheck triggers and development track record', 'accept or inspect_raw (only when a trigger exists); never chooses the label'),
         ('Arbitration (code)', 'classifier proposal, verified signals, verified network claim', 'may only move a proposal to insufficient evidence; records rule, evidence, agent claim')]


def load(folder):
    """Read verified saved traces without mutating the source experiment."""
    from .common import digest
    folder = Path(folder)
    source = folder / 'traces'
    if not source.exists(): source = folder / 'traces_offline'
    paths = sorted(source.glob('*.json'))
    if not paths: raise ValueError(f'No traces found in {folder}')
    traces = []
    for path in paths:
        t = json.loads(path.read_text(encoding='utf-8'))
        actual = digest({k: v for k, v in t.items() if k != 'trace_sha256'})
        if t.get('trace_sha256') != actual: raise ValueError(f'Trace checksum mismatch: {path.name}')
        traces.append(t)
    from .report import validate_comparison_rows
    validate_comparison_rows(traces)
    return traces


def case_level(traces, system):
    """Lowest recorded seed for illustrations only; aggregate tables use all runs."""
    from .report import case_key
    rows = [t for t in traces if t['system'] == system and t['condition'] == 'full']
    first = {}
    for t in sorted(rows, key=lambda t: t['seed']): first.setdefault(case_key(t), t)
    return list(first.values())


def metrics_table(rows):
    """Compatibility adapter backed by the shared failure-aware scorer."""
    from .report import metrics
    m = metrics(rows)
    per = m['per_class'] if m['per_class'] is not None else m['grouped_per_class']
    labels = LABELS if m['per_class'] is not None else m['grouped_row_labels']
    return {'n': m['n'], 'macro_f1': m['six_class_macro_f1'], 'grouped_macro_f1': m['grouped_macro_f1'],
            'per_class': [(label, per[label]['precision'], per[label]['recall'], per[label]['f1-score'], per[label]['support']) for label in labels],
            'cm': m['confusion_matrix'] if m['confusion_matrix'] is not None else m['grouped_confusion_matrix'], 'fa': (m['false_accusations']['numerator'], m['false_accusations']['denominator']),
            'recall': (m['malicious_detection']['numerator'], m['malicious_detection']['denominator']),
            'coverage': m['coverage'], 'uncertain': m['uncertain_fraction'],
            'decided_accuracy': m['quality_on_decided_cases']['grouped_accuracy'], 'decided_n': m['quality_on_decided_cases']['n'],
            'failed': m['failed_runs']}


def cohorts(traces):
    """Keep the common system-comparison cohort separate from larger controls."""
    from .report import case_key, validate_comparison_rows
    validate_comparison_rows(traces)
    full = [t for t in traces if t.get('condition') == 'full']
    systems = sorted({t['system'] for t in full})
    sets = {system: {case_key(t) for t in full if t['system'] == system} for system in systems}
    common = set.intersection(*sets.values()) if sets else set()
    if not common: raise ValueError('No common full-evidence cases across systems')
    matched = [t for t in full if case_key(t) in common]
    # An expansion comparison is valid only across systems with identical case sets.
    groups = defaultdict(list)
    for system, ids in sets.items():
        if ids != common: groups[frozenset(ids)].append(system)
    expansions = [{'systems': names, 'cases': len(ids), 'rows': [t for t in full if t['system'] in names]} for ids, names in groups.items()]
    return matched, expansions, {s: len(ids-common) for s, ids in sets.items()}


def evaluation_scope(traces, run_plan=None):
    """Describe the recorded split without assuming a workflow name means development."""
    splits = {t['reference'].get('split', '') for t in traces}
    development_only = bool(splits) and all('validation' in s or 'train' in s for s in splits)
    if (run_plan or {}).get('stage') == 'preflight_v3_4':
        return {'kind': 'development', 'title': 'Targeted validation checks',
                'description': 'Targeted functional checks on known development cases. This deliberately selected regression cohort is not a representative performance estimate.'}
    if (run_plan or {}).get('stage') == 'assessment_v3_4':
        return {'kind': 'test', 'title': 'Final test evaluation',
                'description': 'Cases were selected before scoring from cases previously unscored in recorded project history. The saved plan excludes known exposures and freezes the source; unrecorded external experiments cannot be certified. Results concern synthetic data.'}
    if development_only:
        return {'kind': 'development', 'title': 'Development evaluation',
                'description': 'Saved development results from their recorded source. Development cases were used during design; these scores are not an untouched test.'}
    return {'kind': 'test', 'title': 'Recorded test evaluation',
            'description': 'Saved test results from their recorded source and selection. The run plan records whether these cases were previously unscored; reanalysis does not make exposed cases untouched.'}


def analysis(traces, run_plan=None):
    from .report import case_key, metrics
    from .revised import paired_vs_baseline, seed_stability, recheck_effectiveness, rule_effectiveness, collapse_report, execution_diagnostics
    matched, expansions, omitted = cohorts(traces)
    systems = sorted({t['system'] for t in matched})
    scope = evaluation_scope(traces, run_plan)
    out = {'report_schema': 3, 'scope': scope['description'], 'evaluation_scope': scope,
           'matched': {'distinct_cases': len({case_key(t) for t in matched}), 'runs': len(matched),
                       'systems': {s: metrics([t for t in matched if t['system'] == s]) for s in systems},
                       'paired_vs_telemetry': paired_vs_baseline(matched),
                       'excluded_from_primary_by_system': omitted,
                       'by_split': {split: {s: metrics([t for t in matched if t['system'] == s and t['reference']['split'] == split]) for s in systems}
                                    for split in sorted({t['reference']['split'] for t in matched})}},
           'expansions': [], 'seed_stability': seed_stability(matched),
           'recheck_effectiveness': recheck_effectiveness(matched), 'rule_effectiveness': rule_effectiveness(matched),
           'specialist_diversity': collapse_report(matched), 'execution_diagnostics': execution_diagnostics(matched), 'robustness': {}}
    if 'arb_no_agents' in systems:
        out['matched']['paired_vs_arb_no_agents'] = paired_vs_baseline(matched, 'arb_no_agents')
    if 'reviewed_no_agents' in systems:
        out['matched']['paired_vs_reviewed_no_agents'] = paired_vs_baseline(matched, 'reviewed_no_agents')
    for e in expansions:
        out['expansions'].append({'distinct_cases': e['cases'], 'systems': {s: metrics([t for t in e['rows'] if t['system'] == s]) for s in e['systems']},
                                  'paired_vs_telemetry': paired_vs_baseline(e['rows']) if 'telemetry' in e['systems'] else {},
                                  'includes_primary_cases': True})
    for cond in sorted({t['condition'] for t in traces} - {'full'}):
        rows = [t for t in traces if t['condition'] == cond]
        out['robustness'][cond] = {s: metrics([t for t in rows if t['system'] == s]) for s in sorted({t['system'] for t in rows})}
    out['recorded_contexts'] = sorted({str(t.get('context')) for t in traces})
    out['recorded_backends'] = sorted({str(t.get('backend')) for t in traces})
    out['recorded_date_range'] = [min(str(t.get('created_at', '')) for t in traces), max(str(t.get('created_at', '')) for t in traces)]
    return out


def _comparison_table(systems):
    lines = ['| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    for name, m in systems.items():
        fa, md = m['false_accusations'], m['malicious_detection']
        f1 = 'N/A (grouped only)' if m['six_class_macro_f1'] is None else f"{m['six_class_macro_f1']:.4f}"
        accuracy = 'N/A' if m['six_class_accuracy'] is None else f"{m['six_class_accuracy']:.3f}"
        lines.append(f"| {name} | {m['distinct_cases']} | {m['n']} | {f1} | {m['grouped_macro_f1']:.4f} | {accuracy} | {fa['numerator']}/{fa['denominator']} | {md['numerator']}/{md['denominator']} | {m['coverage']:.3f} | {m['uncertain_fraction']:.3f} | {m['failed_runs']} |")
    return lines


def _paired_table(comparisons):
    lines = ['| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |', '|---|---|---|---|---|']
    for system, values in comparisons.items():
        for name, value in values.items():
            if not isinstance(value, dict) or 'ci95' not in value: continue
            delta = next(v for k, v in value.items() if k.startswith('mean_difference_vs_'))
            lines.append(f"| {system} | {name} | {value['cases']} | {delta:+.4f} | [{value['ci95'][0]:+.4f}, {value['ci95'][1]:+.4f}] |")
    return lines


def tables(traces, run_plan=None, result=None):
    data = result if result is not None else analysis(traces, run_plan)
    matched, _, _ = cohorts(traces)
    systems = list(data['matched']['systems'])
    is_reviewed = any(t['system'].startswith('reviewed') for t in traces)
    scope = data['scope'] + ' No classifier, rule, prompt or prediction was changed to generate this report.'
    L = ['# Report tables (recomputed from saved traces)', '', scope, '',
         'All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.', '',
         '## 1. System comparison — matched cases', '',
         f"Every system below is scored on the same {data['matched']['distinct_cases']} full-evidence cases. Counts explicitly distinguish runs from distinct cases.", '']
    L += _comparison_table(data['matched']['systems'])
    L += ['', 'Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.', '',
          'The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.', '',
          'A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.', '',
          '### Paired differences versus telemetry', ''] + _paired_table(data['matched']['paired_vs_telemetry'])
    L += ['', 'Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.', '']
    if 'paired_vs_arb_no_agents' in data['matched']:
        L += ['### Paired differences versus arbitration without agents', ''] + _paired_table(data['matched']['paired_vs_arb_no_agents']) + ['']
    if 'paired_vs_reviewed_no_agents' in data['matched']:
        L += ['### Paired differences versus the matched deterministic evidence review', '',
              'This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.', '']
        L += _paired_table(data['matched']['paired_vs_reviewed_no_agents']) + ['']
    if data['expansions']:
        L += ['### Larger control cohorts — separate comparisons', '', 'These rows include the primary matched cases plus additional cases. Do not compare their F1 directly with an LLM row from the smaller cohort, and do not add their case counts to the primary cohort.', '']
        for expansion in data['expansions']:
            L += [f"**{expansion['distinct_cases']} cases per system**", ''] + _comparison_table(expansion['systems']) + ['']
            if expansion['paired_vs_telemetry']: L += _paired_table(expansion['paired_vs_telemetry']) + ['']
    L += ['### Per-split matched results', '']
    for split, values in data['matched']['by_split'].items(): L += [f'**{split}**', ''] + _comparison_table(values) + ['']
    L += ['## 2. Execution cost (mean per run on the matched cases)', '', '| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |', '|---|---|---|---|---|---|---|---|---|']
    for system, m in data['matched']['systems'].items():
        L.append(f"| {system} | {m['n']} | {m['runtime_seconds']['mean']:.2f} | {m['runtime_seconds']['p95']:.2f} | {m['model_calls']['mean']:.1f} | {m['tool_calls']['mean']:.1f} | {m['input_tokens']['mean']:.0f} | {m['output_tokens']['mean']:.0f} | {m['repairs']['mean']:.2f} |")
    L += ['', 'The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.', '']
    L += ['### Response validation and repairs', '', '| system | repair attempts | runs needing repair | repaired successes | terminal failures | rejected audit claims |', '|---|---|---|---|---|---|']
    for system, d in data.get('execution_diagnostics', {}).items():
        L.append(f"| {system} | {d['repair_attempts']} | {d['runs_requiring_repair']}/{d['runs']} | {d['repaired_successes']} | {d['failed_runs']} | {d['rejected_audit_claims']}/{d['audit_records']} |")
    L += ['', 'A repaired success still consumes extra calls and time. Terminal failures remain in every scheduled-run denominator. A rejected auditor claim is separate from a rejected forwarding/network claim.', '']
    for system, m in data['matched']['systems'].items():
        L += [f'## 3. Per-class precision / recall / F1 and confusion matrix: {system}', '', '| class | precision | recall | F1 | support (runs) |', '|---|---|---|---|---|']
        labels = LABELS if m['per_class'] is not None else m['grouped_row_labels']
        columns = LABELS + ['execution_failed'] if m['per_class'] is not None else m['grouped_column_labels']
        per = m['per_class'] if m['per_class'] is not None else m['grouped_per_class']
        matrix = m['confusion_matrix'] if m['per_class'] is not None else m['grouped_confusion_matrix']
        for label in labels:
            q = per[label]
            L.append(f"| {label} | {q['precision']:.3f} | {q['recall']:.3f} | {q['f1-score']:.3f} | {int(q['support'])} |")
        L += ['', '| true / predicted | ' + ' | '.join(SHORT.get(l, l) for l in columns) + ' |', '|---|' + '---|' * len(columns)]
        L += [f'| {SHORT.get(label, label)} | ' + ' | '.join(map(str, row)) + ' |' for label, row in zip(labels, matrix)] + ['']
    roles = ROLES if not is_reviewed else [
        ('Forwarding specialist', 'forwarding and external counters; physical quality evidence', 'descriptive forwarding stance with claim-specific supporting citations'),
        ('Network specialist', 'queue, RSSI and mobility evidence', 'possible network explanation with claim-specific supporting citations'),
        ('Evidence auditor', 'specialist reviews, all evidence and measured checks', 'verified issue; a supported conflict may add an inspection trigger'),
        ('Coordinator', 'classifier proposal, verified findings and concrete triggers', 'accept or one raw inspection; after inspection it closes the review, not a new label vote'),
        ('Single-reviewer ablation', 'combined role evidence and the same inspection tool', 'one reviewer chooses descriptive claims and inspection action'),
        ('No-agent control', 'the same learned proposals, deterministic triggers and raw tool', 'inspect whenever a configured trigger exists, without an LLM'),
        ('Review policy (code)', 'selected summary/detail proposal and availability checks', 'retain learned proposal; empirical bands are review flags, with abstention only for a missing whole evidence family')]
    L += [('## 4. Agent roles in the reviewed workflow' if is_reviewed else '## 4. Agent roles in the historical arbitration workflow'), '', '| role | permitted evidence | structured output |', '|---|---|---|'] + [f'| {a} | {b} | {c} |' for a, b, c in roles]
    primary = next((x for x in ['reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents', 'arbitrated'] if x in systems), None)
    ar = [t for t in matched if t['system'] == primary] if primary else []
    if ar:
        eligible = [t for t in ar if all(r in (t.get('claims') or {}) for r in ('forwarding', 'network'))]
        co = [e['output'] for t in ar for e in t.get('events', []) if e.get('kind') == 'agent' and e.get('name') == 'coordinator']
        L += ['', f'## 5. Agent behaviour in `{primary}` (matched full-evidence runs)', '',
              f"- Both specialist claim records exist in {len(eligible)}/{len(ar)} runs; both accepted in {sum(all(t['claims'][r]['accepted'] for r in ('forwarding', 'network')) for t in eligible)} of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.",
              f"- Network verdicts: {dict(Counter(t['claims']['network']['claimed'] for t in eligible))}.",
              f"- Forwarding verdicts: {dict(Counter(t['claims']['forwarding']['claimed'] for t in eligible))}.",
              f"- Coordinator calls: {len(co)} of {len(ar)} runs; decisions {dict(Counter((o.get('action'), o.get('reason')) for o in co))}."]
    L += ['', '### Specialist verdict diversity', '', '| system | role | claim records | distinct cases | most frequent verdict | share | rejected claims |', '|---|---|---|---|---|---|---|']
    for role, overall in data['specialist_diversity'].items():
        for system, d in overall.get('by_system', {}).items():
            L.append(f"| {system} | {role} | {d['claim_records']} | {d['distinct_cases']} | {d['most_common_verdict']} | {d['most_common_share']:.3f} | {d['rejected_claims']} |")
    L += ['', 'Verdict diversity and claim acceptance describe constrained outputs, not an independent reasoning score. Three seeds do not create three independent cases.', '',
          '### Seed stability', '', '| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |', '|---|---|---|---|---|']
    for system, value in data['seed_stability'].items():
        identical = value['cases_with_identical_label_across_seeds']
        L.append(f"| {system} | {value['cases']} | {value['cases_with_multiple_successful_seeds']} | {'not tested' if identical is None else identical} | {value['assessment']} |")
    L += ['', '### Recheck effectiveness (recorded before/after proposals)', '', '| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |', '|---|---|---|---|---|---|---|']
    for system, value in data['recheck_effectiveness'].items():
        fmt = lambda x: 'unknown' if x is None else str(x)
        L.append(f"| {system} | {value['rechecked_runs']}/{value['runs']} | {value['rechecked_distinct_cases']} | {value['instrumentation']} | {fmt(value['corrected'])} | {fmt(value['made_worse'])} | {value['unobserved_outcome_runs']} |")
    L += ['', 'Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.', '',
          '### Arbitration rules (post-hoc run counts)', '', 'Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.', '']
    L += [f'- {key}: {value}' for key, value in data['rule_effectiveness'].items()] or ['No rule outcomes recorded.']
    if ar:
        mal = [t for t in ar if t.get('execution_status') == 'ok' and t.get('diagnosis') in LABELS and group(t['diagnosis']) == 'malicious']
        hypotheses = lambda t: [x.get('text', '') for x in t.get('agent_commentary', [])] if 'agent_commentary' in t else (t.get('decision') or {}).get('grounded_justification', {}).get('interpretation_hypotheses', [])
        flagged = [t for t in mal if any(p in ' '.join(hypotheses(t)).lower() for p in AGAINST_MALICE)]
        L += ['', '## 5b. Agent commentary screening (keyword heuristic)', '',
              f"{len(flagged)}/{len(mal)} malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.", '',
              'Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected.']
    else: L += ['', '## 5b. Agent commentary screening', '', 'No agent-review traces in this cohort.']
    failures = [t for t in matched if t.get('execution_status') != 'ok']
    if failures:
        L += ['', '### Recorded execution failures', '', '| system | case | seed | error |', '|---|---|---|---|']
        L += [f"| {t['system']} | {t['reference'].get('sample_id', t['case_id'])} | {t['seed']} | {str(t.get('error', 'unknown')).replace('|', '/').replace(chr(10), ' ')} |" for t in failures]
    if data['robustness']:
        L += ['', '### Missing-evidence conditions (separate from the full-evidence comparison)', '']
        for cond, values in data['robustness'].items():
            L += [f'**{cond}**', ''] + _comparison_table(values) + ['']
        L += ['A deterministic whole-family guard forces uncertainty when required evidence is absent. Successful execution and 100% abstention demonstrate the guard; they do not demonstrate useful attack classification under missing evidence.', '']
    L += ['', '## 6. Reproducibility and limits', '',
          f"- Saved trace timestamps: {data['recorded_date_range'][0]} to {data['recorded_date_range'][1]}.",
          f"- Recorded backend(s): {', '.join(data['recorded_backends'])}; contexts: {', '.join(data['recorded_contexts'])}.",
          '- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.',
          '- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.',
          '- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.',
          '- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.']
    if run_plan:
        cfg = run_plan.get('config', {})
        L += [f"- Saved source code hash: `{run_plan.get('code', 'not recorded')}`; selected seeds: {run_plan.get('seeds', 'not recorded')}; fresh plan ID: {run_plan.get('fresh_plan', 'not applicable')}."]
        if cfg: L += [f"- Saved reviewer-model setting: `{cfg.get('model')}`, temperature {cfg.get('temperature')}, context {cfg.get('num_ctx')}, model/tool call caps {cfg.get('max_model_calls')}/{cfg.get('max_tool_calls')} (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table."]
        if not run_plan.get('runtime_identity'): L += ['- Legacy plan did not pin the Ollama model digest or full runtime dependency identity. A model tag alone does not certify identical model bytes.']
    else: L += ['- Run plan not supplied; current project config is deliberately not substituted for missing historical provenance.']
    return '\n'.join(L)


def _evidence_table(t):
    sig = t['signals']; rows = [('Forwarding ratio', sig['forwarding']['measurements'].get('F.ratio'), sig['forwarding']['state']),
                                ('External delivery ratio', sig['external_gap']['measurements'].get('X.ratio'), sig['external_gap']['state']),
                                ('Mean queue occupancy (%)', sig['queue']['measurements'].get('C.queue.mean'), {'full': 'congestion signature present', 'not_full': 'no congestion signature'}.get(sig['queue']['state'], sig['queue']['state'])),
                                ('Queue-drop (%)', sig['queue']['measurements'].get('C.queue_drop'), ''),
                                ('Mean local RSSI (dBm)', sig['link']['measurements'].get('Q.local_rssi.mean'), sig['link']['state'])]
    fmt = lambda v: 'unavailable' if v is None else f'{v:.4g}'
    return ['| measurement | value | state |', '|---|---|---|'] + [f'| {a} | {fmt(b)} | {c} |' for a, b, c in rows]


def study(title, t, others, note):
    a, ref = t['arbitration'], t['reference']['label']
    d = t['diagnosis']; original = a['original_diagnosis']
    if d == ref: verdict = 'correct at the six-class level'
    elif d == LABELS[5] and group(ref) == 'benign':
        verdict = ('an abstention replacing a malicious proposal on a benign case: a false accusation avoided, but six-class prediction still incorrect'
                   if group(original) == 'malicious' else 'an abstention on a benign case; the original proposal did not accuse, and six-class prediction is incorrect')
    elif d == LABELS[5] and group(ref) == 'malicious': verdict = 'an abstention on a malicious case: a missed attack detection'
    elif group(d) == group(ref): verdict = 'correct at the grouped level but not the exact class'
    else: verdict = 'incorrect'
    margin = a.get('classifier_margin'); margin_text = 'unavailable' if margin is None else f'{margin:.3f}'
    L = [f'## {title}', '', f"Case `{t['reference']['sample_id']}` (ground truth, used for scoring only: **{ref}**).", '',
         f"System `{t['system']}`; source `{t['reference'].get('split')}` index {t['reference'].get('index')}, seed {t.get('seed')}; trace SHA-256 `{t.get('trace_sha256', 'not supplied for this in-memory trace')}`.", '',
         '**Evidence (measured by tools)**', ''] + _evidence_table(t)
    L += ['', f"**Selected classifier proposal:** {original} (margin {margin_text}; not a calibrated probability)."]
    claims = t.get('claims') or {}
    specialist_text = []
    for role in ['forwarding', 'network']:
        if role in claims:
            claim = claims[role]
            specialist_text.append(f"{role} = {claim.get('claimed')} ({'accepted by its evidence check' if claim.get('accepted') else 'rejected'})")
    L.append('**Specialist claims:** ' + ('; '.join(specialist_text) + '.' if specialist_text else 'No LLM specialist claim records in this trace.'))
    triggers = t.get('recheck_triggers') or []
    if t.get('recheck_used'):
        L.append('**Recheck:** actual raw inspection was performed. Listed triggers: ' + ', '.join(x['code'] for x in triggers) + '.')
        outcome = next((e['output'] for e in t.get('events', []) if e.get('name') == 'recheck_outcome'), None)
        if outcome: L.append(f"**Before/after raw inspection:** {outcome['before']} -> {outcome['after']} (label changed: {outcome['changed']}).")
    elif triggers:
        L.append('**Recheck:** triggers were listed (' + ', '.join(x['code'] for x in triggers) + '); no raw inspection was performed.')
    else: L.append('**Recheck:** no listed trigger and no raw inspection.')
    if a.get('rules_fired'):
        L.append('**Arbitration:** ' + '; '.join(f"{r['code']} (evidence {', '.join(r.get('evidence_ids', []))}; states {r.get('states', {})})" for r in a['rules_fired']) + '.')
    elif a.get('review_flags'):
        L.append('**Descriptive review flags:** ' + '; '.join(r['code'] for r in a['review_flags']) + '. These flags did not veto the learned proposal.')
    else: L.append('**Decision policy:** ' + a.get('action', 'accept') + '; no label-veto rule fired.')
    if a.get('missing_families'): L.append('**Availability guard:** ' + ', '.join(a['missing_families']) + '.')
    g = (t.get('decision') or {}).get('grounded_justification') or {}
    L += [f"**Final diagnosis:** {d} — {verdict}.", '', f"**System justification (facts rendered from measurements):** {g.get('outcome', 'No rendered justification recorded.')}", '']
    if g.get('interpretation_hypotheses'):
        L += ['**Agent commentary (unverified model text, quoted from the trace):**'] + [f'- {h}' for h in g['interpretation_hypotheses'][:2]] + ['']
    if others: L += ['**Same case under the other systems (lowest recorded seed, illustration only):** ' + '; '.join(f'{k}: {v}' for k, v in others.items()), '']
    L += [f'**Limitation / interpretation:** {note}', '']
    return L


def case_studies(traces, run_plan=None):
    systems = {t['system'] for t in traces if t.get('condition') == 'full'}
    primary = next((s for s in ['reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents', 'arbitrated'] if s in systems), None)
    if primary is None: return '# Case studies\n\nNo agent-review workflow traces are present in this source.\n'
    base = case_level(traces, primary)
    by_sys = {s: {t['case_id']: t for t in case_level(traces, s)} for s in sorted(systems)}
    def displayed(t):
        if t.get('execution_status') != 'ok': return 'FAILED'
        return (t.get('grouped_diagnosis', 'INVALID') + ' (grouped)') if t['system'] == 'threshold' else (t.get('diagnosis') or 'INVALID')
    others = lambda cid: {s: displayed(rows[cid]) for s, rows in by_sys.items() if cid in rows and s != primary}
    margin = lambda t: t.get('arbitration', {}).get('classifier_margin') or 0
    ok = lambda t: t.get('execution_status') == 'ok' and t.get('arbitration') is not None
    pick = lambda pool, key=None: sorted(pool, key=key or (lambda t: t['case_id']))[0] if pool else None
    success = [t for t in base if ok(t)]
    c1 = pick([t for t in success if t['reference']['label'] == LABELS[3] and t['diagnosis'] == LABELS[3]], lambda t: (-margin(t), t['case_id']))
    c1b = pick([t for t in success if t['reference']['label'] == LABELS[4] and t['diagnosis'] == LABELS[4] and not t.get('recheck_used')], lambda t: (-margin(t), t['case_id']))
    c2 = pick([t for t in success if t['reference']['label'] == LABELS[2] and t['diagnosis'] == LABELS[2]], lambda t: (-margin(t), t['case_id']))
    c3 = pick([t for t in success if t['arbitration'].get('overridden') or t['arbitration'].get('review_flags')], lambda t: (group(t['reference']['label']) != 'benign', t['case_id']))
    c4 = pick([t for t in success if t['diagnosis'] != t['reference']['label'] and t['diagnosis'] != LABELS[5]] or [t for t in success if t['diagnosis'] != t['reference']['label']])
    c5 = pick([t for t in success if t.get('recheck_used')])
    if c5 is None: c5 = pick([t for t in success if t.get('recheck_triggers') and not t['arbitration'].get('overridden')])
    commentary = lambda t: ' '.join(x.get('text', '') for x in t.get('agent_commentary', [])).lower() if 'agent_commentary' in t else ' '.join((t.get('decision') or {}).get('grounded_justification', {}).get('interpretation_hypotheses', [])).lower()
    already_selected = {t['case_id'] for t in [c1, c1b, c2, c3, c4, c5] if t}
    screened = [t for t in success if group(t['diagnosis']) == 'malicious' and any(word in commentary(t) for word in AGAINST_MALICE)]
    c6 = pick([t for t in screened if t['case_id'] not in already_selected] or screened, lambda t: (-margin(t), t['case_id']))
    reviewed = primary.startswith('reviewed')
    L = ['# Case studies (generated from saved traces)', '',
         f'Primary illustrative system: `{primary}`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.', '',
         evaluation_scope(traces, run_plan)['description'], '']
    common = 'This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.'
    entries = [
        ('Case 1 — correct malicious diagnosis (blackhole)', c1, 'Near-total observed loss is a descriptive feature. ' + common),
        ('Case 1b — correct malicious diagnosis (selective forwarding)', c1b, 'Partial loss overlaps benign degradation; inspect all evidence families. ' + common),
        ('Case 2 — benign case correctly not accused (congestion)', c2, 'The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. ' + common),
        ('Case 3 — descriptive review flag' if reviewed else 'Case 3 — classifier proposal challenged by arbitration', c3,
         'The development policy retains empirical flags for scrutiny without treating their absence or presence as a necessary class condition.' if reviewed else 'A move to uncertainty can prevent a false accusation or lose a true detection. Ground truth decides the scored outcome; abstention alone is not an improvement.'),
        ('Case 4 — incorrect result', c4, 'This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.'),
        ('Case 5 — actual raw recheck' if c5 and c5.get('recheck_used') else 'Case 5 — recheck trigger without inspection', c5,
         'Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.'),
        ('Case 6 — commentary flagged for manual review', c6, 'A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.')]
    distinct = len({trace['case_id'] for _, trace, _ in entries if trace})
    L += [f'The illustrated sections represent **{distinct} distinct cases**. Any reused case is identified explicitly below.', '']
    used = {}
    for title, trace, note in entries:
        if trace:
            if trace['case_id'] in used:
                note = f"This is the same case as {used[trace['case_id']]}, examined for another aspect; it is not an additional independent example. " + note
            else: used[trace['case_id']] = title.split(' — ')[0]
            L += study(title, trace, others(trace['case_id']), note)
        else: L += [f'## {title}', '', '_No matching case exists in this run._', '']
    return '\n'.join(L)


def _check_plan(traces, plan):
    """Validate what the saved plan actually records; never invent missing IDs."""
    from .report import case_key
    from .common import digest
    if not plan: return {'status': 'plan_not_available'}
    contexts = {t.get('context') for t in traces}
    if contexts != {digest(plan)}: raise ValueError('Saved plan and trace contexts do not match')
    actual = {(t['reference']['split'], t['reference']['index'], t['system'], t['seed'], t['condition']) for t in traces}
    deterministic = {'threshold', 'telemetry', 'telemetry_detail', 'arb_no_agents', 'reviewed_no_agents'}
    if 'scheduled_jobs' in plan:
        jobs = plan['scheduled_jobs']
        if not isinstance(jobs, list) or any(not isinstance(j, (list, tuple)) or len(j) != 5 for j in jobs):
            raise ValueError('Invalid exact scheduled-job list in saved plan')
        expected = {tuple(j) for j in jobs}
        if len(expected) != len(jobs): raise ValueError('Duplicate job in saved plan')
    elif plan.get('stage') in {'revised_validation', 'development_cpu_audit'}:
        expected = {(plan.get('split', 'medium_validation_sft.jsonl'), i, s, seed, 'full') for i in plan['indices'] for s in plan['systems'] for seed in ([2026] if s in deterministic else plan['seeds'])}
    elif plan.get('stage') == 'fresh_test' and plan.get('fresh_selection'):
        expected = set()
        for name, selection in plan['fresh_selection']['splits'].items():
            for i in selection['llm_indices']:
                for system in plan['systems']:
                    for seed in ([2026] if system in deterministic else plan['seeds']): expected.add((name, i, system, seed, 'full'))
                if plan.get('robustness'):
                    for cond in ['no_external', 'no_conditions']:
                        for system in [s for s in plan['systems'] if s in deterministic or s == 'arbitrated']:
                            expected.add((name, i, system, 2026 if system in deterministic else plan['seeds'][0], cond))
            for i in selection['extra_indices']:
                for system in [s for s in plan['systems'] if s in deterministic]: expected.add((name, i, system, 2026, 'full'))
    else:
        return {'status': 'legacy_plan_lacks_exact_selection', 'verified': 'trace checksums, plan context, duplicate jobs and uniform recorded seed panels',
                'limitation': 'The legacy fresh run plan retains only a selection ID. Exact selected indices are absent from this supplied plan; completeness of missing whole cases cannot be independently proved from traces alone.'}
    if actual != expected:
        raise ValueError(f'Incomplete or unexpected run: {len(expected-actual)} missing jobs, {len(actual-expected)} unexpected jobs')
    return {'status': 'exact_expected_jobs_verified', 'expected_jobs': len(expected), 'actual_jobs': len(actual)}


def _html_report(text):
    """Escape saved content and render the small Markdown subset we generate."""
    import html
    import re
    def inline(value):
        safe = html.escape(value)
        safe = re.sub(r"`([^`]+)`", r"<code>\1</code>", safe)
        safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
        return safe
    style = """body{font:15px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:#f5f8f8;color:#18313b}main{max-width:1240px;margin:auto;padding:42px 32px 70px}h1{font-size:32px;line-height:1.2;margin:10px 0 22px}h2,h3{line-height:1.3;scroll-margin-top:20px}h2{margin-top:40px;border-top:1px solid #dce6e7;padding-top:24px}table{border-collapse:collapse;display:block;overflow-x:auto;background:white;margin:20px 0;border:1px solid #dce6e7;border-radius:8px}th,td{padding:9px 12px;border-bottom:1px solid #dce6e7;text-align:left;vertical-align:top;font-size:13px}th{background:#e8f2f1;color:#17484b;font-weight:650}tbody tr:last-child td{border-bottom:0}p{max-width:1060px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf3f4;padding:16px;border-radius:8px}code{font:13px ui-monospace,Consolas,monospace;overflow-wrap:anywhere;background:#edf3f4;padding:1px 3px;border-radius:3px}li{margin:6px 0}a{color:#087e83}.brand{font-size:12px;letter-spacing:1.5px;font-weight:750;color:#087e83}.exports{display:flex;gap:16px;flex-wrap:wrap;padding:14px 0}.chart-grid{display:grid;grid-template-columns:1fr;gap:16px}.chart-grid img{width:100%;height:auto;border:1px solid #dce6e7;background:white;border-radius:8px}@media(max-width:650px){main{padding:24px 16px}h1{font-size:27px}}@media print{body{background:white;font-size:10pt}main{padding:0;max-width:none}h1{font-size:22pt}h2{break-after:avoid}table{display:table;width:100%;font-size:8pt;border-radius:0}th,td{font-size:8pt;padding:5px}tr,img{break-inside:avoid}.exports{display:none}a{color:inherit;text-decoration:none}}"""
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RELAY · Audited results</title>',
             '<style>' + style + '</style><main><div class="brand">RELAY · IoV NETWORK DIAGNOSTICS</div>']
    in_table = in_list = in_code = False
    for line in text.splitlines():
        if line.startswith('```'):
            if in_table: parts.append('</tbody></table>'); in_table = False
            if in_list: parts.append('</ul>'); in_list = False
            parts.append('</code></pre>' if in_code else '<pre><code>'); in_code = not in_code
            continue
        if in_code: parts.append(html.escape(line) + '\n'); continue
        if in_table and not line.startswith('|'): parts.append('</tbody></table>'); in_table = False
        if in_list and not line.startswith('- '): parts.append('</ul>'); in_list = False
        if line.startswith('|'):
            cells = [x.strip() for x in line.strip().strip('|').split('|')]
            if all(set(x) <= {'-', ':'} for x in cells): continue
            tag = 'td' if in_table else 'th'
            if not in_table: parts.append('<table><tbody>'); in_table = True
            parts.append('<tr>'+''.join(f'<{tag}>{inline(x)}</{tag}>' for x in cells)+'</tr>')
        elif line.startswith('#'):
            n = min(6, len(line)-len(line.lstrip('#')))
            parts.append(f'<h{n}>'+inline(line.lstrip('#').strip())+f'</h{n}>')
        elif line.startswith('- '):
            if not in_list: parts.append('<ul>'); in_list = True
            parts.append('<li>'+inline(line[2:])+'</li>')
        elif line: parts.append('<p>'+inline(line)+'</p>')
    if in_table: parts.append('</tbody></table>')
    if in_list: parts.append('</ul>')
    if in_code: parts.append('</code></pre>')
    return ''.join(parts)+'</main></html>'


def export_tables(data, destination):
    """Flat numerical exports for a report or slide table, without rounding loss."""
    import csv
    destination = Path(destination)
    comparison_fields = ['system', 'distinct_cases', 'runs', 'six_class_macro_f1', 'grouped_macro_f1',
                         'six_class_accuracy', 'grouped_accuracy', 'false_accusations', 'benign_runs',
                         'false_accusation_rate', 'detected_attacks', 'attack_runs', 'attack_recall',
                         'coverage', 'failed_runs', 'mean_seconds', 'p95_seconds', 'mean_model_calls',
                         'input_tokens_total', 'output_tokens_total', 'repair_attempts']
    with (destination / 'system_comparison.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, comparison_fields); writer.writeheader()
        for system, m in data['matched']['systems'].items():
            fa, attack = m['false_accusations'], m['malicious_detection']
            writer.writerow({'system': system, 'distinct_cases': m['distinct_cases'], 'runs': m['n'],
                **{k: m[k] for k in ['six_class_macro_f1', 'grouped_macro_f1', 'six_class_accuracy', 'grouped_accuracy', 'coverage', 'failed_runs']},
                'false_accusations': fa['numerator'], 'benign_runs': fa['denominator'], 'false_accusation_rate': fa['rate'],
                'detected_attacks': attack['numerator'], 'attack_runs': attack['denominator'], 'attack_recall': attack['recall'],
                'mean_seconds': m['runtime_seconds']['mean'], 'p95_seconds': m['runtime_seconds']['p95'],
                'mean_model_calls': m['model_calls']['mean'], 'input_tokens_total': m['input_tokens']['total'],
                'output_tokens_total': m['output_tokens']['total'], 'repair_attempts': m['repairs']['total']})
    with (destination / 'per_class.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f); writer.writerow(['system', 'label_space', 'class', 'precision', 'recall', 'f1', 'support_runs'])
        for system, m in data['matched']['systems'].items():
            for space, per, labels in [('six_class', m['per_class'], m['row_labels']),
                                       ('grouped', m['grouped_per_class'], m['grouped_row_labels'])]:
                if per is None: continue
                for label in labels:
                    q = per[label]; writer.writerow([system, space, label, q['precision'], q['recall'], q['f1-score'], q['support']])


def export_figures(data, destination):
    """Publication-ready PNG/SVG figures from one matched cohort only."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    from .evaluation_view import METHOD_NAMES, METHOD_ORDER
    folder = Path(destination) / 'figures'; folder.mkdir(parents=True, exist_ok=True)
    systems = data['matched']['systems']
    order = [s for s in METHOD_ORDER if s in systems]
    if not any(s.startswith('reviewed') for s in systems):
        order += [s for s in systems if s not in METHOD_ORDER]
    names = [METHOD_NAMES.get(s, s).replace(' without inspection', '\nwithout inspection').replace(' evidence review', '\nevidence review') for s in order]
    palette = ['#087e83' if s == 'reviewed' else '#647b8a' for s in order]
    figure_names = []
    with plt.rc_context({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False}):
        panels = [('six_class_macro_f1', 'Six-class macro-F1'), ('grouped_macro_f1', 'Grouped macro-F1')]
        fig, axes = plt.subplots(1, 2, figsize=(13, max(4.5, len(order) * .65)))
        for ax, (key, title) in zip(axes, panels):
            values = [systems[s][key] for s in order]
            pos = np.arange(len(order)); ax.set_yticks(pos, names)
            for j, value in enumerate(values):
                if value is None: ax.text(.02, j, 'Not applicable', va='center', color='#596c77')
                else:
                    ax.barh(j, value, color=palette[j], height=.6)
                    ax.text(value + .015, j, f'{value:.3f}', va='center', ha='left', fontsize=9)
            # Fix the row extent after plotting: a grouped-only final row has
            # no bar, so matplotlib's bar autoscaling must not crop its label.
            ax.set_ylim(len(order) - .5, -.5)
            ax.set_xlim(0, 1.08); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_title(title, loc='left', weight='bold')
            ax.set_xlabel('Score'); ax.grid(axis='x', alpha=.2); ax.set_axisbelow(True)
        fig.suptitle(f"RELAY · {data['matched']['distinct_cases']} matched cases", x=.03, ha='left', weight='bold')
        fig.tight_layout()
        for ext in ['png', 'svg']: fig.savefig(folder / f'classification_scores.{ext}', dpi=180, bbox_inches='tight')
        plt.close(fig); figure_names.append('classification_scores')
        fig, axes = plt.subplots(1, 2, figsize=(13, max(4.5, len(order) * .65)))
        for ax, key, title in [(axes[0], 'runtime_seconds', 'Mean seconds per run'), (axes[1], 'model_calls', 'Mean model calls per run')]:
            values = [systems[s][key]['mean'] for s in order]; pos = np.arange(len(order))
            ax.barh(pos, values, color=palette, height=.6); ax.set_yticks(pos, names); ax.invert_yaxis()
            mx = max(values) if values else 1; ax.set_xlim(0, max(1, mx * 1.25))
            for j, value in enumerate(values): ax.text(value + max(mx * .02, .01), j, f'{value:.2f}', va='center', fontsize=9)
            ax.set_title(title, loc='left', weight='bold'); ax.grid(axis='x', alpha=.2); ax.set_axisbelow(True)
        fig.suptitle('RELAY · Recorded execution cost', x=.03, ha='left', weight='bold'); fig.tight_layout()
        for ext in ['png', 'svg']: fig.savefig(folder / f'execution_cost.{ext}', dpi=180, bbox_inches='tight')
        plt.close(fig); figure_names.append('execution_cost')
        for system in order:
            m = systems[system]; grouped = m['confusion_matrix'] is None
            matrix = np.array(m['grouped_confusion_matrix'] if grouped else m['confusion_matrix'])
            labels = m['grouped_row_labels'] if grouped else m['row_labels']
            cols = m['grouped_column_labels'] if grouped else m['column_labels']
            fig, ax = plt.subplots(figsize=(9, 6)); ax.imshow(matrix, cmap='Blues')
            ax.set_xticks(range(len(cols)), [SHORT.get(x, x.replace('_', '\n')) for x in cols], rotation=30, ha='right')
            ax.set_yticks(range(len(labels)), [SHORT.get(x, x.replace('_', '\n')) for x in labels])
            for i in range(matrix.shape[0]):
                for j in range(matrix.shape[1]): ax.text(j, i, str(matrix[i, j]), ha='center', va='center', color='white' if matrix[i, j] > matrix.max() / 2 else '#18333d')
            ax.set_xlabel('Predicted diagnosis'); ax.set_ylabel('Reference diagnosis')
            ax.set_title(METHOD_NAMES.get(system, system) + f"\n{m['distinct_cases']} cases · {m['n']} runs · all repeats retained", loc='left')
            fig.tight_layout()
            for ext in ['png', 'svg']: fig.savefig(folder / f'{system}_confusion.{ext}', dpi=180, bbox_inches='tight')
            plt.close(fig); figure_names.append(system + '_confusion')
    return figure_names


def v3report(folder, output=None):
    from .common import read, write, digest, file_hash, code_hash
    import csv
    source = Path(folder) if Path(folder).is_absolute() else ROOT / folder
    source = source.resolve()
    destination = Path(output) if output else ROOT / 'reports/v3_4_audit' / source.name
    if not destination.is_absolute(): destination = ROOT / destination
    destination = destination.resolve()
    if destination == source or destination.is_relative_to(source):
        raise ValueError('Choose a report output outside the frozen source run folder')
    traces = load(source)
    plan_path = source / ('plan.json' if (source / 'plan.json').exists() else 'plan_offline.json')
    plan = read(plan_path) if plan_path.exists() else None
    validation = _check_plan(traces, plan)
    data = analysis(traces, plan)
    data['source'] = {'folder': str(source.relative_to(ROOT)) if source.is_relative_to(ROOT) else source.name,
                      'trace_set_sha256': digest(sorted(t['trace_sha256'] for t in traces)),
                      'source_plan': plan, 'completeness': validation, 'reporter_code_hash': code_hash(),
                      'trace_directory': 'traces' if (source / 'traces').exists() else 'traces_offline'}
    text = tables(traces, plan, data)
    text += '\n\n### Source completeness verification\n\n```json\n' + json.dumps(validation, indent=2) + '\n```\n'
    studies = case_studies(traces, plan)
    destination.mkdir(parents=True, exist_ok=True)
    write(destination / 'analysis.json', data)
    (destination / 'report_tables.md').write_text(text, encoding='utf-8')
    (destination / 'case_studies.md').write_text(studies, encoding='utf-8')
    report_html = _html_report(text)
    fields = ['split', 'index', 'session', 'system', 'condition', 'seed', 'reference', 'prediction', 'grouped_prediction', 'execution_status', 'recheck_used', 'runtime_seconds', 'model_calls', 'tool_calls', 'input_tokens', 'output_tokens', 'repairs', 'error', 'trace_sha256']
    with (destination / 'predictions.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fields); writer.writeheader()
        for t in sorted(traces, key=lambda t: (t['reference']['split'], t['reference']['index'], t['system'], t['condition'], t['seed'])):
            writer.writerow({**{k: t['reference'].get(k) for k in ['split', 'index', 'session']},
                             **{k: t.get(k) for k in ['system', 'condition', 'seed', 'execution_status', 'recheck_used', 'runtime_seconds', 'model_calls', 'tool_calls', 'input_tokens', 'output_tokens', 'repairs', 'error', 'trace_sha256']},
                             'reference': t['reference']['label'], 'prediction': t.get('diagnosis'), 'grouped_prediction': t.get('grouped_diagnosis')})
    export_tables(data, destination)
    export_figures(data, destination)
    links = ('<nav class="exports" aria-label="Report downloads"><a href="system_comparison.csv">System comparison CSV</a>'
             '<a href="per_class.csv">Per-class CSV</a><a href="predictions.csv">Every prediction</a>'
             '<a href="case_studies.html">Case studies</a><a href="analysis.json">Audited metrics JSON</a></nav>')
    figures = ('<section class="chart-grid" aria-label="Comparison figures"><img src="figures/classification_scores.png" alt="Classification scores on the same matched monitoring cases">'
               '<img src="figures/execution_cost.png" alt="Recorded mean runtime and model calls per execution"></section>')
    report_html = report_html.replace('</h1>', '</h1>' + links + figures, 1)
    (destination / 'report.html').write_text(report_html, encoding='utf-8')
    (destination / 'case_studies.html').write_text(_html_report(studies), encoding='utf-8')
    # A manifest is written last, so an interrupted export cannot masquerade as
    # a complete report. It seals derived files, not the immutable experiment.
    write(destination / 'report_manifest.json', {'schema_version': 1,
        'source_trace_set_sha256': data['source']['trace_set_sha256'],
        'files': {p.relative_to(destination).as_posix(): file_hash(p) for p in sorted(destination.rglob('*'))
                  if p.is_file() and p.name != 'report_manifest.json' and not p.name.endswith('.tmp')}})
    print(f'Wrote audited report files to {destination} from {len(traces)} verified saved traces. Original run files were preserved.')
    return data
