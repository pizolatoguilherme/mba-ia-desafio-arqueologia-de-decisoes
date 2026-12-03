# HLD: Horalis no estado atual (HEAD)

Este documento retrata a Horalis como ela está no HEAD do repositório. O último commit de código é `989d7cc` (2025-11-18); os commits seguintes, `c6caa5f` e `683762f`, só acrescentam documentação.

Cada afirmação foi conferida no código. Quando um fato vem só dos rastros (`contexto/`, `docs/postmortems/`), a fonte é citada. Quando nenhuma fonte responde, aparece **Needs Input**.

As escolhas com ADR vigente linkam a ADR. O histórico está em [docs/adrs](adrs/README.md).

> O `docs/ARQUITETURA.md` é de julho de 2019 e não descreve mais o sistema. As diferenças estão na seção [11](#11-o-que-o-docsarquiteturamd-de-2019-descreve-e-não-existe-mais).

## 1. Objetivo técnico

A Horalis é um SaaS de agendamento para clínicas, com mais de 900 clínicas ativas em fevereiro de 2025 (`contexto/slack/geral.md`, [2025-02-03 10:00]). O sistema precisa:

- oferecer à equipe da clínica (admin, recepção e profissional) um painel web para:
  - agenda por profissional;
  - cadastro e busca de pacientes;
  - marcação e mudança de status de agendamentos;
  - anexos;
  - lista de espera;
- oferecer ao app do paciente uma API para ver horários livres, marcar, reagendar, listar e cancelar agendamentos;
- enviar lembretes de consulta com até 24 horas de antecedência por WhatsApp e, como fallback, por SMS;
- manter os dados de cada clínica isolados entre clínicas e proteger dados sensíveis de saúde e o CPF, por exigência da LGPD.

## 2. Arquitetura geral

A Horalis é um **monólito Laravel 10 em PHP 8.2** ([ADR-001](adrs/ADR-001-monolito-laravel-com-blade.md)). O mesmo código serve três funções:

1. o painel em Blade e a API REST `/api/v1`, no processo web (PHP-FPM, atrás do nginx);
2. o **worker** de filas (`queue:work`);
3. o **scheduler** (`schedule:work`).

O estado fica fora das instâncias:

- **PostgreSQL**, com os dados de todas as clínicas num schema único com `tenant_id` ([ADR-002](adrs/ADR-002-postgresql-como-banco-de-dados.md), [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md));
- **Redis**, para filas, cache e sessões ([ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md), [ADR-012](adrs/ADR-012-sessoes-no-redis.md));
- **S3**, para os anexos ([ADR-011](adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md)).

Os lembretes saem por serviços externos: a Cloud API do WhatsApp (Meta) e a Twilio, para SMS ([ADR-007](adrs/ADR-007-sms-twilio-como-canal-dos-lembretes.md), [ADR-015](adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md)). Os erros vão para o Sentry.

Os diagramas C4 estão em [docs/c4](c4/):

- [contexto](c4/horalis-c1.puml);
- [containers](c4/horalis-c2.puml);
- [componentes](c4/horalis-c3.puml).

### Containers

| Container | Tecnologia | Papel | No repositório (`docker-compose.yml`) | Em produção |
|---|---|---|---|---|
| Servidor web | nginx 1.27 | Recebe HTTP, entrega `public/` e repassa PHP por FastCGI | serviço `nginx`, porta 8080, gzip ligado (`docker/nginx/default.conf`) | **Needs Input:** as fontes não detalham o servidor web de produção. O postmortem de 2022 cita "duas instâncias da aplicação Laravel atrás de um balanceador" |
| Aplicação web | PHP 8.2-FPM + Laravel 10 | Painel em Blade, API `/api/v1` e health check | serviço `app` (`docker/Dockerfile`) | Instâncias atrás de um balanceador na AWS ([ADR-010](adrs/ADR-010-migracao-da-vps-para-a-aws.md)). Eram duas em 2022, e o número atual é **Needs Input** |
| Worker | mesma imagem, `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | Processa os jobs de lembrete | serviço `worker` | Contêiner de worker na AWS (postmortem de 2022) |
| Scheduler | mesma imagem, `php artisan schedule:work` | Dispara `lembretes:enfileirar` a cada 10 minutos | serviço `scheduler` (`d93c79b`) | **Needs Input:** nenhuma fonte descreve como o scheduler roda em produção depois da saída da VPS |
| Banco de dados | PostgreSQL 16 | Dados de todas as clínicas (schema único) | serviço `postgres`, bancos `horalis` e `horalis_test` | RDS, uma instância ([ADR-010](adrs/ADR-010-migracao-da-vps-para-a-aws.md); postmortem; Slack [2024-02-07 09:40]) |
| Redis | Redis 7.2 | Filas (`notificacoes`, `default`), cache, travas e sessões | serviço `redis` | ElastiCache ([ADR-010](adrs/ADR-010-migracao-da-vps-para-a-aws.md)) |
| Armazenamento de anexos | API do S3 | Arquivos dos anexos, bucket `horalis-anexos` | serviço `s3`, com a imagem adobe/s3mock (`23ac85a`) | Bucket S3 privado, com criptografia e role só com put/get (Slack [2021-08-10 11:08]) |
| App do paciente | aplicativo móvel, fora do repositório | Cliente da API `/api/v1` | n/a | Lojas de aplicativos (Slack [2021-03-24 10:05]). A tecnologia é **Needs Input**: o `docs/ARQUITETURA.md` previa React Native, e nenhuma fonte confirma |

## 3. Componentes do container da aplicação

| Componente | Responsabilidade | Código | ADR |
|---|---|---|---|
| Painel web | Login da equipe, agenda, agendamentos, pacientes, profissionais, lista de espera e anexos | `routes/web.php`, `app/Http/Controllers/*Controller.php`, `resources/views/` | [ADR-001](adrs/ADR-001-monolito-laravel-com-blade.md) |
| API v1 | Token do paciente, horários livres, marcação e reagendamento, listagem e cancelamento | `routes/api.php`, `app/Http/Controllers/Api/V1/`, `app/Http/Resources/AgendamentoResource.php` | [ADR-008](adrs/ADR-008-api-rest-versionada-na-url.md) |
| Autenticação | Sessão do painel (guard `web`, em Redis) e tokens opacos do Sanctum na API (`personal_access_tokens`) | `app/Http/Controllers/Auth/LoginController.php`, `config/auth.php`, `config/sanctum.php` | [ADR-009](adrs/ADR-009-autenticacao-da-api-com-sanctum.md), [ADR-012](adrs/ADR-012-sessoes-no-redis.md) |
| Tenancy | O middleware `tenant` (`IdentificarTenant`) define a clínica a partir do usuário ou paciente autenticado. O `TenantContext` guarda a clínica da requisição. O `BelongsToTenant` e o `TenantScope` filtram e preenchem o `tenant_id` | `app/Http/Middleware/IdentificarTenant.php`, `app/Tenancy/` | [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md) |
| Agenda e disponibilidade | Horários livres por profissional e serviço, considerando disponibilidades, bloqueios, feriados e agendamentos ativos, mais detecção de conflito | `app/Agenda/Disponibilidade.php`, `config/feriados.php` | n/a |
| Criptografia | Cast `encrypted` em `pacientes.cpf` e `agendamentos.notas_clinicas`, e HMAC-SHA256 do CPF para a busca | `app/Criptografia/HashCpf.php`, `app/Models/Paciente.php`, `app/Models/Agendamento.php` | [ADR-013](adrs/ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md) |
| Anexos | Grava no disco `s3` e gera URL temporária de 10 minutos | `app/Anexos/ArmazenamentoAnexos.php`, `app/Http/Controllers/AnexoController.php` | [ADR-011](adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md) |
| Lembretes | O comando `lembretes:enfileirar` seleciona e despacha os lembretes. O job `EnviarLembreteAgendamento` envia. A `FabricaDeCanais` monta a cadeia `CanalComFallback` (WhatsApp e depois SMS), e o `LogCanal` substitui os canais com o driver `log` | `app/Console/Commands/EnfileirarLembretes.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Lembretes/`, `config/lembretes.php` | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md), [ADR-007](adrs/ADR-007-sms-twilio-como-canal-dos-lembretes.md), [ADR-015](adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md) |
| Eventos de agendamento | O `AgendamentoStatusAlterado` dispara o `RegistrarMudancaDeStatus` (log) e o `AvisarListaEspera` (marca `avisado_em`) | `app/Events/`, `app/Listeners/`, `app/Providers/EventServiceProvider.php` | n/a |
| Comandos operacionais | `relatorios:faltas {clinica} --mes=` e `pacientes:criptografar` | `app/Console/Commands/RelatorioFaltas.php`, `app/Console/Commands/CriptografarDadosPacientes.php` | n/a |

## 4. Fluxos de requisição

### 4.1 Painel (equipe da clínica)

1. O navegador chama o nginx, que repassa por FastCGI ao PHP-FPM (`fastcgi_pass app:9000`).
2. O grupo de middlewares `web` lê a sessão no Redis e valida o CSRF.
3. O middleware `auth` exige o usuário logado.
4. O `tenant` (`IdentificarTenant`) carrega a clínica do usuário (`users.tenant_id`) e a guarda no `TenantContext`.
5. O controller consulta os models Eloquent. O `TenantScope` acrescenta `where tenant_id = ?` a toda consulta de model com `BelongsToTenant`, e o `creating` preenche o `tenant_id`.
6. A view Blade é renderizada no servidor.

Exemplo: a busca por CPF calcula o HMAC do CPF digitado e procura por `cpf_hash` (`PacienteController::busca`).

### 4.2 API do app do paciente

1. `POST /api/v1/auth/token` recebe `{email, senha, clinica, dispositivo}`.
2. A clínica é localizada pelo slug e posta no contexto. O paciente é buscado por e-mail dentro dela, e a senha é conferida (`senha` com cast `hashed`). A resposta traz um token Sanctum Bearer, um por dispositivo.
3. As demais rotas passam por `auth:sanctum` e `tenant`, que identifica a clínica pelo dono do token (`9356b12`), e por um limite de 60 requisições por minuto por usuário ou IP (`RouteServiceProvider`).
4. **Marcação** (`POST /api/v1/agendamentos`):
   - numa transação, bloqueia o profissional com `lockForUpdate`;
   - verifica conflito e se o horário está entre os livres do `Disponibilidade`;
   - cria o agendamento;
   - no reagendamento, cancela o anterior.

   Respostas: 409 se o horário acabou de ser ocupado, 422 se está fora da agenda.
5. **Cancelamento** (`DELETE /api/v1/agendamentos/{id}`): só sobre os agendamentos do próprio paciente (404 para os de outro, `c982411`).

### 4.3 Lembretes

1. O scheduler roda `lembretes:enfileirar` a cada 10 minutos, com `withoutOverlapping()` (`app/Console/Kernel.php`).
2. Para cada clínica, o comando calcula "agora" no fuso da clínica (`Tenant::agora()`). Busca agendamentos `agendado` ou `confirmado`, sem lembrete, nas próximas 24 horas. Despacha um `EnviarLembreteAgendamento` por agendamento na fila `notificacoes`. Uma trava `Cache::add("lembretes:enfileirado:{id}")` de 1 hora impede o despacho duplicado.
3. O worker executa o job, com `tries=3`, `timeout=30` e `backoff` de 30, 120 e 300 segundos:
   - recarrega o agendamento;
   - ignora se não está ativo ou se o lembrete já saiu;
   - envia pela cadeia `CanalComFallback`: WhatsApp (Cloud API) se o paciente tem `aceita_whatsapp` e telefone, senão ou em caso de falha SMS (Twilio);
   - grava `lembrete_enviado_em`.
4. Se nenhum canal envia, o job lança `FalhaNoEnvioDoLembrete` e volta para a fila até esgotar as tentativas. Depois vai para `failed_jobs`.

### 4.4 Anexos

- **Upload:** `POST /agendamentos/{id}/anexos` valida o arquivo (pdf, jpg, png ou txt, até 10 MB), grava no S3 em `tenants/{tenant_id}/agendamentos/{id}/{uuid}.{ext}` e registra em `anexos`.
- **Download:** `GET /anexos/{id}` confere o login e a clínica (escopo global) e redireciona para uma URL pré-assinada válida por 10 minutos. O arquivo nunca é público.

## 5. Modelo de dados

Banco PostgreSQL, num schema só (`public`). As tabelas da clínica têm `tenant_id` com chave estrangeira para `tenants` (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`).

| Tabela | Campos principais | Observações |
|---|---|---|
| `tenants` | `nome`, `slug` (único), `timezone` (padrão America/Sao_Paulo) | A coluna `schema` foi removida em 2022 |
| `users` | `tenant_id`, `name`, `email` (único), `password`, `papel` (`admin`, `recepcao`, `profissional`) | Login da equipe do painel |
| `profissionais` | `tenant_id`, `nome`, `especialidade`, `registro`, `email`, `ativo` | |
| `servicos` | `tenant_id`, `nome`, `duracao_minutos` | O fim do agendamento vem da duração |
| `disponibilidades` | `tenant_id`, `profissional_id`, `dia_semana`, `hora_inicio`, `hora_fim` | |
| `bloqueios` | `tenant_id`, `profissional_id` (nulo = clínica inteira), `data`, `data_fim`, `motivo` | |
| `pacientes` | `tenant_id`, `nome`, `cpf` (**criptografado**), `cpf_hash` (HMAC), `telefone`, `email` (único por clínica), `data_nascimento`, `senha` (hash, acesso ao app), `aceita_whatsapp` | Usuário autenticável da API (Sanctum) |
| `agendamentos` | `tenant_id`, `paciente_id`, `profissional_id`, `servico_id`, `inicio`, `fim`, `status` (`agendado`, `confirmado`, `cancelado`, `faltou`, `realizado`), `convenio`, `link_teleconsulta`, `notas_clinicas` (**criptografado**), `lembrete_enviado_em` | |
| `anexos` | `tenant_id`, `agendamento_id`, `caminho` (chave no S3), `nome_original`, `tipo`, `tamanho` | |
| `lista_espera` | `tenant_id`, `paciente_id`, `profissional_id`, `servico_id`, `data_desejada`, `observacao`, `avisado_em` | |
| `personal_access_tokens` | tokens do Sanctum (`tokenable` = paciente), `expires_at` | |
| `failed_jobs`, `password_resets` | tabelas de suporte do Laravel | |

## 6. Interfaces públicas

- **Painel web** (sessão + CSRF): `/login`, `/logout`, `/agenda`, `/agendamentos/novo`, `POST /agendamentos`, `PATCH /agendamentos/{id}/status`, `POST /agendamentos/{id}/anexos`, `/anexos/{id}`, `/pacientes`, `/pacientes/busca`, `/pacientes/{id}`, `POST /pacientes`, `/profissionais`, `/lista-espera` (`routes/web.php`).
- **API do app, v1** (JSON, Bearer Sanctum; [ADR-008](adrs/ADR-008-api-rest-versionada-na-url.md), [ADR-009](adrs/ADR-009-autenticacao-da-api-com-sanctum.md)):

  | Método | Rota | Corpo ou parâmetros |
  |---|---|---|
  | POST | `/api/v1/auth/token` | `{email, senha, clinica, dispositivo?}` |
  | GET | `/api/v1/horarios` | `?profissional_id=&servico_id=&data=AAAA-MM-DD` |
  | GET | `/api/v1/agendamentos` | paginado, 20 por página |
  | POST | `/api/v1/agendamentos` | `{profissional_id, servico_id, inicio: "AAAA-MM-DD HH:MM", convenio?, reagendar_de?}` |
  | DELETE | `/api/v1/agendamentos/{id}` | |

  O contrato da v1 não quebra. Uma mudança incompatível vira `/api/v2`, com a v1 mantida.
- **Health check:** `GET /health` responde `{"status": "ok"}`, sem consultar dependências.
- **Integrações de saída:**
  - WhatsApp Cloud API: `https://graph.facebook.com/{versao}/{phone_number_id}/messages`, Bearer, mensagem de template, padrão `lembrete_consulta`;
  - Twilio: `https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json`, Basic auth;
  - S3: API do S3, com URLs pré-assinadas entregues ao navegador;
  - Sentry: SDK sentry/sentry-laravel 4.
- **Comandos artisan:** `lembretes:enfileirar`, `relatorios:faltas`, `pacientes:criptografar`.

## 7. Escalabilidade

- **Web:** a aplicação não guarda estado local. A sessão e o cache ficam no Redis, e os anexos no S3 ([ADR-011](adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md), [ADR-012](adrs/ADR-012-sessoes-no-redis.md)). Por isso escala horizontalmente atrás do balanceador. `TrustProxies` confia no proxy (`69b2887`).
- **Banco:** uma instância de RDS para todas as clínicas. O schema único faz cada migration rodar uma vez, independentemente do número de clínicas. Isso elimina o deploy de horas e o estado misto de 2022 ([ADR-014](adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)). As tabelas da clínica têm índice em `tenant_id`, e `lista_espera` tem índice composto `(tenant_id, data_desejada)`.
- **Lembretes:** o comando só seleciona e despacha, e o envio é assíncrono no worker ([ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)). A vazão depende do número de workers. O compose sobe um, e o número em produção é **Needs Input**.
- **Concorrência na marcação:** `lockForUpdate` no profissional dentro da transação evita dois agendamentos sobrepostos, e o conflito tardio responde 409.
- **API:** limite de 60 requisições por minuto por usuário ou IP.

## 8. Segurança

- **Isolamento entre clínicas:** feito na aplicação ([ADR-014](adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)), com:
  - escopo global por `tenant_id` nos models;
  - clínica definida pelo usuário ou dono do token, nunca por parâmetro depois do login;
  - testes de isolamento (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`, `tests/Feature/Tenancy/IdentificarTenantTest.php`).
- **Dados sensíveis:**
  - `cpf` e `notas_clinicas` são criptografados pela aplicação, com o cast `encrypted` e a `APP_KEY`;
  - a busca por CPF usa um HMAC-SHA256 com chave própria (`CPF_HASH_KEY`, `config/app.php`) ([ADR-013](adrs/ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md));
  - o banco gerenciado tem criptografia de disco (`contexto/emails/2022-05-03-dpo-criptografia.md`).
- **Autenticação:**
  - painel com e-mail e senha (`Auth::attempt`) e sessão no Redis;
  - app com token opaco do Sanctum, revogável apagando a linha ([ADR-009](adrs/ADR-009-autenticacao-da-api-com-sanctum.md));
  - senhas com hash (casts `hashed`);
  - CSRF no grupo `web`.
- **Anexos:** bucket privado com criptografia e role só com put/get. O download só acontece por URL pré-assinada de 10 minutos, gerada depois da checagem de login e clínica ([ADR-011](adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md)).
- **WhatsApp:** só para pacientes com `aceita_whatsapp`. A integração é direta com a Meta, sem intermediário guardando dados de paciente ([ADR-015](adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md)).
- **Segredos** no ambiente: chaves da AWS, da Twilio, do WhatsApp e do Sentry, mais `APP_KEY` e `CPF_HASH_KEY`. O `.env.example` traz só valores de desenvolvimento.

## 9. Observabilidade

- **Erros:** Sentry (sentry/sentry-laravel 4, `config/sentry.php`), integrado ao `app/Exceptions/Handler.php`. No `.env.example`, `SENTRY_TRACES_SAMPLE_RATE=0`, então só erros, sem tracing. O postmortem de 2022 abriu a ação de alertar quando um mesmo erro passar de 500 eventos em 5 minutos (postmortem, "Ações"). **Needs Input:** a configuração de alertas fica no Sentry, fora do repositório, e nenhuma fonte confirma que a ação foi concluída.
- **Logs:** `LOG_CHANNEL=stderr`, vindo da saída da VPS (`69b2887`), para o coletor do ambiente. **Needs Input:** as fontes não dizem para onde os logs vão em produção. Eventos registrados:
  - mudança de status de agendamento (`RegistrarMudancaDeStatus`);
  - aviso à lista de espera (`AvisarListaEspera`);
  - falha de canal de lembrete (`CanalComFallback`, nível `warning`).

  O `lembretes:enfileirar` imprime o total enfileirado na saída do comando, e não no log.

  Em desenvolvimento, o `LogCanal` registra no log os lembretes que seriam enviados.
- **Saúde:** `GET /health`. O compose usa um arquivo de prontidão (`/tmp/horalis-pronto`) criado pelo `docker/entrypoint.sh` depois das migrations.
- **Filas:** jobs que falham ficam em `failed_jobs` e podem ser reenviados com `queue:retry`, como no incidente de 2022 (postmortem, linha do tempo 15h50).

## 10. Riscos

Riscos e problemas vistos no HEAD, com a evidência de cada um. Não são decisões. Ficam registrados para quem for evoluir o sistema.

1. **Escopo global inativo fora de requisição.** O `TenantScope` só filtra quando há clínica no `TenantContext`, o que não acontece em jobs e comandos. O `lembretes:enfileirar` filtra `tenant_id` explicitamente. O job carrega só o `agendamentoId` e busca sem escopo. A ata de 2022 previa que "os jobs carregam o `tenant_id` no payload", mas o job deixou de carregar o tenant em `827b1b7`. Uma consulta nova em job ou comando sem filtro explícito enxerga todas as clínicas.
2. **Consultas que fogem do escopo.** `DB::table`, SQL cru e `withoutGlobalScopes` ignoram o filtro. Hoje há dois usos:
   - `CriptografarDadosPacientes`, com `DB::table` sobre todas as clínicas, de propósito;
   - `RelatorioFaltas`, que roda sem contexto e depende do `where('agendamentos.tenant_id', ...)` explícito.

   A mitigação combinada em 2022 é organizacional: revisão obrigatória mais testes de isolamento (ata de 2022-05-20, "Riscos discutidos").
3. **`tenant_id` aceita nulo** nas tabelas da clínica (migration de 2022). Uma linha sem clínica fica fora do filtro de todas as clínicas e não é barrada pelo banco.
4. **Papéis não aplicados.** O campo `users.papel` (`admin`, `recepcao`, `profissional`) só aparece no layout. Nenhuma rota ou política restringe ação por papel, então todo usuário logado da clínica pode fazer tudo.
5. **Tokens da API sem expiração.** `config/sanctum.php` tem `'expiration' => null`, e o `createToken` não define `expires_at`. Um token só deixa de valer se for apagado.
6. **Login sem limite de tentativas.** As rotas `POST /login` e `POST /api/v1/auth/token` não têm throttle próprio. A API tem o limite geral de 60 por minuto, e o painel nenhum.
7. **"Aviso" à lista de espera só registra.** O commit `3f24942` ("avisa a lista de espera quando um agendamento é cancelado") só preenche `avisado_em` e escreve no log. Nenhuma mensagem chega ao paciente. **Needs Input:** falta saber se isso era o comportamento esperado.
8. **Dependência de provedores externos nos lembretes.** Meta (template aprovado) e Twilio. A instabilidade da Twilio em 2024 gerou jobs presos e SMS repetidos (Slack [2024-03-12 09:50]). Se os dois canais falharem, o lembrete se perde depois de 3 tentativas.
9. **Redis concentra fila, cache, travas e sessões.** Uma falha dele afeta ao mesmo tempo o login no painel e os lembretes.
10. **Banco único e instância única.** Todas as clínicas (mais de 900) estão numa instância de RDS. O limite de conexões já preocupava em 2022 (ata de 2022-05-20). Uma migration pesada afeta todas as clínicas ao mesmo tempo, mas sem estado misto.
11. **Documentação desatualizada e conhecimento concentrado.** O `docs/ARQUITETURA.md` descreve o sistema de 2019. O contrato da API vive no Postman, fora do repositório (Slack [2022-01-19 14:00]). Quem tomou a maior parte das decisões saiu (`contexto/LEIA-ME.md`). Várias ADRs têm Needs Input.
12. **Ambiente local diferente da produção.** S3 emulado (adobe/s3mock), canais de lembrete com driver `log` e `MAIL_MAILER=log`. O comportamento real dos provedores só aparece em produção.

## 11. O que o `docs/ARQUITETURA.md` de 2019 descreve e não existe mais

| Em 2019 | No HEAD | ADR |
|---|---|---|
| Laravel 5.8 | Laravel 10 + PHP 8.2 | [ADR-001](adrs/ADR-001-monolito-laravel-com-blade.md) |
| Um schema por clínica, `search_path`, `tenants:migrate`, `tenants:criar` | Schema único com `tenant_id`, `TenantScope` e `IdentificarTenant` | [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md) |
| `lembretes:enviar` síncrono por SMTP, chamado pelo cron do servidor | `lembretes:enfileirar` + fila no Redis + worker. Canais WhatsApp → SMS. Sem canal de e-mail | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md), [ADR-015](adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md) |
| Anexos no disco local, download pelo Laravel | S3 com URL pré-assinada | [ADR-011](adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md) |
| Sessão em arquivo | Sessão no Redis | [ADR-012](adrs/ADR-012-sessoes-no-redis.md) |
| Uma VPS com tudo, deploy por `scripts/deploy.sh` | AWS (RDS, ElastiCache, S3, instâncias atrás de balanceador) | [ADR-010](adrs/ADR-010-migracao-da-vps-para-a-aws.md) |
| Pacientes só recebem e-mail, sem acesso ao sistema | App do paciente na API `/api/v1` | [ADR-008](adrs/ADR-008-api-rest-versionada-na-url.md) |
| mailhog no compose de desenvolvimento | Removido em `9ca4b39`. `MAIL_MAILER=log` | n/a |
| "Próximos passos": API GraphQL e agenda em microsserviço | Nenhum dos dois aconteceu. A API é REST e a agenda segue no monólito | [ADR-008](adrs/ADR-008-api-rest-versionada-na-url.md) |
