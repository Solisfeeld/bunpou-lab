# Feedback das atividades

Revisão de 26/11/2026. Depois de responder, o aluno vê primeiro **o essencial**: está certo ou não, qual é a resposta, o que a frase quer dizer e a regra em uma ou duas frases. Não há seção recolhida: a seção "Ver explicação detalhada" foi removida em 27/11/2026, sem passar o conteúdo dela para a explicação principal.

Revisão de 27/11/2026:
- **Regras.** As regras que eram só fórmula, estratégia para achar a resposta ("a resposta diz…") ou referência ao material foram reescritas para explicar a função da estrutura e por que ela serve no contexto. Exemplo (`x578`): "A partícula まで indica o limite temporal de uma ação ou situação. Utilizamos なんじまで para perguntar até que horas algo acontece ou permanece em funcionamento."
- **Por que não.** Cada justificativa diz o que a alternativa escolhida significa ou faz, por que não serve ali e o que a resposta correta faz. Nenhuma depende de outra alternativa ("também é…"). As alternativas que caíam no texto genérico de partícula (`PART_WHY`) ganharam justificativa própria.
- **Nuances.** Onde a remoção da explicação detalhada tirou algo indispensável, a informação voltou à regra em uma frase. Exemplo (`x136`): 〜んですよ acrescenta uma informação sobre o quadro, sem dizer que ele é bonito *porque* é famoso. Tradução: "Sim, ele é muito famoso, sabia?".
- **Traduções.** Seguem as linhas do original: cada fala de diálogo, cada linha de contexto e cada parágrafo em sua própria linha.
- **Notação.** "Adjetivo い／な" e "forma de dicionário", em vez de I-/NA-adjetivo, Vる ou setas.

Código: `feedbackBody` em `index.html`, com os dados em `FBX`, `FORM_TABLE` e `FORM_OF` (logo antes de `feedbackHtml`).

## O que aparece

**Múltipla escolha**

1. Veredito (✓ Correto, ✗ Ainda não ou "Vamos ver juntos" no "Não sei").
2. **Sua resposta → correta**, só quando houve erro.
3. **Por que não:** a diferença específica entre a alternativa escolhida e a correta, só no erro.
4. **Tradução** natural da frase em português.
5. **Regra:** uma ou duas frases.
6. **Formação**, quando o ponto depende de como se monta a forma (ver a lista abaixo).

**Ordenação ★**

- **Frase montada** completa, com o fragmento da posição ★ destacado.
- Tradução, regra curta e, quando cabe, a tabela de formação.

**Texto com lacunas**

- "n de 4 lacunas corretas".
- **Texto completo** com as lacunas preenchidas (verde, ou 朱 onde houve erro).
- Tradução do texto inteiro.
- **Cada lacuna:** a resposta, o que o aluno marcou (se errou) e uma linha de explicação.

O botão do ChatGPT continua lendo o feedback **renderizado**:
- as tabelas viram linhas `a | b | c`;
- os destaques viram `[★ …]` e `[…]`.

## Números

| | Quantidade |
|---|---|
| Atividades praticáveis | 521 (420 múltipla escolha, 77 ★, 24 textos com lacunas) |
| Com tradução revisada | 521 |
| Com regra curta revisada | 521 |
| Com tabela de formação | 119 (87 múltipla escolha, 27 ★, 5 textos) |
| Tabelas distintas | 22 |

As 3 atividades fora da prática (`x182`, `x341`, `x626`) não foram revisadas. Elas continuam no banco, mas não aparecem.

Tamanho do feedback de erro visível, mediana em caracteres: múltipla escolha ≈ 244, ★ ≈ 270. Nos textos com lacunas, ≈ 1 080, porque o texto completo e a tradução já ocupam a maior parte.

## Tabelas de formação

Cada tabela tem três colunas: tipo, estrutura e exemplo. A parte que muda fica destacada. No celular (≤ 560 px), cada linha vira um cartão.

