"""Revisión independiente de la cobertura y los resultados."""
from .spec_loader import read


def review(data, patches, baseline):
    if not patches:
        return ''
    before = read(baseline)
    findings = before['findings']
    if findings != read(baseline.with_name('findings.json')):
        raise ValueError('Los hallazgos difieren del registro inicial')
    if len(patches) != len(findings) or {p['finding'] for p in patches.values()} != set(findings):
        raise ValueError('Se exige una mitigación por hallazgo')
    if set(before['cases']) != set(data['cases']):
        raise ValueError('Cambió la cobertura de pruebas')
    def fixed(report):
        return {k:v for k,v in report['sha256'].items() if k != 'src/app.py'}
    if fixed(before) != fixed(data):
        raise ValueError('Cambiaron los criterios, pruebas o recursos de referencia')
    lines = ['# Trazabilidad de la segunda iteración', '',
             '| Requisito | Control | Hallazgo | Mitigación | Antes | Después |',
             '|---|---|---|---|---|---|']
    for mid, patch in patches.items():
        fid = patch['finding']
        item = findings[fid]
        key = item['control']
        if patch['control'] != key or before['cases'][key]['passed']:
            raise ValueError('El parche no corresponde a un incumplimiento previo')
        result = 'Cumple' if data['cases'][key]['passed'] else 'Pendiente'
        lines.append(f"| {item['requirement']} | {key} | {fid} | {mid} | Falla | {result} |")
    return '\n'.join(lines)+'\n'
