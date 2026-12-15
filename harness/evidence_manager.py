"""Informes reproducibles de Altura."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import platform
from .spec_loader import ROOT


def report(cases, controls):
    paths = [ROOT / p for p in ('app.py', 'check_ui.py', 'harness.py', 'specs/criterios.json')]
    for pattern in ('src/**/*.py', 'src/web/*', 'src/catalog.json', 'tests/**/*.py',
                    'harness/*.py', 'specs/00[12]-*/acceptance.json'):
        paths.extend(sorted(ROOT.glob(pattern)))
    failed = [key for key, result in cases.items() if not result['passed']]
    findings = {f'H-{key}': dict(control=key, requirement=controls[key]['requirement'],
                                 observed=cases[key]['observed'])
                for key in failed if key in controls}
    return dict(utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                scope='127.0.0.1 / SQLite temporal', pentest='pendiente',
                passed=len(cases)-len(failed), failed=failed, findings=findings,
                sha256={p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                        for p in paths}, cases=cases)


def save(directory, data, matrix):
    directory.mkdir(parents=True, exist_ok=False)
    def write(name, obj):
        (directory/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',
                                    encoding='utf-8')
    write('results.json', data)
    write('findings.json', data['findings'])
    write('state.json', {'developer': 'ejecutado', 'security': 'ejecutado',
                         'remediation': 'evaluada' if matrix else 'pendiente',
                         'reviewer': 'rechazado' if data['failed'] else 'conforme',
                         'pentest': 'pendiente'})
    lines = ['# Resultado del arnés', '', f"{data['passed']} de {len(data['cases'])} criterios conformes.",
             'Prueba de penetración formal pendiente.', '',
             '| Caso | Criterio | Resultado |','|---|---|---|']
    for key, case in data['cases'].items():
        outcome = 'Cumple' if case['passed'] else 'Falla'
        lines.append(f"| {key} | {case['rule']} | {outcome} |")
    (directory/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    if matrix:
        (directory/'comparison.md').write_text(matrix, encoding='utf-8')
