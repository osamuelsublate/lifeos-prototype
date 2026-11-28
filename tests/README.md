# Testes

Os testes abrem o protótipo num navegador de verdade (Chromium, pelo Playwright) e conferem as telas e os fluxos. Não há testes de unidade: o front é estático e o que importa é o que aparece e o que acontece ao clicar e arrastar.

## Como rodar

Suba o servidor na raiz do repositório:

```bash
python3 -m http.server 8765
```

Em outro terminal, rode tudo:

```bash
uv run --with playwright python tests/todos.py
```

Na primeira vez, instale o navegador do Playwright:

```bash
uv run --with playwright python -m playwright install chromium
```

Para rodar um teste só:

```bash
uv run --with playwright python tests/calendario.py
```

Opções:

- Outra URL: passe-a como argumento (`tests/todos.py http://localhost:9000/index.html`) ou em `LIFEOS_URL`.
- Outro binário do Chromium: `LIFEOS_CHROME=/caminho/do/chrome`.
- Só alguns testes: `tests/todos.py calendario galaxia`.

Cada teste imprime `ok` ou `FALHA` por verificação e termina com o código de saída 1 se algo falhou ou se a página registrou algum erro. Os prints que alguns testes tiram vão para `tests/saida/` (fora do git).

## O que cada teste cobre

| Teste | O que confere |
|---|---|
| `varredura.py` | Visita todas as telas, seguindo os links a partir do menu, em tema escuro, tema claro e celular. Em cada rota: sem erro de página nem de console, com conteúdo, sem rolagem horizontal. |
| `tours.py` | O onboarding: toda região declarada existe na tela; **todo controle visível está dentro de alguma região** (cobertura de 100%); o tour completo anda da primeira à última tela, com o cartão dentro da janela em cada passo, e guarda o progresso. |
| `volume.py` | Com o volume de dados de exemplo, cada tela abre em menos de 8 s e sem erro. |
| `calendario.py` | Calendário: sem coluna da direita, janela do cartão, editar (título, horário, agenda, pessoas, link, local, descrição), arrastar, esticar, criar clicando e arrastando no vazio, evento × tarefa, repetição personalizada, anexos, agendas × listas de tarefas, excluir e desfazer, mês e dia. |
| `agenda_abre_no_calendario.py` | A aba Agenda abre no Calendário, na última visão usada; as Tarefas continuam no endereço delas. |
| `sugestoes_no_chat.py` | Uma sugestão acionada na tela abre o chat flutuante e se aplica ali, sem passar por Aprovações; enviar um e-mail sai na hora; Aprovações continua com o que as rotinas pararam. |
| `widgets_troca_70.py` | No Início, um widget só toma o lugar de outro ao cobrir 70% dele (para o lado e para cima). |
| `widgets_maior_e_rolagem.py` | Trocar com um widget maior, sem ficar indo e voltando; a página rola sozinha ao arrastar perto da borda. |
| `widgets_so_o_arrastado.py` | Ao mover um widget para cima ou para baixo de um maior, os vizinhos de linha não saem do lugar. |
| `galaxia.py` | O widget da Memória: de ponta a ponta, todos os tipos de ponto, dica ao passar o cursor, clique que abre a referência, legenda, zoom, temas e celular. |
| `galaxia_zoom.py` | A roda do mouse só dá zoom depois de um clique dentro do widget; fora dele, rola a página. |
| `apps_e_menu.py` | A aba Apps (formatos da lista, ajuda no "?"), fixar apps no menu principal e o menu "Mais" quando as abas não cabem. |
| `apps_cartao.py` | O cartão de app: ícone, título, categoria e descrição, todos do mesmo tamanho. |
| `novo_app_entrevista.py` | A entrevista do "Novo app": pergunta a pergunta, opções, "Você decide", voltar, resumo, criar, e o app criado com o que ficou combinado. |
| `nomes.py` | Os nomes atuais nas telas ("Triagem", o widget "Memória"). |

## Escrever um teste novo

```python
from _comum import *

t = Teste('meu teste')
with sync_playwright() as p:
    b = navegador(p)
    pg = pagina(b, t)                 # 1440 × 900, sem boas-vindas; erros de página vão para t.erros
    ir(pg, 'agenda/semana')
    t.checa('o botão Criar existe', pg.locator('#agd-cal-novo').count() == 1)
    b.close()
t.fim()
```

`pagina()` aceita `tema='claro'`, `largura`, `altura`, `celular=True` e `semtour=False` (para ver as boas-vindas).

Os dados de exemplo saem de uma semente fixa, então as telas são iguais a cada carga. A única coisa que muda com o tempo é a simulação das execuções, que anda uma batida por segundo.
