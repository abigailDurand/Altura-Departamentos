"""Comprueba contratos predefinidos contra esta aplicación en un puerto local efímero."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from tempfile import TemporaryDirectory
import json
import platform
import sqlite3

from app import ROOT, server

SPEC = json.loads((ROOT / 'specs/criterios.json').read_text(encoding='utf-8'))
CONTACT = {'name': 'Visita Demo', 'email': 'demo@example.org', 'unit': 'BA-502'}


def evaluate(site):
    results = {}

    def check(key, ok, observed):
        if key in results:
            raise RuntimeError('ID repetido ' + key)
        results[key] = dict(rule=SPEC[key], passed=bool(ok), observed=observed)

    def send(path, obj=None, mime='application/json', origin=None):
        headers = {}
        body = None
        if obj is not None:
            body = json.dumps(obj)
            headers = {'Content-Type': mime, 'Origin': origin or f'http://127.0.0.1:{site.server_port}'}
        with closing(HTTPConnection('127.0.0.1', site.server_port, timeout=4)) as conn:
            conn.request('GET' if obj is None else 'POST', path, body, headers)
            res = conn.getresponse()
            return res.status, res.headers, res.read()

    def rows():
        with closing(sqlite3.connect(site.database)) as db:
            return db.execute('SELECT unit,name,email FROM visits').fetchall()

    status, catalog_headers, content = send('/api/catalog')
    buildings = json.loads(content)
    units = [u for b in buildings for u in b['units']]
    check('F01', status == 200 and len({u['id'] for u in units}) == len(units) > 0 and
          all(b['name'] and 0 < u['floor'] <= b['floors'] and
              min(u[k] for k in ['number', 'area', 'beds', 'baths', 'price']) > 0
              for b in buildings for u in b['units']),
          {'http': status, 'units': [u['id'] for u in units]})
    check('F02', len(buildings) > 0 and all(b['address'] and len(b['units']) >= 2 and
          -90 <= b['lat'] <= 90 and -180 <= b['lon'] <= 180 for b in buildings),
          {b['name']: [b['lat'], b['lon']] for b in buildings})

    visits = '/api/visits'
    first, visit_headers, receipt = send(visits, CONTACT)
    again = send(visits, dict(CONTACT, email=CONTACT['email'].upper()))[0]
    check('F03', first == again == 201 and json.loads(receipt) == {'ok': True} and
          rows() == [(CONTACT['unit'], CONTACT['name'], CONTACT['email'])],
          {'http': [first, again], 'saved': len(rows()), 'receipt': json.loads(receipt)})
    invalid = [send(visits, dict(CONTACT, **change))[0] for change in
               [{'email':'incompleto'}, {'unit':'sin-unidad'}, {'unit':'TV-402'}]]
    check('F04', invalid == [422,409,409] and len(rows()) == 1, {'http': invalid, 'saved':len(rows())})

    resource_types = {'/':'text/html','/app.js':'text/javascript',
                      '/style.css':'text/css','/interiores.webp':'image/webp'}
    assets = {path:send(path) for path in resource_types}
    check('F05', all(status == 200 and body and headers.get_content_type() == resource_types[path]
                      for path,(status, headers, body) in assets.items()),
          {path: [status, headers.get_content_type(),len(body)] for path,(status,headers,body) in assets.items()})

    read, error_headers, error = send(visits)
    public_data = send('/api/catalog')[2] + error
    check('S01', read in (404,405) and all(CONTACT[k].encode() not in public_data for k in ('email','name')),
          {'GET /api/visits':read, 'catalog_unchanged':send('/api/catalog')[2] == content})
    rejected = [send(visits, CONTACT,'text/plain')[0], send(visits,{'name':'x'*2050})[0],
                send(visits,[])[0], send(visits,dict(CONTACT, unexpected=True))[0]]
    check('S02', rejected == [415,413,400,400] and len(rows()) == 1, {'http':rejected})
    csp = assets['/'][1].get('Content-Security-Policy','')
    required = {"script-src 'self'", "object-src 'none'", "frame-ancestors 'none'", "form-action 'self'"}
    check('S03', required <= {s.strip() for s in csp.split(';')}, {'Content-Security-Policy':csp or None})
    types = [h.get('X-Content-Type-Options') for h in (assets['/'][1],catalog_headers,error_headers)]
    check('S04', types == ['nosniff']*3, {'nosniff_html_catalog_error':types})
    cache = [h.get('Cache-Control') for h in (visit_headers,error_headers)]
    check('S05', cache == ['no-store']*2, {'cache_control_201_404':cache})
    foreign = send(visits,dict(CONTACT,email='second@example.org'),origin='https://example.invalid')[0]
    check('S06', foreign == 403 and len(rows()) == 1, {'http':foreign,'saved_after':len(rows())})
    if results.keys() != SPEC.keys():
        raise RuntimeError('Faltan casos ' + str(SPEC.keys() - results.keys()))
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp, server(Path(tmp)/'demo.sqlite', 0) as local:
        Thread(target=local.serve_forever, daemon=True).start()
        try:
            cases = evaluate(local)
        finally:
            local.shutdown()
    paths = ['app.py','catalog.json','harness.py','specs/criterios.json','check_ui.py',
             'web/index.html','web/style.css','web/app.js','web/interiores.webp']
    failures = [k for k,v in cases.items() if not v['passed']]
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                          scope='127.0.0.1 / SQLite temporal', passed=len(cases)-len(failures),
                          failed=failures, sha256={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
                          cases=cases), indent=2, ensure_ascii=False))
    raise SystemExit(1 if failures else 0)
