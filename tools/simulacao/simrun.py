"""Roda um cenário do simulador contra um Bunpou Lab servido localmente.

Uso:  python tools/simulacao/simrun.py <porta> tools/simulacao/scen.js > resultado.json
Navegador: Chromium do Playwright, ou o executável em $BROWSER_PATH.
"""
import sys, json, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
port = sys.argv[1]; scen = sys.argv[2]
SIM = open(os.path.join(HERE, 'sim.js'), encoding='utf-8').read()
SC = open(scen, encoding='utf-8').read()
with sync_playwright() as p:
    exe = os.environ.get('BROWSER_PATH')
    b = p.chromium.launch(executable_path=exe, headless=True) if exe else p.chromium.launch(headless=True)
    pg = b.new_context().new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(600)
    pg.add_script_tag(content=SIM)
    print(json.dumps(pg.evaluate(SC), ensure_ascii=False))
    errs = [e for e in errs if '@netlify/identity' not in e]
    if errs: print('ERR', errs[:3], file=sys.stderr)
    b.close()
