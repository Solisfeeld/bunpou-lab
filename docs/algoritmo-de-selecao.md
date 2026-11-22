# Algoritmo de seleção de atividades

Como o Bunpou Lab decide **quais pontos gramaticais** e **quais atividades** entram em cada sessão. Tudo está em `index.html`, no bloco *SELEÇÃO COM COBERTURA*.

## O problema (diagnóstico de nov/2026)

Na prática real, as mesmas questões se repetiam, ～ながら quase nunca aparecia e で, から e ので apareciam o tempo todo. Foram encontradas três causas:

1. **A fraqueza nunca expirava.** A fila de cada etapa era ordenada por `weakScore`, que somava **todos** os erros do histórico. Um ponto errado nas primeiras semanas ficava no topo para sempre, mesmo depois de muitos acertos seguidos.
2. **O orçamento acabava no topo da fila.** A sessão consumia os ~10 primeiros pontos dessa ordenação. Os pontos errados no começo (で, から, ので…) voltavam todo dia, e os pontos mais novos raramente eram alcançados.
3. **Dentro do ponto, o único freio era "não repetir os últimos 8 IDs".** Em pontos com poucas atividades, isso significava a mesma meia dúzia de questões em rodízio. Quase duplicatas (mesma frase-modelo, só muda o substantivo) passavam pelo filtro de ID. Foi o caso de 友だちに会いました (ver [correcoes-pedagogicas.md](correcoes-pedagogicas.md)).

## O que mudou

### 1. Domínio do ponto ≠ familiaridade com a atividade

São dois registros separados:

| Registro | Onde | Mede |
|---|---|---|
| Domínio do **ponto** | `S.gp[gid]` (já existia) | estado SRS, intervalo, vencimento, histórico recente `rh` |
| Familiaridade com a **atividade** | `S.ex[id]` (novo) | quantas vezes foi apresentada (`n`), última sessão (`s`), último resultado (`r`), acertos seguidos (`k`) |

Errar uma atividade enfraquece o **ponto**. Acertar uma atividade várias vezes a "esfria", mas não muda o domínio do ponto além do que o SRS já faz.

**Migração:** o histórico antigo é por ponto. O registro por atividade começa vazio (`ex: {}`) e não é inventado a partir do histórico. A lista antiga `r.used` (últimos IDs por ponto) só conta como "recente" se o ponto foi praticado nas duas últimas sessões. Sem essa regra, aquelas atividades ficariam congeladas para sempre.

### 2. A fraqueza expira (janela recente)

`stateOf` e `weakScore` passaram a usar a janela `rh`, com os últimos 8 resultados do ponto (1 acerto, 0,5 acerto inseguro, −1 erro):

- um ponto é **fraco** se, nos últimos 6 resultados, tem ≥ 2 erros que somam ≥ 50% da janela, sem 2 acertos seguidos no fim; ou se errou por último e tem menos de 2 acertos sem ajuda;
- pontos sem `rh` (histórico anterior à atualização) usam a regra antiga, limitada.

Consequência: um ponto que você errou em outubro e acertou várias vezes depois deixa de ser "fraco" e para de monopolizar as sessões.

### 3. Ponto primeiro, atividade depois, por cota

Cada ponto liberado cai em **um** de quatro grupos (`pointBuckets`):

| Grupo | Critério |
|---|---|
| **R** dificuldade | errou por último ou está "fraco" pela janela recente |
| **D** revisão | intervalo de repetição vencido, sem dificuldade atual |
| **N** novidade | ponto nunca visto, ou com atividades ainda não apresentadas |
| **M** manutenção | visto, sem pendência, todo o material já apresentado |

`mixPoints` intercala os grupos por déficit. A cada vaga entra o grupo mais abaixo da sua fração-alvo, e um grupo vazio cede a vaga aos outros. As cotas por etapa (`STAGE_MIX`) são:

| Etapa | N | R | D | M |
|---|---|---|---|---|
| Recuperação | 25% | 30% | 30% | 15% |
| Reconhecimento e contraste | 45% | 20% | 15% | 20% |
| Contexto | 50% | 20% | 15% | 15% |
| Ordenação ★ | 45% | 20% | 15% | 20% |
| Complemento (top-up) | 45% | 20% | 20% | 15% |
| Prática rápida | 40% | 30% | 20% | 10% |

No conjunto da sessão isso dá **~40–50% novidade, ~30–40% dificuldade + revisão e ~10–20% manutenção**. **Treinar pontos fracos** não usa cotas: só entra o que está fraco (`weakTrainList`).

