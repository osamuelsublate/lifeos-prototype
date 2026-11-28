# Só o widget da galáxia no Início: monta, ocupa a largura, passa o cursor, clica, zoom, legenda, temas, celular.
import os
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
B = BASE + '?semtour'
OUT = os.path.join(SAIDA, 'gx') + '/'
os.makedirs(OUT, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
with sync_playwright() as p:
    b = navegador(p)
    for tema in ['escuro', 'claro']:
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(f"try {{ localStorage.setItem('lifeos-tema', '{tema}') }} catch (e) {{}}")
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
        pg.on('console', lambda m: m.type == 'error' and erros.append(m.text[:300]))
        pg.goto(B + '#/'); pg.wait_for_timeout(3500)
        w = pg.locator('.wd[data-w="memoria"]'); w.scroll_into_view_if_needed(); pg.wait_for_timeout(800)
        bw = w.bounding_box(); g = pg.locator('#wgrade').bounding_box()
        checa(f'[{tema}] galáxia de ponta a ponta ({bw["width"]:.0f} de {g["width"]:.0f})', abs(bw['width'] - g['width']) < 4 and bw['width'] > 2.5 * bw['height'])
        checa(f'[{tema}] canvas montado', pg.locator('#ini-gx canvas').count() == 1)
        n = pg.evaluate("() => { const g = document.querySelector('#ini-gx').gx; const c = {}; g.corpos.forEach(x => c[x.tipo] = (c[x.tipo] || 0) + 1); return c; }")
        print('  corpos:', n)
        checa(f'[{tema}] tem todos os tipos', all(n.get(t, 0) > 0 for t in ['claude', 'skill', 'rotina', 'app', 'appnota', 'artefato', 'nota']))
        pg.locator('#ini-gx').screenshot(path=OUT + f'gx-{tema}.png')
        cb = pg.locator('#ini-gx').bounding_box()
        def passar(id):
            nonlocal_cb = pg.locator('#ini-gx').bounding_box(); cb.update(nonlocal_cb)
            pos = pg.evaluate(f"() => document.querySelector('#ini-gx').gx.tela({id!r})")
            pg.mouse.move(cb['x'] + pos['x'], cb['y'] + pos['y']); pg.wait_for_timeout(250)
            pos = pg.evaluate(f"() => document.querySelector('#ini-gx').gx.tela({id!r})")  # orbita: corrige
            pg.mouse.move(cb['x'] + pos['x'], cb['y'] + pos['y']); pg.wait_for_timeout(250)
            return pos
        passar('claude')
        checa(f'[{tema}] cursor no centro mostra o Claude', pg.locator('#ini-gx-dica').is_visible() and 'Claude' in pg.inner_text('#ini-gx-dica'))
        passar('app:Agenda')
        t = pg.inner_text('#ini-gx-dica') if pg.locator('#ini-gx-dica').is_visible() else ''
        checa(f'[{tema}] cursor num app mostra nome e descrição ({t[:40]!r})', 'Agenda' in t and 'Calendário' in t)
        pg.screenshot(path=OUT + f'gx-dica-{tema}.png', clip={'x': bw['x'], 'y': bw['y'], 'width': bw['width'], 'height': bw['height']})
        if tema == 'escuro':
            # zoom com a roda: aproxima e os rótulos das skills aparecem
            pg.click('[data-gx="centro"]'); pg.wait_for_timeout(200)  # o zoom só vale depois de clicar dentro do widget
            pg.mouse.move(cb['x'] + cb['width'] / 2, cb['y'] + cb['height'] / 2)
            y0 = pg.evaluate('scrollY')
            for _ in range(6): pg.mouse.wheel(0, -240); pg.wait_for_timeout(80)
            pg.wait_for_timeout(700)
            checa('roda dá zoom sem rolar a página', pg.evaluate('scrollY') == y0)
            vis = pg.evaluate("() => [...document.querySelectorAll('.gx-rot-skill')].filter(s => !s.hidden).length")
            checa(f'de perto aparecem os nomes das skills ({vis})', vis > 0)
            pg.locator('#ini-gx').screenshot(path=OUT + 'gx-zoom.png')
            # arrastar gira
            pg.mouse.move(cb['x'] + 300, cb['y'] + 200); pg.mouse.down(); pg.mouse.move(cb['x'] + 500, cb['y'] + 230, steps=10); pg.mouse.up(); pg.wait_for_timeout(500)
            checa('depois de arrastar continua na Início', pg.evaluate('location.hash') in ('#/', ''))
            pg.click('[data-gx="centro"]'); pg.wait_for_timeout(1200)
            # legenda esconde as notas
            pg.click('.gx-leg[data-tipo="nota"]'); pg.wait_for_timeout(300)
            checa('legenda desliga as notas', pg.get_attribute('.gx-leg[data-tipo="nota"]', 'aria-pressed') == 'false')
            pg.locator('#ini-gx').screenshot(path=OUT + 'gx-sem-notas.png')
            pg.click('.gx-leg[data-tipo="nota"]'); pg.wait_for_timeout(300)
            # clicar numa skill abre a skill
            passar('skill:/diario')
            pos = pg.evaluate("() => document.querySelector('#ini-gx').gx.tela('skill:/diario')")
            print('  dica antes do clique:', pg.locator('#ini-gx-dica').is_visible() and pg.inner_text('#ini-gx-dica')[:30], pos, pg.evaluate("([x,y]) => document.elementFromPoint(x,y).className", [cb['x'] + pos['x'], cb['y'] + pos['y']]))
            pg.mouse.click(cb['x'] + pos['x'], cb['y'] + pos['y']); pg.wait_for_timeout(900)
            checa(f'clicar na skill abre a skill ({pg.evaluate("location.hash")})', pg.evaluate('location.hash') == '#/skills/diario')
            pg.go_back(); pg.wait_for_timeout(2500)
            w = pg.locator('.wd[data-w="memoria"]'); w.scroll_into_view_if_needed(); pg.wait_for_timeout(700); cb = pg.locator('#ini-gx').bounding_box()
            nota = pg.evaluate("() => document.querySelector('#ini-gx').gx.corpos.find(c => c.tipo === 'nota').id")
            passar(nota)
            pos = pg.evaluate(f"() => document.querySelector('#ini-gx').gx.tela({nota!r})")
            pg.mouse.click(cb['x'] + pos['x'], cb['y'] + pos['y']); pg.wait_for_timeout(900)
            checa(f'clicar numa nota abre a nota ({pg.evaluate("location.hash")})', pg.evaluate('location.hash') == '#/memoria/' + nota[5:])
        ctx.close()
    # celular
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
    pg.goto(B + '#/'); pg.wait_for_timeout(3500)
    w = pg.locator('.wd[data-w="memoria"]'); w.scroll_into_view_if_needed(); pg.wait_for_timeout(800)
    checa('celular: sem rolagem lateral', pg.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    leg = pg.locator('#ini-gx-leg').bounding_box(); bw = w.bounding_box()
    checa('celular: legenda cabe no widget', leg['x'] >= bw['x'] - 1 and leg['x'] + leg['width'] <= bw['x'] + bw['width'] + 1)
    w.screenshot(path=OUT + 'gx-celular.png')
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros[:10]: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
