"""Prototipo local de Altura. Solo se publica la lista explícita de recursos."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT.parent / 'visitas.sqlite'
CATALOG = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))
UNITS = {u['id']: u for b in CATALOG for u in b['units']}
ASSETS = {
    '/': ('index.html', 'text/html; charset=utf-8'),
    '/style.css': ('style.css', 'text/css'),
    '/app.js': ('app.js', 'text/javascript'),
    '/interiores.webp': ('interiores.webp', 'image/webp'),
}


def initialize(path):
    with closing(sqlite3.connect(path)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS visits (
            unit TEXT NOT NULL, name TEXT NOT NULL, email TEXT NOT NULL,
            created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE (unit,email))""")


def register(db_path, payload):
    fields = {'unit', 'name', 'email'}
    if not isinstance(payload, dict) or set(payload) != fields or not all(
            isinstance(v, str) and v.isprintable() for v in payload.values()):
        return 400
    unit = UNITS.get(payload['unit'])
    if not unit or not unit['available']:
        return 409
    name = payload['name'].strip()
    email = payload['email'].strip().lower()
    if not (2 <= len(name) <= 80 and len(email) <= 254 and
            re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", email)):
        return 422
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("INSERT INTO visits(unit,name,email) VALUES(?,?,?) "
                   "ON CONFLICT(unit,email) DO NOTHING", (unit['id'], name, email))
    return 201


class Handler(BaseHTTPRequestHandler):
    server_version = 'Altura'
    sys_version = ''

    def end_headers(self):
        self.send_header('Content-Security-Policy', (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "object-src 'none'; base-uri 'none'; form-action 'self'; "
            "frame-ancestors 'none'; frame-src https://www.openstreetmap.org"
        ))
        self.send_header('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        pass  # No registrar contactos ni cadenas de consulta.

    def respond(self, status, data, content_type='application/json; charset=utf-8'):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/api/catalog':
            return self.respond(200, CATALOG)
        if self.path in ASSETS:
            name, mime = ASSETS[self.path]
            return self.respond(200, (ROOT / 'web' / name).read_bytes(), mime)
        self.respond(404, {'ok': False})

    def do_POST(self):
        if self.path != '/api/visits':
            return self.respond(404, {'ok': False})
        host = self.headers.get('Host')
        allowed = {f'{name}:{self.server.server_port}' for name in ('127.0.0.1', 'localhost')}
        if host not in allowed or self.headers.get_all('Origin') != [f'http://{host}']:
            return self.respond(403, {'ok': False})
        if self.headers.get_content_type() != 'application/json':
            return self.respond(415, {'ok': False})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 2048:
                return self.respond(413, {'ok': False})
            payload = json.loads(self.rfile.read(size).decode())
            status = register(self.server.database, payload)
        except (ValueError, RecursionError):
            status = 400
        except sqlite3.Error:
            status = 503
        self.respond(status, {'ok': status == 201})


def server(path=DATABASE, port=8000):
    initialize(path)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    httpd.database = path
    return httpd


def main():
    if sys.argv[1:] == ['visitas']:
        initialize(DATABASE)
        with closing(sqlite3.connect(DATABASE)) as db:
            for row in db.execute('SELECT created, unit, name, email FROM visits ORDER BY created DESC'):
                print(*row, sep=' | ')
    else:
        with server() as site:
            print('Altura en http://127.0.0.1:8000')
            site.serve_forever()
