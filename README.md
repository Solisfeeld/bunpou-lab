# Bunpou Lab

Aplicação web para estudar e praticar gramática japonesa do JLPT N5. O conteúdo é organizado em pontos gramaticais, cada um com explicação, exemplos e exercícios. A prática é montada a partir do que você já liberou e do que precisa revisar.

## Site

[https://bunpou-lab.netlify.app/](https://bunpou-lab.netlify.app/)

## Recursos

**Tipos de exercício**

- Múltipla escolha.
- Ordenação no formato ★ (並べかえ): monte a frase mentalmente e indique o fragmento que fica na posição ★.
- Textos com lacunas, em que cada lacuna é decidida pelo contexto.

**Modos de prática**

- **Sessão de gramática**: dividida em etapas (recuperação, reconhecimento e contraste, contexto, ordenação ★, erros e consolidação). Dura 15, 30, 45 ou 60 minutos.
- **Prática rápida**: 5 ou 10 minutos, só com múltipla escolha.
- **Outros**: revisão mista, pontos fracos e prática de um ponto, de uma lição ou de uma fonte inteira.

**Correção e revisão**

- Feedback curto depois de cada resposta: veredito, a resposta correta, por que a alternativa escolhida não serve, a tradução natural da frase e a regra em uma ou duas frases.
  - Nos pontos de formação (なる, とき, ので, 〜くて…), uma tabela mostra como se monta cada tipo de palavra, com as exceções (いい → よく).
  - Na ordenação ★, aparece a frase montada com o fragmento ★ destacado; nos textos com lacunas, o texto completo preenchido e uma linha por lacuna.
  - O ponto-chave, outro exemplo e o contraste ficam em **Ver explicação detalhada**, recolhido.
  - Todas as 521 atividades praticáveis foram revisadas. Ver [docs/feedback.md](docs/feedback.md).
- Botão "Não sei", que mostra a explicação e marca o ponto para revisão.
- Botão "Chutei", para registrar um acerto feito sem certeza.
- Revisão espaçada: cada ponto gramatical tem um estado (novo, em aprendizagem, fraco, consolidando, forte, consolidado), e o que foi errado volta nas próximas sessões.
- Seleção com cobertura: cada sessão mistura novidade (~40–50%), dificuldade e revisão (~30–40%) e manutenção (~10–20%). A fraqueza de um ponto expira com acertos recentes; cada atividade "esfria" depois de acertos seguidos. Nenhuma atividade, texto repetido ou quase duplicata aparece duas vezes na mesma sessão. Detalhes e simulações em [docs/algoritmo-de-selecao.md](docs/algoritmo-de-selecao.md).

**Conteúdo e progresso**

- Fichas dos pontos gramaticais com estrutura, uso, exemplos, erros comuns e dicas.
- Ajustes para escolher as fontes de estudo e quais lições ou conjuntos de questões estão liberados.
- Indicação da origem de cada atividade.
- Página de progresso, com **Cobertura**: pontos já praticados e ainda não praticados, atividades já apresentadas, pontos pedindo reforço e revisões vencidas.
- Kanji com furigana em todo o conteúdo pedagógico, restrito ao conjunto de kanji estudados (ver [docs/furigana.md](docs/furigana.md)).
- **Sessões interrompidas:** fechar a aba, o navegador ou atualizar a página salva a prática exatamente onde parou: atividade, escolha, tesoura, feedback, fila de reforço e tempo de sessão. A tela inicial oferece **Continuar sessão anterior** ou **Descartar** (com confirmação), e nada é retomado sozinho. O cronômetro conta o tempo da sessão aberta: trocar de aba ou minimizar o navegador não pausa; só fechar ou atualizar a página interrompe, e esse período não é somado. Ver [docs/sessoes-interrompidas.md](docs/sessoes-interrompidas.md).
- Cartão do **Katsuyou Lab** (conjugação) na seção Ferramentas da tela inicial, que abre em nova guia. Login, progresso e armazenamento dos dois apps continuam separados.
- Ferramentas da questão:
  - **tesoura** à esquerda de cada alternativa, para eliminar a alternativa sem marcá-la;
  - **Takoboto** no canto inferior direito do cartão: o ícone abre um balão para digitar a palavra, e Enter ou GO pesquisam em nova aba;
  - **ChatGPT**, depois da correção.
- Atalhos de teclado:
  - `1`–`4` escolhem a alternativa;
  - `Enter` responde e, depois da correção, avança;
  - `Esc` fecha o balão do Takoboto ou um painel; sem nada aberto, abre **Sair da sessão?** (Sair já selecionado, setas alternam, `Enter` confirma, `Esc` cancela).
- O progresso fica salvo no navegador. Login com Google é opcional e serve para sincronizar o progresso entre dispositivos.

## Fontes de estudo

Os pontos gramaticais e a sequência de estudo foram organizados com apoio destes materiais:

- Introdutório Rikai e Básico 1 Rikai (Marugoto A1 e A2 りかい);
- Nihongo no Kotsu;
- TRY! N5;
- JLPT Official Practice Workbook e provas anteriores do JLPT N5 (2013/07, 2021/12, 2023/07, 2024/07, 2025/07 e 2025/12) e uma prova N5 de 2018 de mês não identificado;
- simulados N5 do Bunpro, usados apenas como referência das estruturas cobradas (ver abaixo).

O conteúdo tem três origens diferentes, e cada atividade indica a sua:

- **Autoral**: explicações, feedbacks e exercícios escritos para o Bunpou Lab. Não são conteúdo oficial do JLPT nem dos materiais citados.
- **Adaptado ou baseado em materiais de estudo**: exercícios ligados às lições do Rikai, do Nihongo no Kotsu e do TRY! N5.
- **Prática JLPT**: questões de gramática do Practice Workbook e de provas JLPT N5, agrupadas na interface como "Prática JLPT" (conjuntos 2012, 2013/07, 2018, 2021/12, 2023/07, 2024/07, 2025/07 e 2025/12). Mantêm o enunciado, as alternativas e o gabarito originais. A origem exata (por exemplo, "Prova JLPT N5 — julho de 2013" ou "JLPT Official Practice Workbook — N5 (2012)") e o número da questão ficam no detalhe de origem da atividade. As explicações que acompanham essas questões são do Bunpou Lab.
- **Referência Bunpro — Simulados N5**: exercícios autorais do Bunpou Lab, escritos a partir das estruturas de gramática cobradas nos simulados N5 1 a 5 do Bunpro. Não reproduzem as questões do Bunpro e não são provas oficiais; cada atividade indica o simulado e a questão de referência.

## Tecnologias

- **HTML, CSS e JavaScript**, sem framework. A aplicação inteira está em `index.html`.
- **Vite**, usado só para empacotar o módulo de login e sincronização (`src/auth-sync.js`).
- **Netlify**: hospedagem, Netlify Identity (login com Google), Netlify Functions e Netlify Database (tabela de progresso por usuário).
- **TypeScript**, na função de sincronização (`netlify/functions/progress.mts`).
- **Google Fonts** (Shippori Mincho e Zen Kaku Gothic New).
- Sistema visual "Sakura", compartilhado com o Katsuyou Lab, com temas claro e escuro: [docs/design-system.md](docs/design-system.md).

## Executando localmente

Requer Node.js. O build no Netlify usa a versão 20.

Instalar as dependências:

```bash
npm install
```

Iniciar o servidor de desenvolvimento:

```bash
npm run dev
```

Gerar o build de produção (em `dist/`) e visualizá-lo:

```bash
npm run build
npm run preview
```

Login e sincronização dependem dos serviços do Netlify (Identity, Functions e Database). Sem eles, a aplicação continua funcionando com o progresso salvo no navegador.

## Testes

```bash
python3 -m http.server 8765 --bind 127.0.0.1
python tests/funcional.py http://127.0.0.1:8765/index.html
python tests/retomada.py  http://127.0.0.1:8765/index.html
# cronômetro (sobre o build): npm run build && python3 -m http.server 8768 --directory dist
python tests/cronometro.py --app bunpou --url http://127.0.0.1:8768/
```

O teste funcional (Playwright) percorre todos os modos de prática, os tipos de atividade, as ferramentas da questão, os filtros e a migração de dados. O simulador em `tools/simulacao/` compara versões ao longo de dias virtuais de uso. Ver [docs/testes-e-limitacoes.md](docs/testes-e-limitacoes.md).

## Estrutura do projeto

```text
bunpou-lab/
├── index.html
├── src/
│   └── auth-sync.js
├── docs/
├── tests/
│   ├── funcional.py
│   └── retomada.py
├── tools/
│   └── simulacao/
├── netlify/
│   ├── functions/
│   │   └── progress.mts
│   └── database/
│       └── migrations/
├── netlify.toml
├── package.json
└── vite.config.js
```

- `index.html`: a aplicação inteira (interface, conteúdo gramatical, exercícios e lógica de prática e revisão).
- `src/auth-sync.js`: login com Google e sincronização do progresso com a conta.
- `docs/`: algoritmo de seleção, feedback, correções pedagógicas, furigana, sistema visual, testes e limitações.
- `tests/funcional.py` e `tests/retomada.py`: testes em navegador real (funcional e sessões interrompidas).
- `tools/simulacao/`: simulador de uso usado para comparar o algoritmo antes e depois.
- `netlify/functions/progress.mts`: função que lê e grava o progresso do usuário autenticado.
- `netlify/database/migrations/`: criação da tabela de progresso.
- `netlify.toml`: configuração de build e publicação no Netlify.
- `package.json`: dependências e scripts.
- `vite.config.js`: configuração do build.

## Documentação

- [Algoritmo de seleção](docs/algoritmo-de-selecao.md): diagnóstico, regras, cotas e simulações antes × depois.
- [Sessões interrompidas](docs/sessoes-interrompidas.md): salvar, pausar, retomar e descartar.
- [Feedback das atividades](docs/feedback.md): o que aparece depois de responder, as tabelas de formação e a revisão das 521 atividades.
- [Correções pedagógicas](docs/correcoes-pedagogicas.md): 友だちに会いました, x481, x336 e o bloco "Contexto".
- [Kanji e furigana](docs/furigana.md): regras, cobertura e exceções.
- [Sistema visual](docs/design-system.md): tokens, componentes, acessibilidade e responsividade.
- [Testes, deploy e limitações](docs/testes-e-limitacoes.md).

## Status do projeto

O projeto está em uso ativo para o estudo do JLPT N5 e recebe ajustes conforme problemas reais aparecem durante a prática.

## Autoria

Projeto mantido pela organização Solisfeeld.

## Aviso

O JLPT (Japanese-Language Proficiency Test) é aplicado pela Japan Foundation e pela Japan Educational Exchanges and Services (JEES). O Bunpou Lab é um projeto independente: não é oficial e não tem afiliação com as organizações responsáveis pelo exame, nem com as editoras ou os autores dos materiais citados. Os materiais externos mantêm os direitos de seus respectivos autores e proprietários.
