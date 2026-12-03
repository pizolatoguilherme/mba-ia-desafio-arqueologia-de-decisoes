# ADR-010: Migração da produção da VPS para a AWS, com serviços gerenciados

- **Status:** Accepted
- **Data:** 2021-06-07
- **supersedes:** [ADR-003: Hospedagem de toda a produção numa única VPS](ADR-003-hospedagem-em-vps-unica.md)

## Contexto e problema

Até 2021, toda a produção rodava numa única VPS ([ADR-003](ADR-003-hospedagem-em-vps-unica.md)). Em 2020, o Slack registra limites desse arranjo:

- o SMTP da VPS ficava lento à tarde ([2020-02-11 09:22]);
- o PostgreSQL ficava "apertado na VPS de tarde" ([2020-02-12 10:15]);
- o disco chegou a 85% ([2020-05-06 14:20]);
- o SQS foi descartado por não estarem na AWS: "se um dia a gente for pra lá a gente revê" ([2020-02-12 10:19]).

Em 2021-06-07, Rafael registra no `#arquitetura`: "a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30" (`contexto/slack/arquitetura.md`, [2021-06-07 09:35]).

**Needs Input:** o material exportado não traz a discussão que levou à migração. Faltam três informações:

- o motivo da decisão. Os problemas da VPS acima são contexto e não aparecem associados à decisão em nenhuma fonte;
- quem decidiu e quando;
- se houve meta de custo ou de disponibilidade.

O `contexto/LEIA-ME.md` avisa que há decisões que "aparecem só depois de tomadas, sem a discussão que levou até elas".

## Fatores de decisão

**Needs Input:** nenhum fator está registrado nas fontes.

## Opções consideradas

1. **AWS com banco e Redis gerenciados (RDS e ElastiCache) e a aplicação e o worker em contêineres.**
2. **Continuar na VPS.** É o estado anterior, abandonado.

**Needs Input:** não há registro de outras opções avaliadas, como outro provedor de nuvem ou uma VPS maior.

## Decisão

A produção passa a rodar na AWS:

- PostgreSQL gerenciado (RDS), em uma instância;
- Redis gerenciado (ElastiCache), para filas e sessões;
- a aplicação Laravel e o worker em contêineres.

Em 2022 o postmortem descreve duas instâncias da aplicação atrás de um balanceador, um contêiner de worker e o Sentry (`docs/postmortems/2022-04-12-deploy-travado.md`, "Contexto da infraestrutura").

Mudanças no repositório ligadas à migração:

- `69b2887` (2021-05-11) prepara a aplicação para rodar atrás do balanceador: `TrustProxies` confia no proxy e o log vai para `stderr`;
- `cad4e26` (2021-06-08) remove o script de deploy da VPS e o crontab;
- `d93c79b` (2021-06-15) coloca o scheduler num contêiner próprio, rodando `schedule:work` no lugar do cron do servidor.

**Sobre a data:** a ADR usa 2021-06-07, a primeira fonte que afirma a migração. A data em que ela foi decidida é Needs Input.

## Consequências

### Positivas

- Passou a ser possível ter mais de uma instância da aplicação atrás do balanceador. "Subi ontem no fim do dia a segunda instância da aplicação atrás do balanceador" ([2021-08-10 09:12]).
- Com o S3 e o ElastiCache disponíveis, os anexos e as sessões saíram do disco local das instâncias ([ADR-011](ADR-011-anexos-no-s3-com-url-pre-assinada.md), [ADR-012](ADR-012-sessoes-no-redis.md)).
- O banco gerenciado tem criptografia de disco ativa (`contexto/emails/2022-05-03-dpo-criptografia.md`, item 2).

### Negativas

- O estado local das instâncias quebrou com duas instâncias. Anexos davam 404, e usuários eram deslogados. A segunda instância teve de ser retirada até a correção ([2021-08-10 10:40]–[2021-08-10 10:51]).
- O limite de conexões do RDS virou preocupação (`contexto/atas/2022-05-20-reuniao-tenancy.md`, opção b).
- Manutenções do provedor geram janelas de indisponibilidade, por exemplo a atualização do RDS com cerca de 10 minutos fora ([2024-02-07 09:40]).

## Evidências

- **Commits:**
  - `69b2887`: configuração para rodar atrás do load balancer;
  - `cad4e26`: remove o script de deploy da VPS;
  - `d93c79b`: scheduler em contêiner próprio.
- **Arquivos:**
  - `app/Http/Middleware/TrustProxies.php`;
  - `scripts/deploy.sh` (removido em `cad4e26`);
  - `docker-compose.yml`;
  - `.env.example`.
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2020-02-12 10:19], [2021-06-07 09:35], [2021-08-10 09:12]–[2021-08-10 10:51], [2024-02-07 09:40]);
  - `docs/postmortems/2022-04-12-deploy-travado.md` ("Contexto da infraestrutura");
  - `contexto/emails/2022-05-03-dpo-criptografia.md`;
  - `contexto/LEIA-ME.md`.
