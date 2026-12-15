"""Recorrido opcional con Playwright para Python y Chromium."""
import json
from pathlib import Path
import tempfile
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from app import server

def run(browser, url, width):
    page = browser.new_page(viewport={'width':width, 'height':860})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route('https://www.openstreetmap.org/**', lambda route: route.fulfill(status=200,body='Mapa externo omitido'))
    page.set_default_timeout(3500)
    page.goto(url)
    q = page.locator
    expect(q('article')).to_have_count(6)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=str(Path(tempfile.gettempdir()) / f'altura-{width}.png'))
    q('#building').select_option('Casa Palma')
    q('#beds').select_option('1')
    q('#price').select_option('200000')
    expect(q('article')).to_have_count(1)
    q('.heart').click()
    page.reload()
    q('#favorites').click()
    expect(q('article')).to_have_count(1)
    expect(q('article')).to_contain_text('Casa Palma')
    q('#all').click()
    q('#clear').click()
    q('#sort').select_option('low')
    expect(q('article').first).to_contain_text('198,000')
    q('#map').click()
    q('[data-place]').last.click()
    expect(q('article')).to_have_count(2)
    assert 'marker=' in q('iframe').get_attribute('src')
    q('#grid').click()
    q('[data-open=TV-402]').click()
    expect(q('#request')).to_have_count(0)
    q('#close').click()
    q('[data-open=BA-502]').click()
    expect(q('dialog')).to_contain_text('Piso 5 de 8')
    expect(q('dialog')).to_contain_text('-9.2951')
    q('#request').click()
    q('[name=name]').fill('Visita Demo')
    q('[name=email]').fill(f'demo{width}@example.org')
    q('#visit button').click()
    expect(q('#status')).to_contain_text('Solicitud registrada')
    assert not errors, errors
    page.close()
    return {'width':width, 'result':'PASS', 'errors':errors}

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp, server(Path(temp)/'db', 0) as http, sync_playwright() as p:
        Thread(target=http.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel="chrome")
        try:
            print(json.dumps({'browser':browser.version,'external_map':'stub',
                              'cases':[run(browser, 'http://127.0.0.1:'+str(http.server_port), w)
                                       for w in (1366,390)]}, indent=2))
        finally:
            browser.close()
            http.shutdown()
