"""Local, sequential MCP tools over stdio. No paths, sampling or write tools."""
import json
import sys

from . import planning_api
from .contracts import MAX_INPUT_BYTES, canonical_bytes, decode_json

VERSIONS = ('2025-11-25', '2025-06-18')


def _error(identifier, code, message):
    return dict(jsonrpc='2.0', id=identifier, error=dict(code=code, message=message))


class Session:
    def __init__(self):
        self.phase = 'new'
        self.names = {tool['name'] for tool in planning_api.tools()}

    def handle(self, request):
        if not isinstance(request, dict) or request.get('jsonrpc') != '2.0':
            return _error(None, -32600, 'Expected a JSON-RPC 2.0 object')
        method, params, key = request.get('method'), request.get('params', {}), request.get('id')
        if not isinstance(method, str):
            return _error(None, -32600, 'Expected method name')
        if 'id' not in request:
            if method == 'notifications/initialized' and self.phase == 'negotiated':
                self.phase = 'ready'
            return None
        if type(key) not in (int, str):
            return _error(None, -32600, 'Expected string or integer id')
        if not isinstance(params, dict):
            return _error(key, -32602, 'Expected object params')
        if method == 'ping':
            result = {}
        elif method == 'initialize' and self.phase == 'new':
            version = params.get('protocolVersion')
            if not isinstance(version, str):
                return _error(key, -32602, 'Missing protocolVersion')
            result = dict(protocolVersion=version if version in VERSIONS else VERSIONS[0],
                          capabilities=dict(tools=dict(listChanged=False)),
                          serverInfo=dict(name='grid-horizons-planning', version='1.0.0'))
            self.phase = 'negotiated'
        elif self.phase != 'ready':
            return _error(key, -32600, 'Initialize the session first')
        elif method == 'tools/list':
            result = dict(tools=planning_api.tools())
        elif method == 'tools/call':
            name = params.get('name')
            if not isinstance(name, str) or name not in self.names:
                return _error(key, -32602, 'Unknown tool')
            try:
                data = planning_api.invoke(name, params.get('arguments', {}))
                result = dict(content=[dict(type='text', text=json.dumps(data, allow_nan=False))],
                              structuredContent=data, isError=False)
            except ValueError as exc:
                result = dict(content=[dict(type='text', text=str(exc))], isError=True)
            except Exception:
                # Contain an unexpected tool error at the protocol boundary.
                return _error(key, -32603, 'Internal planning tool error')
        else:
            return _error(key, -32601, 'Method not found')
        return dict(jsonrpc='2.0', id=key, result=result)


def serve():
    """One bounded UTF-8 JSON message per line. Drain oversize frames before resuming."""
    session = Session()
    stream = sys.stdin.buffer
    size = MAX_INPUT_BYTES + 1
    while line := stream.readline(size):
        if len(line) == size and not line.endswith(b'\n'):
            while tail := stream.readline(size):
                if tail.endswith(b'\n'):
                    break
            response = _error(None, -32700, 'Request exceeds 1 MiB')
        else:
            try:
                request = decode_json(line.removesuffix(b'\n'))
            except ValueError:
                response = _error(None, -32700, 'Invalid JSON request')
            else:
                response = session.handle(request)
        if response is not None:
            sys.stdout.buffer.write(canonical_bytes(response) + b'\n')
            sys.stdout.buffer.flush()
    return 0
