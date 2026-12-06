"""Fixed local completion protocol: regression preflight, validation, then final assessment.

The new assessment selection is made before scoring. All recorded prior test
exposures, development sessions and duplicate telemetry are excluded. An old
selection is never regenerated or advertised as unseen. No model is trained here.
"""
from pathlib import Path
import hashlib
import json
import tempfile
import zipfile

from iov.data import load_dataset
from iov.locking import exclusive
from iov.schemas import LABELS
from .common import ROOT, code_hash, contained, digest, file_hash, now, read, write
from .data import SPLITS, check_data_plan, development

REVIEWED = ['reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents']
LLM = ['reviewed', 'reviewed_single', 'reviewed_no_recheck']
CONTROLS = ['reviewed_no_agents', 'telemetry', 'telemetry_detail', 'threshold']
PREFLIGHT_CASES = {
    51: '732e99cc77c7d8de1fd9', 169: 'a97e784d45b9f0107eb4',
    254: 'ad59e6bed5bce3d71a07', 469: '2ee7adc91af5b0b74ff7',
    486: 'b335804b2959e0ee1e90', 565: '818f24c15258423bff9a',
}
PREREGISTERED = {
    'primary': 'Six-class macro-F1 of multi-agent evidence review compared with telemetry on the identical selected cases.',
    'secondary': 'False accusations, malicious recall, coverage, execution failures, runtime, calls and tokens; report all trade-offs.',
    'ablations': 'Compare multi-agent review with a single reviewer, no inspection and deterministic evidence review.',
    'uncertainty': 'Three configured LLM seeds per case. Average within cases; bootstrap distinct cases or sessions. Repeats are not new cases.',
    'inspection': 'Count actual inspections, before/after corrections and harms. A trigger or discussion alone is not inspection.',
    'missing_evidence': 'Separately remove whole external-report and network-condition families. This tests abstention guards, not retained diagnosis accuracy.',
    'failure_policy': 'Retain failed runs in scheduled denominators. No selective retries or removal.',
    'freeze': 'No thresholds, prompts, routing, models or selection changes after assessment results are inspected. Negative results remain findings.',
}


def scheduled(jobs):
    return [list(job[2:]) for job in jobs]


def _preflight_schedule(indices, controls, seeds):
    rows = []
    for i in indices:
        for system in ['telemetry', 'reviewed_no_agents', *LLM]:
            chosen = seeds if system == 'reviewed_single' else [42] if system in LLM else [2026]
            rows += [('medium_validation_sft.jsonl', i, system, seed, 'full') for seed in chosen]
    rows += [('medium_validation_sft.jsonl', i, system, 42, condition)
             for i in controls for condition in ['no_external', 'no_conditions'] for system in REVIEWED]
    return rows


