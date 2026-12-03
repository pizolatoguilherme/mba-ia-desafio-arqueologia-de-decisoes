# ADR-004: Isolamento das clínicas por schema no PostgreSQL

- **Status:** Superseded
- **Data:** 2019-04-02
- **superseded by:** [ADR-014: Schema único com tenant_id e escopo global na aplicação](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)
- **depends on:** [ADR-002: PostgreSQL como banco de dados](ADR-002-postgresql-como-banco-de-dados.md)

## Contexto e problema

A Horalis guarda dados de saúde de pacientes, que a LGPD trata como dados sensíveis. O advogado da empresa, Dr. Otávio, recomendou que os dados de cada clínica ficassem isolados "da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma clínica para outra" (`contexto/atas/2019-04-02-kickoff-tecnico.md`, seção 3).

O problema era como separar os dados das clínicas no mesmo sistema.

## Fatores de decisão

- Proteger dados sensíveis (LGPD), seguindo a orientação jurídica.
- Um erro de programação, como uma consulta sem filtro, não pode mostrar pacientes de outra clínica.

## Opções consideradas

1. **Um schema por clínica (`clinica_<slug>`) no mesmo banco, com as mesmas tabelas.**
2. **Banco único com uma coluna `clinica_id` em cada tabela, filtrada nas consultas.** Descartada "pelo risco de vazamento de dados entre clínicas: basta uma consulta sem o filtro para mostrar dados de outra clínica" (ata, seção 3).

## Decisão

Opção 1, conforme o kickoff. A implementação foi:

- o schema `public` guarda só `tenants` e `users`;
- o middleware `DefinirSchemaTenant` troca o `search_path` da conexão para `clinica_<slug>, public` conforme a clínica do usuário logado (`7a4da6a`);
- as migrations da clínica ficam em `database/migrations/tenant` e rodam em todos os schemas com `php artisan tenants:migrate` (`797ec44`);
- `php artisan tenants:criar` cria a clínica, o schema e o admin (`47031f4`).

O `docs/ARQUITETURA.md` repete o motivo: "O isolamento por schema existe por causa da LGPD [...]. Essa foi a orientação do advogado da empresa".

## Consequências

### Positivas

- Uma consulta esquecida sem filtro não enxerga outra clínica (ata, seção 3; `docs/ARQUITETURA.md`).

### Negativas

- Rafael já observou no kickoff que seria preciso rodar migrations em todos os schemas e criar um schema a cada clínica nova (ata, seção 3).
- O tempo de migration cresceu com o número de clínicas:
  - cerca de 10 minutos com 60 clínicas, em 2020;
  - 5h30 com 380 schemas, em 2022.

  No deploy de 2022-04-12, as clínicas ficaram com erro 500 até o schema delas ser migrado (`docs/postmortems/2022-04-12-deploy-travado.md`, "Causa raiz").
- Todo deploy com migration tinha um estado misto, com parte das clínicas no schema novo e parte no antigo (postmortem; `contexto/atas/2022-05-20-reuniao-tenancy.md`, "Contexto").
- A escolha complicou outras decisões:
  - na fila, "em qual schema essa tabela ficaria" pesou contra o driver `database` (`contexto/slack/arquitetura.md`, [2020-02-12 10:16]);
  - na API, a tabela de tokens ficou no schema da clínica, e o app passou a mandar o slug no login e no header `X-Clinica` ([2021-02-18 15:20]; `e75f608`).

## Substituição

Substituída pela [ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md). O schema por clínica foi removido em `827b1b7` (2022-06-28), depois da janela de migração concluída em [2022-06-27 09:10].

## Evidências

- **Commits:** `3b304c1`, `7a4da6a`, `797ec44`, `47031f4`, `827b1b7` (remoção).
- **Arquivos:**
  - `app/Http/Middleware/DefinirSchemaTenant.php`;
  - `app/Tenancy/GerenciadorSchemas.php`;
  - `app/Console/Commands/TenantsMigrate.php`;
  - `app/Console/Commands/CriarTenant.php`.

  Todos foram removidos em `827b1b7` e existem no histórico da main.
- **Rastros:**
  - `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 3);
  - `docs/ARQUITETURA.md` ("Banco de dados e clínicas");
  - `docs/postmortems/2022-04-12-deploy-travado.md`;
  - `contexto/slack/arquitetura.md` ([2019-05-14 10:07], [2020-02-12 10:16], [2021-02-18 15:20]).
