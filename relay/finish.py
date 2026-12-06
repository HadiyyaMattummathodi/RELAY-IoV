"""A single local handoff command; reports never rewrite the frozen experiments."""
import subprocess
import sys
from pathlib import Path
from .common import ROOT, read, write, now, file_hash, code_hash, digest


def finish(live_smoke=False, skip_tests=False, tag='v3_4_preflight'):
    from .package import verify
    from .common import verify_artifact
    from .experiments import validate_run_options
    cfg=read(ROOT/'config.json');validate_run_options(cfg,tag=tag)
    output=ROOT/'reports/v3_4_local_checks';output.mkdir(parents=True,exist_ok=True)
    record={'started_at':now(),'code_hash':code_hash(),'config_sha256':file_hash(ROOT/'config.json'),
            'steps':{},'live_smoke_requested':live_smoke,'success':False}
    def save():write(output/'latest.json',record)
    save()
    try:
        print('1/4 Verifying release and supplied CPU model files...',flush=True)
        verify();verify_artifact(ROOT/'artifacts/learned');record['steps']['integrity']='passed';save()
        if not skip_tests:
            log=output/'tests.log';print('2/4 Running CPU/software checks; log: '+str(log),flush=True)
            with log.open('w',encoding='utf-8') as stream:
                completed=subprocess.run([sys.executable,'-m','relay','check'],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
            record['steps']['tests']={'exit_code':completed.returncode,'log':str(log.relative_to(ROOT))}
            save()
            if completed.returncode:
                print(log.read_text(encoding='utf-8')[-12000:]);raise RuntimeError('A software check failed; see reports/v3_4_local_checks/tests.log. Historical results were preserved.')
        else:
            record['steps']['tests']='skipped explicitly; this command does not claim they passed'
        print('3/4 Generating corrected reports from the saved traces...',flush=True)
        from .v3report import v3report
        reports=[]; pending_reports=[]
        for name in ['revised_validation_v3_3_validation','revised_validation_v3_4_validation','v3_4_assessment']:
            folder=ROOT/'runs'/name
            if folder.is_dir():
                # A user may rerun local checks after interrupting the long
                # completion command. A partial future experiment must not
                # prevent the preflight receipt from being renewed and resumed.
                plan_path=folder/'plan.json'
                plan=read(plan_path) if plan_path.is_file() else {}
                expected=None
                if isinstance(plan.get('scheduled_jobs'),list):
                    expected=len(plan['scheduled_jobs'])
                elif plan.get('stage')=='revised_validation':
                    deterministic={'threshold','telemetry','telemetry_detail','arb_no_agents','reviewed_no_agents'}
                    expected=len(plan['indices'])*sum(1 if s in deterministic else len(plan['seeds']) for s in plan['systems'])
                saved=len(list((folder/'traces').glob('*.json')))
                if expected is not None and saved<expected:
                    pending_reports.append({'folder':name,'saved':saved,'scheduled':expected})
                    print(f'  {name}: {saved}/{expected} saved; its report will be generated after the identical completion command resumes.',flush=True)
                    continue
                v3report(folder);reports.append(name)
        record['steps']['reports']={'generated':reports,'pending_incomplete':pending_reports};save()
        if live_smoke:
            print('4/4 Checking local Ollama and the targeted citation, inspection and evidence-availability regression cases...',flush=True)
            from .runtime import start
            from .completion import preflight, passed
            start()
            summary=preflight(tag=tag)
            folder=ROOT/'runs'/tag
            record['steps']['live_preflight']={'folder':str(folder.relative_to(ROOT)),
                    'completed_runs':summary['execution']['completed_runs'],
                    'failed_runs':summary['execution']['failed_runs'], 'passed':passed(summary),
                    'scope':'Known citation failures and inspection/audit triggers, class-spanning controls and missing-family guards. Functional check, not a performance estimate.'}
            save()
            if not passed(summary):
                raise RuntimeError('Live preflight contains failed or missing runs or a guard failure; see '+str(folder/'summary.md')+'. The final assessment has not started.')
        else:
            print('4/4 Live Ollama smoke not requested. Use --live-smoke for the final local model check.',flush=True)
            record['steps']['live_preflight']={'passed':False,'scope':'not requested'}
        record['success']=True;record['finished_at']=now();save()
        print('Requested checks passed. Receipt: '+str(output/'latest.json'),flush=True)
        if live_smoke:
            print('Next: 05_COMPLETE_PROJECT.cmd runs the fixed comparisons and generates the submission materials.',flush=True)
        return record
    except Exception as exc:
        record['error']=type(exc).__name__+': '+str(exc);record['finished_at']=now();save()
        from .materials import collect
        try:
            collect()
        except Exception as bundle_error:
            record['bundle_error']=type(bundle_error).__name__+': '+str(bundle_error);save()
            print('The original check failure is retained above. Result collection also failed: '+str(bundle_error)+'. Close any open review ZIP and run 07_COLLECT_RESULTS.cmd.',flush=True)
        raise
