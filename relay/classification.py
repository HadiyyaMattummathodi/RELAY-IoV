"""One exact prompt shared by BF16 training and raw GGUF inference."""
import json
from iov.schemas import LABELS
from .features import extract

LETTERS='ABCDEF'
MODEL_ID='Qwen/Qwen3-4B-Instruct-2507'
SYSTEM='''Classify synthetic IoV monitoring telemetry. Return exactly one letter and nothing else.
A=honest_normal
B=honest_link_degradation
C=honest_congestion_full_queue
D=malicious_blackhole
E=malicious_selective_forwarding
F=uncertain_needs_more_evidence
F.ratio is overheard forwarded/received; X.ratio is external delivered/sent. Ratios are not authenticated packet matching. C.queue values and C.queue_drop are percentages; RSSI is dBm; speed is m/s. Missing values are unknown. Physical observations only; no answer labels, history, identities or generator metadata are supplied. Distinguish benign link loss or congestion from malicious dropping. Use F when evidence is ambiguous.'''

def payload(case,detailed=False):
    values=extract(case,detailed)
    # Stable precision bounds prompt size, identical in training and deployment.
    values={k:round(v,5) if isinstance(v,float) else v for k,v in sorted(values.items())}
    return json.dumps({'view':'detail' if detailed else 'summary','telemetry':values},separators=(',',':'),allow_nan=False)

def prompt(case,detailed=False):
    return '<|im_start|>system\n'+SYSTEM+'<|im_end|>\n<|im_start|>user\n'+payload(case,detailed)+'<|im_end|>\n<|im_start|>assistant\n'

def decode(text):
    text=text.strip()
    if text not in LETTERS or len(text)!=1:raise ValueError('Classifier did not return exactly A–F: '+repr(text[:60]))
    return LABELS[LETTERS.index(text)]