def freeze_source(folder, plan):
    """Preserve the exact source underlying an experiment, independently of reports."""
    path = Path(folder) / 'source_snapshot.zip'
    with exclusive(path.with_suffix('.zip.lock')):
        files = [p for name in ['relay', 'iov'] for p in (ROOT/name).rglob('*')
                 if p.is_file() and p.suffix in {'.py', '.txt', '.html', '.css', '.js'}]
        # Hash and archive the same captured bytes. Reopening each source after
        # hashing could publish a snapshot whose contents did not match its ID.
        contents = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in sorted(files)}
        hashes = {name: hashlib.sha256(value).hexdigest() for name, value in contents.items()}
        expected = digest(hashes)
        if expected != plan['code']:
            raise ValueError('Source changed while preparing the experiment; no jobs have started.')
        requirements = (ROOT/'requirements.txt').read_bytes()
        expected_names = set(contents) | {'source_identity.json', 'config.json', 'requirements.txt'}
        if path.exists():
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                if len(names) != len(set(names)) or set(names) != expected_names:
                    raise ValueError('Saved source snapshot has missing, duplicate or unexpected entries.')
                saved = json.loads(archive.read('source_identity.json'))
                if saved.get('code_hash') != expected or saved.get('files') != hashes:
                    raise ValueError('Saved source snapshot does not match this experiment.')
                if any(hashlib.sha256(archive.read(name)).hexdigest() != h for name, h in hashes.items()):
                    raise ValueError('Saved source snapshot changed.')
                if (json.loads(archive.read('config.json')) != plan['config']
                        or archive.read('requirements.txt') != requirements):
                    raise ValueError('Saved source snapshot configuration or requirements changed.')
            return
        with tempfile.NamedTemporaryFile(prefix='.source_snapshot_', suffix='.incomplete',
                                         dir=path.parent, delete=False) as handle:
            temp = Path(handle.name)
        try:
            with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED) as archive:
                for name, value in contents.items(): archive.writestr(name, value)
                archive.writestr('source_identity.json', json.dumps({'code_hash': expected, 'files': hashes}, indent=2))
                archive.writestr('config.json', json.dumps(plan['config'], indent=2))
                archive.writestr('requirements.txt', requirements)
            if code_hash() != expected:
                raise ValueError('Source changed while freezing the experiment; no jobs have started.')
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def _run(folder, plan, jobs, cfg, workers=1):
    from .experiments import execute_jobs, guarded_plan
    from .revised import summarize, markdown
    from .v3report import v3report
    if plan.get('stage') == 'assessment_v3_4':
        selection = plan.get('selection', {})
        binding = selection.get('assessment_binding', {})
        if (selection.get('code_at_selection') != plan.get('code')
                or binding.get('tag') != plan.get('tag')
                or binding.get('config_sha256') != file_hash(ROOT/'config.json')
                or binding.get('policy_sha256') != file_hash(ROOT/'artifacts/policy.json')
                or binding.get('runtime_identity') != plan.get('runtime_identity')
                or read(ROOT/'config.json') != cfg):
            raise ValueError('Assessment execution differs from its frozen selection protocol; no jobs have started.')
    plan['scheduled_jobs'] = scheduled(jobs)
    context = guarded_plan(folder, plan)
    freeze_source(folder, plan)
    if code_hash() != plan['code']:
        raise ValueError('Source changed after its snapshot was frozen; no jobs have started.')
    traces = execute_jobs(jobs, Path(folder)/'traces', cfg, plan['backend'], workers, None, context)
    if code_hash() != plan['code']:
        raise ValueError('Source changed during the experiment. Saved traces were preserved; do not combine them with a different source.')
    full = [t for t in traces if t['condition'] == 'full']
    expected_full = sum(job[-1] == 'full' for job in jobs)
    summary = summarize(full, expected_full)
    summary['execution'] = {'scheduled_runs': len(jobs), 'completed_runs': len(traces),
                            'complete': len(traces) == len(jobs),
                            'failed_runs': sum(t.get('execution_status') != 'ok' for t in traces)}
    guards = [t for t in traces if t['condition'] != 'full']
    summary['availability_guards'] = {
        'runs': len(guards),
        'failed_runs': sum(t.get('execution_status') != 'ok' for t in guards),
        'unexpected_decisions': sum(t.get('diagnosis') != 'uncertain_needs_more_evidence' for t in guards),
        'unexpected_model_calls': sum(t.get('model_calls', 0) for t in guards),
        'scope': 'Whole-family abstention and zero model calls; not evidence of diagnosis under partial data.',
    }
    summary['protocol'] = plan['stage']
    write(Path(folder)/'summary.json', summary)
    (Path(folder)/'summary.md').write_text(markdown(summary) + '\n\n## Availability guards\n\n' +
        json.dumps(summary['availability_guards'], indent=2) + '\n', encoding='utf-8')
    # Reports are generated even when an execution failed, so failure evidence is
    # available without requiring the user to discover a second command.
    v3report(folder)
    return summary


