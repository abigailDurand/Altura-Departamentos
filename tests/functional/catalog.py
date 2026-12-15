"""Escenarios funcionales de la especificación 001."""
import json


def run(send, rows, check, CONTACT):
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

    return content, catalog_headers, assets, visit_headers