| Tabela | Pontos que a mostram |
|---|---|
| `naru` | 〜く／〜に なる, com いい → よく |
| `naruSuru` | なる × する |
| `adverbial` | adjetivo como advérbio (〜く／〜に) |
| `toki` | とき: の／な／direto／forma simples, e a diferença る／た |
| `node`, `kara` | ので (なので com substantivo e な) × から |
| `omou` | 〜と おもう |
| `ndesu` | 〜んです |
| `sukiNoga` | 〜のが すき／じょうず |
| `rentai` | substantivo qualificado por substantivo, adjetivo ou verbo (の／な／direto) |
| `kute` | 〜くて／〜で, com いい → よくて |
| `passado`, `negativa`, `formal`, `futsuu` | conjugação de adjetivos e substantivos (でした, じゃない, かった…) |
| `sou` | 〜そうです (aparência), com いい → よさそう |
| `sugiru` | 〜すぎる |
| `deshou` | 〜でしょう |
| `kedo` | 〜けど／〜が (concessão) |
| `maeAto` | 〜まえに／〜あとで |
| `nominal` | 〜の／〜こと (nominalização) |
| `tameni` | 〜ために |

`ga-contraste` não usa a tabela de `kedo`: essas questões tratam do が introdutório, não de concessão.

## Exemplos (erro)

**Partícula (`x672`):** きのう 学校で 先生（　）会いました。
- Sua resposta: を → correta: に.
- Por que não: em japonês, 会います não recebe objeto com を; a pessoa leva に.
- Tradução: Ontem encontrei o professor na escola.
- Regra: に marca a pessoa encontrada com 会う; で marca o lugar do encontro. Com と (先生と 会う), o encontro soa combinado entre os dois.

**Adjetivo な + なる (`x91`):** こうえんが（　）なります。
- きれいく → きれいに. Por que não: "く é a forma do adjetivo い antes de なります. きれい é adjetivo な e recebe に: きれいに なります."
- Formação: い: tira o い + く + なる (いい → よく なる); な: + に + なる; substantivo: + に + なる.

**とき (`x83`):** ひまだ → ひまな. A tabela mostra の／な／direto／forma simples e a nota "com verbo, a forma de dicionário indica que a ação ainda não terminou, e a forma た, que já terminou".

**ので (`x109`):** ので → なので. Regra: antes de ので, o adjetivo な afirmativo leva な (すきなので).

**ながら (`x481`):** "Tomar banho e dormir na cama não acontecem ao mesmo tempo: um vem depois do outro. Para sequência, use 〜てから."

**★ (`x504`):** Frase montada: これは あね が **つくった** ケーキ です。 Regra: "Uma oração pode qualificar um substantivo vindo logo antes dele: あねが つくった ケーキ, 'o bolo que minha irmã fez'." Tabela `rentai`.

**Texto com lacunas (`x493`):** 2 de 4. Cada lacuna: "まで (você: から) — から marca o início do percurso e まで, o fim: うちから かいしゃまで."

## Cuidados da revisão

- **Nada de regra absoluta errada.**
  - `x672` diz que と também é possível com 会う, mas com outro sentido.
  - `x58` diz "com verbo negativo, どこにも significa “a lugar nenhum”", sem afirmar que a palavra só existe assim; `x113` explica a forma de dicionário antes de まえに sem "nunca".
  - `x481` diz "normalmente da mesma pessoa".
- **Regras que não eram regras.** Algumas eram só a tradução e outras, nos ★, só repetiam a frase. Elas foram reescritas como regra que explica a função, por exemplo "Para perguntar qual de duas opções, cada opção leva と, e どちら leva が".
- **Exceções nas tabelas:** いい → よく／よくて／よさそう.
- **Nomes próprios de leitura ambígua** (東, 花川, 中田, 中山町) não ganham leitura na tradução. Ver [furigana.md](furigana.md).
- **Nada da metodologia mudou:** seleção, SRS, correção e IDs são os mesmos. Mudou só o texto exibido depois da correção.
