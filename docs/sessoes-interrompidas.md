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

O cartão mostra o modo, a etapa atual (na Sessão de gramática), as atividades feitas e planejadas, o tempo estudado e quando foi salva.

## Cronômetro: tempo estudado, não tempo de relógio

O relógio conta só o tempo com a prática à vista. Ele pausa quando:

- a página fica oculta: outra aba, app minimizado, tela bloqueada, celular em outro app;
- a tela de sessão não está à vista: Ajustes por cima, painel da conta, um diálogo aberto;
- o site é fechado: o tempo acumulado fica salvo com a sessão, e o intervalo fechado nunca é somado.

Exemplo: 23 min 15 s estudados, navegador fechado, volta no dia seguinte. A sessão retomada continua de **23:15**.

**Proteção contra suspensões.** Se o sistema suspende os timers sem avisar (computador dormindo com a página aberta), um intervalo sem pulso conta no máximo 15 s (`CLOCK_MAX_GAP`).

**Mudança em relação à versão anterior.** Antes, trocar de aba **não** pausava: o relógio media tempo decorrido. Agora mede tempo estudado.

## Gravação progressiva

Não depende de `beforeunload`, que o celular frequentemente não dispara. A sessão é gravada:

- **Imediatamente:**
  - ao iniciar e ao retomar;
  - ao responder, ao usar "Não sei" e "Chutei";
  - em `visibilitychange` (oculta), `pagehide`, `freeze` e `beforeunload`.
- **Logo depois de redesenhar (≈ 0,35 s):** ao escolher alternativa, eliminar com a tesoura, montar a ordem ou avançar.
- **A cada 10 s de estudo.**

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

`tests/retomada.py`: navegador real com perfil persistente, 32 verificações. Cobre fechar e reabrir o navegador e a aba, atualizar a página, retomar antes e depois de responder e durante o feedback, tesoura, ordem, fila de reforço, cronômetro (23:15 após 3 dias), pausa com a página oculta, teto de suspensão, duas abas, descarte com confirmação, conclusão normal de uma sessão retomada e ausência de dupla contagem no SRS.