Teto por ponto: 1 atividade por sessão para pontos sem urgência e 2 para os urgentes. O teto só relaxa quando uma volta inteira pela lista não rende nada.

### 4. Escolha da atividade dentro do ponto (`exValue` + `pickBest`)

| Situação da atividade | Valor |
|---|---|
| inédita | 3 |
| vista antes da atualização e nunca depois | 1,9 |
| errada há ≥ 2 sessões | 1,6 |
| acerto inseguro há ≥ 1 sessão | 1,4 |
| acertada, depois do período de esfriamento | 1 a 1,9 |
| acertada, ainda esfriando | −1 a −2 |
| errada ou insegura **nesta** sessão | −2 |

- O **esfriamento** dobra a cada acerto seguido: 2, 4, 8, 16, 32 sessões (`cool = 2^k`).
- Cada apresentação desconta um pouco (`wear`, até −0,84). Assim, uma atividade de contraste que serve a vários pontos pequenos não vira figurinha fixa.
- `pickBest` sorteia entre as de maior valor (faixa de 0,35), nunca em ordem fixa.
- **Piso (`EX_FLOOR = −1,2`):** atividade acertada na sessão anterior não entra só para completar orçamento.
- **Rede de segurança (`FLOOR_RESCUE = 0,35`):** se, respeitando o piso, a sessão não chega a 35% do tempo planejado, ela é montada de novo sem o piso. As inéditas continuam vindo primeiro, e as vagas restantes ficam com as atividades vistas há **mais** tempo. Vale para sessão, prática rápida e revisão mista. Só acontece quando quase todo o material liberado foi visto há pouco. Na primeira rodada de simulações, os resultados foram idênticos com e sem a rede: ela não disparou em nenhum perfil.

### 5. Sem duplicatas na mesma sessão

`exKeys`/`keyClash` bloqueiam, dentro de uma sessão:

- o mesmo **ID**;
- o mesmo **texto** de enunciado (normalizado);
- duas atividades da mesma **família** de quase duplicatas (`EX_FAMILY`: `x672/x718/x626`, `x637/x664`, `x19/x341`).

`dedupeRun` repete a verificação na abertura de qualquer prática, e `altExercise` escolhe uma atividade **diferente** do mesmo ponto quando um erro é reapresentado.

### 6. Atividades retiradas da prática

`PRACTICE_RETIRED = {x182, x626, x341}`. O objeto, o ID e o histórico ficam no banco, mas a atividade não é mais sorteada:

- `x626` é cópia autoral de `x672` (prova 2021/12): mesma frase-modelo, mesmas alternativas, mesmo gabarito;
- `x341` repete `x19` palavra por palavra.

### 7. Modos preservados

| Modo | Seleção |
|---|---|
| Sessão de gramática | etapas + cotas + top-up por ritmo real |
| Prática rápida | só múltipla escolha, cotas `quick` |
| Revisão mista | 1 por ponto, dos menos vistos para os mais antigos (`buildByPoint`) |
| Treinar pontos fracos | só pontos fracos, até 3 por ponto, intercalados (`buildByPoint`) |
| Ponto / lição / fonte | recorte explícito; usa as mesmas regras de duplicata |

## Simulações (antes × depois)

Mesmo motor do app (`buildSession`, `submit`, `applyResult`…), executado no navegador com sementes fixas e dias virtuais. O "antes" é a versão publicada `31d2d44`; o "depois" é esta versão.

Perfis:

| Perfil | Descrição |
|---|---|
| A30 | 30 dias, 30 min/dia, acerta 75% |
| B30 | 30 dias, acerta 95% |
| C30 | 30 dias, 85%, mas só 30% em ながら, たり, てから, とき |
| D | 30 dias de histórico + 14 dias medidos, 75% |
| E14 | 14 dias só com uma prova liberada |
| F30 | erra で, から, ので, ながら, たり e に (pessoa) nos 8 primeiros dias, depois acerta 95% |
| Q14 | 14 dias só de prática rápida (10 min) |
| M14 | 14 dias só de revisão mista |
| K14 | 7 dias de sessão + 7 de pontos fracos |
| S15 / S60 | 14 dias de sessões de 15 / 60 min |

