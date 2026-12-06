"""Physical telemetry only. Evaluation targets are never accepted by this module."""
import math
import statistics
from iov.evidence import Evidence

FEATURE_VERSION = 'physical-summary-and-raw-v1'

def physical_flags(flags):
    return [f for f in flags if not any(term in f.lower() for term in ['blockchain_read','h.historical','h.payment','willingness'])]

def extract(case, detailed=False):
    e = Evidence(case); result = {}
    for key, record in e.records.items():
        if key.startswith(('H.','X.w')) or key in {'C.willingness','Q.flags'}: continue
        value = record['value']
        result[key] = float(value) if type(value) in (int,float) else None
    result['Q.flag_count'] = len(physical_flags(e.flags))
    for suffix in ['rx','tx','ratio','age','rssi']:
        values = [r['value'] for k,r in e.records.items()
                  if k.startswith('X.w') and k.endswith('.'+suffix) and r['value'] is not None]
        for name, func in [('mean',statistics.mean),('min',min),('max',max)]:
            result[f'X.watchdogs.{suffix}.{name}'] = func(values) if values else None
    if detailed:
        start,end = case.window['start_s'],case.window['end_s']
        for key, samples in e.raw.items():
            if not key.endswith('.raw') or not isinstance(samples,list): continue
            pairs = sorted((s['t_s'],s['value']) for s in samples if isinstance(s,dict)
                           and type(s.get('value')) in (int,float) and s.get('t_s') is not None
                           and start <= s['t_s'] <= end
                           and (not key.startswith('C.queue') or 0<=s['value']<=100)
                           and (not key.startswith('C.speed') or s['value']>=0))
            prefix = 'D.'+key[:-4]
            values = [v for _,v in pairs]
            result[prefix+'.std'] = statistics.pstdev(values) if values else None
            result[prefix+'.range'] = max(values)-min(values) if values else None
            if len(pairs)>1 and pairs[-1][0]>pairs[0][0]:
                result[prefix+'.endpoint_change_per_second'] = (pairs[-1][1]-pairs[0][1])/(pairs[-1][0]-pairs[0][0])
            else: result[prefix+'.endpoint_change_per_second'] = None
            if key.startswith('C.queue'):
                # These are descriptive occupancy fractions, not attack cutoffs.
                result[prefix+'.fraction_ge_90'] = sum(v>=90 for v in values)/len(values) if values else None
                result[prefix+'.fraction_zero'] = sum(v==0 for v in values)/len(values) if values else None
        reports = [r for k,r in e.records.items() if k.startswith('X.w') and k.endswith('.age') and r['value'] is not None]
        result['D.fresh_watchdog_fraction'] = sum(r['value']<=10 for r in reports)/len(reports) if reports else None
    for k,v in result.items():
        if v is not None and not math.isfinite(v): raise ValueError('Non-finite feature: '+k)
    return result

def factual_summary(case):
    """Every numerical sentence is rendered from actual values, not generated text."""
    e = Evidence(case); records=e.records; facts=[]
    for key,label in [('F.rx','Packets overheard arriving'),('F.tx','Packets overheard forwarded'),
                      ('F.ratio','Overheard forwarding ratio'),('X.ratio','External aggregate delivery ratio'),
                      ('C.queue.mean','Mean reported queue occupancy'),('C.queue.min','Minimum reported queue occupancy'),
                      ('C.queue.max','Maximum reported queue occupancy'),('C.queue_drop','Reported queue-drop rate'),
                      ('Q.local_rssi.mean','Mean local-monitor RSSI'),('C.upstream_rssi.mean','Mean reported upstream RSSI'),
                      ('C.downstream_rssi.mean','Mean reported downstream RSSI')]:
        r=records[key];v=r['value']
        text='unavailable' if v is None else f'{v:g} {r["unit"]}'.strip()
        facts.append({'evidence_id':key,'value':v,'unit':r['unit'],'text':f'{label}: {text}.'})
    return facts

def compact_records(case, groups=None, detailed=False):
    e=Evidence(case)
    records={k:{'value':v['value'],'unit':v['unit']} for k,v in e.records.items()
             if (groups is None or v['group'] in groups) and not k.startswith('H.') and k!='C.willingness'}
    if 'Q.flags' in records:records['Q.flags']['value']=physical_flags(records['Q.flags']['value'])
    return records
