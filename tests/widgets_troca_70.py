# Só o arrastar dos widgets: o arrastado só toma o lugar do outro depois de cobrir 70% dele (para o lado e para cima).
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
    cx = lambda id: pg.locator(f'.wd[data-w="{id}"]').bounding_box()
    arr = lambda: {x['id']: (x['x'], x['y']) for x in pg.evaluate("JSON.parse(localStorage.getItem('lifeos-inicio-v2')).itens")}
    def centro(id): pg.evaluate(f"document.querySelector('.wd[data-w=\"{id}\"]').scrollIntoView({{block: 'center'}})"); pg.wait_for_timeout(400)
    # --- para o lado: Treino (9,9) sobre Finanças (6,9), mesma largura
    centro('app:treino'); t = cx('app:treino'); f = cx('app:financas'); passo = t['x'] - f['x']
    pg.mouse.move(t['x'] + 150, t['y'] + 18); pg.mouse.down(); pg.mouse.move(t['x'] + 140, t['y'] + 18, steps=3)
    pg.mouse.move(t['x'] + 150 - passo * 0.5, t['y'] + 18, steps=12); pg.wait_for_timeout(400)
    f2 = cx('app:financas'); s = pg.locator('.wd-sombra').bounding_box()
    checa('lado, 50% coberto: Finanças não sai do lugar', abs(f2['x'] - f['x']) < 2 and abs(s['x'] - t['x']) < 2)
    pg.mouse.move(t['x'] + 150 - passo * 0.62, t['y'] + 18, steps=6); pg.wait_for_timeout(400)
    checa('lado, 62% coberto: ainda não', abs(cx('app:financas')['x'] - f['x']) < 2)
    pg.mouse.move(t['x'] + 150 - passo * 0.8, t['y'] + 18, steps=6); pg.wait_for_timeout(500)
    f3 = cx('app:financas'); s = pg.locator('.wd-sombra').bounding_box()
    checa(f'lado, 80% coberto: Treino toma o lugar e Finanças vai para o lugar dele', abs(s['x'] - f['x']) < 2 and abs(f3['x'] - t['x']) < 2 and abs(f3['y'] - t['y']) < 2)
    pg.mouse.up(); pg.wait_for_timeout(600); a = arr()
    checa(f'lado: ficou gravado trocado ({a["app:treino"]}, {a["app:financas"]})', a['app:treino'] == (6, 9) and a['app:financas'] == (9, 9))
    # --- para cima: Rotinas (0,15) sobre Hábitos (0,12)
    centro('habitos'); ro = cx('rotinas'); ha = cx('habitos')
    pg.mouse.move(ro['x'] + 200, ro['y'] + 18); pg.mouse.down(); pg.mouse.move(ro['x'] + 200, ro['y'] + 8, steps=3)
    pg.mouse.move(ro['x'] + 200, ro['y'] + 18 - ro['height'] * 0.5 - 14, steps=10); pg.wait_for_timeout(400)
    checa('cima, uns 50% coberto: Hábitos não sai do lugar', abs(cx('habitos')['y'] - ha['y']) < 2 and abs(pg.locator('.wd-sombra').bounding_box()['y'] - ro['y']) < 2)
    pg.mouse.move(ro['x'] + 200, ro['y'] + 18 - ro['height'] * 0.85 - 14, steps=8); pg.wait_for_timeout(500)
    s = pg.locator('.wd-sombra').bounding_box()
    checa('cima, 85% coberto: Rotinas sobe e Hábitos desce', s['y'] < ro['y'] - 20 and cx('habitos')['y'] > s['y'])
    pg.mouse.up(); pg.wait_for_timeout(600); a = arr()
    checa(f'cima: gravado com Rotinas acima de Hábitos ({a["rotinas"]}, {a["habitos"]})', a['rotinas'][1] < a['habitos'][1])
    # --- lugar livre: desce para o fim da página sem empurrar ninguém
    sobre = pg.evaluate("""() => { const r = [...document.querySelectorAll('.wd')].map(e => [e.dataset.w, e.getBoundingClientRect()]); const out = [];
      for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) { const a = r[i][1], b = r[j][1]; if (a.left < b.right - 2 && b.left < a.right - 2 && a.top < b.bottom - 2 && b.top < a.bottom - 2) out.push(r[i][0] + '×' + r[j][0]); } return out; }""")
    checa(f'sem sobreposição no fim ({sobre})', sobre == [])
    pg.screenshot(path=os.path.join(SAIDA, 'wd70.png'), full_page=True)
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
