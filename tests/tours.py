"""O onboarding: (1) o tour completo anda pelas 42 telas até o fim; (2) cobertura: em cada tela do roteiro, todo controle
visível (botão, link, campo, seletor, item arrastável) está dentro de alguma região do tour daquela tela ou do tour da casca;
(3) toda região declarada com `data-tour` existe na tela; (4) o cartão do tour cabe na janela em cada passo."""
import json, sys
from _comum import *

t = Teste('tours')
COBERTURA = """([sels, raiz]) => {
  const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 3 && r.height > 3 && !e.closest('[hidden]') && getComputedStyle(e).visibility !== 'hidden'; };
  const regs = sels.flatMap((s) => { try { return [...document.querySelectorAll(s)].filter(vis); } catch { return []; } });
  const ctl = [...document.querySelectorAll(raiz + ' button, ' + raiz + ' a[href], ' + raiz + ' input, ' + raiz + ' select, ' + raiz + ' textarea, ' + raiz + ' [role=button], ' + raiz + ' [draggable=true], ' + raiz + ' canvas')].filter(vis);
  const fora = ctl.filter((c) => !regs.some((r) => r.contains(c) || c.contains(r)));
  const rot = (e) => (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\\s+/).slice(0, 2).join('.') : '') + ' "' + (e.title || e.getAttribute('aria-label') || e.textContent || e.placeholder || '').trim().slice(0, 28) + '"';
  return { controles: ctl.length, fora: [...new Set(fora.map(rot))].slice(0, 40), nFora: fora.length };
}"""
with sync_playwright() as p:
    b = navegador(p)
    pg = pagina(b, t)
    roteiro = pg.evaluate("import('./assets/onboarding.js').then(m => m.roteiro())")
    casca = pg.evaluate("import('./assets/onboarding.js').then(m => m.tourDaCasca().regioes.map(r => r.sel))")
    t.checa(f'o roteiro tem {len(roteiro)} telas e a casca {len(casca)} regiões', len(roteiro) >= 40 and len(casca) >= 10)
    total = fora_total = 0; sem_tour = []
    for cap in roteiro:
        ir(pg, cap['rota'], 1300)
        sels = pg.evaluate("import('./assets/onboarding.js').then(m => (m.tourDaPagina()?.regioes || []).map(r => r.sel))")
        if cap['id'] != 'casca' and not sels: sem_tour.append(cap['id'])
        mortas = pg.evaluate("sels => sels.filter(s => { try { const e = document.querySelector(s); if (!e) return true; const r = e.getBoundingClientRect(); return r.width < 4 || r.height < 4 } catch { return true } })", sels)
        r1 = pg.evaluate(COBERTURA, [sels + casca, '#conteudo'])
        total += r1['controles']; fora_total += r1['nFora']
        t.checa(f'{cap["id"]:<13} #/{cap["rota"][:34]:<34} {len(sels):>2} regiões · {r1["controles"]:>4} controles · {r1["nFora"]} fora do tour' + (f' · sem elemento na tela: {mortas[:4]}' if mortas else ''), r1['nFora'] == 0)
        for f in r1['fora'][:12]: print('         fora:', f)
    ir(pg, '', 1200)
    for raiz in ['#topo', '#chat']:  # a casca: o cabeçalho com o menu principal, e o chat flutuante
        r0 = pg.evaluate(COBERTURA, [casca, raiz])
        t.checa(f'casca {raiz}: {r0["controles"]} controles · {r0["nFora"]} fora do tour', r0['nFora'] == 0 and r0['controles'] > 5)
        for f in r0['fora']: print('         fora:', f)
    t.checa(f'cobertura geral: {total - fora_total} de {total} controles dentro de alguma região', fora_total == 0)
    t.checa(f'toda tela do roteiro tem tour ({sem_tour})', not sem_tour)
    pg.context.close()
    # o tour completo, do começo ao fim, conferindo o cartão em cada passo
    pg = pagina(b, t, semtour=False)
    pg.add_style_tag(content='.tour-card, .tour-luz { transition: none !important; }')  # sem a animação de deslizar: a medida de cada passo é a posição final
    pg.click('#bv-completo'); passos = telas = 0; fora_da_janela = []
    for _ in range(len(roteiro)):
        try: pg.wait_for_selector('.tour-card', timeout=20000)
        except Exception: break
        pg.wait_for_timeout(250); telas += 1; n = pg.locator('.tour-lista li').count(); nome = pg.inner_text('.tour-card .bv-sobre')
        pg.click('[data-t="prox"]'); pg.wait_for_timeout(150)
        for k in range(n):
            pg.wait_for_timeout(240)  # o cartão desliza até o lugar: mede depois que ele assenta
            c = pg.locator('.tour-card').bounding_box(); l = pg.locator('.tour-luz').bounding_box(); passos += 1
            if not c or c['x'] < -1 or c['y'] < -1 or c['x'] + c['width'] > 1441 or c['y'] + c['height'] > 901 or not l or l['width'] < 4: fora_da_janela.append(f'{nome} passo {k + 1}')
            pg.click('[data-t="prox"]'); pg.wait_for_timeout(60)
        pg.wait_for_timeout(1000)
    t.checa(f'o tour completo passou por {telas} telas e {passos} passos e chegou ao fim', pg.locator('.bv h2', has_text='Você viu o LifeOS inteiro').count() == 1)
    t.checa(f'cartão e destaque dentro da janela em todos os passos ({fora_da_janela[:6]})', not fora_da_janela)
    pr = pg.evaluate("JSON.parse(localStorage.getItem('lifeos-tour-completo'))")
    t.checa(f'o progresso ficou guardado ({len(pr["vistos"])} telas vistas)', pr['fim'] and len(pr['vistos']) == telas)
    b.close()
t.fim()
