"""Ejecución determinista de los roles del proyecto."""
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from tempfile import TemporaryDirectory
import json
import sqlite3

from src.app import server
from tests.functional import catalog
from tests.security import contracts
from .spec_loader import load, ROOT
from .evidence_manager import report, save
from .validator import review

CONTACT = {'name': 'Visita Demo', 'email': 'demo@example.org', 'unit': 'BA-502'}


def evaluate(site, SPEC, controls):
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

    context = catalog.run(send, rows, check, CONTACT)
    contracts.run(send, rows, check, CONTACT, context, controls)
    if results.keys() != SPEC.keys():
        raise RuntimeError('Faltan casos ' + str(SPEC.keys() - results.keys()))
    return results


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='Directorio nuevo para evidencias')
    args = parser.parse_args()
    rules, controls, patches = load()
    with TemporaryDirectory() as tmp, server(Path(tmp)/'demo.sqlite', 0) as local:
        Thread(target=local.serve_forever, daemon=True).start()
        try:
            cases = evaluate(local, rules, controls)
        finally:
            local.shutdown()
    data = report(cases, controls)
    baseline = ROOT / 'evidence/before/results.json'
    if (ROOT / 'evidence/after').exists() and not patches:
        raise ValueError('Falta el contrato de mitigaciones')
    matrix = review(data, patches, baseline)
    if args.out:
        save(args.out, data, matrix)
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return int(bool(data['failed']))
