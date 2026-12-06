"""Loopback dashboard with live progress, measured evidence and versioned replay."""
from copy import deepcopy
from html import escape
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json
import mimetypes
import threading
import webbrowser
import re
from urllib.parse import urlparse, parse_qs, quote, unquote
from uuid import uuid4
from iov.data import load_dataset
from .common import ROOT, read, write, contained, digest, code_hash
from .client import Client
from .learning import DiagnosticTool
from .workflow import Runner

RUN_SYSTEMS = {'threshold', 'telemetry', 'telemetry_detail', 'adapted', 'unadapted', 'single', 'collaborative', 'no_recheck',
               'arbitrated', 'arb_no_recheck', 'arb_single', 'arb_no_agents',
               'reviewed', 'reviewed_no_recheck', 'reviewed_single', 'reviewed_no_agents'}
REPLAY_FOLDER = re.compile(r'^(final|v3_4_assessment|revised_validation_[A-Za-z0-9_\-]+|fresh_test_[A-Za-z0-9_\-]+)$')
REPLAY_NAME = re.compile(r'^[0-9a-f]{24}\.json$')
CURRENT_SYSTEMS = {'reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents', 'telemetry'}


def monitoring_name(index):
    return f'Monitoring case {int(index) + 1:04d}'


def replay_dir(folder):
    if not REPLAY_FOLDER.fullmatch(folder):
        raise ValueError('Invalid replay folder')
    return contained(ROOT / 'runs', folder + '/traces')


def _read_replay(path, folder):
    trace = read(path)
    expected = trace.get('trace_sha256')
    if expected and expected != digest({k: v for k, v in trace.items() if k != 'trace_sha256'}):
        raise ValueError('Saved trace integrity check failed; restore the original trace before replaying it.')
    # Display metadata is added to the response only. The saved trace is never rewritten.
    plan = {}
    for name in ('plan.json', 'frozen_plan.json'):
        candidate = ROOT / 'runs' / folder / name
        if candidate.is_file():
            plan = read(candidate)
            break
    identity = plan.get('identity', plan)
    trace['_display'] = {'source_folder': folder, 'trace_file': path.name,
                         'trace_integrity': 'verified' if expected else 'not sealed',
                         'source_code': identity.get('code'), 'context': trace.get('context'),
                         'note': 'Saved result from the recorded source version; not a new run of the current code.'}
    return trace


def list_replays(current_only=False):
    """First seed only, with challenge/trigger examples first; source folder stays visible."""
    rows = []
    folders = sorted((p for p in (ROOT / 'runs').glob('*') if p.is_dir() and REPLAY_FOLDER.fullmatch(p.name)),
                     key=lambda p: (p.name == 'v3_4_assessment',
                                    max((q.stat().st_mtime_ns for q in p.glob('traces/*.json')), default=p.stat().st_mtime_ns)),
                     reverse=True)
    for folder_path in folders:
        folder = folder_path.name
        if current_only:
            try:
                plan = read(folder_path / 'plan.json') if (folder_path / 'plan.json').is_file() else {}
                if str(plan.get('stage', '')).startswith('preflight') or 'smoke' in str(plan.get('tag', '')):
                    continue
            except (OSError, ValueError, TypeError):
                continue
        try:
            files = sorted(replay_dir(folder).glob('*.json'))
        except ValueError:
            continue
        selected = []
        for f in files:
            try:
                r = read(f)
                if r.get('condition') != 'full':
                    continue
                wanted = {'reviewed'} if current_only else ({'collaborative'} if folder == 'final' else {'arbitrated', 'reviewed'})
                if r.get('system') not in wanted:
                    continue
                flag = ''
                if r.get('arbitration', {}).get('overridden'):
                    flag = '⚑ challenged · '
                elif r.get('recheck_triggers'):
                    flag = '◆ recheck trigger · '
                ref = r.get('reference', {})
                label = monitoring_name(ref['index']) if 'validation' in ref.get('split', '') and 'index' in ref else 'Recorded case ' + str(len(selected) + 1).zfill(3)
                selected.append((0 if r.get('recheck_used') else 1, {'file': folder + '/' + f.name, 'seed': r['seed'], 'system': r['system'],
                    'name': label + (' · raw inspection' if r.get('recheck_used') else '') if current_only else flag + folder + ' · ' + r['system'] + ' · ' + str(ref.get('sample_id', '')),
                    'sample_id': ref.get('sample_id'), 'source_folder': folder, 'index': ref.get('index'),
                    'recheck_used': bool(r.get('recheck_used')), 'status': r.get('execution_status')}))
            except (OSError, ValueError, KeyError, TypeError):
                continue
        first_seeds = {sysn: min(r['seed'] for _, r in selected if r['system'] == sysn) for sysn in {r['system'] for _, r in selected}}
        rows.extend(x for x in selected if x[1]['seed'] == first_seeds[x[1]['system']])
        # The main interface shows one coherent, most recent reviewed cohort.
        # Older traces remain addressable for audits without mixing versions.
        if current_only and rows:
            break
    return [r for _, r in sorted(rows, key=lambda x: (x[0], x[1]['name']))]


