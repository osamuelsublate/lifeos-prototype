# O volume ×50: cada tela que lê os dados abre, sem erro, e em quanto tempo.
import os, time
import os, sys
from playwright.sync_api import sync_playwright
from _comum import BASE, navegador
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida"); os.makedirs(SAIDA, exist_ok=True)
ok, falhas, erros = [], [], []
def checa(n, c): (ok if c else falhas).append(n); print(('ok ' if c else 'FALHA ') + n, flush=True)
U = BASE + '?semtour#/'
OUT = os.path.join(SAIDA, 'vol') + '/'; os.makedirs(OUT, exist_ok=True)
ROTAS = ['', 'agenda/semana', 'agenda/calendario', 'agenda/hoje', 'agenda/tarefas', 'agenda/habitos', 'diario', 'email', 'entregas', 'aprovacoes', 'memoria', 'memoria/ideias', 'memoria/triagem',
  'memoria/artefatos', 'memoria/grafo', 'memoria/historico', 'apps', 'apps/financas', 'apps/treino', 'claude', 'skills', 'rotinas', 'atividade', 'insights']
with sync_playwright() as p:
    b = navegador(p)
    pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    pg.on('pageerror', lambda e: erros.append((pg.evaluate('location.hash') if False else '', str(e)[:300])))
    pg.on('console', lambda m: m.type == 'error' and erros.append(('', m.text[:300])))
    t0 = time.time(); pg.goto(U); pg.wait_for_selector('#conteudo > *', timeout=60000); carga = time.time() - t0
    pg.wait_for_timeout(1500)
    n = pg.evaluate("""Promise.all([import('./assets/dados/memoria.js'), import('./assets/loja.js'), import('./assets/dados/agenda.js'), import('./assets/dados/email.js'), import('./assets/dados/diario.js'), import('./assets/dados/artefatos.js')]).then(([m, l, a, e, d, ar]) => ({
      notas: m.ARQUIVOS.length, skills: l.loja.skills.length, rotinas: l.loja.rotinas.length, tarefas: l.loja.tarefas.length, execucoes: l.loja.execucoes.length, eventos: a.eventos.length, emails: e.emails.length, diario: d.entradas.length, artefatos: ar.ARTEFATOS.length }))""")
    print('  volume:', n, f'· carga {carga:.1f}s')
    checa(f'primeira carga em {carga:.1f}s', carga < 12)
    for r in ROTAS:
        n0 = len(erros); t = time.time()
        pg.evaluate(f"location.hash = '#/{r}'"); pg.wait_for_timeout(300)
        try: pg.wait_for_function("document.querySelector('#conteudo') && document.querySelector('#conteudo').innerText.length > 40", timeout=20000)
        except Exception: pass
        dt = time.time() - t; txt = len(pg.inner_text('#conteudo'))
        checa(f'#/{r:<18} {dt:4.1f}s  {txt:>7} caracteres', len(erros) == n0 and txt > 40 and dt < 8)
    b.close()
print(f'\n{len(ok)} ok, {len(falhas)} falhas, {len(erros)} erros'); [print('ERRO', e) for e in erros[:8]]
sys.exit(1 if falhas or erros else 0)
