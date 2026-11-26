# Testes, deploy e limitações

## Teste funcional (`tests/funcional.py`)

Roda num navegador real (Playwright + Chromium) contra o app servido localmente. Não usa conta: o progresso fica no `localStorage` do navegador de teste.

```bash
python3 -m http.server 8765 --bind 127.0.0.1      # na raiz do projeto
pip install playwright && playwright install chromium
python tests/funcional.py http://127.0.0.1:8765/index.html
```

Para usar outro navegador Chromium, defina `BROWSER_PATH`.

**O que verifica (58 itens)**

- **Home e navegação:** a home renderiza; a barra superior não tem navegação entre laboratórios; o cartão do Katsuyou na home aponta para `https://katsuyou-lab.netlify.app/` e abre em nova guia (`target="_blank"`, `rel="noopener"`); "Mini JLPT" não aparece em nenhuma tela.
- **Sessões de 15, 30, 45 e 60 min:** montam, são jogadas até o fim com acertos, erros, "não sei" e "Chutei", e chegam ao resultado sem nenhuma atividade repetida por ID.
- **Tipos de atividade:** múltipla escolha, ★, texto com lacunas, ordenação e preenchimento. Cada um é corrigido como acerto, erro e "não sei".
- **Outros modos:** prática rápida de 5 e 10 min, revisão mista, pontos fracos e praticar ponto (ながら), lição e fonte. Todos completam sem duplicata.
- **Ferramentas da questão:**
  - Takoboto no canto inferior direito do cartão, na linha de Responder;
  - o clique abre o balão com foco no campo; o balão fica acima do ícone e cobre a largura dele; o ícone e Responder não se movem; o cartão não muda de altura;
  - animação: fechado, o balão está invisível e reduzido; aberto, opaco e no tamanho real;
  - `Enter` e GO abrem o Takoboto com `lang=por` em nova aba (`noopener`), com a busca codificada (`a&b?c #d` → `a%26b%3Fc%20%23d`);
  - `Esc` fecha primeiro o balão, sem abrir a saída; clicar fora fecha; o ícone abre e fecha;
  - depois de responder, o balão abre na linha de Continuar e guarda o texto; ao avançar, fecha e o campo volta vazio;
  - a tesoura fica à esquerda da alternativa, clicar nela não marca a alternativa, e ela elimina, bloqueia e restaura;
  - os botões ficam dentro do cartão;
  - o texto para o ChatGPT sai sem furigana nem markup.
- **Modal de saída:**
  - abre; `Esc` fecha sem sair; confirmar volta à home;
  - Sair começa selecionado, sem sombra nem contorno;
  - as setas trocam a seleção, a cor muda e a largura não;
  - `Enter` com Continuar mantém a sessão, e com Sair encerra.
- **Ajustes:**
  - não há opção de romaji;
  - em Prática JLPT, "Coleção 1" não aparece mais;
  - o conjunto **2012** liga e desliga o mesmo conjunto de antes (22 questões);
  - a origem continua "JLPT Official Practice Workbook — N5 (2012)".
- **Filtros:** desligar uma fonte reduz o conteúdo e religá-la restaura.
- **Dados:**
  - a migração preserva o histórico por ponto, não inventa histórico por atividade e é idempotente;
  - o progresso é gravado no `localStorage`;
  - o SRS registra vencimento e histórico recente.
- **Erros de JavaScript:** nenhum. O único aviso esperado é o módulo `@netlify/identity`, que não existe no servidor estático local.

**Limite do teste:** as respostas são dadas instantaneamente. Como o complemento da sessão usa o ritmo **real**, uma sessão de 15 min jogada assim recebe muito mais atividades do que receberia em uso real (o relógio quase não anda). O teste mede correção e ausência de duplicatas, não a duração.

## Sessões interrompidas (`tests/retomada.py`)

```bash
python tests/retomada.py http://127.0.0.1:8765/index.html
```

31 verificações em navegador real, com perfil persistente num diretório temporário: fechar o navegador encerra o processo de verdade. Detalhes em [sessoes-interrompidas.md](sessoes-interrompidas.md).

## Cronômetro (`tests/cronometro.py`)

```bash
npm run build && python3 -m http.server 8768 --bind 127.0.0.1 --directory dist
python tests/cronometro.py --app bunpou --url http://127.0.0.1:8768/
```

Tempos medidos com espera **real**:
- 2 min com outra aba na frente (página oculta e timers congelados pelo Chromium);
- 1 min de navegador minimizado (timers congelados);
- 30 s com outro aplicativo à frente;
- 90 s com a aba fechada;
- retomada e recarga da página;
- estabilidade da barra de rolagem.

O mesmo script está em `katsuyou-lab/e2e/` (`--app katsuyou`). Use `--rapido` para esperas curtas.

## Simulações (`tools/simulacao/`)

```bash
python tools/simulacao/simrun.py 8765 tools/simulacao/scen.js > depois.json
python tools/simulacao/simcmp.py antes.json depois.json
```

`sim.js` simula dias de uso com o próprio motor do app (montagem, correção, SRS) e um aluno com taxa de acerto configurável por ponto. As sementes são fixas, e o mesmo cenário dá o mesmo resultado. Os resultados estão em [algoritmo-de-selecao.md](algoritmo-de-selecao.md).

Para o "antes", sirva a versão anterior (`git worktree add ../antes 31d2d44`) em outra porta.

## Auditoria de furigana

`tools/auditoria-furigana.py` renderiza cada atividade praticável em quatro estados (antes de responder, acerto, erro e "não sei") e todas as fichas de pontos, e lista os kanji sem furigana. Resultado atual: 32 ocorrências, todas em quatro nomes próprios de prova com leitura ambígua (ver [furigana.md](furigana.md)).

## Build e deploy

```bash
npm install
npm run build          # Vite: empacota src/auth-sync.js e copia index.html para dist/
```

O deploy é automático pelo Netlify a cada push na branch `main` (configuração em `netlify.toml`). Este projeto não cria sites nem altera domínios no Netlify.

## Limitações conhecidas

- **Sessão interrompida é local ao dispositivo.** Ela não vai para a nuvem; o que já foi respondido vai, como sempre.
- **Login e sincronização não são testados automaticamente.** Dependem do Netlify Identity e das Functions publicadas; localmente o app funciona sem eles (verificado). Testes manuais de conta devem usar uma conta de teste, nunca a conta real de estudo.
- **Histórico por atividade começa nesta versão.** Sessões anteriores foram registradas por ponto. A cobertura "atividades já apresentadas" começa em zero e cresce com o uso, e o app não estima o passado.
- **Prática rápida só usa múltipla escolha.** Pontos sem atividade curta desse tipo (23 no cenário Q14) só aparecem na sessão completa.
- **Quatro nomes próprios de provas** ficam sem furigana porque a leitura é ambígua (ver [furigana.md](furigana.md)).
- **A rede de segurança do piso** (`FLOOR_RESCUE`) pode trazer de volta atividades vistas recentemente quando quase todo o material liberado já foi visto há pouco. É o comportamento pretendido: antes uma sessão de 60 min podia sair com 6 atividades.