def preflight(tag='v3_4_preflight', workers=1):
    from .experiments import config, evaluation_identity, validate_run_options
    cfg = config(); seeds = validate_run_options(cfg, workers=workers, tag=tag)
    if len(seeds) < 3:
        raise ValueError('The release preflight requires three distinct configured seeds.')
    _, _, cases, targets, counts = development()
    for i, identity in PREFLIGHT_CASES.items():
        if cases[i].case_id != identity:
            raise ValueError('Regression case identity changed; restore the supplied dataset.')
    controls = [min((i for i, t in enumerate(targets) if t.label == label),
                    key=lambda i: digest(['v3_4_preflight_control', i])) for label in LABELS]
    indices = sorted(set(PREFLIGHT_CASES) | set(controls))
    jobs = [(cases[row[1]], targets[row[1]], *row) for row in _preflight_schedule(indices, controls, seeds)]
    backend = read(ROOT/'artifacts/policy.json')['backend']
    plan = {'stage': 'preflight_v3_4', 'tag': tag, 'code': code_hash(), 'config': cfg, 'backend': backend,
            'workers': workers, 'data': counts, 'indices': indices, 'control_indices': controls, 'seeds': seeds,
            'selection': 'Six known citation/inspection/audit regression cases plus one deterministic control per development class.',
            'scope': 'Targeted functional check on development cases; not a representative performance estimate.',
            'runtime_identity': evaluation_identity(cfg, backend, True)}
    return _run(ROOT/'runs'/tag, plan, jobs, cfg, workers)


def _selection_indices(obj):
    """Recognize recorded selection formats; never read labels for ranking."""
    found = {name: set() for name in SPLITS}
    if not isinstance(obj, dict): return found
    for name, spec in obj.get('splits', {}).items():
        if name not in found or not isinstance(spec, dict): continue
        for field in ['indices', 'llm_indices', 'extra_indices']:
            values = spec.get(field, [])
            if not isinstance(values, list) or any(type(i) is not int or i < 0 for i in values):
                raise ValueError('A recorded selection has invalid indices for ' + name)
            found[name].update(values)
    for field in ['data_plan', 'fresh_plan', 'fresh_selection', 'selection']:
        if isinstance(obj.get(field), dict):
            child = _selection_indices(obj[field])
            for name in found: found[name].update(child[name])
    for row in obj.get('scheduled_jobs', []):
        if isinstance(row, list) and len(row) == 5 and row[0] in found:
            if type(row[1]) is not int or row[1] < 0:
                raise ValueError('A recorded schedule has an invalid test index')
            found[row[0]].add(row[1])
    return found


def recorded_exclusions(ignore_run_tag=None):
    """Collect earlier selections AND actual exposures, including failed runs."""
    retired = read(ROOT/'provenance/retired_test_indices.json')
    if any(not isinstance(retired.get(name), list) or any(type(i) is not int or i < 0 for i in retired[name])
           for name in SPLITS):
        raise ValueError('The retired-test exclusion record has invalid indices')
    used = {name: set(retired[name]) for name in SPLITS}
    sources = {}
    plans = set((ROOT/'artifacts').glob('*plan*.json'))
    plans.update((ROOT/'artifacts').glob('*selection*.json'))
    plans.update((ROOT/'provenance').glob('*plan*.json'))
    for filename in ['plan*.json', 'frozen_plan.json']:
        plans.update((ROOT/'runs').rglob(filename))
    for p in sorted(plans):
        if p.name == 'data_plan_v3_4_assessment.json': continue
        if ignore_run_tag and p.is_relative_to(ROOT/'runs'/ignore_run_tag): continue
        obj = read(p); indices = _selection_indices(obj)
        if any(indices.values()):
            sources[p.relative_to(ROOT).as_posix()] = file_hash(p)
            for name in used: used[name].update(indices[name])
    # Saved interactive traces are exposures too, even if no formal plan exists.
    for p in sorted((ROOT/'runs').rglob('*.json')):
        if ignore_run_tag and p.is_relative_to(ROOT/'runs'/ignore_run_tag): continue
        obj = read(p)
        ref = obj.get('reference') if isinstance(obj, dict) else None
        if isinstance(ref, dict) and ref.get('split') in used:
            if not isinstance(ref.get('index'), int) or isinstance(ref['index'], bool):
                raise ValueError('A recorded test exposure has no valid index: ' + str(p))
            if 'trace_sha256' in obj and obj['trace_sha256'] != digest({k: v for k, v in obj.items() if k != 'trace_sha256'}):
                raise ValueError('A saved test trace changed: ' + str(p))
            used[ref['split']].add(ref['index'])
    return used, sources


