# Sessões interrompidas: salvar, pausar e retomar

Fechar a aba, fechar o navegador, atualizar a página ou sair do site no meio de uma prática não perde nada. A prática fica salva exatamente onde parou e pode ser retomada pela tela inicial.

Código: bloco *SESSÃO INTERROMPIDA* em `index.html` (`persistRun`, `restoreRun`, `resumeSavedRun`, `discardSavedRun`, `savedRunCard`).

## O que acontece

| Situação | Resultado |
|---|---|
| Fechou a aba, o navegador ou atualizou a página | A tela inicial mostra o cartão **Continuar sessão anterior**. A sessão não é retomada sozinha. |
| **Continuar sessão** | Volta à mesma atividade: alternativa escolhida, alternativas eliminadas com a tesoura, ordem montada e, se a correção já estava na tela, o mesmo feedback, sem responder de novo. |
| **Descartar** | Pede confirmação. Some só a sessão em andamento: as respostas já dadas continuam no progresso. |
| Começar outra prática com uma sessão salva | Pede confirmação antes de descartar a salva. |
| **Encerrar sessão** ou conclusão normal | O resultado é preservado e a sessão deixa de ser "interrompida". |

O cartão mostra o modo, a etapa atual (na Sessão de gramática), as atividades feitas e planejadas, o tempo de sessão e quando foi salva.

## Cronômetro: tempo da sessão aberta

**Aba oculta não é sessão encerrada.** Trocar de aba, minimizar o navegador ou usar outro aplicativo **não** pausa: a sessão continua aberta e o tempo continua correndo.

**Como a contagem funciona:**
- É por tempo absoluto: cada pulso soma `Date.now() − clockLast`.
- O navegador reduz ou suspende os timers de abas em segundo plano. Na volta (evento `visibilitychange`, `focus`, `pageshow` ou o próximo pulso), o intervalo inteiro é reconciliado de uma vez, sem teto.

**O relógio pausa só:**
- nas interrupções voluntárias de dentro do app: Ajustes por cima da sessão, painel da conta, um diálogo aberto;
- quando a página é **descarregada** (`pagehide`: aba ou navegador fechados, página atualizada, navegação para outro site). O tempo até esse instante é gravado com a sessão, e o intervalo com a página descarregada nunca é somado.

Exemplo: 23 min 15 s de sessão, navegador fechado, volta no dia seguinte. A sessão retomada continua de **23:15**.

**Histórico de mudanças:**
- Na versão de 21/11/2026, a aba oculta pausava o relógio e um intervalo sem pulso contava no máximo 15 s. Isso estava errado e foi corrigido em 23/11/2026.
- `beforeunload` só grava; quem pausa é `pagehide`, porque `beforeunload` pode disparar sem que a página saia.

## Gravação progressiva

Não depende de `beforeunload`, que o celular frequentemente não dispara. A sessão é gravada:

- **Imediatamente:**
  - ao iniciar e ao retomar;
  - ao responder, ao usar "Não sei" e "Chutei";
  - em `visibilitychange` (oculta), `freeze` e `beforeunload` (só gravam) e em `pagehide` (grava e pausa).
- **Logo depois de redesenhar (≈ 0,35 s):** ao escolher alternativa, eliminar com a tesoura, montar a ordem ou avançar.
- **A cada 10 s de sessão**, inclusive em segundo plano, quando o navegador deixa o timer rodar.

## O que é salvo

- Identificação da sessão, modo, duração planejada e tempo acumulado.
- Lista e ordem das atividades, por ID. A lista nunca é sorteada de novo.
- Posição atual, etapa, controle do complemento (`topUps`) e encerramento suave.
- Resposta em andamento e alternativas eliminadas.
- Correção exibida (feedback), registro da sessão (acertos, erros, "Não sei", "Chutei") e fila de reforço dos erros.
- Instantâneos que permitem converter um acerto em "Chutei" depois de retomar, sem contar duas vezes.

## Integridade do SRS

- A sessão fica numa chave própria (`<chave do progresso>:run`), **fora** do objeto de progresso. Por isso não vai para a sincronização entre dispositivos; o que já foi respondido vai, como sempre.
- Em cada resposta, a sessão é gravada **antes** do progresso, no mesmo `save()`. Se a página morrer entre as duas gravações, perde-se no máximo uma atualização de SRS. Nunca uma resposta é reaplicada.
- Retomar não reaplica nada: o teste confere que o SRS e o histórico por atividade ficam idênticos antes e depois da retomada.

## Duas abas

- Cada aba tem um identificador. Quem retoma a sessão passa a ser o dono dela. A outra aba, avisada pelo evento `storage`, larga a sessão sem gravar nada e mostra "Esta sessão continuou em outra aba."
- Quando uma aba grava progresso, as outras recarregam o estado, para nunca gravar por cima.

## Sincronização

A sessão interrompida é local ao dispositivo em que foi iniciada. Se o login trocar de perfil no meio de uma sessão, ela passa a ser gravada na chave do perfil novo. Login e sincronização reais não foram exercitados nos testes automáticos (ver [testes-e-limitacoes.md](testes-e-limitacoes.md)).

## Testes

`tests/retomada.py`: navegador real com perfil persistente, 31 verificações. Cobre fechar e reabrir o navegador e a aba, atualizar a página, retomar antes e depois de responder e durante o feedback, tesoura, ordem, fila de reforço, cronômetro (23:15 após 3 dias), página oculta sem pausa, reconciliação de 10 min de timers suspensos, duas abas, descarte com confirmação, conclusão normal de uma sessão retomada e ausência de dupla contagem no SRS.

`tests/cronometro.py`: tempos medidos com espera real. Cobre 2 min com outra aba na frente (página oculta e timers congelados), 1 min de navegador minimizado (timers congelados), 30 s com outro aplicativo à frente, 90 s com a aba fechada, retomada, recarga da página e estabilidade da barra de rolagem.
