# ADR-006: Fila no Redis com worker dedicado para os lembretes

- **Status:** Accepted
- **Data:** 2020-02-12
- **supersedes:** [ADR-005: Envio síncrono dos lembretes por um comando agendado no cron](ADR-005-lembretes-sincronos-por-comando-agendado.md)

## Contexto e problema

Em 2020-02-11 a Clínica Movimento reclamou que pacientes recebiam o lembrete duas ou três vezes. O `lembretes:enviar` levava 14 minutos, mais que o intervalo de 10 do cron, e duas execuções pegavam os mesmos agendamentos. O envio síncrono, com uma conexão SMTP por e-mail, era o que tornava o comando lento (`contexto/slack/arquitetura.md`, [2020-02-11 09:14]–[2020-02-11 09:22]).

O problema era eliminar a duplicação sem atrasar os lembretes.

## Fatores de decisão

- Acabar com a duplicação e também com o tempo de execução. Juliana: o paliativo "resolve a duplicação, não o tempo" ([2020-02-11 09:31]).
- Não aumentar a carga do PostgreSQL, "que já fica apertado na VPS de tarde" ([2020-02-12 10:15]).
- Não depender de um provedor de nuvem que a empresa não usava ([2020-02-12 10:19]).

## Opções consideradas

1. **Só `withoutOverlapping` no agendamento do comando.** Resolve a duplicação, mas a execução seguinte só pula e os lembretes atrasam ([2020-02-11 09:30]–[2020-02-11 09:31]).
2. **Fila do Laravel com driver `database`.** É a mais fácil, só precisa da tabela `jobs`. Rafael descartou: o worker faria polling e lock na tabela o tempo todo, pesando no PostgreSQL, e havia a dúvida de em qual schema a tabela ficaria ([2020-02-12 10:12]–[2020-02-12 10:16]).
3. **Fila no SQS.** Descartada porque a empresa não estava na AWS: "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê" ([2020-02-12 10:18]–[2020-02-12 10:19]).
4. **Fila no Redis com um worker em contêiner separado.** "Redis eu topo, é leve" ([2020-02-12 10:21]–[2020-02-12 10:23]).

## Decisão

Opção 4, fechada por Rafael em [2020-02-12 10:25]–[2020-02-12 10:26]: "redis + worker dedicado". Ela tem quatro partes:

- O comando vira `lembretes:enfileirar` e só seleciona o que deve sair, despachando um job `EnviarLembreteAgendamento` por lembrete na fila `notificacoes`, separada da `default`.
- O `withoutOverlapping` entra junto ([2020-02-11 09:33]).
- Uma trava no cache por agendamento impede despachar o mesmo lembrete duas vezes ([2020-02-12 10:28]–[2020-02-12 10:29]; `8142e75`).
- O worker roda num contêiner próprio, reiniciado pelo supervisor ([2020-02-17 09:40]).

O HEAD mantém a mesma estrutura:

- `app/Console/Kernel.php` agenda `lembretes:enfileirar` a cada 10 minutos com `withoutOverlapping()`;
- `app/Console/Commands/EnfileirarLembretes.php` usa `Cache::add` como trava;
- o serviço `worker` do `docker-compose.yml` consome `notificacoes,default`.

## Consequências

### Positivas

- O comando passou a rodar em 3 segundos, e não houve mais reclamação de lembrete duplicado ([2020-02-17 11:20], [2020-02-18 09:05]).
- Jobs que falham ficam na fila e podem ser reprocessados. No incidente de 2022, "os jobs de lembrete ficaram no Redis e puderam ser reprocessados" (`docs/postmortems/2022-04-12-deploy-travado.md`, "O que funcionou").
- O envio virou um ponto único, o job, onde depois entrou a abstração de canais ([ADR-007](ADR-007-sms-twilio-como-canal-dos-lembretes.md)).

### Negativas

- Dois componentes novos para operar: o Redis e o worker (`e4cf1d5`).
- O timeout do job e o do worker precisam ficar coerentes. Em 2024-03-11 o worker matava jobs antes do fim, os jobs voltavam para a fila e alguns SMS saíram repetidos. A correção ajustou timeout, tries e backoff em `83763e2` ([2024-03-12 09:50]–[2024-03-12 09:58]).
- No deploy de 2022-04-12, os jobs falharam para as clínicas não migradas, e o worker precisou ser pausado à mão (postmortem, linha do tempo 13h20).

## Evidências

- **Commits:**
  - `e4cf1d5`: Redis e worker no docker-compose;
  - `2fb26b9`: job de envio;
  - `d79772d`: `lembretes:enfileirar`;
  - `6252025`: tabela de failed jobs;
  - `8142e75`: trava contra duplicado;
  - `83763e2`: timeouts.
- **Arquivos:**
  - `app/Jobs/EnviarLembreteAgendamento.php`;
  - `app/Console/Commands/EnfileirarLembretes.php`;
  - `app/Console/Kernel.php`;
  - `config/queue.php`;
  - `docker-compose.yml`.
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2020-02-11 09:14] a [2020-02-18 09:05], [2024-03-12 09:50]);
  - `docs/postmortems/2022-04-12-deploy-travado.md`.