def choose_unscored(loaded, used, blocked_sessions, blocked_hashes, per_split=50, seed=20261204):
    """Pure label-blind selection; sessions and content are deduplicated globally."""
    if isinstance(per_split, bool) or not isinstance(per_split, int) or per_split < 1:
        raise ValueError('per_split must be a positive integer')
    blocked_sessions, blocked_hashes = set(blocked_sessions), set(blocked_hashes)
    selected_sessions, selected_hashes, result = set(), set(), {}
    for name in SPLITS:
        cases, targets = loaded[name]
        for i in used[name]:
            if isinstance(i, bool) or not isinstance(i, int) or not 0 <= i < len(cases):
                raise ValueError('Recorded exclusion index is invalid in ' + name)
            blocked_sessions.add(targets[i].session); blocked_hashes.add(cases[i].case_id)
    for name in SPLITS:
        cases, targets = loaded[name]
        eligible = [i for i in range(len(cases)) if i not in used[name]
                    and targets[i].session not in blocked_sessions and cases[i].case_id not in blocked_hashes]
        chosen = []
        for i in sorted(eligible, key=lambda i: digest([name, i, seed])):
            if targets[i].session in selected_sessions or cases[i].case_id in selected_hashes: continue
            chosen.append(i); selected_sessions.add(targets[i].session); selected_hashes.add(cases[i].case_id)
            if len(chosen) == per_split: break
        if len(chosen) != per_split:
            raise ValueError(f'Only {len(chosen)} disjoint unscored cases remain in {name}; the fixed assessment needs {per_split}. No results were scored.')
        result[name] = {'indices': sorted(chosen), 'eligible_before_cross_split_dedup': len(eligible), 'total': len(cases)}
    return result


def prepare_assessment(runtime_identity=None, tag='v3_4_assessment'):
    path = ROOT/'artifacts/data_plan_v3_4_assessment.json'
    with exclusive(path.with_suffix('.json.lock')):
        source_at_start = code_hash()
        binding_at_start = {'tag': tag, 'config_sha256': file_hash(ROOT/'config.json'),
                            'policy_sha256': file_hash(ROOT/'artifacts/policy.json'),
                            'runtime_identity': runtime_identity}
        if path.exists():
            plan = read(path); check_data_plan(plan)
            if plan['code_at_selection'] != source_at_start:
                raise ValueError('Source changed after the final assessment was selected. Preserve the recorded assessment; do not reselect or relabel it as unseen.')
            frozen = plan.get('assessment_binding', {})
            if frozen != binding_at_start:
                raise ValueError('The assessment tag, configuration, policy or model identity changed after selection. Resume its exact recorded protocol; do not repeat it as a new unseen test.')
            # A new independent experiment may have exposed a selected case
            # since the selection was frozen. Its own partial/resumed run is
            # excluded from this check; all other exposures remain exclusions.
            recent, _ = recorded_exclusions(ignore_run_tag=tag)
            original = plan['previously_selected_or_scored_indices']
            combined = {name: recent[name] | set(original[name]) for name in SPLITS}
            train, tt, val, vt, _ = development()
            loaded = {name: load_dataset(ROOT/'monitoring-dataset'/name) for name in SPLITS}
            expected = choose_unscored(loaded, combined, {t.session for t in tt+vt},
                                       {c.case_id for c in train+val}, plan['per_split'], plan['selection_seed'])
            if any(expected[name]['indices'] != plan['splits'][name]['indices'] for name in SPLITS):
                raise ValueError('Another recorded experiment exposed a selected case or shared session/telemetry after assessment selection. Preserve this plan; do not reselect it as unseen.')
            return plan
        used, sources = recorded_exclusions()
        train, tt, val, vt, counts = development()
        loaded = {name: load_dataset(ROOT/'monitoring-dataset'/name) for name in SPLITS}
        splits = choose_unscored(loaded, used, {t.session for t in tt+vt}, {c.case_id for c in train+val})
        for name in splits: splits[name]['sha256'] = file_hash(ROOT/'monitoring-dataset'/name)
        plan = {'schema_version': 3, 'created_at': now(), 'selection_seed': 20261204, 'per_split': 50,
                'code_at_selection': source_at_start, 'development': counts, 'splits': splits,
                'assessment_binding': binding_at_start,
                'previously_selected_or_scored_indices': {n: sorted(v) for n, v in used.items()},
                'prior_selection_sources': sources, 'preregistered': PREREGISTERED,
                'test_selection': 'Fixed SHA256 order; exclude all recorded prior selections/exposures, retired cases, development sessions and duplicate telemetry. Labels do not select or rank cases.',
                'scope': 'Previously unscored in recorded project history. Unrecorded external experiments cannot be certified. Synthetic data only.'}
        if (code_hash() != source_at_start or file_hash(ROOT/'config.json') != binding_at_start['config_sha256']
                or file_hash(ROOT/'artifacts/policy.json') != binding_at_start['policy_sha256']):
            raise ValueError('Source or configuration changed during assessment selection; no selection was published or scored.')
        plan['plan_id'] = digest(plan)[:16]
        write(path, plan)
        return plan