def results_page():
    return (ROOT / 'relay/web/index.html').read_bytes()


def legacy_results_page():
    """Retained for archived links; the ordinary results route opens the dashboard."""
    rows = []
    audit = ROOT / 'reports/v3_3_audit'
    for path in sorted(audit.rglob('*')) if audit.exists() else []:
        if path.is_file() and path.name in {'report_tables.md', 'case_studies.md', 'analysis.json', 'predictions.csv', 'report.html'}:
            relative = path.relative_to(ROOT).as_posix()
            rows.append(('Corrected analysis of saved experiments', relative))
    for folder in sorted((ROOT / 'runs').glob('*')):
        if not folder.is_dir() or not REPLAY_FOLDER.fullmatch(folder.name):
            continue
        for name in ('summary.md', 'summary_offline.md', 'report_tables.md', 'case_studies.md', 'report/report.html'):
            path = folder / name
            if path.is_file():
                rows.append(('Historical result — ' + folder.name, path.relative_to(ROOT).as_posix()))
    items = ''.join('<li><strong>' + escape(label) + '</strong><br><a href="/results/' + quote(path, safe='/') + '">' + escape(path) + '</a></li>' for label, path in rows)
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>RELAY experiment results</title>'
            '<style>body{font:16px system-ui;max-width:1000px;margin:3rem auto;padding:0 1rem;line-height:1.6}li{margin:1rem 0}</style>'
            '<a href="/">Back to dashboard</a><h1>Experiment results</h1>'
            '<p>Use corrected analysis for comparisons on the same cases. Historical folders record the code version used at the time. '
            'They do not measure the performance of a later patch. Download CSV or JSON for exact values.</p><ul>' + items + '</ul></html>').encode('utf-8')


def result_file(relative):
    # Report downloads are deliberately limited to audited, public result files.
    # Never expose configuration, artifacts, source, or arbitrary paths.
    relative = unquote(relative)
    parts = relative.split('/')
    if len(parts) >= 4 and parts[0] == 'reports' and re.fullmatch(r'v3_[34]_audit', parts[1]):
        file = contained(ROOT / 'reports' / parts[1], '/'.join(parts[2:]))
        if file.suffix.lower() in {'.html', '.md', '.json', '.csv', '.svg', '.png', '.pdf'}:
            return file
        raise ValueError('Unknown results file')
    if len(parts) >= 3 and parts[0] == 'runs' and REPLAY_FOLDER.fullmatch(parts[1]):
        allowed = {'summary.md', 'summary_offline.md', 'report_tables.md', 'case_studies.md', 'report/report.html'}
        tail = '/'.join(parts[2:])
        if tail in allowed:
            return contained(ROOT / 'runs', '/'.join(parts[1:]))
    raise ValueError('Unknown results file')


class State:
    def __init__(self):
        self.cases, self.targets = load_dataset(ROOT / 'monitoring-dataset/medium_validation_sft.jsonl')
        self.tool = DiagnosticTool()
        self.lock = threading.Lock()
        self.running = False
        self.events = []
        self.result = None
        self.error = None
        self.replays = None
        self.run_id = None
        self.active_request = None


def handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_bytes(self, body, content_type, status=200):
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def send(self, value, status=200):
            self.send_bytes(json.dumps(value, allow_nan=False).encode(), 'application/json; charset=utf-8', status)

        def local_host(self):
            host = urlparse('http://' + self.headers.get('Host', '')).hostname
            return host in {'127.0.0.1', 'localhost', '::1'}

        def do_GET(self):
            path = urlparse(self.path)
            try:
                if not self.local_host():
                    self.send({'error': 'Use the loopback dashboard address printed in the terminal'}, 403)
                    return
                if path.path == '/api/cases':
                    policy = ROOT / 'artifacts/policy.json'
                    self.send({'cases': [{'index': i, 'name': monitoring_name(i), 'sample_id': t.sample_id} for i, t in enumerate(state.targets)],
                               'backend': read(policy)['backend'] if policy.exists() else 'telemetry',
                               'model': read(ROOT / 'config.json')['model'],
                               'final_complete': (ROOT / 'runs/final/completed.json').exists()})
                    return
                if path.path == '/api/status':
                    with state.lock:
                        status = deepcopy({'running': state.running, 'run_id': getattr(state, 'run_id', None),
                                           'request': getattr(state, 'active_request', None),
                                           'events': state.events, 'result': state.result, 'error': state.error})
                    self.send(status)
                    return
                if path.path == '/api/replays':
                    if parse_qs(path.query).get('current', [''])[0] == '1':
                        self.send(list_replays(current_only=True))
                        return
                    with state.lock:
                        if state.replays is None:
                            state.replays = list_replays()
                        rows = list(state.replays)
                    self.send(rows)
                    return
                if path.path == '/api/replay':
                    name = parse_qs(path.query).get('file', [''])[0]
                    folder, _, leaf = name.rpartition('/')
                    if not folder:
                        folder = 'final'
                    if not REPLAY_NAME.fullmatch(leaf):
                        raise ValueError('Invalid replay filename')
                    self.send(_read_replay(contained(replay_dir(folder), leaf), folder))
                    return
                if path.path == '/api/evaluation':
                    from .evaluation_view import evaluation_summary
                    self.send(evaluation_summary(ROOT))
                    return
                if path.path in {'/results', '/results/'}:
                    self.send_bytes(results_page(), 'text/html; charset=utf-8')
                    return
                if path.path.startswith('/results/'):
                    file = result_file(path.path[len('/results/'):])
                elif path.path.startswith('/report/'):
                    relative = path.path[len('/report/'):]
                    file = contained(ROOT / 'runs/final/report', relative or 'report.html')
                else:
                    file = contained(ROOT / 'relay/web', 'index.html' if path.path == '/' else path.path.lstrip('/'))
                if not file.is_file():
                    self.send({'error': 'File not available yet'}, 404)
                    return
                kind = mimetypes.guess_type(str(file))[0] or 'application/octet-stream'
                if file.suffix == '.md':
                    kind = 'text/plain; charset=utf-8'
                self.send_bytes(file.read_bytes(), kind)
            except (ValueError, OSError, KeyError, TypeError) as exc:
                self.send({'error': str(exc)}, 400)

        def do_POST(self):
            try:
                if self.path != '/api/run':
                    self.send({'error': 'Unknown endpoint'}, 404)
                    return
                if not self.local_host():
                    raise ValueError('Only the loopback dashboard host is accepted')
                origin = self.headers.get('Origin')
                if origin:
                    parsed = urlparse(origin)
                    if (parsed.scheme != 'http' or parsed.hostname not in {'127.0.0.1', 'localhost', '::1'}
                            or (parsed.port or 80) != self.server.server_port):
                        raise ValueError('Only requests from this local dashboard are accepted')
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size < 4096:
                    raise ValueError('Invalid request size')
                request = json.loads(self.rfile.read(size))
                index, system, seed = request['index'], request['system'], request.get('seed', 42)
                if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(state.cases):
                    raise ValueError('Validation case index must be an integer in range')
                if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed <= 2147483647:
                    raise ValueError('Seed must be an integer between 0 and 2147483647')
                if not isinstance(system, str) or system not in RUN_SYSTEMS:
                    raise ValueError('Unknown system')
                with state.lock:
                    if state.running:
                        self.send({'error': 'A diagnosis is already running'}, 409)
                        return
                    state.running = True
                    state.events = []
                    state.result = None
                    state.error = None
                    state.run_id = uuid4().hex
                    state.active_request = {'index': index, 'system': system, 'seed': seed}
                    run_id = state.run_id
                def work():
                    try:
                        cfg = read(ROOT / 'config.json')
                        policy = ROOT / 'artifacts/policy.json'
                        backend = read(policy)['backend'] if policy.exists() else 'telemetry'
                        def event(e):
                            with state.lock:
                                state.events.append(deepcopy(e))
                        trace = Runner(cfg, state.tool, Client(cfg), backend).run(state.cases[index], system, seed, event)
                        target = state.targets[index]
                        trace['reference'] = {'label': target.label, 'sample_id': target.sample_id, 'split': 'medium_validation_sft.jsonl', 'index': index}
                        trace['demo_metadata'] = {'source_code': code_hash(), 'run_id': run_id,
                                                  'analysis_kind': 'interactive_development'}
                        write(ROOT / 'runs/demo/latest.json', trace)
                        with state.lock:
                            state.result = trace
                    except Exception as exc:
                        with state.lock:
                            state.error = str(exc)
                    finally:
                        with state.lock:
                            state.running = False
                threading.Thread(target=work, daemon=True).start()
                self.send({'started': True, 'run_id': run_id}, 202)
            except (ValueError, KeyError, TypeError) as exc:
                self.send({'error': str(exc)}, 400)
    return Handler


def serve(port=8765):
    if not isinstance(port, int) or not 1024 <= port <= 65530:
        raise ValueError('Dashboard port must be between 1024 and 65530')
    state = State()
    server = None
    first = port
    for candidate in range(first, first + 6):
        try:
            server = ThreadingHTTPServer(('127.0.0.1', candidate), handler(state))
            port = candidate
            break
        except OSError:
            if candidate == first + 5:
                raise
    url = f'http://127.0.0.1:{port}'
    print('RELAY dashboard: ' + url + ' (keep this window open)', flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    finally:
        server.server_close()
