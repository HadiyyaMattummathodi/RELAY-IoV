"""Verified, read-only data for the dashboard's Performance evaluation page.

One saved experiment is shown at a time. Source selection never pools scores
across versions or case cohorts, and a report cannot conceal a failed run.
"""
from copy import deepcopy
from pathlib import Path

from .common import ROOT, code_hash, contained, digest, file_hash, read

METHOD_NAMES = {
    'reviewed': 'Multi-agent evidence review',
    'reviewed_single': 'Single-agent review',
    'reviewed_no_recheck': 'Multi-agent review without inspection',
    'reviewed_no_agents': 'Deterministic evidence review',
    'telemetry': 'Telemetry classifier',
    'telemetry_detail': 'Detailed telemetry classifier',
    'threshold': 'Fixed threshold baseline',
    'arbitrated': 'Historical arbitration',
    'arb_no_recheck': 'Historical arbitration without inspection',
    'arb_single': 'Historical single-agent arbitration',
    'arb_no_agents': 'Historical deterministic arbitration',
    'single': 'Historical single agent',
    'collaborative': 'Historical collaborative agents',
}
METHOD_ORDER = ['reviewed', 'reviewed_single', 'reviewed_no_recheck',
                'reviewed_no_agents', 'telemetry', 'telemetry_detail', 'threshold']
DISPLAY_METHODS = ['reviewed', 'reviewed_single', 'reviewed_no_recheck',
                   'reviewed_no_agents', 'telemetry', 'threshold']
_CACHE = {}


def _candidate_reports(root):
    candidates = []
    for parent in [root / 'reports/v3_4_audit', root / 'reports/v3_3_audit']:
        for path in parent.glob('*/analysis.json'):
            try:
                data = read(path); systems = data['matched']['systems']
                if not any(s.startswith('reviewed') for s in systems): continue
                plan = data.get('source', {}).get('source_plan') or {}
                stage = plan.get('stage', '')
                preflight = stage.startswith('preflight') or 'smoke' in str(plan.get('tag', ''))
                # Prefer an evaluation with the main method over a CPU-only
                # development audit, and a full evaluation over a smoke check.
                rank = (not preflight, 'reviewed' in systems,
                        data.get('recorded_date_range', ['', ''])[-1],
                        parent.name == 'v3_4_audit')
                candidates.append((rank, path, data))
            except (OSError, ValueError, KeyError, TypeError):
                continue
    return sorted(candidates, key=lambda x: x[0], reverse=True)


