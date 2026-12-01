"""Explicit read-only archive replay entrypoint; separate from writer startup.

source_manifest is an explicit JSON path, exactly:
  {"world_id": "<canonical UUID>", "files": {
    "world.sqlite": "<lowercase SHA256>", "index.html": "<SHA256>",
    "app.js": "<SHA256>", "app.css": "<SHA256>"}}
All files must already exist. Copy only world.sqlite to a fresh archive directory
before invocation; never point the replay at the active writer's data directory.
No actors database, authority, migration or world initialization is needed.
"""
import json
import math
import signal
import threading
import time
from pathlib import Path
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .replay_archive import ReplayArchiveError


class ReplayHTTPServer(ThreadingHTTPServer):
    # Join owned request handlers on close, including browser preconnections.
    daemon_threads = False
    block_on_close = True


class ReadOnlyTrace:
    """Narrow protocol over the original read functions, not a writer subclass."""
    def __init__(self, world):
        from .adjudication import Adjudicator
        self.world = world
        self._read = Adjudicator._read.__get__(self, type(self))
        self.trace = Adjudicator.trace.__get__(self, type(self))
        self._child_id = Adjudicator._child_id


class ReplayReader:
    """Only public observation operations; no actor, scheduler or DM factory."""
    def __init__(self, world, archive=None):
        self._world = world
        self._archive = archive
        self._trace = ReadOnlyTrace(world)

    def _assert_archive(self):
        if self._archive is not None:
            self._archive.assert_unchanged()

    def snapshot(self, seq=None):
        self._assert_archive()
        state = self._world.snapshot(seq)
        state['causality'] = self._trace.trace(seq=state['revision'])
        state['runtime'] = dict(read_only=True, busy=False, pause_requested=False, error=None)
        if seq is not None:
            state['runtime']['historical'] = True
        self._assert_archive()
        return state

    def observe(self, person_id, seq=None):
        self._assert_archive()
        view = self._world.observe(person_id, seq=seq)
        self._assert_archive()
        return view



def _validated_inputs(source_manifest, data_dir, web_root, nonce, port):
    """Validate files and syntax before importing any world machinery."""
    if type(port) is not int or not 0 <= port <= 65535:
        raise ValueError('INVALID_PORT')
    if type(nonce) is not str or re.fullmatch(r'[A-Za-z0-9_-]{1,128}', nonce) is None:
        raise ValueError('INVALID_NONCE')
    from .replay_archive import ReplayArchive
    return ReplayArchive.open(source_manifest, data_dir, web_root)


