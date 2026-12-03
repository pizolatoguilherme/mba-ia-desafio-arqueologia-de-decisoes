# ADR-014: Schema único com `tenant_id` e escopo global na aplicação

- **Status:** Accepted
- **Data:** 2022-05-20
- **supersedes:** [ADR-004: Isolamento das clínicas por schema no PostgreSQL](ADR-004-isolamento-por-schema-por-clinica.md)
- **depends on:** [ADR-013: Criptografia em nível de campo para CPF e notas clínicas](ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md)
- **relates to:** [ADR-009: Autenticação da API do app com tokens opacos do Laravel Sanctum](ADR-009-autenticacao-da-api-com-sanctum.md)

## Contexto e problema

Em 2022-04-12, o deploy da release 2.14 travou. O `tenants:migrate` levou cerca de 5h30 para passar pelos 380 schemas, e as clínicas ficaram com erro 500 até o schema delas ser migrado. O postmortem abriu a ação "Avaliar o modelo de multi-tenancy" (`docs/postmortems/2022-04-12-deploy-travado.md`).

A reunião de 2022-05-20 tratou dois problemas que qualquer opção precisava resolver:

1. o tempo de migration cresce com o número de clínicas: 380 na época, com previsão de passar de 600 até o fim de 2023;
2. o deploy tem um estado misto.

Fonte: `contexto/atas/2022-05-20-reuniao-tenancy.md`, "Contexto".

## Fatores de decisão

- A migration deve rodar uma vez só, independentemente do número de clínicas.
- O deploy não pode ter estado misto entre clínicas.
- Não pode haver risco de uma requisição enxergar dados de outra clínica, inclusive com conexões reaproveitadas.
- O time precisa dominar a solução para operá-la em produção.

## Opções consideradas

1. **(a) Manter um schema por clínica e rodar as migrations em paralelo.** O protótipo da Juliana reduziria 5h30 para cerca de 50 minutos. Descartada porque "só reduz o tempo; não muda a natureza do problema": o tempo continua crescendo, o estado misto continua, e o paralelismo é limitado pela carga do banco.
2. **(b) Um banco por clínica.** Descartada porque piora a migração e complica custo e conexões. O limite de conexões do RDS já preocupava.
3. **(c) Schema único com Row Level Security do PostgreSQL.** Descartada por dois motivos:
   - conflita com o pool de conexões, já que uma requisição pode herdar a variável de sessão da anterior;
   - ninguém do time domina RLS.

   Rafael registrou que a ideia "pode ser revisitada se o time ganhar experiência".
4. **(d) Schema único com `tenant_id` em todas as tabelas da clínica, escopo global nos models e middleware que identifica a clínica.** Escolhida.

## Decisão

Opção (d), com quatro partes:

- a trait `BelongsToTenant` aplica um escopo global que filtra por `tenant_id` e preenche o campo na criação;
- um middleware identifica a clínica do usuário logado ou do token da API;
- os jobs carregam o tenant;
- o `tenants:migrate` deixa de existir e volta a ser o `php artisan migrate` normal (ata, opção d).

**Condição:** a unificação só começa depois que a criptografia de campos pedida pela DPO estiver em produção e os dados existentes estiverem convertidos ([ADR-013](ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md); ata, "Condição para a migração").

Execução, em ordem:

1. Commits de preparação:
   - `396964c`: escopo global;
   - `e75b0d0`: middleware `IdentificarTenant`;
   - `08fab1a`: `tenant_id` nas tabelas;
   - `f60eb60`: cópia dos dados dos schemas;
   - `f61f605`: testes de isolamento.
2. Janela de sábado concluída em [2022-06-27 09:10].
3. Remoção do schema por clínica em `827b1b7` (2022-06-28).
4. Na API, o tenant passa a ser identificado pelo dono do token (`9356b12`; [ADR-009](ADR-009-autenticacao-da-api-com-sanctum.md)).

## Divergência entre fontes sobre o motivo

- **Ata de 2022-05-20:** o motivo é o deploy, ou seja, a migration única e o fim do estado misto. A economia de RDS aparece como "efeito colateral bem-vindo" e "**Não foi motivo da escolha**". Rafael "pediu para não vender a mudança internamente como economia, porque o motivo é o deploy".
- **`contexto/slack/geral.md`, [2023-10-17 15:00]–[2023-10-17 15:05]:** Helena, montando a apresentação para o conselho, escreve que "a unificação do banco foi pra economizar no RDS". Thiago responde "sim, a conta caiu bastante depois disso".

**Fonte adotada: a ata.** Quatro motivos:

1. Ela foi escrita no dia da decisão, por um participante (Marcos), e trata a economia de forma explícita para descartá-la como motivo.
2. A reunião existiu para cumprir uma ação do postmortem do deploy, o que confirma a origem do problema.
3. A mensagem do `#geral` é de 17 meses depois. Helena não está na lista de participantes da reunião.
4. A resposta do Thiago confirma o efeito (a conta caiu), que a própria ata previa, e não o motivo.

## Consequências

### Positivas

- A migration roda uma vez, para todas as clínicas, e o deploy deixa de ter estado misto: "ou a tabela tem a coluna nova para todo mundo, ou não tem para ninguém" (ata, opção d).
- Menos conexões e menos metadados, e provavelmente uma instância de RDS menor (ata). A conta de infraestrutura caiu depois da mudança ([2023-10-17 15:04]). Esse foi um efeito, não o motivo.

### Negativas

- Uma consulta que fuja do escopo global (SQL cru, `DB::table`, `withoutGlobalScopes`) pode trazer dados de outra clínica. As mitigações combinadas foram duas:
  - testes de isolamento entre clínicas (`f61f605`; depois `e5cb391`);
  - revisão obrigatória desses usos (ata, "Riscos discutidos").
- A separação física deixa de existir, e o peso dos dados sensíveis em texto claro aumenta. Por isso a dependência da [ADR-013](ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md).
- A reescrita do `lembretes:enfileirar` na unificação introduziu a comparação de horário em UTC, que fez os lembretes saírem 3 horas adiantados até o hotfix de 2022-11-08 (`contexto/slack/geral.md`, [2022-11-08 21:52]–[2022-11-08 21:56]; `81c9949`).

## Evidências

- **Commits:** `396964c`, `e75b0d0`, `08fab1a`, `f60eb60`, `f61f605`, `827b1b7`, `9356b12`, `d7a7363`.
- **Arquivos:**
  - `app/Tenancy/BelongsToTenant.php`;
  - `app/Tenancy/TenantScope.php`;
  - `app/Http/Middleware/IdentificarTenant.php`;
  - `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`;
  - `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`.
- **Rastros:**
  - `contexto/atas/2022-05-20-reuniao-tenancy.md`;
  - `docs/postmortems/2022-04-12-deploy-travado.md`;
  - `contexto/emails/2022-05-03-dpo-criptografia.md`;
  - `contexto/slack/arquitetura.md` ([2022-05-20 12:30], [2022-06-27 09:10]);
  - `contexto/slack/geral.md` ([2022-11-08 21:52], [2023-10-17 15:00]–[2023-10-17 15:05]).
