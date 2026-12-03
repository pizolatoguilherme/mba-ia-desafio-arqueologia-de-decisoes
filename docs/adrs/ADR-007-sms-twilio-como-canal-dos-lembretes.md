# ADR-007: SMS pela Twilio como canal dos lembretes, por trás de uma interface de canal

- **Status:** Accepted
- **Data:** 2020-03-10
- **amended by:** [ADR-015: WhatsApp pela Cloud API da Meta como canal principal, com fallback para SMS](ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md)
- **depends on:** [ADR-006: Fila no Redis com worker dedicado para os lembretes](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)

## Contexto e problema

Em 2020-03-10, Helena relatou que as seis clínicas com quem conversou diziam a mesma coisa: "paciente não lê e-mail". Na Odonto Vila Mariana, as faltas subiram para 22% em fevereiro (`contexto/slack/arquitetura.md`, [2020-03-10 10:02]–[2020-03-10 10:03]). Até então, o lembrete só saía por e-mail ([ADR-005](ADR-005-lembretes-sincronos-por-comando-agendado.md), [ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)).

O problema era por qual canal lembrar o paciente para reduzir as faltas.

## Fatores de decisão

- O paciente não abre o e-mail, e o horário do envio não resolve isso ([2020-03-10 10:14]–[2020-03-10 10:15]).
- As clínicas pedem SMS e também WhatsApp ([2020-03-10 10:06]).
- Rapidez: "sms dá pra fazer rápido" ([2020-03-10 10:10]).
- Deixar o sistema preparado para o WhatsApp no futuro ([2020-03-10 10:22]).

## Opções consideradas

1. **Continuar só no e-mail, melhorando texto e horário, por exemplo com envios 24 h e 2 h antes.** Proposta do Marcos. Descartada: "o paciente não abre o e-mail, não é questão de horário" ([2020-03-10 10:12]–[2020-03-10 10:15]).
2. **WhatsApp.** Fica para depois: "whatsapp oficial hoje é bem burocrático" ([2020-03-10 10:10]).
3. **SMS por um provedor externo.** Escolhida: "provedor externo, não vou inventar nada. olhei o Twilio, API simples e tem número brasileiro" ([2020-03-10 10:18]).

**Needs Input:** as fontes não registram se outros provedores de SMS além da Twilio foram comparados, nem qual era o custo previsto por mensagem. A planilha citada em [2020-03-11 14:15] não está no material exportado.

## Decisão

SMS pela Twilio como canal dos lembretes. O job não chama a Twilio diretamente: chama a interface `CanalLembrete`, com `enviar($paciente, $mensagem)`. Com isso:

- o e-mail vira só uma implementação (`EmailCanal`);
- o SMS vira outra (`SmsTwilio`);
- o WhatsApp, no futuro, seria "só mais uma" ([2020-03-10 10:24]).

O canal é único para todas as clínicas e configurado no `.env` ([2020-03-10 10:27]). O commit `ecca671` define `LEMBRETES_CANAL=sms` como padrão. A entrada em produção começou pelas três parceiras ([2020-03-16 11:45]).

## Consequências

### Positivas

- A interface permitiu acrescentar canais sem reescrever o job:
  - em julho de 2020, um canal de log para o desenvolvimento (`8e6ba6a`);
  - em 2023, o WhatsApp. Marcos: "entrou como mais uma implementação do `CanalLembrete` [...] quase não mexemos no job". Juliana: "a interface de 2020 se pagou" (`contexto/slack/geral.md`, [2023-09-12 10:05]–[2023-09-12 10:06]).

### Negativas

- Custo por mensagem: "uns centavos" ([2020-03-11 14:15]). Em 2023 o SMS é descrito como "caro por mensagem" (`contexto/slack/geral.md`, [2023-09-12 10:18]).
- Dependência de um provedor externo:
  - em 2024-03-11 a Twilio ficou instável, com timeouts, jobs presos e SMS repetidos ([2024-03-12 09:50]–[2024-03-12 09:52]);
  - telefones sem DDD exigiram correção (`13eb367`).
- O canal é o mesmo para todas as clínicas, e a escolha por clínica ficou de fora ([2020-03-10 10:25]–[2020-03-10 10:27]).

## Emenda

Emendada pela [ADR-015](ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md). O canal único configurado no `.env` deu lugar a uma cadeia, WhatsApp primeiro e SMS como fallback (`16d93d2`). O SMS pela Twilio e a interface `CanalLembrete` continuam vigentes no HEAD.

## Evidências

- **Commits:**
  - `850b301`: interface de canal;
  - `8aad430`: canal de SMS (Twilio);
  - `ecca671`: configuração no env;
  - `4c4d6a8`: testes dos canais;
  - `8e6ba6a`: canal de log.
- **Arquivos:**
  - `app/Lembretes/CanalLembrete.php`;
  - `app/Lembretes/Canais/SmsTwilio.php`;
  - `app/Lembretes/Canais/EmailCanal.php` (removido em `5b4aca3`);
  - `config/lembretes.php`.
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2020-03-10 10:02] a [2020-03-16 11:45], [2024-03-12 09:50]);
  - `contexto/slack/geral.md` ([2023-09-12 10:05], [2023-09-12 10:18]).
