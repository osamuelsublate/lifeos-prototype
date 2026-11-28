"""Varredura geral: visita todas as telas (seguindo os links internos a partir do menu) em tema escuro, tema claro e celular.
Em cada rota confere: sem erro de página nem de console, a tela tem conteúdo, e não há rolagem horizontal."""
import re, sys
from _comum import *

AREAS = ['', 'agenda', 'agenda/semana', 'agenda/calendario', 'agenda/dia', 'agenda/hoje', 'agenda/tarefas', 'agenda/habitos', 'agenda/foco', 'diario', 'email', 'entregas', 'aprovacoes',
         'memoria', 'memoria/entrada', 'memoria/triagem', 'memoria/perguntar', 'memoria/artefatos', 'memoria/grafo', 'memoria/historico', 'apps', 'apps/financas', 'apps/treino',
         'claude', 'skills', 'rotinas', 'atividade', 'insights', 'config', 'config/conectores', 'config/notificacoes']
LINKS = "() => [...new Set([...document.querySelectorAll('#conteudo a[href^=\"#/\"]')].map((a) => decodeURIComponent(a.getAttribute('href').slice(2).split('?')[0])))]"
MAX = int(next((a for a in sys.argv[1:] if a.isdigit()), 140))
t = Teste('varredura')

with sync_playwright() as p:
    b = navegador(p)
    pg = pagina(b, t, tema='escuro')
    fila, vistas, moldes = list(AREAS), [], {}
    while fila and len(vistas) < MAX:  # largura primeiro; no máximo 3 rotas por molde de detalhe (ids, datas, nomes de arquivo)
        r = fila.pop(0)
        if r in vistas: continue
        molde = re.sub(r'/[^/]*(\d|\.md)[^/]*', '/#', r) if r.count('/') else r
        molde = re.sub(r'^(skills|rotinas|entregas|aprovacoes|atividade|email|apps|memoria/[^/]+)/[^/]+$', r'\1/#', molde)
        moldes[molde] = moldes.get(molde, 0) + 1
        if moldes[molde] > 3: continue
        n0 = len(t.erros); ir(pg, r, 1100); vistas.append(r)
        txt = pg.inner_text('#conteudo').strip()
        problemas = []
        if len(txt) < 40: problemas.append('tela quase vazia')
        if 'não encontrada' in txt.lower() or 'não existe' in txt.lower()[:200]: problemas.append('rota sem página')
        if pg.evaluate('document.documentElement.scrollWidth > innerWidth + 1'): problemas.append('rolagem horizontal')
        if len(t.erros) > n0: problemas.append('erro: ' + t.erros[-1][:120])
        if problemas: t.checa(f'[escuro 1440] #/{r}: {"; ".join(problemas)}', False)
        if r.count('/') < 3:
            for l in pg.evaluate(LINKS):
                if l not in vistas and l not in fila: fila.append(l)
    t.checa(f'{len(vistas)} rotas visitadas no tema escuro (1440 px)', len(vistas) >= 60)
    pg.context.close()
    for nome, kw in [('claro 1440', dict(tema='claro')), ('celular 390', dict(largura=390, altura=844, celular=True))]:
        pg = pagina(b, t, **kw); ruins = 0
        for r in vistas:
            n0 = len(t.erros); ir(pg, r, 800)
            problemas = []
            if len(pg.inner_text('#conteudo').strip()) < 40: problemas.append('tela quase vazia')
            if pg.evaluate('document.documentElement.scrollWidth > innerWidth + 1'): problemas.append(f'rolagem horizontal ({pg.evaluate("document.documentElement.scrollWidth")} px)')
            if len(t.erros) > n0: problemas.append('erro: ' + t.erros[-1][:120])
            if problemas: ruins += 1; t.checa(f'[{nome}] #/{r}: {"; ".join(problemas)}', False)
        t.checa(f'{len(vistas)} rotas em {nome}: {ruins} com problema', ruins == 0)
        pg.context.close()
    b.close()
t.fim()
