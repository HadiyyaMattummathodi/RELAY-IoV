"""Local Ollama transport. Never sends labels; never uses a paid/cloud endpoint."""
import json
import time
import urllib.request
import urllib.error
from urllib.parse import urlparse


class ModelError(RuntimeError):
    pass


class Ollama:
    def __init__(self, settings):
        self.settings = settings
        parsed = urlparse(settings.base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"localhost", "127.0.0.1", "::1"} or parsed.username is not None or parsed.password is not None:
            raise ValueError("This local-only project requires a loopback HTTP Ollama URL")
        # Ignore proxy environment variables for local inference.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(self, endpoint, data=None, timeout=None):
        req = urllib.request.Request(self.settings.base_url.rstrip("/") + endpoint,
                data=json.dumps(data).encode() if data is not None else None,
                headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=timeout or self.settings.timeout_seconds) as response:
                result = json.load(response)
        except (OSError, ValueError, urllib.error.URLError) as exc:
            raise ModelError(f"Ollama unavailable or invalid response: {exc}") from exc
        if not isinstance(result, dict):
            raise ModelError('Ollama returned a non-object response')
        if "error" in result:
            raise ModelError(str(result["error"]))
        return result

    def info(self):
        version = self.request("/api/version", timeout=10)
        models = self.request("/api/tags", timeout=10).get("models", [])
        match = next((m for m in models if self.settings.model in {m.get("name"), m.get("model")}), None)
        if not match:
            raise ModelError(f"Model not downloaded. Run: ollama pull {self.settings.model}")
        if "cloud" in self.settings.model.lower():
            raise ModelError("Cloud model tags are excluded from this local prototype")
        show = self.request("/api/show", {"model": self.settings.model}, timeout=15)
        if show.get("remote_host") or show.get("remote_model"):
            raise ModelError("Remote model detected; select a downloaded local model")
        finetune = str(show.get('model_info', {}).get('general.finetune', '')).lower()
        if 'thinking' in finetune and 'instruct' not in finetune:
            raise ModelError('This release uses non-thinking inference. Select qwen3:4b-instruct-2507-q4_K_M in config.json; the generic qwen3:4b tag may resolve to a thinking-only variant.')
        if show.get('capabilities') and 'completion' not in show['capabilities']:
            raise ModelError('Selected model does not support text completion')
        return {"ollama_version": version.get("version"), "model": match,
                "capabilities": show.get("capabilities"), "model_info": show.get("model_info", {})}

    def generate(self, prompt, payload, schema, seed, max_tokens):
        before = time.perf_counter()
        response = self.request("/api/chat", {
            "model": self.settings.model, "stream": False, "think": False,
            "keep_alive": "30m", "format": schema,
            "messages": [{"role": "system", "content": prompt},
                         {"role": "user", "content": json.dumps(payload, allow_nan=False)}],
            "options": {"seed": seed, "temperature": self.settings.temperature,
                        "num_ctx": self.settings.num_ctx, "num_predict": max_tokens}})
        message = response.get('message')
        if not isinstance(message, dict) or not isinstance(message.get('content'), str):
            raise ModelError('Ollama response has no text content')
        if response.get('done') is False:
            raise ModelError('Ollama returned an unfinished non-streaming response')
        text = message['content']
        # Hidden reasoning is neither requested nor stored.
        usage = {"input_tokens": response.get("prompt_eval_count", 0),
                 "output_tokens": response.get("eval_count", 0),
                 "runtime_seconds": time.perf_counter() - before,
                 "done_reason": response.get("done_reason", "unknown")}
        for name in ('load_duration', 'prompt_eval_duration', 'eval_duration', 'total_duration'):
            if isinstance(response.get(name), (int, float)):
                usage[name.removesuffix('_duration') + '_seconds'] = response[name] / 1e9
        return text, usage

    def probe(self):
        """Health check only: tests the actual local structured-output endpoint."""
        identity = self.info()
        schema = {'type':'object','properties':{'ready':{'type':'boolean','const':True}},
                  'required':['ready'],'additionalProperties':False}
        text, usage = self.generate('Return the JSON object required by the schema.',
                                    {'ready':True}, schema, 42, 32)
        try:
            if json.loads(text) != {'ready':True}:
                raise ValueError('Unexpected health-check output')
        except ValueError as exc:
            raise ModelError('Local structured-output health check failed: ' + str(exc)) from exc
        return {'identity':identity, 'usage':usage, 'scope':'Connection and JSON generation; not diagnosis accuracy'}