def assessment(tag='v3_4_assessment', workers=1):
    from .experiments import config, evaluation_identity, validate_run_options
    require_current_checks()
    cfg = config(); seeds = validate_run_options(cfg, workers=workers, tag=tag)
    if len(seeds) != 3: raise ValueError('The final assessment requires exactly three distinct configured LLM seeds.')
    backend = read(ROOT/'artifacts/policy.json')['backend']
    runtime_identity = evaluation_identity(cfg, backend, True)
    require_current_checks(runtime_identity=runtime_identity)
    require_current_validation(cfg, backend, runtime_identity)
    selection = prepare_assessment(runtime_identity, tag)
    jobs = []
    for split, spec in selection['splits'].items():
        cases, targets = load_dataset(ROOT/'monitoring-dataset'/split)
        for i in spec['indices']:
            for system in [*LLM, *CONTROLS]:
                for seed in seeds if system in LLM else [2026]:
                    jobs.append((cases[i], targets[i], split, i, system, seed, 'full'))
        # Five cases per split, four reviewed methods, two whole-family masks.
        # These guards make no LLM calls; they are outside the primary comparison.
        for i in spec['indices'][:5]:
            for condition in ['no_external', 'no_conditions']:
                for system in REVIEWED:
                    jobs.append((cases[i], targets[i], split, i, system, 42, condition))
    plan = {'stage': 'assessment_v3_4', 'tag': tag, 'code': code_hash(), 'config': cfg,
            'backend': backend, 'workers': workers, 'seeds': seeds, 'selection': selection,
            'systems': [*LLM, *CONTROLS], 'preregistered': PREREGISTERED,
            'runtime_identity': runtime_identity}
    return _run(ROOT/'runs'/tag, plan, jobs, cfg, workers)


def passed(summary):
    if not isinstance(summary, dict): return False
    execution = summary.get('execution', summary)
    guards = summary.get('availability_guards', {})
    expected, actual = execution.get('scheduled_runs'), execution.get('completed_runs')
    failures = execution.get('failed_runs')
    no_failures = (isinstance(failures, dict) and not failures) or (type(failures) is int and failures == 0)
    return (execution.get('complete') is True and type(expected) is int and expected > 0
            and type(actual) is int and actual == expected and no_failures
            and not any(guards.get(k, 0) for k in ['failed_runs', 'unexpected_decisions', 'unexpected_model_calls']))


