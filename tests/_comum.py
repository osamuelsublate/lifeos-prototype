"""O que os testes compartilham: abrir o navegador, a URL do protótipo e o contador de verificações.

Uso de qualquer teste:  uv run --with playwright python tests/<arquivo>.py [URL do index.html]
A URL padrão é http://localhost:8765/index.html (suba com `python3 -m http.server 8765` na raiz do repositório).
O Chromium vem de `playwright install chromium`; para usar outro binário, defina LIFEOS_CHROME=/caminho/do/chrome.
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith('http')), os.environ.get('LIFEOS_URL', 'http://localhost:8765/index.html'))
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']  # WebGL por software: os gráficos 3D montam sem placa de vídeo
CHROME = os.environ.get('LIFEOS_CHROME')

class Teste:
    def __init__(self, nome):
        self.nome, self.ok, self.falhas, self.erros = nome, [], [], []
    def checa(self, descricao, condicao):
        (self.ok if condicao else self.falhas).append(descricao)
        print(('ok    ' if condicao else 'FALHA ') + descricao, flush=True)
        return bool(condicao)
    def fim(self):
        erros = sorted(set(self.erros))
        print(f'\n{self.nome}: {len(self.ok)} ok, {len(self.falhas)} falhas, {len(erros)} erros de página')
        for e in erros[:15]: print('  ERRO', e)
        sys.exit(1 if self.falhas or erros else 0)

def navegador(p):
    return p.chromium.launch(args=ARGS, **({'executable_path': CHROME} if CHROME else {}))

def pagina(b, t, largura=1440, altura=900, tema=None, semtour=True, celular=False):
    ctx = b.new_context(viewport={'width': largura, 'height': altura}, **({'is_mobile': True, 'has_touch': True} if celular else {}))
    if tema: ctx.add_init_script(f"try {{ localStorage.setItem('lifeos-tema', '{tema}') }} catch (e) {{}}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: t.erros.append(str(e)[:260]))
    pg.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and t.erros.append('console: ' + m.text[:260]))
    pg.goto(BASE + ('?semtour' if semtour else '') + '#/'); pg.wait_for_selector('#conteudo > *', timeout=60000); pg.wait_for_timeout(1500)
    return pg

def ir(pg, rota, espera=900):
    pg.evaluate("r => { location.hash = '#/' + r }", rota); pg.wait_for_timeout(espera)
