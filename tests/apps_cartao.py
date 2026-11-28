import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
with sync_playwright() as p:
    b = navegador(p)
    pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    pg.on('pageerror', lambda e: erros.append(str(e)[:300])); pg.on('console', lambda m: m.type == 'error' and erros.append(m.text[:300]))
    pg.goto(BASE + '?semtour#/apps'); pg.wait_for_timeout(3000)
    t = pg.inner_text('#conteudo')
    checa('sem os sugeridos', 'Sugeridos' not in t and 'Criar este app' not in t)
    c = pg.locator('.v-cartoes .apps-item:not(.apps-novo)')
    txt = [c.nth(i).inner_text() for i in range(c.count())]
    checa(f'cartão: só nome, categoria e descrição ({txt})', txt[0].split('\n') == ['Finanças', 'Finanças', 'Gastos categorizados e contas a pagar'] and 'R$' not in ''.join(txt) and 'Força' not in ''.join(txt))
    cx = pg.evaluate("[...document.querySelectorAll('.v-cartoes .apps-item')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)] })")
    checa(f'todos os cartões do mesmo tamanho ({cx})', len({tuple(x) for x in cx}) == 1)
    pos = pg.evaluate("[...document.querySelectorAll('.v-cartoes .apps-item:not(.apps-novo)')].map(e => { const t = e.getBoundingClientRect().top; return ['.apps-topo', '.apps-cat', '.apps-desc'].map(s => Math.round(e.querySelector(s).getBoundingClientRect().top - t)) })")
    checa(f'mesmo desenho por dentro ({pos})', len({tuple(x) for x in pos}) == 1)
    for v in ['lista', 'icones', 'cartoes']: pg.click(f'#ap-vista [data-v="{v}"]'); pg.wait_for_timeout(150)
    checa('os outros formatos e o Novo app continuam', pg.locator('.v-cartoes [data-novo]').count() == 1)
    pg.click('[data-novo]'); pg.wait_for_timeout(300); checa('ideias continuam na entrevista', pg.locator('.ent-op[data-ideia]').count() == 4)
    pg.keyboard.press('Escape'); pg.locator('#ap-grade').screenshot(path=os.path.join(SAIDA, 'apps_cartao.png'))
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros'); [print('ERRO', e) for e in erros[:5]]
sys.exit(1 if falhas or erros else 0)
