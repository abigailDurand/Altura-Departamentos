"""Carga estricta de los contratos de aceptación."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / 'specs'


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Clave repetida en la spec: {key}')
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def load():
    rules = read(SPECS/'criterios.json')
    functions = read(SPECS/'001-aplicacion/acceptance.json')
    controls = read(SPECS/'002-evaluacion-seguridad/acceptance.json')
    patch = SPECS/'003-mitigaciones/acceptance.json'
    if set(functions) & set(controls) or set(functions) | set(controls) != set(rules):
        raise ValueError('Cobertura de reglas incompleta o ambigua')
    requirements = {item['requirement'] for item in functions.values()}
    if any(item['requirement'] not in requirements for item in controls.values()):
        raise ValueError('Referencia funcional inexistente')
    return rules, controls, read(patch) if patch.exists() else {}
