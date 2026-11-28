# Só o arrastar: mover um widget para cima ou para baixo de um maior não leva os vizinhos de linha junto.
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
    pg = b.new_context(viewport={'width': 1440, 'height': 1300}).new_page()
    pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
    pg.goto(U); pg.wait_for_timeout(3500)
    cx = lambda id: pg.locator(f'.wd[data-w="{id}"]').bounding_box()
    arr = lambda: {x['id']: (x['x'], x['y']) for x in pg.evaluate("JSON.parse(localStorage.getItem('lifeos-inicio-v2')).itens")}
    def arrastar(id, frac):  # frac da altura do próprio widget: negativo sobe
        a = cx(id); pg.mouse.move(a['x'] + 20, a['y'] + 18); pg.mouse.down(); pg.mouse.move(a['x'] + 20, a['y'] + 18 + (8 if frac > 0 else -8), steps=3)
        pg.mouse.move(a['x'] + 20, a['y'] + 18 + a['height'] * frac, steps=12); pg.wait_for_timeout(500)
    # padrão: galáxia (0,4, 12×5); abaixo dela passos (0,9), finanças (6,9), treino (9,9)
    arrastar('app:treino', -0.85)
    s = pg.locator('.wd-sombra').bounding_box(); g = cx('memoria'); f = cx('app:financas')
    checa('durante o arrasto: a sombra do Treino acima da galáxia e o Finanças continua abaixo dela', s['y'] < g['y'] and f['y'] > g['y'])
    pg.mouse.up(); pg.wait_for_timeout(700); r = arr()
    checa(f'para cima: só o Treino subiu (treino {r["app:treino"]}, galáxia {r["memoria"]}, finanças {r["app:financas"]}, passos {r["passos"]})',
          r['app:treino'] == (9, 4) and r['memoria'] == (0, 7) and r['app:financas'] == (6, 12) and r['passos'] == (0, 12))
    checa(f'sem sobreposição ({pg.evaluate(SOBRE)})', pg.evaluate(SOBRE) == [])
    arrastar('app:treino', 0.85); pg.mouse.up(); pg.wait_for_timeout(700); r = arr()
    checa(f'de volta para baixo: tudo como era (treino {r["app:treino"]}, galáxia {r["memoria"]}, finanças {r["app:financas"]}, passos {r["passos"]})',
          r['app:treino'] == (9, 9) and r['memoria'] == (0, 4) and r['app:financas'] == (6, 9) and r['passos'] == (0, 9))
    # para baixo: a Agenda (6,0) desce para baixo da galáxia; Entregas, Aprovações e E-mail não saem da primeira linha
    arrastar('agenda', 0.85); pg.mouse.up(); pg.wait_for_timeout(700); r = arr()
    checa(f'para baixo: só a Agenda desceu (agenda {r["agenda"]}, galáxia {r["memoria"]}, entregas {r["entregas"]}, aprovações {r["aprovacoes"]}, e-mail {r["email"]})',
          r['agenda'] == (6, 9) and r['memoria'] == (0, 4) and r['entregas'] == (0, 0) and r['aprovacoes'] == (9, 0) and r['email'] == (9, 2))
    checa(f'sem sobreposição ({pg.evaluate(SOBRE)})', pg.evaluate(SOBRE) == [])
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
