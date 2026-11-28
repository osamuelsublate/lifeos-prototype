# Só os nomes: Jardinagem → Triagem (Memória, skill, rotina, widget) e o widget Galáxia → Memória.
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
B = BASE + '?semtour#/'
with sync_playwright() as p:
    b = navegador(p)
    pg = b.new_context(viewport={'width': 1440, 'height': 1000}).new_page()
    pg.on('pageerror', lambda e: erros.append(str(e)[:300]))
    pg.on('console', lambda m: m.type == 'error' and erros.append(m.text[:300]))
    def ir(r, espera=1500): pg.evaluate(f"location.hash = '#/{r}'"); pg.wait_for_timeout(espera)
    resto = []
    def sobra(onde):
        t = pg.inner_text('body')
        if 'ardinagem' in t or 'Galáxia' in t: resto.append(onde)
    pg.goto(B); pg.wait_for_timeout(3500)
    w = pg.locator('.wd[data-w="memoria"]')
    checa('widget se chama Memória', w.locator('.wd-nome').inner_text().strip() == 'Memória')
    checa('chip do widget diz Triagem', 'Triagem' in w.locator('#ini-gx-chips').inner_text())
    sobra('inicio')
    w.locator('#ini-gx-chips a', has_text='Triagem').click(); pg.wait_for_timeout(1800)
    checa(f'o chip abre a triagem ({pg.evaluate("location.hash")})', pg.evaluate('location.hash') == '#/memoria/triagem')
    checa('a tela da triagem monta com as propostas', pg.locator('[data-tour="mem.jardim"]').count() >= 1 and 'proposta' in pg.inner_text('#conteudo'))
    sobra('memoria/triagem')
    ir('memoria/jardim'); checa(f'o link antigo cai na triagem ({pg.evaluate("location.hash")})', pg.evaluate('location.hash') == '#/memoria/triagem')
    ir('memoria'); checa('fundo do cofre fala em triagem', 'triagem' in pg.inner_text('#conteudo').lower()); sobra('memoria')
    ir('skills/triagem'); checa('a skill /triagem abre', '/triagem' in pg.inner_text('#conteudo') and 'não encontrad' not in pg.inner_text('#conteudo').lower()); sobra('skills/triagem')
    ir('skills'); sobra('skills'); checa('lista de skills tem /triagem', '/triagem' in pg.inner_text('#conteudo'))
    ir('rotinas/triagem-das-notas'); checa('a rotina Triagem das notas abre', 'Triagem das notas' in pg.inner_text('#conteudo')); sobra('rotinas/triagem-das-notas')
    ir('rotinas'); sobra('rotinas'); ir('entregas'); sobra('entregas'); ir('atividade'); sobra('atividade')
    # rodar a triagem pela tela
    ir('memoria/triagem')
    bt = pg.locator('#conteudo button', has_text='Rodar')
    if bt.count(): bt.first.click(); pg.wait_for_timeout(1200)
    checa('rodar a triagem cria a execução /triagem', pg.evaluate("import('./assets/loja.js').then(m => m.loja.execucoes.some(r => r.fluxo === '/triagem'))"))
    checa(f'nenhum "Jardinagem" ou "Galáxia" sobrou nas telas ({resto})', resto == [])
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros')
for e in erros[:8]: print('ERRO', e)
sys.exit(1 if falhas or erros else 0)