def _verified_stage(folder, stage, cfg, backend, runtime_identity=None):
    """Validate scheduled identities and saved failures, not a summary's boolean."""
    from .v3report import load
    folder = contained(ROOT/'runs', Path(folder).resolve().relative_to((ROOT/'runs').resolve()))
    plan = read(folder/'plan.json')
    if (plan.get('stage') != stage or plan.get('code') != code_hash()
            or plan.get('config') != cfg or plan.get('backend') != backend):
        raise ValueError('A prerequisite experiment is not for the current source, configuration and backend: ' + folder.name)
    if runtime_identity is not None and plan.get('runtime_identity') != runtime_identity:
        raise ValueError('Model, learned artifact or runtime changed after the prerequisite experiment: ' + folder.name)
    if stage == 'revised_validation':
        if (set(plan.get('systems', [])) != set(LLM+CONTROLS) or len(plan.get('indices', [])) != 120
                or len(set(plan.get('indices', []))) != 120
                or any(type(i) is not int or i < 0 for i in plan.get('indices', []))
                or plan.get('seeds') != cfg['seeds'] or len(cfg['seeds']) != 3):
            raise ValueError('The final assessment needs the fixed 120-case, seven-method, three-seed development comparison.')
        expected = {('medium_validation_sft.jsonl', i, system, seed, 'full')
                    for i in plan['indices'] for system in plan['systems']
                    for seed in (plan['seeds'] if system in LLM else [2026])}
    else:
        indices, controls, seeds = plan.get('indices', []), plan.get('control_indices', []), plan.get('seeds', [])
        if (not set(PREFLIGHT_CASES) <= set(indices) or len(indices) != len(set(indices))
                or any(type(i) is not int or i < 0 for i in indices)
                or len(controls) != len(LABELS) or len(set(controls)) != len(LABELS)
                or not set(controls) <= set(indices) or seeds != cfg['seeds'] or len(seeds) < 3):
            raise ValueError('The targeted live preflight is missing a required regression case.')
        expected = set(_preflight_schedule(indices, controls, seeds))
        saved_schedule = [tuple(row) for row in plan.get('scheduled_jobs', [])]
        if set(saved_schedule) != expected or len(saved_schedule) != len(expected):
            raise ValueError('The targeted live preflight has no complete unique schedule.')
    traces = load(folder)
    actual = [tuple(t.get('job', [])) for t in traces]
    if len(actual) != len(expected) or set(actual) != expected or len(actual) != len(set(actual)):
        raise ValueError('A prerequisite experiment is incomplete or contains unexpected runs: ' + folder.name)
    context = digest(plan)
    for trace in traces:
        if trace.get('context') != context:
            raise ValueError('A prerequisite trace does not match its saved plan: ' + folder.name)
        if trace.get('execution_status') != 'ok':
            raise ValueError('A prerequisite experiment contains a failed execution: ' + folder.name)
        ref = trace.get('reference', {})
        if [ref.get('split'), ref.get('index'), trace.get('system'), trace.get('seed'), trace.get('condition')] != trace.get('job'):
            raise ValueError('A prerequisite trace job identity disagrees with its result: ' + folder.name)
        if trace.get('backend') != backend:
            raise ValueError('A prerequisite trace used a different diagnostic backend: ' + folder.name)
        if trace.get('condition') != 'full' and (trace.get('diagnosis') != 'uncertain_needs_more_evidence'
                                                or trace.get('model_calls', 0) != 0):
            raise ValueError('A prerequisite availability guard failed: ' + folder.name)
    return plan


