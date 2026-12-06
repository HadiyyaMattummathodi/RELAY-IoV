"""Loopback-only Ollama calls, bounded at the workflow layer."""
import json
import time
from types import SimpleNamespace
from urllib.parse import urlparse
from iov.model_client import Ollama,ModelError
from .classification import prompt,decode

class Client:
    def __init__(self,config):
        endpoint = config.get('base_url', '')
        parsed = urlparse(endpoint)
        try:
            port = parsed.port
        except ValueError as exc:
            raise ValueError('config.json base_url has an invalid port') from exc
        if (parsed.scheme != 'http' or parsed.hostname not in {'127.0.0.1', 'localhost', '::1'}
                or parsed.username is not None or parsed.password is not None
                or parsed.path not in {'', '/'} or parsed.query or parsed.fragment or port == 0):
            raise ValueError('config.json base_url must be a loopback HTTP endpoint, for example http://127.0.0.1:11434')
        self.config=config;self.api=Ollama(SimpleNamespace(**config))

    def _call(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ModelError as exc:
            message = str(exc)
            if any(word in message.lower() for word in ('refused', '10061', 'timed out', 'timeout')):
                raise ModelError(f"Ollama is not reachable or did not respond at {self.config['base_url']}. "
                                 'Open Ollama (or run python -m relay start), then check that config.json base_url '
                                 'matches its listening port. Original error: ' + message) from exc
            raise

    def identity(self,model=None):
        cfg={**self.config,'model':model or self.config['model']}
        data=self._call(Ollama(SimpleNamespace(**cfg)).info)
        return {'ollama_version':data['ollama_version'],'model':cfg['model'],
                'digest':data['model'].get('digest'),'details':data['model'].get('details'),
                'model_info':data.get('model_info')}

    def review(self,system,payload,schema,seed,max_tokens):
        return self._call(self.api.generate,system,payload,schema,seed,max_tokens)

    def classify(self,case,detailed=False,adapted=True):
        model=self.config['ft_model'] if adapted else self.config['model'];start=time.perf_counter()
        response=self._call(self.api.request,'/api/generate',{'model':model,'prompt':prompt(case,detailed),
              'raw':True,'stream':False,'keep_alive':'30m',
              'options':{'temperature':0,'seed':2026,'num_ctx':self.config['num_ctx'],'num_predict':1}})
        usage={'input_tokens':response.get('prompt_eval_count',0),'output_tokens':response.get('eval_count',0),
               'runtime_seconds':time.perf_counter()-start,'done_reason':response.get('done_reason','unknown')}
        # Reaching the ONE-token limit is intentional for this classification head.
        result={'diagnosis':None,'raw_output':response.get('response',''),'view':'detail' if detailed else 'summary',
                'model_source':model,'score_kind':'greedy next-token classification; no calibrated probability','scores':{},'margin':None}
        try: result['diagnosis']=decode(result['raw_output'])
        except ValueError as exc: result['error']=str(exc)
        return result,usage

    def probe(self):return self._call(self.api.probe)
