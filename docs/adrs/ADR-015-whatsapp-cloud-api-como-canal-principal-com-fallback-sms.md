# ADR-015: WhatsApp pela Cloud API da Meta como canal principal dos lembretes, com fallback para SMS

- **Status:** Accepted
- **Data:** 2023-09-12
- **amends:** [ADR-007: SMS pela Twilio como canal dos lembretes, por trás de uma interface de canal](ADR-007-sms-twilio-como-canal-dos-lembretes.md)

## Contexto e problema

Desde 2020 as clínicas pediam WhatsApp. Na época, ele ficou de fora por ser "bem burocrático" ([ADR-007](ADR-007-sms-twilio-como-canal-dos-lembretes.md); `contexto/slack/arquitetura.md`, [2020-03-10 10:06]–[2020-03-10 10:10]). O lembrete saía por SMS, num canal único para todas as clínicas.

Em julho e agosto de 2023, um piloto em 40 clínicas mediu a queda das faltas de 18% para 11% (`contexto/slack/geral.md`, [2023-09-12 10:02]).

O problema era como incluir o WhatsApp sem perder o alcance do SMS e sem acrescentar intermediários.

## Fatores de decisão

- Reduzir as faltas. O SMS "é o 18% do piloto" ([2023-09-12 10:18]).
- Custo: o SMS "é caro por mensagem" ([2023-09-12 10:18]). Um BSP cobraria por mensagem em cima do que a Meta já cobra ([2023-09-12 10:24]).
- Privacidade: com um BSP, haveria "mais um intermediário guardando dado de paciente" ([2023-09-12 10:24]).
- O WhatsApp só pode ir para pacientes com aceite registrado ([2023-09-12 10:01]).

## Opções consideradas

1. **Ficar só no SMS.** Descartada: o SMS corresponde aos 18% de faltas do piloto, é caro e o paciente lê muito menos do que o WhatsApp ([2023-09-12 10:15]–[2023-09-12 10:18]).
2. **WhatsApp por um BSP (provedor de soluções de negócio).** Dois foram avaliados. Descartados porque cobram por mensagem em cima da Meta e seriam mais um intermediário com dados de paciente ([2023-09-12 10:24]).
3. **WhatsApp direto na Cloud API da Meta.** Escolhida: "template aprovado no gerenciador da Meta e uma chamada HTTP por lembrete" ([2023-09-12 10:25]).

## Decisão

Opção 3, anunciada por Rafael em [2023-09-12 10:00]–[2023-09-12 10:01]:

- o WhatsApp é o canal principal dos lembretes em todas as clínicas, e o SMS fica de fallback;
- o WhatsApp só vai para pacientes com `aceita_whatsapp` marcado;
- sem aceite, ou se a mensagem falhar, sai SMS como antes.

A implementação é mais uma implementação de `CanalLembrete` ([2023-09-12 10:05]):

- `WhatsAppCloud` (`174d1ba`);
- o aceite no cadastro do paciente (`e1dc55f`);
- uma cadeia `CanalComFallback`, montada pela `FabricaDeCanais` a partir de `config('lembretes.canais') = ['whatsapp', 'sms']` (`16d93d2`).

Essa decisão emenda a [ADR-007](ADR-007-sms-twilio-como-canal-dos-lembretes.md): o canal único configurado no `.env` (`LEMBRETES_CANAL`) dá lugar à cadeia, e o SMS pela Twilio permanece como segundo canal.

## Consequências

### Positivas

- Nas clínicas do piloto, as faltas caíram de 18% para 11% ([2023-09-12 10:02]).
- O job quase não mudou: a cadeia é mais uma implementação de `CanalLembrete` ([2023-09-12 10:05]).
- Não há intermediário entre a Horalis e a Meta guardando dados de paciente ([2023-09-12 10:24]).

### Negativas

- Os lembretes passam a depender de dois provedores externos: a Meta, com template aprovado no gerenciador, e a Twilio no fallback. A instabilidade da Twilio em 2024 ainda afetou os lembretes (`contexto/slack/arquitetura.md`, [2024-03-12 09:50]).
- O aceite fica no cadastro do painel e, na época, ainda não existia no app ([2023-09-12 10:09]).
- O canal de e-mail ficou fora da cadeia e foi removido do código em `5b4aca3` (2023-12-05).

## Evidências

- **Commits:**
  - `174d1ba`: canal de WhatsApp pela Cloud API;
  - `e1dc55f`: opt-in de WhatsApp;
  - `16d93d2`: WhatsApp como canal principal com fallback;
  - `0e38e8f`: testes do fallback.
- **Arquivos:**
  - `app/Lembretes/Canais/WhatsAppCloud.php`;
  - `app/Lembretes/CanalComFallback.php`;
  - `app/Lembretes/FabricaDeCanais.php`;
  - `config/lembretes.php`;
  - `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`.
- **Rastros:**
  - `contexto/slack/geral.md` ([2023-09-12 10:00]–[2023-09-12 10:32]);
  - `contexto/slack/arquitetura.md` ([2020-03-10 10:06]–[2020-03-10 10:22], [2024-03-12 09:50]).
