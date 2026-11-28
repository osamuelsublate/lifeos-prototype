# LifeOS (protótipo)

Um painel para a sua vida, operado pelo Claude Code. Este repositório é o **protótipo do front**: todas as telas funcionam, com dados de exemplo, e tudo o que o Claude faria é simulado no navegador.

São três peças, e este repositório é a primeira:

| Peça | O que é | Aqui |
|---|---|---|
| **O front** | O painel: mostra tudo e recebe os seus cliques. Não pensa. | Este repositório. |
| **Os arquivos (a memória)** | Notas, diário, skills e rotinas em texto, numa pasta sua. | Dados de exemplo em `assets/dados/`. |
| **O Claude Code (o motor)** | Faz o trabalho que pede inteligência, quando você pede ou no horário de cada rotina. | Simulado por `assets/loja.js`. |

## Como rodar

O front é estático: HTML, CSS e módulos JavaScript, sem build e sem dependências para instalar. Sirva a pasta com qualquer servidor de arquivos.

```bash
python3 -m http.server 8765
```

Abra `http://localhost:8765/index.html`.

- Na primeira visita aparecem as boas-vindas, com o **tour completo** (42 telas, com o progresso guardado).
- `index.html?semtour` pula as boas-vindas. `index.html?tour` abre direto o tour da tela.
- O 3D usa three.js carregado de uma CDN, então a primeira carga precisa de internet.
- Para voltar ao estado inicial, limpe os dados do site no navegador: o que você muda fica só no `localStorage`.

## O que tem no app

| Área | O que é | Documentação |
|---|---|---|
| Cabeçalho, menu e chat flutuante | O que aparece em todas as telas, os atalhos e o onboarding | [docs/01-navegacao-e-chat.md](docs/01-navegacao-e-chat.md) |
| Início | Os widgets, que você arrasta e redimensiona, e a galáxia 3D | [docs/02-inicio.md](docs/02-inicio.md) |
| Agenda | Calendário no molde do Google Agenda, tarefas, hábitos e foco | [docs/03-agenda.md](docs/03-agenda.md) |
| Diário | Uma pergunta, uma folha em branco, o humor e o histórico | [docs/04-diario.md](docs/04-diario.md) |
| E-mail | A caixa de entrada no molde do Gmail, já triada pelo Claude | [docs/05-email.md](docs/05-email.md) |
| Entregas e Aprovações | Os resultados do Claude, e o que as rotinas param para você revisar | [docs/06-entregas-e-aprovacoes.md](docs/06-entregas-e-aprovacoes.md) |
| Memória | O cofre de notas, a triagem, os artefatos, o grafo 3D e o histórico | [docs/07-memoria.md](docs/07-memoria.md) |
| Apps | Telas sob medida, criadas por uma entrevista com o Claude | [docs/08-apps.md](docs/08-apps.md) |
| Claude | Skills, rotinas, atividade e uso do plano | [docs/09-claude.md](docs/09-claude.md) |
| Configurações | Conectores, permissões, tetos e preferências | [docs/10-configuracoes.md](docs/10-configuracoes.md) |

Para quem vai mexer no código:

- [docs/arquitetura.md](docs/arquitetura.md): como o front é montado (roteador, contrato de uma página, a `loja`, o design system, o que fica guardado no navegador).
- [docs/integracao-com-o-claude.md](docs/integracao-com-o-claude.md): como trocar a simulação pelo Claude de verdade, com o mapa de cada conceito do LifeOS para o mecanismo do Claude Code e do Agent SDK.
- [docs/onboarding.md](docs/onboarding.md): as boas-vindas, o tour de cada tela, o tour completo e como manter a cobertura em 100%.
- [docs/dados-de-exemplo.md](docs/dados-de-exemplo.md): o que é dado de exemplo, de onde vem e como trocar.

## As regras do produto

- **Cada coisa na tela é de um tipo.** **A**: só o front (você mexe direto, sem IA). **B**: você pede, o Claude faz. **C**: o Claude faz sozinho, numa rotina agendada. O tour de cada tela diz o tipo de cada região.
- **O LifeOS é a fonte da verdade.** O que o Claude produz chega em **Entregas**. O aviso é sobre o resultado, e não sobre a skill ter rodado.
- **Aprovações é só para rotinas.** O que uma rotina automática quer fazer fora do LifeOS (enviar, pagar, marcar) para e espera o seu ok. O que você mesmo clica vale na hora.
- **Sugestão se resolve no chat.** Uma sugestão acionada na tela abre o chat flutuante, e você aplica ali.
- **Manipulação direta.** Arrastar, puxar a borda e soltar, em vez de menus de opções.
- **Skill não tem modelo.** O modelo é de quem dispara: o chat, no pedido avulso, ou a rotina.

## Estrutura

```
index.html                 a casca: cabeçalho, menu principal e o ponto de montagem das telas
assets/
  app.js                   roteador, cabeçalho, abas, chat flutuante, atalhos
  loja.js                  o estado e a simulação: execuções, entregas, tarefas, skills, rotinas, uso
  onboarding.js            boas-vindas, tour de cada tela e o tour completo
  icons.js  ds.css         os ícones e o design system (temas claro e escuro)
  tres.js  tres-grafo.js  tres-vida.js    os componentes 3D (three.js)
  paginas/                 uma tela por arquivo (.js e .css)
  dados/                   os dados de exemplo e as regras de cada área
docs/                      a documentação
tests/                     os testes de navegador (Playwright)
tutorial.html  tutorial/   o tour em página, com um print de cada tela
```

## Testes

Os testes abrem o app num navegador e conferem as telas e os fluxos. Precisam de Python e do Playwright.

```bash
python3 -m http.server 8765
```

```bash
uv run --with playwright python tests/todos.py
```

Detalhes em [tests/README.md](tests/README.md).

## Limites do protótipo

- Nada sai do navegador: não há servidor, conta, e-mail de verdade nem calendário de verdade.
- O Claude é simulado. As execuções andam por um relógio, e as respostas do chat e as perguntas da entrevista do "Novo app" seguem um roteiro.
- Os dados de exemplo são gerados a cada carga, com uma semente fixa, e representam cerca de dois anos de uso.
- O que você muda (arranjo dos widgets, tema, listas, eventos) fica no `localStorage` ou só na memória da página.
