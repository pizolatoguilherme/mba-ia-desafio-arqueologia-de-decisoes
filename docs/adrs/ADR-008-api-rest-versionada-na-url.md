# ADR-008: API REST versionada na URL (/api/v1), dentro do monólito

- **Status:** Accepted
- **Data:** 2021-02-17
- **relates to:** [ADR-001: Monólito em PHP com Laravel e telas em Blade](ADR-001-monolito-laravel-com-blade.md)

## Contexto e problema

Em 2021-02-17, Rafael e Beatriz fecharam o escopo do app do paciente: ver horários livres, marcar, ver os agendamentos e cancelar. Até ali, tudo no Horalis era Blade, e o app precisava de uma API (`contexto/slack/arquitetura.md`, [2021-02-17 10:00]–[2021-02-17 10:03]).

O documento de arquitetura de 2019 previa outra coisa. Em "Próximos passos", ele diz: "App do paciente em React Native, consumindo uma API GraphQL" (`docs/ARQUITETURA.md`).

O problema era que estilo de API expor ao app e como evoluir o contrato sem quebrar versões antigas instaladas.

## Fatores de decisão

- Não dá para forçar a atualização de um app de loja: "tem paciente que vai ficar meses com a versão velha instalada", então o contrato não pode quebrar ([2021-02-17 10:10]–[2021-02-17 10:11]).
- A versão precisa ser fácil de enxergar no log e de rotear. No app, ela é só a base URL ([2021-02-17 10:15]).
- Simplicidade ([2021-02-17 10:16]).

## Opções consideradas

1. **REST com a versão na URL (/api/v1/...).** Se o contrato mudar muito, vira /api/v2, e a v1 continua viva (Beatriz, [2021-02-17 10:10]–[2021-02-17 10:11]).
2. **REST com a versão no header.** Marcos achou "mais correto". Descartada porque na URL é mais fácil de ver no log, de rotear e de configurar no app ([2021-02-17 10:13]–[2021-02-17 10:15]).
3. **API GraphQL**, o plano registrado no `docs/ARQUITETURA.md` em 2019.

**Needs Input:** a conversa de 2021 não menciona GraphQL. Falta saber quando e por que o plano de 2019 foi abandonado. Também não há registro de que a API em outro serviço, fora do monólito, tenha sido considerada. Rafael só afirma que "a api mora no mesmo monolito" ([2021-02-17 10:03]).

## Decisão

API REST com a versão na URL, servida pelo próprio monólito em `routes/api.php`. Rafael: "fechado: REST, /api/v1" ([2021-02-17 10:30]). A autenticação é tratada na [ADR-009](ADR-009-autenticacao-da-api-com-sanctum.md).

Os endpoints entraram entre `e75f608` e `4f09b9c`, e a v1 foi para produção em [2021-03-24 10:05]. No HEAD, `routes/api.php` expõe sob o prefixo `v1`:

- POST /auth/token;
- GET /horarios;
- GET /agendamentos;
- POST /agendamentos;
- DELETE /agendamentos/{id}.

## Consequências

### Positivas

- O contrato se manteve estável:
  - no upgrade para o Laravel 10, "a api não mudou nada pra fora" ([2023-07-05 10:04]–[2023-07-05 10:05]);
  - o app 3.0 "continua usando /api/v1, não precisou de v2" ([2023-08-01 14:30]).
- Novas capacidades entraram sem nova versão: paginação (`1cd87ff`), dados do profissional e do serviço (`5da94bb`) e reagendamento (`09c6423`).

### Negativas

- O monólito passou a ter duas interfaces para manter: o painel em Blade e a API.
- No deploy de 2022-04-12, a API caiu junto com o painel: "erro 500 em GET /api/v1/agendamentos e no fluxo de marcação" (`docs/postmortems/2022-04-12-deploy-travado.md`, "Impacto").
- O contrato da v1 é documentado fora do repositório, num workspace do Postman. O link chegou a quebrar ([2021-02-22 11:00]–[2021-02-22 11:32], [2022-01-19 14:00]).

## Evidências

- **Commits:**
  - `e75f608`: login do paciente por token;
  - `c1f87bc`: horários livres;
  - `5d1b376`: agendamentos do paciente;
  - `b267361`: cancelamento;
  - `4f09b9c`: testes da v1;
  - `09c6423`: reagendamento.
- **Arquivos:**
  - `routes/api.php`;
  - `app/Http/Controllers/Api/V1/AgendamentoController.php`;
  - `app/Http/Controllers/Api/V1/HorarioController.php`;
  - `app/Http/Resources/AgendamentoResource.php`.
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2021-02-17 10:00]–[2021-02-17 10:30], [2021-03-24 10:05], [2023-07-05 10:04], [2023-08-01 14:30]);
  - `docs/ARQUITETURA.md` ("Próximos passos");
  - `docs/postmortems/2022-04-12-deploy-travado.md`.
