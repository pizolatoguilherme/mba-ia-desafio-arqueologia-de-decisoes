# ADR-009: Autenticação da API do app com tokens opacos do Laravel Sanctum

- **Status:** Accepted
- **Data:** 2021-02-17
- **depends on:** [ADR-008: API REST versionada na URL, dentro do monólito](ADR-008-api-rest-versionada-na-url.md)
- **relates to:** [ADR-014: Schema único com tenant_id e escopo global na aplicação](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)

## Contexto e problema

A API do app do paciente ([ADR-008](ADR-008-api-rest-versionada-na-url.md)) precisava autenticar pacientes. Juliana levantou o caso que guiou a escolha: "paciente perde o celular, clínica bloqueia o paciente, como derruba o token?" (`contexto/slack/arquitetura.md`, [2021-02-17 10:24]).

O problema era como autenticar o app de forma que o acesso pudesse ser revogado.

## Fatores de decisão

- O token precisa poder ser revogado, por exemplo quando o paciente perde o celular ou a clínica o bloqueia ([2021-02-17 10:24]).
- Não reinventar sessão em cima de outro mecanismo ([2021-02-17 10:27]).
- Menos dependências de terceiros: o Sanctum "é oficial do laravel" ([2021-02-17 10:28]).

## Opções consideradas

1. **JWT com tymon/jwt-auth.** Proposta da Beatriz, que já usava em outro emprego ([2021-02-17 10:20]). Por ser stateless, é difícil de revogar. As saídas sugeridas foram uma blacklist no cache ou um token curto com refresh, e Rafael respondeu: "aí a gente reinventa sessão em cima de jwt" ([2021-02-17 10:24]–[2021-02-17 10:27]).
2. **Laravel Sanctum com token opaco guardado no banco.** "Revogar é apagar a linha" ([2021-02-17 10:27]).

## Decisão

Opção 2: "Sanctum com um token por dispositivo" ([2021-02-17 10:30]).

O pacote foi instalado em `4381c6b`, e o login do paciente por token entrou em `e75f608`. No HEAD:

- POST /api/v1/auth/token recebe e-mail, senha, slug da clínica e nome do dispositivo;
- devolve um token Bearer criado com `createToken` (`app/Http/Controllers/Api/V1/AuthController.php`);
- as demais rotas usam `auth:sanctum` (`routes/api.php`).

Em 2021, com o schema por clínica ([ADR-004](ADR-004-isolamento-por-schema-por-clinica.md)), a tabela de tokens ficava no schema da clínica. O app mandava o slug no login e no header `X-Clinica`, para o middleware ajustar o `search_path` antes do Sanctum ([2021-02-18 15:12]–[2021-02-18 15:20]; `e75f608`). Com a unificação ([ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)), a clínica passou a ser identificada pelo dono do token, e o header deixou de ser usado (`9356b12`).

## Consequências

### Positivas

- Revogar um token é apagar uma linha de `personal_access_tokens` ([2021-02-17 10:27]).
- Uma dependência de terceiros a menos ([2021-02-17 10:28]).
- Cada dispositivo tem o próprio token: o `createToken` recebe o nome do dispositivo.

### Negativas

- O login depende de o app informar a clínica (campo `clinica` no `AuthController`). Até 2022 dependia também do header `X-Clinica` em todas as requisições ([2021-02-18 15:20]).
- Validar um token exige o banco, onde os tokens ficam guardados. Na época do schema por clínica, isso amarrou a autenticação à escolha do schema ([2021-02-18 15:12]–[2021-02-18 15:20]).

## Evidências

- **Commits:**
  - `4381c6b`: instala o Sanctum;
  - `e75f608`: login do paciente por token;
  - `9356b12`: tenant identificado pelo dono do token.
- **Arquivos:**
  - `config/sanctum.php`;
  - `app/Http/Controllers/Api/V1/AuthController.php`;
  - `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`;
  - `routes/api.php`.
- **Rastros:** `contexto/slack/arquitetura.md` ([2021-02-17 10:20]–[2021-02-17 10:30], [2021-02-18 15:12]–[2021-02-18 15:20]).
