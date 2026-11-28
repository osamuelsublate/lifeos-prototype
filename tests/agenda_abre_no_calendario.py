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
    h = lambda: pg.evaluate('location.hash')
    pg.goto(BASE + '?semtour#/'); pg.wait_for_timeout(3000)
    pg.click('#abas a[data-area="agenda"]'); pg.wait_for_timeout(1500)
    checa(f'a aba Agenda abre o Calendário ({h()})', h() == '#/agenda/calendario' and pg.evaluate("document.querySelector('#abas a.on').dataset.area") == 'agenda')
    trilho = pg.evaluate("[...document.querySelectorAll('.agd-trilho a, .agd-rail a, [class*=trilho] a')].map(a => [a.getAttribute('href'), a.className])")
    print('  trilho:', trilho[:5])
    pg.go_back(); pg.wait_for_timeout(1200)
    checa(f'voltar sai da Agenda, sem ficar preso ({h()})', h() in ('#/', ''))
    pg.click('#abas a[data-area="agenda"]'); pg.wait_for_timeout(1200)
    pg.click('a[href="#/agenda/hoje"]'); pg.wait_for_timeout(1200)
    checa(f'Tarefas no menu lateral abre o Hoje ({h()})', h() == '#/agenda/hoje' and 'Hoje' in pg.inner_text('#conteudo'))
    pg.click('a[href="#/agenda/tarefas"]'); pg.wait_for_timeout(800); pg.click('a[href="#/agenda/hoje"] >> nth=-1'); pg.wait_for_timeout(800)
    checa(f'a lista Hoje continua abrindo ({h()})', h() == '#/agenda/hoje')
    pg.evaluate("location.hash = '#/agenda/semana'"); pg.wait_for_timeout(1200)
    pg.click('#abas a[data-area=""]'); pg.wait_for_timeout(1000); pg.click('#abas a[data-area="agenda"]'); pg.wait_for_timeout(1200)
    checa(f'depois de usar a semana, a aba abre na semana ({h()})', h() == '#/agenda/semana')
    pg.evaluate("location.hash = '#/hoje'"); pg.wait_for_timeout(1200); checa(f'o endereço antigo do Hoje continua valendo ({h()})', h() == '#/agenda/hoje')
    pg.evaluate("location.hash = '#/'"); pg.wait_for_timeout(1500)
    checa('o widget "Hoje na Agenda" leva ao Hoje', pg.get_attribute('.wd[data-w="agenda"] .wd-nome', 'href') == '#/agenda/hoje')
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros'); [print('ERRO', e) for e in erros[:5]]
sys.exit(1 if falhas or erros else 0)
