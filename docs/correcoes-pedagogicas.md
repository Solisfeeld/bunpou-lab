# Correções pedagógicas (nov/2026)

Nenhuma correção apagou atividade, mudou ID ou alterou histórico já registrado.

## 友だちに会いました aparecendo repetido

**O que acontecia:** a mesma frase, "ontem, em tal lugar, encontrei (alguém)", voltava várias vezes, às vezes na mesma sessão.

**Atividades envolvidas** (todas do ponto `ni-aite`, に marcando a pessoa encontrada):

| ID | Origem | Enunciado |
|---|---|---|
| `x672` | Prova 2021/12 | きのう 学校で 先生（　）会いました。 |
| `x718` | Prova (Workbook/provas) | きのう スーパーで 田中さん（　）会いました。 |
| `x626` | Autoral | きのう、デパートで ともだち（　）あいました。 |

**Causa:** uma combinação de quatro fatores.

1. As três atividades têm a mesma frase-modelo, as mesmas alternativas e o mesmo gabarito; só muda o substantivo. O filtro antigo, que só comparava IDs, as tratava como diferentes.
2. O ponto tem poucas atividades, e o filtro "não repetir os últimos 8 IDs" não segurava nada.
3. O teto de 2 atividades por ponto permitia duas da mesma família na mesma sessão.
4. Um erro antigo em に deixava o ponto como "fraco" para sempre (fraqueza acumulada), e ele entrava em toda sessão.

**Tratamento (sem apagar nada):**

- `x626` saiu da prática (`PRACTICE_RETIRED`). Era a cópia autoral da questão de prova `x672`. O objeto, o ID e o histórico continuam no banco.
- As três formam uma **família** (`EX_FAMILY`): no máximo uma por sessão.
- Foram verificadas e tratadas da mesma forma outras duas famílias:
  - `x637`/`x664` (もう/まだ), que ficam limitadas a uma por sessão;
  - `x19`/`x341`, em que `x341` repetia `x19` palavra por palavra e também saiu da prática.
- A fraqueza agora expira (janela recente) e cada atividade "esfria" depois de acertos seguidos. Ver [algoritmo-de-selecao.md](algoritmo-de-selecao.md).

## x481 — ～ながら

**Antes:** a pergunta generalizava ("verbos pontuais nunca vão com ながら") e uma alternativa usava たり…たり, fora da comparação.

**Agora:** *"Em qual destas frases 〜ながら está bem empregado?"*

| | Frase | Avaliação |
|---|---|---|
| A | ははが りょうりを しながら、ちちが テレビを みます。 | errada: sujeitos diferentes |
| B | ひるごはんを たべながら、よる えいがを みました。 | errada: o almoço e o filme à noite não são simultâneos |
| **C** | **おんがくを ききながら、しゅくだいを します。** | **correta** |
| D | シャワーを あびながら、ベッドで ねます。 | errada: uma ação vem depois da outra |

As quatro usam ながら e têm a mesma estrutura. O feedback de cada distrator explica o motivo concreto e oferece a forma certa (とき, forma て, 〜てから). Nenhuma explicação afirma regra absoluta sobre "verbos pontuais".

## x336 — が × は com いいです

**Mantida a versão com が:** ばんごはんは なに（　）いいですか → **が**.

O feedback foi suavizado para não fazer afirmações absolutas:

- explica que, **nesta** pergunta de escolha, なに é a informação nova e por isso leva が;
- diz explicitamente que は não é errado com いいです em geral (どようびは いいですよ é natural para comentar algo já mencionado);
- sobre なにも, diz "no que se estuda no N5, なにも aparece com verbo negativo", em vez de "なにも nunca…".

## Contexto auxiliar separado do enunciado

Algumas atividades trazem uma frase que **situa** a questão mas não é a frase-alvo (ex.: あいては その 店を しりません。). Ela se misturava ao enunciado e parecia parte da pergunta.

Agora essa frase fica num bloco à parte, com o rótulo **Contexto**, recuado e em tom mais suave (`.qctx`). A frase-alvo continua em destaque logo abaixo. Quando ajuda, há uma glosa curta em português (`.qctx-pt`). Em `x426`, por exemplo: "Você foi a uma loja nova; a pessoa com quem você fala não conhece essa loja."

Atividades tratadas (17, todas autorais da fonte TRY! N5): `x370`, `x371`, `x372`, `x386`, `x400`, `x401`, `x402`, `x426`, `x432`, `x433`, `x434`, `x440`, `x456`, `x470`, `x475`, `x486`, `x491`.

Questões de prova (Workbook/JLPT) **não** foram alteradas: o enunciado delas é preservado como no original.
