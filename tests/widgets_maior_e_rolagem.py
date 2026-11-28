# Só o arrastar: o de cima toma o lugar de um widget maior embaixo (e não volta), sem ficar indo e voltando; a página rola sozinha na borda.
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
U = BASE + '?semtour#/'
SOBRE = """() => { const r = [...document.querySelectorAll('.wd')].map(e => [e.dataset.w, e.getBoundingClientRect()]); const out = [];
  for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) { const a = r[i][1], b = r[j][1]; if (a.left < b.right - 2 && b.left < a.right - 2 && a.top < b.bottom - 2 && b.top < a.bottom - 2) out.push(r[i][0] + '×' + r[j][0]); } return out; }"""
with sync_playwright() as p:
    b = navegador(p)
    def nova():
        pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
        pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
        pg.goto(U); pg.wait_for_timeout(3500); return pg
    cx = lambda pg, id: pg.locator(f'.wd[data-w="{id}"]').bounding_box()
    arr = lambda pg: {x['id']: (x['x'], x['y']) for x in pg.evaluate("JSON.parse(localStorage.getItem('lifeos-inicio-v2')).itens")}
    # --- 1) Agenda (6,0, 3×4) para baixo, sobre a Galáxia (0,4, 12×5)
    pg = nova()
    a = cx(pg, 'agenda'); g = cx(pg, 'memoria')
    pg.mouse.move(a['x'] + 20, a['y'] + 18); pg.mouse.down(); pg.mouse.move(a['x'] + 20, a['y'] + 30, steps=3)
    pg.mouse.move(a['x'] + 20, a['y'] + 18 + a['height'] * 0.5, steps=10); pg.wait_for_timeout(400)
    checa('50% dentro da galáxia: nada troca', abs(cx(pg, 'memoria')['y'] - g['y']) < 2)
    pg.mouse.move(a['x'] + 20, a['y'] + 18 + a['height'] * 0.8, steps=8); pg.wait_for_timeout(500)
    g2 = cx(pg, 'memoria'); s = pg.locator('.wd-sombra').bounding_box()
    checa(f'80% dentro: a Agenda vai para baixo da galáxia, que fica onde está', abs(g2['y'] - g['y']) < 2 and s['y'] > g2['y'] + g2['height'] - 4)
    # parado ou tremendo no mesmo ponto: não fica indo e voltando
    ys = []
    for d in [2, -2, 3, -3, 1, -1]: pg.mouse.move(a['x'] + 20 + d, a['y'] + 18 + a['height'] * 0.8 + d); pg.wait_for_timeout(120); ys.append(round(cx(pg, 'memoria')['y']))
    checa(f'tremendo no mesmo ponto não fica indo e voltando ({set(ys)})', len(set(ys)) == 1)
    pg.mouse.up(); pg.wait_for_timeout(700); r = arr(pg)
    checa(f'soltou: a Agenda ficou abaixo da galáxia e não voltou (agenda {r["agenda"]}, galáxia {r["memoria"]})', r['memoria'] == (0, 4) and r['agenda'] == (6, 9))
    checa(f'sem sobreposição ({pg.evaluate(SOBRE)})', pg.evaluate(SOBRE) == [])
    # e de volta para cima: Agenda sobre a galáxia (agora acima dela)
    pg.evaluate("document.querySelector('.wd[data-w=\"agenda\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(500)
    a = cx(pg, 'agenda'); g = cx(pg, 'memoria')
    pg.mouse.move(a['x'] + 20, a['y'] + 18); pg.mouse.down(); pg.mouse.move(a['x'] + 20, a['y'] + 8, steps=3)
    pg.mouse.move(a['x'] + 20, a['y'] + 18 - a['height'] * 0.85, steps=10); pg.wait_for_timeout(500); pg.mouse.up(); pg.wait_for_timeout(700); r = arr(pg)
    checa(f'para cima: a Agenda volta para cima da galáxia (agenda {r["agenda"]}, galáxia {r["memoria"]})', r['agenda'][1] < r['memoria'][1])
    pg.context.close()
    # --- 2) a página rola sozinha ao arrastar perto do fim (e do topo) da janela
    pg = nova()
    a = cx(pg, 'aprovacoes')
    pg.mouse.move(a['x'] + 20, a['y'] + 18); pg.mouse.down(); pg.mouse.move(a['x'] + 20, a['y'] + 40, steps=3)
    pg.mouse.move(a['x'] + 20, 880, steps=12); pg.wait_for_timeout(1500)
    y1 = pg.evaluate('scrollY'); d = cx(pg, 'aprovacoes')
    checa(f'no fim da janela a página rola sozinha (scrollY {y1:.0f})', y1 > 300)
    checa(f'o widget continua preso ao ponteiro ({d["y"]:.0f})', abs(d['y'] - (880 - 18)) < 6 and abs(d['x'] - a['x']) < 6)
    pg.mouse.move(a['x'] + 20, 120, steps=12); pg.wait_for_timeout(900)
    y2 = pg.evaluate('scrollY')
    checa(f'no topo ela rola de volta ({y2:.0f})', y2 < y1 - 150)
    pg.mouse.move(a['x'] + 20, 500, steps=6); pg.wait_for_timeout(300); y3 = pg.evaluate('scrollY'); pg.wait_for_timeout(400)
    checa('no meio da janela a página fica parada', pg.evaluate('scrollY') == y3)
    pg.mouse.up(); pg.wait_for_timeout(700)
    checa(f'soltou sem sobreposição ({pg.evaluate(SOBRE)})', pg.evaluate(SOBRE) == [])
    y4 = pg.evaluate('scrollY'); pg.wait_for_timeout(400)
    checa('depois de soltar a rolagem para', pg.evaluate('scrollY') == y4)
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
