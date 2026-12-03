# ADR-003: Hospedagem de toda a produção numa única VPS

- **Status:** Superseded
- **Data:** 2019-04-02
- **superseded by:** [ADR-010: Migração da produção da VPS para a AWS](ADR-010-migracao-da-vps-para-a-aws.md)

## Contexto e problema

O MVP precisava de um ambiente de produção até o começo de julho de 2019. O kickoff registra, em "Outros pontos de stack": "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups". Também registra: "Envio de e-mail: SMTP do provedor da VPS por enquanto" (`contexto/atas/2019-04-02-kickoff-tecnico.md`, seção 2).

**Needs Input:** as fontes não dizem por que a escolha foi uma VPS. Falta saber com o Rafael Lima (ex-CTO) se o motivo foi custo, familiaridade ou o tamanho do MVP.

## Fatores de decisão

- O CTO assumiria pessoalmente o servidor e os backups (ata, seções 2 e 4).

**Needs Input:** nenhum outro fator está registrado.

## Opções consideradas

1. **Uma única VPS com tudo: nginx, PHP-FPM, PostgreSQL e cron.**

**Needs Input:** as fontes não registram alternativas avaliadas em 2019, como nuvem gerenciada ou mais de um servidor. A AWS só aparece em 2020, como algo a rever "se um dia a gente for pra lá" (`contexto/slack/arquitetura.md`, [2020-02-12 10:19]).

## Decisão

Toda a produção numa única VPS. O `docs/ARQUITETURA.md` (julho de 2019) descreve: "Produção roda numa única VPS: nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor, com backup diário do banco feito pelo provedor". O deploy era feito por `scripts/deploy.sh`, e o cron do servidor ficava em `scripts/crontab` (commit `48fa4b5`, 2019-06-25).

## Consequências

### Positivas

- Um único servidor, operado pelo próprio CTO, sustentou o MVP no prazo (`contexto/slack/arquitetura.md`, [2019-07-01 09:00]).
- O e-mail dos lembretes saiu pelo SMTP do próprio provedor, sem contratar outro serviço (ata, seção 2).

### Negativas

- Todos os componentes disputavam os mesmos recursos:
  - "o smtp da VPS fica lento de tarde" ([2020-02-11 09:22]);
  - "o Postgres, que já fica apertado na VPS de tarde" ([2020-02-12 10:15]).
- A operação era manual e pessoal. O disco chegou a 85% por dumps antigos de backup ([2020-05-06 14:20] a [2020-05-11 09:10]).
- Fora da AWS, o SQS foi descartado na escolha da fila: "não vou abrir conta na aws só pra ter fila" ([2020-02-12 10:19]; [ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)).

## Substituição

Substituída pela [ADR-010](ADR-010-migracao-da-vps-para-a-aws.md). A migração para a AWS terminou em junho de 2021: "a VPS desliga dia 30" ([2021-06-07 09:35]). O script de deploy da VPS foi removido em `cad4e26` (2021-06-08).

## Evidências

- **Commits:** `48fa4b5` (script de deploy na VPS), `e4cf1d5` (o deploy passa a reiniciar o worker), `cad4e26` (remoção do script).
- **Arquivos:** `scripts/deploy.sh`, `scripts/crontab`, `scripts/supervisor/horalis-worker.conf`. Todos foram removidos em `cad4e26` e existem no histórico da main.
- **Rastros:**
  - `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2);
  - `docs/ARQUITETURA.md` ("Infraestrutura");
  - `contexto/slack/arquitetura.md` ([2020-02-11 09:22], [2020-02-12 10:15], [2020-02-12 10:19], [2020-05-06 14:20], [2021-06-07 09:35]).