def make_replay_server(*, source_manifest, data_dir, web_root, nonce, port):
    archive = _validated_inputs(source_manifest, data_dir, web_root, nonce, port)
    from .world import WorldStore, WorldError
    world = WorldStore(archive.world_path,
                       immutable_readonly=archive.immutable_readonly)
    initial = world.snapshot()
    archive.assert_unchanged()
    if not isinstance(initial, dict) or initial.get('world_id') != archive.world_id:
        raise ValueError('WORLD_MISMATCH')
    reader = ReplayReader(world, archive)
    blobs = archive.web_blobs
    def sequence(query):
        if 'seq' not in query:
            return None
        values = query['seq']
        if (len(values) != 1 or not re.fullmatch(r'[0-9]{1,19}', values[0])
                or not 1 <= int(values[0]) <= 2**63-1):
            raise ValueError('INVALID_SEQUENCE')
        return int(values[0])

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(2)
            super().setup()

        def log_message(self, *args):
            pass

        def send_payload(self, status, payload, mime):
            self.send_response(status)
            self.send_header('Content-Type', mime+'; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'")
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(payload)

        def reply(self, status, body):
            self.send_payload(status, json.dumps(body, ensure_ascii=False, allow_nan=False).encode('utf-8'), 'application/json')

        def reply_read(self, status, body):
            archive.assert_unchanged()
            self.reply(status, body)

        def trusted(self):
            port = self.server.server_port
            hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
            origins = self.headers.get_all('Origin', [])
            return (len(self.headers.get_all('Host', [])) == 1
                and self.headers.get('Host', '').lower() in hosts
                and len(origins) <= 1
                and (not origins or origins[0] in {f'http://{host}' for host in hosts}))

        def error(self, status, code):
            self.reply(status, {'error':{'code':code,'message':'请求未完成；只读归档不提供写操作'}})

        def reject_write(self):
            self.error(405, 'READ_ONLY') if self.trusted() else self.error(403, 'FORBIDDEN')

        def __getattr__(self, name):
            # BaseHTTPRequestHandler dispatches arbitrary HTTP methods via do_*.
            if name.startswith('do_'):
                return self.reject_write
            raise AttributeError(name)

        def do_GET(self):
            if not self.trusted():
                self.error(403, 'FORBIDDEN'); return
            try:
                archive.assert_unchanged()
                if len(self.path) > 4096:
                    raise ValueError('INVALID_REQUEST')
                parsed = urlsplit(self.path)
                if parsed.scheme or parsed.netloc or parsed.fragment:
                    raise ValueError('INVALID_REQUEST')
                query = parse_qs(parsed.query, keep_blank_values=True, max_num_fields=16)
                if parsed.path == '/api/meta' and not query:
                    self.reply_read(200, dict(mode='readonly-replay', read_only=True,
                        ready=True, archive_schema=archive.schema,
                        world_id=archive.world_id,
                        capabilities=['readonly-replay','history-person','causal-trace','map-topology'],
                        limitations=['只读归档，不调用模型，不推进世界。']))
                elif parsed.path == '/api/state':
                    if set(query)-{'seq'}:
                        raise ValueError('INVALID_SEQUENCE')
                    self.reply_read(200, reader.snapshot(sequence(query)))
                elif parsed.path == '/api/person':
                    if (set(query)-{'id','seq'} or 'id' not in query or len(query['id']) != 1
                            or not query['id'][0] or len(query['id'][0]) > 256):
                        raise ValueError('INVALID_PERSON')
                    self.reply_read(200, reader.observe(query['id'][0], sequence(query)))
                elif parsed.path in ('/','/index.html','/app.js','/app.css') and not query:
                    name = 'index.html' if parsed.path == '/' else parsed.path[1:]
                    archive.assert_unchanged()
                    self.send_payload(200, blobs[name], {'index.html':'text/html','app.js':'text/javascript','app.css':'text/css'}[name])
                else:
                    self.error(404, 'NOT_FOUND')
            except ReplayArchiveError as error:
                self.error(409, error.code)
            except ValueError as error:
                code = str(error) if str(error) in {'INVALID_SEQUENCE','INVALID_PERSON'} else 'INVALID_REQUEST'
                self.error(400, code)
            except WorldError as error:
                self.error(409, error.code)
            except Exception:
                self.error(500, 'TECHNICAL_ERROR')

    server = ReplayHTTPServer(('127.0.0.1', port), Handler)
    server.archive = archive
    server.replay_world = world
    return server


def _serve_until_stopped(server, run_for=None):
    """Run the replay loop with bounded signal-safe shutdown semantics."""
    stopped = threading.Event()
    handlers = []

    def stop(_signum, _frame):
        stopped.set()

    if threading.current_thread() is threading.main_thread():
        for signum in (getattr(signal, 'SIGINT', None), getattr(signal, 'SIGTERM', None)):
            if signum is None:
                continue
            try:
                handlers.append((signum, signal.getsignal(signum)))
                signal.signal(signum, stop)
            except (OSError, ValueError):
                pass
    deadline = None if run_for is None else time.monotonic() + run_for
    try:
        while not stopped.is_set():
            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                server.timeout = min(0.1, remaining)
            else:
                server.timeout = 0.1
            server.handle_request()
    except KeyboardInterrupt:
        stopped.set()
    finally:
        for signum, previous in handlers:
            try:
                signal.signal(signum, previous)
            except (OSError, ValueError):
                pass


def main(argv=None):
    """No default data, port, identity, assets or source attestation."""
    import argparse
    parser = argparse.ArgumentParser(description='文明剧团只读归档回放（不调用模型）')
    parser.add_argument('--source-manifest', required=True, type=Path)
    parser.add_argument('--data-dir', required=True, type=Path)
    parser.add_argument('--web-root', required=True, type=Path)
    parser.add_argument('--nonce', required=True)
    parser.add_argument('--port', required=True, type=int)
    parser.add_argument('--run-for', type=float)
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error('port must be between 0 and 65535')
    if re.fullmatch(r'[A-Za-z0-9_-]{1,128}', args.nonce) is None:
        parser.error('invalid nonce')
    if args.run_for is not None and (not math.isfinite(args.run_for) or not 0 < args.run_for <= 3600):
        parser.error('run-for must be finite and greater than 0 and at most 3600 seconds')
    try:
        server = make_replay_server(source_manifest=args.source_manifest, data_dir=args.data_dir,
            web_root=args.web_root, nonce=args.nonce, port=args.port)
    except Exception:
        parser.error('replay input validation failed; no world created')
    try:
        import os
        print(json.dumps(dict(event='REPLAY_READY', ready=True,
            mode='readonly-replay', read_only=True, pid=os.getpid(),
            nonce=args.nonce, host='127.0.0.1', port=server.server_port,
            url='http://127.0.0.1:'+str(server.server_port)),
            ensure_ascii=False, separators=(',', ':')), flush=True)
        _serve_until_stopped(server, args.run_for)
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