def _fingerprint(root, report_file, data):
    source = data.get('source', {})
    source_folder = contained(root, source.get('folder', ''))
    if not source_folder.is_dir(): raise ValueError('The source experiment for this report is unavailable')
    traces = source_folder / source.get('trace_directory', 'traces')
    if not traces.exists(): traces = source_folder / 'traces_offline'
    paths = [report_file] + sorted(traces.glob('*.json'))
    paths += [p for p in (source_folder / 'plan.json', source_folder / 'plan_offline.json') if p.is_file()]
    paths += [p for p in report_file.parent.rglob('*') if p.is_file() and p != report_file]
    if not any(p.parent == traces for p in paths): raise ValueError('The source experiment has no saved traces')
    return source_folder, tuple((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in paths)


def verify_report(root, report_file, data=None):
    """Verify a derived report against its original trace set and saved plan."""
    from .v3report import load, _check_plan, cohorts
    from .report import metrics
    root, report_file = Path(root).resolve(), Path(report_file).resolve()
    if not report_file.is_relative_to(root / 'reports'): raise ValueError('Report is outside the project reports directory')
    data = data or read(report_file)
    source = data.get('source', {})
    source_folder = contained(root, source.get('folder', ''))
    traces = load(source_folder)
    if digest(sorted(t['trace_sha256'] for t in traces)) != source.get('trace_set_sha256'):
        raise ValueError('Report and saved trace set do not match; regenerate the report')
    plan_path = source_folder / ('plan.json' if (source_folder / 'plan.json').exists() else 'plan_offline.json')
    plan = read(plan_path) if plan_path.exists() else None
    if plan != source.get('source_plan'):
        raise ValueError('Report and saved experiment plan do not match')
    completeness = _check_plan(traces, plan)
    matched, _, _ = cohorts(traces)
    actual_systems = {t['system'] for t in matched}
    reported_systems = data.get('matched', {}).get('systems', {})
    if actual_systems != set(reported_systems):
        raise ValueError('Report methods do not match the saved experiment')
    for system in actual_systems:
        measured = metrics([t for t in matched if t['system'] == system])
        for field in ['n', 'distinct_cases', 'six_class_macro_f1', 'grouped_macro_f1',
                      'confusion_matrix', 'grouped_confusion_matrix', 'failed_runs',
                      'false_accusations', 'malicious_detection', 'coverage']:
            if measured[field] != reported_systems[system].get(field):
                raise ValueError('Report metrics differ from saved traces: ' + system + '/' + field)
    manifest_path = report_file.parent / 'report_manifest.json'
    if manifest_path.exists():
        manifest = read(manifest_path)
        if manifest.get('source_trace_set_sha256') != source.get('trace_set_sha256'):
            raise ValueError('Report manifest identifies a different source trace set')
        for relative, expected in manifest.get('files', {}).items():
            path = contained(report_file.parent, relative)
            if not path.is_file() or file_hash(path) != expected:
                raise ValueError('Report export is missing or changed: ' + relative)
    elif data.get('report_schema', 0) >= 3:
        raise ValueError('Report generation is incomplete; its completion manifest is missing')
    return traces, plan, completeness


def evaluation_summary(root=None):
    """Return one coherent verified cohort, suitable for JSON serialization."""
    root = Path(root or ROOT).resolve()
    candidates = _candidate_reports(root)
    if not candidates:
        return {'status': 'empty', 'title': 'Performance evaluation', 'systems': [],
                'notes': ['No audited evaluation for the current review methods is available.'], 'downloads': []}
    _, report_file, data = candidates[0]
    try:
        source_folder, fingerprint = _fingerprint(root, report_file, data)
        current = code_hash()
        key = (str(root), str(report_file), current, fingerprint)
        if key in _CACHE: return deepcopy(_CACHE[key])
        traces, plan, completeness = verify_report(root, report_file, data)
        # Older reports may lack the repaired behavioural diagnostics. Recompute
        # those from verified traces, not from the old display summary.
        from .revised import collapse_report, execution_diagnostics, recheck_effectiveness
        from .v3report import cohorts, evaluation_scope
        matched, _, _ = cohorts(traces)
        inspection = recheck_effectiveness(matched)
        diagnostics = execution_diagnostics(matched)
        diversity = collapse_report(matched)
        scope = evaluation_scope(traces, plan)
        source = data['source']; saved_code = (plan or {}).get('code')
        source_matches = bool(saved_code and saved_code == current)
        names = [s for s in DISPLAY_METHODS if s in data['matched']['systems']]
        systems = [{'id': s, 'name': METHOD_NAMES[s], **data['matched']['systems'][s],
                    'inspection': inspection.get(s), 'stability': data.get('seed_stability', {}).get(s),
                    'response_validation': diagnostics.get(s)} for s in names]
        failed = [t for t in traces if t.get('execution_status') != 'ok']
        matched_failed = [t for t in matched if t.get('execution_status') != 'ok']
        downloads = []
        labels = {'report.html': 'Full results', 'report_tables.md': 'Report tables',
                  'case_studies.html': 'Case studies', 'case_studies.md': 'Case studies (Markdown)',
                  'predictions.csv': 'Predictions and failures', 'analysis.json': 'Audited metrics',
                  'system_comparison.csv': 'System comparison (CSV)', 'per_class.csv': 'Per-class results (CSV)',
                  'figures/classification_scores.png': 'Classification chart (PNG)',
                  'figures/classification_scores.svg': 'Classification chart (SVG)',
                  'figures/execution_cost.png': 'Execution cost chart (PNG)'}
        for filename, label in labels.items():
            path = report_file.parent / filename
            if path.is_file(): downloads.append({'label': label, 'path': path.relative_to(root).as_posix()})
        comparisons = {'vs_telemetry': {s: v for s, v in data['matched'].get('paired_vs_telemetry', {}).items() if s in names},
                       'vs_no_agents': {s: v for s, v in data['matched'].get('paired_vs_reviewed_no_agents', {}).items() if s in names}}
        notes = [scope['description'],
                 'Repeated seeds are executions of the same monitoring cases. Matched comparisons average seeds within each case.',
                 'False accusations count benign cases called malicious. Attack recall, coverage and failures must be read alongside that rate.']
        if not source_matches: notes.append('These recorded results belong to an earlier source snapshot; they do not measure the current installed code.')
        if failed: notes.append(f'{len(failed)} failed executions remain in their evidence-condition results.')
        result = {'status': 'available', 'title': scope['title'], 'systems': systems,
                  'primary_system': 'reviewed' if 'reviewed' in names else names[0],
                  'source': {'folder': source_folder.relative_to(root).as_posix(), 'run_label': source_folder.name,
                             'source_code': saved_code, 'reporter_code': source.get('reporter_code_hash'),
                             'source_matches_current': source_matches, 'current_code': current,
                             'recorded_start': data.get('recorded_date_range', [None, None])[0],
                             'recorded_end': data.get('recorded_date_range', [None, None])[-1],
                             'completeness': completeness, 'trace_count': len(traces),
                             'distinct_cases': data['matched']['distinct_cases'], 'source_kind': scope['kind'],
                             'matched_runs': data['matched']['runs'], 'seeds': (plan or {}).get('seeds'),
                             'failed_runs': len(failed), 'matched_failed_runs': len(matched_failed),
                             'selection': (plan or {}).get('selection')},
                  'comparisons': comparisons, 'specialist_diversity': diversity,
                  'downloads': downloads, 'notes': notes,
                  'by_split': {split: {s: m for s, m in values.items() if s in names}
                               for split, values in data['matched'].get('by_split', {}).items()},
                  'robustness': {condition: {s: m for s, m in values.items() if s in names}
                                 for condition, values in data.get('robustness', {}).items()},
                  'failures': [{'system': t['system'], 'case_id': t['reference'].get('sample_id', t.get('case_id')),
                                'condition': t.get('condition', 'full'), 'seed': t['seed'], 'error': t.get('error')} for t in failed]}
        _CACHE.clear(); _CACHE[key] = deepcopy(result)
        return result
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'status': 'error', 'title': 'Performance evaluation', 'systems': [], 'downloads': [],
                'notes': ['The selected report could not be verified against its saved experiment.'], 'error': str(exc)}
