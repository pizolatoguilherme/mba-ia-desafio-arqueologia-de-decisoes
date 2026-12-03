# ADR-005: Envio síncrono dos lembretes por um comando agendado no cron

- **Status:** Superseded
- **Data:** 2019-06-03
- **superseded by:** [ADR-006: Fila no Redis com worker dedicado para os lembretes](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)

## Contexto e problema

O escopo do MVP incluía o "lembrete do atendimento para o paciente por e-mail". Para o envio, o kickoff registrou só: "Lembretes: comando agendado no cron (detalhes com a Juliana)" (`contexto/atas/2019-04-02-kickoff-tecnico.md`, seções 1 e 2). Em junho de 2019 o sistema atendia três clínicas.

O problema era como o comando entregaria os e-mails.

## Fatores de decisão

- Volume pequeno: "por enquanto síncrono mesmo, são 3 clínicas" (Rafael, `contexto/slack/arquitetura.md`, [2019-06-03 15:42]).

## Opções consideradas

1. **Enviar cada e-mail na hora, dentro do próprio comando agendado.**

**Needs Input:** as fontes não registram alternativas avaliadas em 2019, como uma fila. A expressão "por enquanto" mostra que a solução era vista como provisória. Falta saber se houve outra opção na mesa e em que volume ela seria revista.

## Decisão

Opção 1. O comando `php artisan lembretes:enviar`:

- é agendado no `app/Console/Kernel.php` para rodar a cada 10 minutos, com o cron do servidor chamando `schedule:run` a cada minuto;
- passa por todas as clínicas;
- busca os agendamentos das próximas 24 horas ainda sem lembrete;
- envia o e-mail na hora, de forma síncrona, pelo SMTP do `.env`;
- grava `lembrete_enviado_em`.

Fontes: `docs/ARQUITETURA.md` ("Lembretes"); commit `2187466`.

**Divergência de autoria, sem efeito sobre o motivo:** a ata atribui os lembretes à Juliana, que anuncia "lembrete por e-mail pronto" em [2019-06-03 15:40] e depois diz "quando eu escrevi isso" ([2020-02-11 09:21]). O commit `2187466`, porém, é do Rafael. A ADR adota o Slack para dizer quem conduziu a solução e o commit para a data e o conteúdo.

## Consequências

### Positivas

- Com três clínicas, o comando rodava em cerca de 20 segundos ([2020-02-11 09:21]).

### Negativas

- O tempo de execução cresceu com o número de clínicas. Em fevereiro de 2020 o comando levou 14 minutos, mais que o intervalo de 10 do cron. A execução seguinte começava antes de a anterior acabar, as duas pegavam os mesmos agendamentos, e pacientes recebiam o lembrete duas ou três vezes ([2020-02-11 09:14] a [2020-02-11 09:16]).
- O envio síncrono abria uma conexão SMTP por e-mail, e o SMTP da VPS ficava lento à tarde ([2020-02-11 09:22]).

## Substituição

Substituída pela [ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md). O comando virou `lembretes:enfileirar` em `d79772d` (2020-02-17).

## Evidências

- **Commits:**
  - `2187466`: lembrete de consulta por e-mail;
  - `4115d91`: não mandar lembrete para agendamento cancelado;
  - `136dc02`: testes do comando;
  - `d79772d`: substituição.
- **Arquivos:**
  - `app/Console/Commands/EnviarLembretes.php` (removido em `d79772d`);
  - `app/Mail/LembreteConsulta.php`;
  - `app/Console/Kernel.php`.
- **Rastros:**
  - `contexto/atas/2019-04-02-kickoff-tecnico.md`;
  - `docs/ARQUITETURA.md` ("Lembretes");
  - `contexto/slack/arquitetura.md` ([2019-06-03 15:40], [2019-06-03 15:42], [2020-02-11 09:14]–[2020-02-11 09:22]).
