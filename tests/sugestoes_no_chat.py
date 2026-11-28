# Só a regra nova: sugestão acionada na tela vira conversa no chat (sem Aprovações); ações suas (enviar, mostrar no Google) valem na hora.
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
U = BASE + '?semtour#/'
with sync_playwright() as p:
    b = navegador(p)
    pg = b.new_context(viewport={'width': 1600, 'height': 900}).new_page()
    pg.on('pageerror', lambda e: erros.append(str(e)[:300])); pg.on('console', lambda m: m.type == 'error' and erros.append(m.text[:300]))
    pg.goto(U + 'agenda/semana'); pg.wait_for_timeout(3000)
    aguard = lambda: pg.evaluate("import('./assets/loja.js').then(m => m.loja.aguardando().length)")
    a0 = aguard()
    btn = pg.locator('#agd-lado [data-conf="c1"]')
    checa('o conflito oferece "Resolver com o Claude"', btn.count() == 1 and 'Resolver com o Claude' in btn.inner_text())
    btn.click(); pg.wait_for_timeout(500)
    msg = pg.inner_text('#chat-msgs')
    checa('abre o chat com a sugestão e os botões', pg.locator('#chat-painel').is_visible() and 'Workshop de produto' in msg and pg.locator('[data-chat-acao]').count() == 2)
    checa(f'nada foi para Aprovações ({a0} → {aguard()})', aguard() == a0)
    pg.screenshot(path=os.path.join(SAIDA, 'sug_chat.png'))
    pg.locator('[data-chat-acao]', has_text='Aplicar').click(); pg.wait_for_timeout(500)
    x = pg.evaluate("import('./assets/dados/agenda.js').then(m => { const e = m.eventos.find(y => y.id === 'e-imobiliaria'); return [e.ini, e.fim, e.conflito || null, m.conflitos.find(c => c.id === 'c1').resolvido] })")
    checa(f'"Aplicar" no chat muda a agenda na hora ({x})', x == [16, 16.5, None, True] and 'O conflito sumiu' in pg.inner_text('#chat-msgs') and pg.locator('[data-chat-acao]').count() == 0)
    checa('o conflito aparece resolvido pelo chat', 'Resolvido pelo chat' in pg.inner_text('#agd-lado') and aguard() == a0)
    # propor outro horário (dentro da janela do evento do Google)
    pg.evaluate("document.querySelector('#agd-sem-rolo').scrollTop = 96"); pg.wait_for_timeout(200)
    pg.click('[data-bloco="e-mae"]'); pg.wait_for_timeout(300)
    checa('a janela do evento não oferece mais "Propor outro horário" via aprovação', pg.locator('.agd-janela #agd-remarcar').count() == 0)
    pg.keyboard.press('Escape')
    # e-mail: enviar a resposta sai na hora, sem Aprovações
    pg.evaluate("location.hash = '#/email'"); pg.wait_for_timeout(1500)
    a1 = aguard(); pg.click('#gm-escrever, [data-escrever], button:has-text("Escrever")'); pg.wait_for_timeout(400)
    pg.fill('#gm-j-para', 'ana@exemplo.com'); pg.fill('#gm-j-assunto', 'Teste'); pg.fill('#gm-j-txt', 'Oi!'); pg.click('[data-j="enviar"]'); pg.wait_for_timeout(500)
    ag = pg.evaluate("import('./assets/loja.js').then(m => m.loja.aguardando().some(r => r.titulo === 'Enviar: Teste'))")
    checa('enviar um e-mail não cai em Aprovações', not ag)
    st = pg.evaluate("import('./assets/loja.js').then(m => m.loja.execucoes.find(r => r.titulo === 'Enviar: Teste')?.estado)")
    checa(f'o envio já está andando ({st})', st in ('rodando', 'feito', 'fila'))
    # a aprovação de rotina continua existindo (o boleto do condomínio, da rotina Pagar contas)
    pg.evaluate("location.hash = '#/aprovacoes'"); pg.wait_for_timeout(1500)
    checa('Aprovações continua com o que as rotinas pararam', 'Condomínio' in pg.inner_text('#conteudo') or 'condomínio' in pg.inner_text('#conteudo'))
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros'); [print('ERRO', e) for e in erros[:6]]
sys.exit(1 if falhas or erros else 0)
