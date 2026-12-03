# ADR-002: PostgreSQL como banco de dados

- **Status:** Accepted
- **Data:** 2019-04-01

## Contexto e problema

O MVP de 2019 precisava de um banco relacional para agenda, pacientes e agendamentos ([ADR-001](ADR-001-monolito-laravel-com-blade.md)). No primeiro commit do repositório, `c5c258b` (2019-04-01), o `.env.example` já vem com `DB_CONNECTION=pgsql`. No kickoff do dia seguinte, a ata lista em "Outros pontos de stack": "Banco: Postgres (o Rafael já deixou configurado)" (`contexto/atas/2019-04-02-kickoff-tecnico.md`, seção 2).

**Needs Input:** as fontes não registram por que o PostgreSQL foi escolhido. A ata só diz que ele já estava configurado. Falta saber com o Rafael Lima (ex-CTO) qual foi o motivo da escolha e se ela foi discutida com alguém.

## Fatores de decisão

**Needs Input:** nenhum fator está registrado. O único fato disponível é que o CTO configurou o banco antes da reunião de kickoff.

## Opções consideradas

1. **PostgreSQL.** É a opção configurada em `c5c258b`.

**Needs Input:** as fontes não registram nenhuma alternativa considerada, como outro banco relacional ou um serviço gerenciado. Falta saber se houve comparação.

## Decisão

PostgreSQL como único banco da aplicação. A escolha segue vigente no HEAD:

- `DB_CONNECTION=pgsql` no `.env.example`;
- serviço `postgres` no `docker-compose.yml`, com a imagem `postgres:16.15-alpine`;
- extensão `pdo_pgsql` no `docker/Dockerfile`.

Desde a migração para a AWS, a produção usa PostgreSQL gerenciado no RDS (`docs/postmortems/2022-04-12-deploy-travado.md`, "Contexto da infraestrutura"; [ADR-010](ADR-010-migracao-da-vps-para-a-aws.md)).

**Sobre a data:** o único commit que implementa a escolha é `c5c258b`, de 2019-04-01. A ata de 2019-04-02 confirma que o banco "já" estava configurado, então a data é a do commit.

## Consequências

### Positivas

- O isolamento por clínica de 2019 se apoiou nos schemas do PostgreSQL e na troca de `search_path` por requisição ([ADR-004](ADR-004-isolamento-por-schema-por-clinica.md); `docs/ARQUITETURA.md`, "Banco de dados e clínicas").
- Na migração para a AWS houve um equivalente gerenciado (RDS), e a aplicação não precisou trocar de banco ([ADR-010](ADR-010-migracao-da-vps-para-a-aws.md)).

### Negativas

- O banco foi gargalo em dois momentos registrados:
  - na VPS, em 2020: "o Postgres, que já fica apertado na VPS de tarde" (`contexto/slack/arquitetura.md`, [2020-02-12 10:15]);
  - no RDS, em 2022: "o limite de conexões do RDS já é uma preocupação hoje" (`contexto/atas/2022-05-20-reuniao-tenancy.md`, opção b).
- O PostgreSQL roda em UTC, enquanto os agendamentos são gravados no horário local. Comparar com o `now()` do banco fez os lembretes saírem 3 horas adiantados (`contexto/slack/geral.md`, [2022-11-08 21:53]; correção em `81c9949`).
- O banco exige atualizações de versão periódicas:
  - 13 (`ea99585`);
  - 15 (`3962b4f`);
  - 16 (`c83bd4a`);
  - atualização do RDS com indisponibilidade de cerca de 10 minutos (`contexto/slack/arquitetura.md`, [2024-02-07 09:40]).

## Evidências

- **Commits:** `c5c258b` (projeto inicial com `pgsql`), `ea99585`, `3962b4f`, `c83bd4a`.
- **Arquivos:** `.env.example`, `config/database.php`, `docker-compose.yml`, `docker/Dockerfile`.
- **Rastros:**
  - `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2);
  - `docs/ARQUITETURA.md` ("Banco de dados e clínicas");
  - `contexto/slack/arquitetura.md` ([2020-02-12 10:15], [2024-02-07 09:40]);
  - `contexto/atas/2022-05-20-reuniao-tenancy.md`.
