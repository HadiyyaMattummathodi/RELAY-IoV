"""CPU-only evaluation on the existing DEVELOPMENT validation file.

No training, threshold search, model calls, or held-out test files are used.
Each prediction calls the supplied manifest-verified classifier normally.
"""
import argparse
from pathlib import Path
import sys
import shutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from iov.data import load_dataset
from relay.common import read, write, digest, file_hash, code_hash, environment
from relay.experiments import execute_jobs, guarded_plan, config, evaluation_identity, validate_run_options
from relay.revised import summarize, markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', default='cpu_1000')
    parser.add_argument('--include-threshold', action='store_true', help='Also score the saved development-selected grouped threshold rule; no retuning')
    args = parser.parse_args()
    cfg = config(); validate_run_options(cfg, workers=1, seeds=1, tag=args.tag)
    dataset = ROOT / 'monitoring-dataset/medium_validation_sft.jsonl'
    cases, targets = load_dataset(dataset)
    systems = ['telemetry', 'telemetry_detail', 'reviewed_no_agents']
    if args.include_threshold: systems.append('threshold')
    source_names = ['relay/workflow.py', 'relay/workflow_reviewed.py', 'relay/reviewed.py', 'relay/features.py',
                    'relay/checks.py', 'relay/arbitration.py', 'relay/learning.py', 'relay/experiments.py', 'iov/baselines.py']
    before = {name: file_hash(ROOT / name) for name in source_names}
    plan = {'stage': 'development_cpu_audit', 'scope': 'Existing validation data only; not a fresh or untouched test.',
            'config': cfg, 'backend': 'telemetry', 'systems': systems, 'seeds': [2026], 'workers': 1,
            'split': dataset.name, 'indices': list(range(len(cases))), 'dataset_sha256': file_hash(dataset),
            'code': code_hash(), 'inference_source_hashes': before,
            'runtime_identity': evaluation_identity(cfg, 'telemetry', use_llm=False),
            'model_training': 'None; existing manifest-verified saved weights. No label reaches Runner.run.'}
    folder = ROOT / 'reports/v3_3_development' / args.tag
    context = guarded_plan(folder, plan)
    for name, expected in before.items():
        source = ROOT / name
        if file_hash(source) != expected: raise RuntimeError('Inference source changed before execution')
        destination = folder / 'source_snapshot' / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    jobs = [(case, target, dataset.name, i, system, 2026, 'full')
            for i, (case, target) in enumerate(zip(cases, targets)) for system in systems]
    rows = execute_jobs(jobs, folder / 'traces', cfg, 'telemetry', 1, None, context)
    after = {name: file_hash(ROOT / name) for name in source_names}
    if before != after:
        raise RuntimeError('Inference source changed during the run; preserve this run and repeat under a new tag with stable source')
    # Verify actual model outputs against the previously saved development CSVs.
    import csv
    reproduction = {}
    for system, view in [('telemetry', 'summary'), ('telemetry_detail', 'detail')]:
        path = ROOT / 'artifacts/learned' / (view + '_validation.csv')
        with path.open(encoding='utf-8', newline='') as stream:
            saved = {r['sample_id']: r for r in csv.DictReader(stream)}
        selected = [r for r in rows if r['system'] == system]
        mismatches, max_score_error = [], 0.0
        for trace in selected:
            old = saved[trace['reference']['sample_id']]
            if old['prediction'] != trace.get('diagnosis'): mismatches.append(trace['reference']['index'])
            for label, score in trace.get('proposal', {}).get('scores', {}).items():
                max_score_error = max(max_score_error, abs(score - float(old['score_' + label])))
        reproduction[view] = {'saved_csv_sha256': file_hash(path), 'cases_compared': len(selected),
                              'prediction_mismatches': mismatches, 'max_absolute_score_error': max_score_error}
        if mismatches or max_score_error > 1e-10:
            raise RuntimeError(f'{view} model does not reproduce its saved development output')
    result = summarize(rows, len(jobs))
    result.update(scope=plan['scope'], source_plan_id=context, classifier_reproduction=reproduction,
                  source_unchanged_during_run=True, interpretation='Development-only result; no evidence yet for live LLM roles or untouched-test performance of v3.3.')
    write(folder / 'summary.json', result)
    text = '# V3.3 CPU development evaluation\n\n' + plan['scope'] + '\n\n'
    text += 'Actual saved model weights were used, without cached inference or retraining. Host CPU timings are not laptop or LLM timings.\n\n'
    text += markdown(result) + '\n\nClassifier reproduction: ' + str(reproduction) + '\n'
    (folder / 'summary.md').write_text(text, encoding='utf-8')
    print(text)
    print('Wrote', folder)


if __name__ == '__main__':
    main()