def require_current_checks(runtime_identity=None):
    """The same gate applies to complete() and a direct assessment() invocation."""
    from .package import verify
    verify()
    path = ROOT/'reports/v3_4_local_checks/latest.json'
    check = read(path) if path.exists() else {}
    tests = check.get('steps', {}).get('tests')
    live = check.get('steps', {}).get('live_preflight', {})
    if (check.get('success') is not True or check.get('code_hash') != code_hash()
            or check.get('config_sha256') != file_hash(ROOT/'config.json')
            or not isinstance(tests, dict) or tests.get('exit_code') != 0
            or live.get('passed') is not True or not isinstance(live.get('folder'), str)):
        raise ValueError('Run 04_FINAL_CHECKS.cmd for this exact source and config before completing the project.')
    cfg = read(ROOT/'config.json'); backend = read(ROOT/'artifacts/policy.json')['backend']
    folder = contained(ROOT, live['folder'])
    _verified_stage(folder, 'preflight_v3_4', cfg, backend, runtime_identity)
    return check


def require_current_validation(cfg, backend, runtime_identity):
    folder = ROOT/'runs/revised_validation_v3_4_validation'
    if not (folder/'plan.json').exists():
        raise ValueError('Run 05_COMPLETE_PROJECT.cmd first: the current development comparison must pass before final assessment.')
    _verified_stage(folder, 'revised_validation', cfg, backend, runtime_identity)
    return folder


def complete():
    """One resumable command, with current checks required before final scoring."""
    from .revised import revalidate
    from .v3report import v3report
    from .materials import materials, collect
    require_current_checks()
    receipt = ROOT/'reports/v3_4_local_checks/completion.json'
    record = {'code_hash': code_hash(), 'started_at': now(), 'success': False, 'steps': {}}
    write(receipt, record)
    try:
        from .runtime import start
        start()
        print('1/3 Development comparison: 120 cases, three LLM seeds, seven methods.', flush=True)
        summary = revalidate(per_class=20, seeds=3, systems=[*LLM, 'reviewed_no_agents', 'threshold', 'telemetry_detail'], tag='v3_4_validation')
        folder = ROOT/'runs/revised_validation_v3_4_validation'
        v3report(folder)
        record['steps']['validation'] = {'folder': str(folder.relative_to(ROOT)), 'passed': passed(summary)}
        write(receipt, record)
        if not passed(summary):
            raise RuntimeError('Development comparison contains failures. Its audited report and review bundle are available; final assessment has not started.')
        print('2/3 Frozen final assessment: 200 previously unscored cases, three LLM seeds, plus availability guards.', flush=True)
        summary = assessment()
        final_folder = ROOT/'runs/v3_4_assessment'
        record['steps']['assessment'] = {'folder': str(final_folder.relative_to(ROOT)), 'passed': passed(summary)}
        write(receipt, record)
        print('3/3 Generating report, presentation, figures, case studies and review bundle.', flush=True)
        materials(final_folder)
        if not passed(summary):
            raise RuntimeError('Assessment contains execution or guard failures. All results were retained and materials identify them; do not report them as a successful completion.')
        record['success'] = True
        record['evaluation_and_materials_completed'] = True
    except Exception as exc:
        record['error'] = type(exc).__name__ + ': ' + str(exc)
        raise
    finally:
        record['finished_at'] = now(); write(receipt, record)
        try:
            collect()
        except Exception as exc:
            record['bundle_error'] = type(exc).__name__ + ': ' + str(exc)
            try:
                write(receipt, record)
            except Exception as receipt_error:
                print('Could not update the completion receipt: ' + str(receipt_error), flush=True)
            print('Review bundle could not be collected. Saved results and materials remain in runs/ and reports/. '
                  'Close an open RELAY_REVIEW_BUNDLE.zip, then run 07_COLLECT_RESULTS.cmd.', flush=True)
            if record.get('success'):
                raise RuntimeError('Evaluation and material generation completed, but review-bundle collection failed. '
                                   'Run only 07_COLLECT_RESULTS.cmd; no evaluation rerun is needed. ' + str(exc)) from exc
            # Preserve the original test/model/report failure already propagating
            # out of the try block; a ZIP/OneDrive error must not hide its cause.
    print('Evaluation and material generation completed. Open reports/v3_4_submission/index.html.', flush=True)
    return record
