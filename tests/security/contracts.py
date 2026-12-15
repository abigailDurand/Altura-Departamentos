"""Controles defensivos predefinidos de la especificación 002."""


def run(send, rows, check, CONTACT, context, controls):
    content, catalog_headers, assets, visit_headers = context
    visits = '/api/visits'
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
    for key, rule in controls.items():
        if 'header' in rule:
            value = assets['/'][1].get(rule['header'])
            check(key, value == rule['expected'], {rule['header']: value})
