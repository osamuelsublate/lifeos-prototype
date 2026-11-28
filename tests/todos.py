"""Roda todos os testes, um depois do outro, e mostra o resumo.

  python3 -m http.server 8765                              # na raiz do repositório, em outro terminal
  uv run --with playwright python tests/todos.py [URL] [nomes dos testes]
"""
import os, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
ORDEM = ['varredura', 'tours', 'volume', 'calendario', 'agenda_abre_no_calendario', 'sugestoes_no_chat', 'widgets_troca_70', 'widgets_maior_e_rolagem', 'widgets_so_o_arrastado',
         'galaxia', 'galaxia_zoom', 'apps_e_menu', 'apps_cartao', 'novo_app_entrevista', 'nomes']
url = [a for a in sys.argv[1:] if a.startswith('http')]
pedidos = [a for a in sys.argv[1:] if not a.startswith('http')]
testes = [n for n in ORDEM if not pedidos or n in pedidos]
resultado = []
for n in testes:
    print(f'\n━━ {n} ' + '━' * (70 - len(n)), flush=True)
    t0 = time.time()
    r = subprocess.run([sys.executable, os.path.join(AQUI, n + '.py'), *url], cwd=AQUI)
    resultado.append((n, r.returncode, time.time() - t0))
print('\n' + '━' * 74)
for n, cod, seg in resultado:
    print(f'{"ok   " if cod == 0 else "FALHA"} {n:<30} {seg:5.0f} s')
ruins = [n for n, cod, _ in resultado if cod]
print(f'\n{len(resultado) - len(ruins)} de {len(resultado)} testes passaram' + (f'; falharam: {", ".join(ruins)}' if ruins else ''))
sys.exit(1 if ruins else 0)
