"""Documented entry point: python -m relay COMMAND."""
import argparse
import json
import sys
from .common import ROOT,read,write

def main():
    p=argparse.ArgumentParser(description='RELAY: IoV network diagnosis and evidence review')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('prepare');sub.add_parser('check');sub.add_parser('verify')
    runtime=sub.add_parser('start');runtime.add_argument('--workers',type=int,choices=[1,2],default=1);runtime.add_argument('--a100',action='store_true');runtime.add_argument('--with-finetuned',action='store_true',help='import the optional local fine-tuned GGUF; unnecessary for telemetry workflows')
    for name in ['validate','final']:
        cmd=sub.add_parser(name);cmd.add_argument('--workers',type=int,choices=[1,2],default=1);cmd.add_argument('--persist')
    diagnose=sub.add_parser('diagnose');diagnose.add_argument('--index',type=int,default=0)
    diagnose.add_argument('--system',choices=['threshold','telemetry','telemetry_detail','adapted','unadapted','single','collaborative','no_recheck','arbitrated','arb_no_recheck','arb_single','arb_no_agents','reviewed','reviewed_single','reviewed_no_recheck','reviewed_no_agents'],default='reviewed')
    diagnose.add_argument('--seed',type=int,default=42)
    rv=sub.add_parser('revalidate');rv.add_argument('--workers',type=int,choices=[1,2],default=1);rv.add_argument('--per-class',type=int,default=20);rv.add_argument('--offline',action='store_true',help='no LLM: only the deterministic systems');rv.add_argument('--seeds',type=int,choices=[1,2,3],default=None,help='number of seeds (default: all configured)');rv.add_argument('--systems',nargs='+',default=None,help='methods to compare; telemetry is included as the control');rv.add_argument('--tag',default='v3_4_validation',help='output folder suffix')
    fr=sub.add_parser('freshtest');fr.add_argument('--workers',type=int,choices=[1,2],default=1);fr.add_argument('--offline',action='store_true',help='no LLM: deterministic systems only');fr.add_argument('--seeds',type=int,choices=[1,2,3],default=None);fr.add_argument('--systems',nargs='+',default=None);fr.add_argument('--per-split',type=int,default=50);fr.add_argument('--extra',type=int,default=150,help='extra fresh cases per split for the deterministic expansion');fr.add_argument('--robustness',action='store_true',help='also remove whole evidence families');fr.add_argument('--with-v2',action='store_true',help='include the original v2 single/collaborative systems');fr.add_argument('--tag',default='v3_1')
    vr=sub.add_parser('v3report');vr.add_argument('--folder',required=True);vr.add_argument('--output',help='new report destination; historical traces are read only')
    finish=sub.add_parser('finish',help='local release checks, corrected reports and targeted live regression preflight')
    finish.add_argument('--live-smoke',action='store_true');finish.add_argument('--skip-tests',action='store_true',help='reuse a just-completed test run; normally leave off')
    finish.add_argument('--tag',default='v3_4_preflight')
    sub.add_parser('complete',help='fixed development comparison, frozen final assessment and report/presentation materials')
    sub.add_parser('collect',help='build the small review ZIP containing new results, logs and exact source')
    material=sub.add_parser('materials',help='regenerate report and presentation material from saved traces; no model calls')
    material.add_argument('--folder',default='runs/v3_4_assessment')
    assess=sub.add_parser('assessment',help='run or resume the frozen final assessment after local checks')
    assess.add_argument('--tag',default='v3_4_assessment')
    serve=sub.add_parser('serve');serve.add_argument('--port',type=int,default=8765)
    package=sub.add_parser('package');package.add_argument('--output',required=True);package.add_argument('--include-finetuned',action='store_true',help='include optional GGUF weights if present (large)')
    args=p.parse_args()
    if args.command=='verify':
        from .package import verify
        verify()
    elif args.command=='prepare':
        from .data import prepare
        from .learning import train_models
        prepare(per_split=read(ROOT/'config.json')['cases_per_split']);train_models()
    elif args.command=='check':
        import unittest
        suite=unittest.defaultTestLoader.discover(str(ROOT/'tests_v2'))
        result=unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():raise SystemExit(1)
    elif args.command=='start':
        from .runtime import start
        start(args.workers,args.a100,include_finetuned=args.with_finetuned)
    elif args.command in {'validate','final'}:
        from .experiments import validation,final
        (validation if args.command=='validate' else final)(args.workers,args.persist)
    elif args.command=='diagnose':
        from iov.data import load_dataset
        from .learning import DiagnosticTool
        from .workflow import Runner
        from .client import Client
        c,t=load_dataset(ROOT/'monitoring-dataset/medium_validation_sft.jsonl')
        if not 0<=args.index<len(c):raise ValueError('Validation index out of range')
        cfg=read(ROOT/'config.json');policy=ROOT/'artifacts/policy.json';backend=read(policy)['backend'] if policy.exists() else 'telemetry'
        trace=Runner(cfg,DiagnosticTool(),Client(cfg),backend).run(c[args.index],args.system,args.seed)
        trace['reference']={'sample_id':t[args.index].sample_id,'label':t[args.index].label,'split':'medium_validation_sft.jsonl','index':args.index}
        write(ROOT/'runs/demo/latest.json',trace);print(json.dumps(trace,indent=2))
        if trace['execution_status']!='ok':raise SystemExit(1)
    elif args.command=='revalidate':
        from .revised import revalidate
        result=revalidate(args.workers,args.per_class,args.offline,args.seeds,args.systems,args.tag)
        if result['failed_runs'] or not result['complete']:
            raise SystemExit('Validation saved, but failed or missing runs remain. See the summary; failures were retained.')
    elif args.command=='freshtest':
        from .fresh import freshtest
        result=freshtest(args.workers,args.offline,args.seeds,args.systems,args.per_split,args.extra,args.robustness,args.with_v2,args.tag)
        if result['execution']['failed_runs'] or not result['execution']['complete']:
            raise SystemExit('Fresh-test run saved, but failed or missing runs remain. See the summary; failures were retained.')
    elif args.command=='v3report':
        from .v3report import v3report
        v3report(args.folder,args.output)
    elif args.command=='finish':
        from .finish import finish
        finish(live_smoke=args.live_smoke,skip_tests=args.skip_tests,tag=args.tag)
    elif args.command=='complete':
        from .completion import complete
        complete()
    elif args.command=='assessment':
        from .completion import assessment, passed
        result=assessment(tag=args.tag)
        if not passed(result):raise SystemExit('Assessment contains failed or missing runs. Audited results were retained.')
    elif args.command=='materials':
        from .materials import materials
        materials(args.folder)
    elif args.command=='collect':
        from .materials import collect
        collect()
    elif args.command=='serve':
        from .dashboard import serve
        serve(args.port)
    elif args.command=='package':
        from .package import package
        package(args.output,args.include_finetuned)

if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:
        print('\nStopped. Completed traces/checkpoints are retained. Rerun the same command to resume.',file=sys.stderr);sys.exit(130)
    except Exception as exc:
        print(f'\nSTOPPED: {type(exc).__name__}: {exc}',file=sys.stderr);sys.exit(1)
