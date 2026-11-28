# Só o zoom da galáxia: sem clicar a roda rola a página; depois de clicar dentro dá zoom; clicar fora volta a rolar.
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
with sync_playwright() as p:
    b = navegador(p)
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
    pg.goto(BASE + '?semtour#/'); pg.wait_for_timeout(3500)
    pg.evaluate("document.querySelector('.wd[data-w=\"memoria\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(800)
    cb = pg.locator('#ini-gx').bounding_box(); cx, cy = cb['x'] + cb['width'] * 0.75, cb['y'] + cb['height'] * 0.4
    z = lambda: pg.evaluate("() => { const g = document.querySelector('#ini-gx').gx; const p = g.tela('claude'); return Math.round(p.x) + ',' + Math.round(p.y) }")
    pg.mouse.move(cx, cy); y0 = pg.evaluate('scrollY'); z0 = z()
    pg.mouse.wheel(0, 300); pg.wait_for_timeout(600)
    checa('sem clicar: a roda rola a página', pg.evaluate('scrollY') > y0)
    checa('sem clicar: aparece o aviso', pg.locator('.gx-aviso').is_visible())
    pg.evaluate("document.querySelector('.wd[data-w=\"memoria\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(500)
    cb = pg.locator('#ini-gx').bounding_box(); cx, cy = cb['x'] + cb['width'] * 0.75, cb['y'] + cb['height'] * 0.4
    pg.click('[data-gx="centro"]'); pg.wait_for_timeout(300)
    checa('clicar num vazio não sai da Início', pg.evaluate('location.hash') in ('#/', ''))
    pg.mouse.move(cx, cy); y1 = pg.evaluate('scrollY'); a = z()
    for _ in range(3): pg.mouse.wheel(0, -200); pg.wait_for_timeout(80)
    pg.wait_for_timeout(700)
    checa('depois de clicar: a roda dá zoom sem rolar', pg.evaluate('scrollY') == y1 and z() != a)
    pg.click('.gx-leg[data-tipo="nota"]'); pg.click('.gx-leg[data-tipo="nota"]'); pg.mouse.move(cx, cy); y2 = pg.evaluate('scrollY')
    pg.mouse.wheel(0, -200); pg.wait_for_timeout(500)
    checa('clicar na legenda não desliga o zoom', pg.evaluate('scrollY') == y2)
    pg.locator('.wd[data-w="passos"] .wd-cab').click(position={'x': 330, 'y': 12}); pg.wait_for_timeout(300)  # fora: o cabeçalho de outro widget
    pg.evaluate("document.querySelector('.wd[data-w=\"memoria\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(500)
    pg.mouse.move(cx, cy); y3 = pg.evaluate('scrollY')
    pg.mouse.wheel(0, 300); pg.wait_for_timeout(600)
    checa('clicar fora: a roda volta a rolar a página', pg.evaluate('scrollY') > y3)
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
