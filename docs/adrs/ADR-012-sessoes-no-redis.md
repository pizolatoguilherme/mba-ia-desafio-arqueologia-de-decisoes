# ADR-012: Sessões do painel no Redis

- **Status:** Accepted
- **Data:** 2021-08-10
- **depends on:** [ADR-010: Migração da produção da VPS para a AWS](ADR-010-migracao-da-vps-para-a-aws.md)
- **relates to:** [ADR-011: Anexos no S3, com download por URL pré-assinada](ADR-011-anexos-no-s3-com-url-pre-assinada.md)

## Contexto e problema

A sessão do painel era a padrão do Laravel, em arquivo, guardada em `storage/framework/sessions` (`docs/ARQUITETURA.md`, "Autenticação").

Com a segunda instância atrás do balanceador, usuários passaram a ser deslogados "do nada". Juliana: "sessão também tá em arquivo, storage/framework/sessions. trocou de instância, perdeu a sessão" (`contexto/slack/arquitetura.md`, [2021-08-10 10:46]–[2021-08-10 10:47]).

O problema era manter a sessão do usuário quando uma requisição cai em outra instância.

## Fatores de decisão

- A sessão precisa valer em qualquer instância ([2021-08-10 10:47]).
- Aproveitar o que já existe: "a sessão vai pro Redis, que a gente já tem no ElastiCache" ([2021-08-10 11:06]).

## Opções consideradas

1. **Manter a sessão em arquivo com uma única instância.** Foi o estado provisório depois de tirar a segunda instância ([2021-08-10 10:50]–[2021-08-10 10:51]).
2. **Sessão no Redis (ElastiCache), usando a conexão que já existia.** Escolhida ([2021-08-10 11:06], [2021-08-10 11:13]).

**Needs Input:** as fontes não registram outras alternativas consideradas, como sessão no banco ou afinidade de sessão no balanceador.

## Decisão

Opção 2, decidida "no mesmo movimento" dos anexos no S3 ([ADR-011](ADR-011-anexos-no-s3-com-url-pre-assinada.md)). Rafael: "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe" ([2021-08-10 11:13]).

O commit `4e96d46` (2021-08-17) muda o driver de sessão e também o de cache para `redis`. No HEAD, `config/session.php` e `config/cache.php` têm `redis` como padrão, e o `.env.example` tem `SESSION_DRIVER=redis` e `CACHE_DRIVER=redis`.

## Consequências

### Positivas

- As duas instâncias voltaram ao balanceador. Os testes alternando de instância passaram ([2021-08-18 08:50]–[2021-08-18 10:02]).
- Nenhum serviço novo: o ElastiCache já existia para as filas ([2021-08-10 11:06]; [ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)).

### Negativas

- O Redis passou a concentrar filas, cache e sessões. O postmortem de 2022 o descreve como "Redis gerenciado (ElastiCache) para fila e sessões", e o README do repositório antes do enunciado diz "filas, cache e sessão" (`dafd64b`).

  **Needs Input:** as fontes não registram se isso foi avaliado como risco de disponibilidade.

## Evidências

- **Commits:** `4e96d46` (sessões no Redis).
- **Arquivos:** `config/session.php`, `config/cache.php`, `.env.example`.
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2021-08-10 10:46]–[2021-08-10 11:13], [2021-08-18 08:50]);
  - `docs/ARQUITETURA.md` ("Autenticação");
  - `docs/postmortems/2022-04-12-deploy-travado.md` ("Contexto da infraestrutura").
