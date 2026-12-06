"""Four roles, bounded tool routing and explicit learned arbitration.

Final class ownership is visible: a trained diagnostic tool, not an LLM vote.
All systems share the same evidence boundary. Targets are never arguments here.
"""
import json
import copy
import time
from iov.evidence import Evidence
from iov.schemas import UNCERTAIN,group
from iov.baselines import threshold_predict
from .contracts import Review,Audit,Route,PROMPTS
from .features import compact_records,factual_summary,extract
from .common import now,ROOT,read

class Runner:
    def __init__(self,config,tool,client=None,backend='telemetry',threshold=None):
        self.config=config;self.tool=tool;self.client=client;self.backend=backend
        self.threshold=threshold if threshold is not None else read(ROOT/'artifacts/learned/threshold.json')['selected']['threshold']

    def run(self,case,system='collaborative',seed=42,on_event=None):
        if system=='threshold':
            trace=threshold_predict(case,self.threshold)
            trace['seed']=seed  # retain the scheduled identity; the rule is deterministic
            return trace
        if system.startswith('reviewed'):
            from .workflow_reviewed import run_reviewed
            return run_reviewed(self,case,system,seed,on_event)
        if system.startswith('arb'):
            from .workflow_v3 import run_arbitrated  # v3 systems; v2 systems below are unchanged
            return run_arbitrated(self,case,system,seed,on_event)
        start=time.perf_counter();events=[];calls=tools=outputs=inputs=repairs=0;callback_active=on_event
        trace={'schema_version':2,'case_id':case.case_id,'condition':case.condition,'system':system,'seed':seed,
               'created_at':now(),'execution_status':'failed','diagnosis':None,'grouped_diagnosis':None,
               'backend':self.backend,'events':events,'recheck_used':False,'error':None,
               'facts':factual_summary(case),'class_ownership':'Selected trained diagnostic tool; agents control evidence acquisition.'}
        e=Evidence(case,self.config['stale_report_seconds'])
        records=compact_records(case)
        def event(kind,name,output):
            nonlocal callback_active
            value={'sequence':len(events)+1,'kind':kind,'name':name,'output':copy.deepcopy(output)};events.append(value)
            if callback_active:
                try:callback_active(copy.deepcopy(value))
                except Exception as exc:
                    callback_active=None
                    events.append({'sequence':len(events)+1,'kind':'observer_error','name':'event_callback',
                                   'output':{'error':type(exc).__name__+': '+str(exc)[:300],'policy':'Callback disabled; diagnosis and stored trace continue.'}})
        def usage(u):
            nonlocal outputs,inputs
            outputs+=int(u.get('output_tokens',0));inputs+=int(u.get('input_tokens',0))
        def toolcall(name,fn):
            nonlocal tools
            if tools>=self.config['max_tool_calls']:raise RuntimeError('Tool-call budget reached')
            tools+=1;result=fn();event('tool',name,result);return result
        def diagnose(detailed=False,backend=None):
            nonlocal calls,tools
            selected=backend or self.backend
            if selected=='telemetry':return toolcall('learned_diagnosis_'+('detail' if detailed else 'summary'),lambda:self.tool.predict(case,detailed))
            if calls>=self.config['max_model_calls']:raise RuntimeError('Model-call budget reached')
            if tools>=self.config['max_tool_calls']:raise RuntimeError('Tool-call budget reached')
            tools+=1
            calls+=1;result,u=self.client.classify(case,detailed,adapted=selected=='adapted');usage(u)
            event('model_usage','diagnostic_classifier',u);event('tool','adapted_diagnosis' if selected=='adapted' else 'unadapted_diagnosis',result)
            if not result.get('diagnosis'):raise ValueError(result.get('error','Invalid classifier output'))
            return result
        def agent(role,payload,contract,allowed):
            nonlocal calls,repairs
            # Constrain generation and independently validate the exact same role view.
            # Raw IDs become visible only after this role receives the inspection.
            allowed_ids=sorted(set(allowed))
            schema=contract.model_json_schema()
            schema['properties']['evidence_ids']['items']={'type':'string','enum':allowed_ids}
            attempt=0
            while True:
                if calls>=self.config['max_model_calls'] or outputs>=self.config['total_output_budget']:raise RuntimeError('Model/output budget reached')
                calls+=1
                text,u=self.client.review(PROMPTS[role],payload,schema,seed+calls*1009,
                       min(self.config['max_output_tokens'],self.config['total_output_budget']-outputs))
                usage(u);event('model_usage',role,u)
                try:
                    if u.get('done_reason')=='length':raise ValueError('Review response hit its token limit')
                    response=contract.model_validate_json(text)
                    if set(response.evidence_ids)-set(allowed_ids):raise ValueError('Cited evidence was not in this role\'s view')
                    out=response.model_dump();event('agent',role,out);return out
                except ValueError as exc:
                    event('validation_error',role,{'error':str(exc)[:400],'response':text[:1500]})
                    if repairs>=1 or attempt>=1:raise
                    repairs+=1;attempt+=1
                    payload={**payload,'allowed_evidence_ids':allowed_ids,'repair_instruction':'Return a complete valid object; cite only supplied IDs. '+str(exc)[:180]}
        try:
            if system in {'telemetry','telemetry_detail','adapted','unadapted'}:
                selected='telemetry' if system.startswith('telemetry') else system
                proposal=diagnose(system=='telemetry_detail',selected)
            elif system in {'single','collaborative','no_recheck'}:
                proposal=diagnose()
                forwarding=toolcall('summarise_forwarding',lambda:compact_records(case,['forwarding','external','quality']))
                network=toolcall('inspect_conditions',lambda:compact_records(case,['conditions','quality']))
                if system=='single':
                    route=agent('single',{'evidence':records,'proposal':proposal,'rechecked':False},Route,records)
                else:
                    a=agent('forwarding',{'evidence':forwarding},Review,forwarding)
                    b=agent('network',{'evidence':network},Review,network)
                    audit=agent('audit',{'evidence':records,'forwarding_review':a,'network_review':b},Audit,records)
                    route=agent('coordinator',{'evidence':records,'proposal':proposal,'reviews':[a,b],'audit':audit,
                          'rechecked':False,'raw_tool_enabled':system!='no_recheck'},Route,records)
                if route['action']=='inspect_raw' and system!='no_recheck':
                    trace['recheck_used']=True
                    before_recheck=proposal['diagnosis']
                    # Always the same full raw-inspection tool. Focus is logged, not a hidden routing rule.
                    detail=toolcall('inspect_raw',lambda:{'requested_focus':route['focus'],
                        'samples':{k:v for k,v in e.raw.items() if k.endswith('.raw')},
                        'additional_features':{k:v for k,v in extract(case,True).items() if k.startswith('D.')}})
                    detail_ids=set(records)|set(detail['samples'])|set(detail['additional_features'])
                    proposal=diagnose(True)
                    event('decision','recheck_outcome',{'before':before_recheck,'after':proposal['diagnosis'],'changed':before_recheck!=proposal['diagnosis']})
                    if system=='single':
                        final_route=agent('single',{'evidence':records,'raw_inspection':detail,'proposal':proposal,'rechecked':True},Route,detail_ids)
                    else:
                        audit=agent('audit',{'evidence':records,'raw_inspection':detail,'proposal':proposal,
                                  'forwarding_review':a,'network_review':b},Audit,detail_ids)
                        final_route=agent('coordinator',{'evidence':records,'raw_inspection':detail,'proposal':proposal,
                                  'reviews':[a,b],'audit':audit,'rechecked':True,'raw_tool_enabled':False},Route,detail_ids)
                    if final_route['action']=='inspect_raw':event('budget','recheck_refused',{'reason':'At most one raw inspection per case; current result retained.'})
                elif route['action']=='inspect_raw':event('ablation','recheck_disabled',{'requested':True})
            else:raise ValueError('Unknown system '+system)
            # Missing whole evidence families are out of the fitted full-evidence domain.
            # This explicit abstention rule is identical across learned baselines and agent systems.
            if case.condition in {'no_external','no_conditions'}:
                event('quality_guard','missing_family',{'policy':'Abstain when an entire trained evidence family is removed.'})
                proposal={**proposal,'diagnosis':UNCERTAIN,'quality_guard':case.condition}
            trace.update(execution_status='ok',diagnosis=proposal['diagnosis'],grouped_diagnosis=group(proposal['diagnosis']),proposal=proposal)
            reviews=[x['output'] for x in events if x['kind']=='agent']
            candidates=[x['candidate'] for x in reviews if 'candidate' in x]
            references=sorted({key for x in reviews for key in x.get('evidence_ids',[])})
            if not references:references=[f['evidence_id'] for f in trace['facts'] if f['value'] is not None]
            disagreement=len(set(candidates))>1
            trace['decision']={'diagnosis':proposal['diagnosis'],'uncertainty':'abstained' if proposal['diagnosis']==UNCERTAIN else 'substantive; confidence is not calibrated',
                'supporting_evidence_ids':references[:10],'agent_disagreement':disagreement,
                'justification':'The selected diagnostic component returned '+proposal['diagnosis']+'. '
                    +('Original samples were inspected and the detailed feature model was applied. ' if trace['recheck_used'] else 'The summary feature model was applied. ')
                    +('Specialist candidates differed; the explicit arbitration rule retained the diagnostic component after the coordinator\'s inspection decision. ' if disagreement else '')
                    +'This is a learned association in synthetic telemetry, not proof of intent.',
                'aggregation_rule':'Coordinator chooses evidence acquisition; selected diagnostic tool owns the final label; missing-family guard may abstain.',
                'limitations':['Synthetic generator and source reliability limit generalization.','Aggregate counters do not authenticate packet matching.','LLM interpretations are hypotheses and may contain unsupported causal claims.']}
        except Exception as exc:
            trace.update(execution_status='failed',diagnosis=None,grouped_diagnosis=None)
            trace['error']=type(exc).__name__+': '+str(exc)[:700];event('failure',system,{'error':trace['error']})
        trace.update(runtime_seconds=time.perf_counter()-start,model_calls=calls,tool_calls=tools,
                     input_tokens=inputs,output_tokens=outputs,repairs=repairs,model_api_cost_usd=0)
        return trace