| Perfil | atividades | atividades distintas | pontos distintos | pontos nunca vistos | máx. repetições de 1 atividade | fatia dos 5 pontos mais vistos | duplicatas na sessão |
|---|---|---|---|---|---|---|---|
| A30 | 782 → 780 | 348 → **427** | 116 → **134** | 18 → **0** | 11 → 7 | 11,6% → 11,7% | 0 → 0 |
| B30 | 791 → 780 | 410 → **474** | 134 → 133 | 0 → 1 | 11 → 7 | 11,1% → 9,1% | 0 → 0 |
| C30 | 780 → 780 | 310 → **427** | 104 → **134** | 30 → **0** | 18 → 11 | 27,4% → 14,0% | 0 → 0 |
| D | 1144 → 1144 | 361 → **460** | 116 → **134** | 18 → **0** | 14 → 10 | 14,5% → 8,4% | 0 → 0 |
| E14 | 396 → 396 | 105 → 115 | 59 → 61 | 2 → 0 | 14 → 7 | 33,1% → 15,4% | 0 → 0 |
| F30 | 780 → 780 | 377 → **444** | 134 → 134 | 0 → 0 | 15 → 10 | 21,9% → 11,5% | 0 → 0 |
| Q14 | 154 → 154 | 44 → **129** | 18 → **112** | 116 → **22** | 9 → 4 | 45,5% → 20,8% | 0 → 0 |
| M14 | 336 → 336 | 335 → 326 | 127 → 134 | 7 → 0 | 2 → 2 | 11,6% → 6,0% | 0 → 0 |
| K14 | 285 → 322 | 179 → 175 | 62 → **118** | 72 → **16** | 4 → 6 | 25,6% → 28,6% | 0 → 0 |
| S15 | 196 → 196 | 128 → 157 | 47 → **120** | 87 → **14** | 5 → 5 | 26,5% → 18,4% | 0 → 0 |
| S60 | 736 → 737 | 373 → **443** | 134 → 134 | 0 → 0 | 10 → 6 | 14,8% → 8,7% | 0 → 0 |

Rodada de 22/11/2026, com o "antes" servido a partir de `git worktree` do commit `31d2d44`. Os números do "antes" reproduzem exatamente os da primeira medição. Os do "depois" variam algumas unidades entre rodadas, porque os identificadores de sessão e de aba também consomem o gerador aleatório semeado; a direção e o tamanho dos ganhos se mantêm.

O cenário F30 reproduz a queixa original. Apresentações em 30 dias, antes → depois:

| Ponto | Antes | Depois |
|---|---|---|
| で (local da ação) | 64 | 9 |
| から (motivo) | 34 | 23 |
| に (pessoa) | 31 | 10 |
| ので | 22 | 21 |
| ながら | 4 | 8 |
| ～たり～たり | 3 | 4 |

- **D (uso longo):** ながら passou de 4 para 16 apresentações nos 14 dias medidos, e ～たり de 4 para 10.
- **C30 (aluno com dificuldade em ながら, たり, てから e とき):** antes, とき sozinho tinha 72 apresentações em 30 dias, e os três pontos difíceis ocupavam as três primeiras posições. Agora continuam recebendo mais prática que a média (ながら 34, てから 30, たり 20, とき 11), mas os 134 pontos aparecem.

**O que piorou ou não mudou:**

- **M14 e K14:** −9 e −4 atividades distintas. A revisão mista já era um-por-ponto e agora respeita o esfriamento; pontos fracos insiste nos mesmos pontos por definição. Em K14 a repetição máxima de uma atividade subiu de 4 para 6, pelo mesmo motivo.
- **B30:** 1 ponto ficou sem aparecer em 30 dias (antes, 0). É um aluno que acerta 95%, e o ponto restante tem poucas atividades.
- **Q14:** ainda ficam 22 pontos sem prática rápida, porque esses pontos não têm nenhuma atividade de múltipla escolha curta.
- **A30:** 12 pontos terminam "fracos", contra 1 antes. Não é regressão de aprendizado: a regra antiga escondia fraquezas recentes atrás de acertos antigos, e a janela recente as mostra.

## Pontos inacessíveis

Os pontos que nunca apareciam (18 em A30, 30 em C30) eram alcançáveis. Ficavam fora porque o orçamento terminava antes, no topo da fila de urgência. Com as cotas, a novidade tem vaga garantida em todas as etapas. Os pontos que continuam sem aparecer em algum perfil são:

- os sem atividade compatível com o modo (prática rápida só usa múltipla escolha);
- os de fontes desligadas no perfil.
