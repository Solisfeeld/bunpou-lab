# Kanji e furigana

O Bunpou Lab mostra o japonês com kanji e com a leitura por cima (`<ruby>`/`<rt>`). Isso é só **apresentação**. Os dados das atividades continuam como foram escritos, e nada desta camada toca em gabarito, chaves de `wr`, comparação de respostas, SRS ou ordem das ★.

Código: bloco *KANJI E FURIGANA* em `index.html` (`JK_KNOWN`, `JK`, `jv`, `jx`, `jopts`, `noRuby`).

## Regras

**Conjunto autorizado (`JK_KNOWN`)**
- Só pode ser **introduzido** kanji da lista do aluno e das seções かんじ／漢字を読みましょう do Rikai (A1 e A2).
- Palavra que exigiria outro kanji fica em hiragana.

**Léxico fechado**
- Cada palavra (`NOUN`, `VERB`, `RUBY_N`, `RUBY_V`, `RUBY_A`) traz a própria leitura.
- Uma palavra só muda se casar inteira e com terminação válida.
- Forma errada de propósito (たいへんかったです) não casa com nada e fica como está.

**Leitura contextual**
- 日 sozinho → ひ, exceto em 日よう.
- 中 depois de ） ou 〜 → ちゅう.
- 本 como contador → ぽん/ぼん/ほん.
- 屋 depois de katakana é permitido.
- 来る/来た/来ない recebem く/き/こ conforme a forma.

**Kanji já presente no texto**
- Nunca é trocado; no máximo ganha furigana, se a leitura estiver no léxico.
- Sem leitura confirmada, fica sem furigana.

**Alternativas: tudo ou nada (`jopts`)**
- Se só a correta convertesse, o desenho entregaria o gabarito. Por isso, ou todas as alternativas convertem, ou nenhuma.
- Os grupos conferidos à mão (`KANA_KEEP`: `x411`, `x524`) ficam com a forma original.

**Provas e Workbook (`ext`)**
- O enunciado é preservado; ganham **apenas** furigana, nunca kanji novo.

**ChatGPT**
- O texto copiado para o ChatGPT passa por `noRuby`: sai japonês normal, sem leituras entre parênteses nem markup.
- O teste funcional verifica isso.

## Cobertura

A auditoria (`tools/auditoria-furigana.py`) renderiza cada atividade praticável em quatro estados (antes de responder, acerto, erro e "não sei") e também as fichas dos pontos. Ela procura kanji **sem** furigana.

| | Antes | Depois |
|---|---|---|
| Trechos distintos sem furigana | 65 | 4 |
| Ocorrências | 2081 | 32 |

As 32 ocorrências restantes são nomes próprios de questões de prova. Ficam sem furigana porque a leitura não pode ser confirmada:

| Trecho | Ocorrências | Onde | Por quê |
|---|---|---|---|
| 東 | 8 | x535 | sobrenome: ひがし／あずま |
| 花川駅 (e 花川 na tradução) | 7 + 3 | x634 | topônimo fictício: はなかわ／はながわ |
| 中田 | 7 | x636 | なかた／なかだ |
| 中山町 | 7 | x654 | まち／ちょう |

Eram 23 até 26/11/2026. O aumento vem do feedback novo: 中山町 aparece também na **frase montada** da ordenação ★ (+3), e as traduções de `x634` e `x636` mantêm 花川 e 中田 em kanji (+3 cada), em vez de escolher uma leitura romanizada. Pelo mesmo motivo, a tradução de `x654` diz "bairro de Nakayama" e a de `x535` mantém 東. Continuam os mesmos quatro nomes; nenhum kanji novo ficou sem leitura.

Inventar a leitura seria pior do que não mostrar nenhuma.

Áreas cobertas pela correção: enunciados, alternativas, feedback (regra, contraste, explicações), fichas dos pontos, chips, resultados e progresso. Rótulos fixos da interface (por exemplo 「<ruby>辞書形<rt>じしょけい</rt></ruby>」 e 「<ruby>文法<rt>ぶんぽう</rt></ruby>ラボ」) também ganharam leitura.
