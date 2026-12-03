# Decisões arquiteturais da Horalis (2019–2025)

Esta pasta é a porta de entrada para as decisões que moldaram a Horalis. Cada ADR foi reconstruída a partir de três tipos de fonte:

- o código;
- o histórico do git;
- os rastros: `contexto/`, `docs/ARQUITETURA.md` e `docs/postmortems/`.

O que as fontes não respondem está marcado como **Needs Input**, com o que falta saber. Nenhuma ADR registra decisão nova nem opinião sobre as antigas. Riscos e problemas atuais ficam na seção de riscos do [HLD](../HLD.md#10-riscos).

**Formato.** As ADRs seguem o MADR, com as seções em português:

- Contexto e problema;
- Fatores de decisão;
- Opções consideradas;
- Decisão;
- Consequências (positivas e negativas);
- Evidências.

Os metadados no topo trazem `Status`, `Data` (AAAA-MM-DD) e as relações (`supersedes`, `superseded by`, `amends`, `amended by`, `depends on`, `relates to`).

**Data.** A data é a da decisão, sustentada por um commit ou rastro citado na própria ADR. Quando o commit é anterior ao rastro (ADR-001 e ADR-002), vale o commit. O raciocínio está em [mapeamento.md](mapeamento.md#como-a-data-de-cada-adr-foi-escolhida).

## Linha do tempo

| # | Decisão | Status | Data | Relações |
|---|---|---|---|---|
| [ADR-001](ADR-001-monolito-laravel-com-blade.md) | Monólito em PHP com Laravel e telas em Blade | Accepted | 2019-04-01 | relates to ADR-008 |
| [ADR-002](ADR-002-postgresql-como-banco-de-dados.md) | PostgreSQL como banco de dados | Accepted | 2019-04-01 | n/a |
| [ADR-003](ADR-003-hospedagem-em-vps-unica.md) | Hospedagem de toda a produção numa única VPS | Superseded | 2019-04-02 | superseded by ADR-010 |
| [ADR-004](ADR-004-isolamento-por-schema-por-clinica.md) | Isolamento das clínicas por schema no PostgreSQL | Superseded | 2019-04-02 | superseded by ADR-014; depends on ADR-002 |
| [ADR-005](ADR-005-lembretes-sincronos-por-comando-agendado.md) | Envio síncrono dos lembretes por comando agendado no cron | Superseded | 2019-06-03 | superseded by ADR-006 |
| [ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md) | Fila no Redis com worker dedicado para os lembretes | Accepted | 2020-02-12 | supersedes ADR-005 |
| [ADR-007](ADR-007-sms-twilio-como-canal-dos-lembretes.md) | SMS pela Twilio como canal dos lembretes, atrás de uma interface de canal | Accepted | 2020-03-10 | amended by ADR-015; depends on ADR-006 |
| [ADR-008](ADR-008-api-rest-versionada-na-url.md) | API REST versionada na URL (/api/v1), dentro do monólito | Accepted | 2021-02-17 | relates to ADR-001 |
| [ADR-009](ADR-009-autenticacao-da-api-com-sanctum.md) | Autenticação da API com tokens opacos do Sanctum | Accepted | 2021-02-17 | depends on ADR-008; relates to ADR-014 |
| [ADR-010](ADR-010-migracao-da-vps-para-a-aws.md) | Migração da produção da VPS para a AWS | Accepted | 2021-06-07 | supersedes ADR-003 |
| [ADR-011](ADR-011-anexos-no-s3-com-url-pre-assinada.md) | Anexos no S3, com download por URL pré-assinada | Accepted | 2021-08-10 | depends on ADR-010; relates to ADR-012 |
| [ADR-012](ADR-012-sessoes-no-redis.md) | Sessões do painel no Redis | Accepted | 2021-08-10 | depends on ADR-010; relates to ADR-011 |
| [ADR-013](ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md) | Criptografia em nível de campo para CPF e notas clínicas | Accepted | 2022-05-04 | n/a |
| [ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md) | Schema único com tenant_id e escopo global na aplicação | Accepted | 2022-05-20 | supersedes ADR-004; depends on ADR-013; relates to ADR-009 |
| [ADR-015](ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md) | WhatsApp pela Cloud API como canal principal, com fallback para SMS | Accepted | 2023-09-12 | amends ADR-007 |

Resumo:

- **Vigentes no HEAD:** 12 decisões.
- **Superseded:** ADR-003, ADR-004 e ADR-005.
- **Com Needs Input:** ADR-002, 003, 005, 007, 008, 010, 011 e 012.
- **Com divergência entre fontes sobre o motivo:** ADR-014. As fontes discordam entre deploy e economia de RDS, e a ADR adota a ata.

## Relações entre as ADRs

Cada seta corresponde a uma relação declarada nos metadados. Pares recíprocos, como `supersedes` e `superseded by`, aparecem como uma seta só, partindo da ADR mais nova. As ADRs com status Superseded estão em cinza.

```mermaid
flowchart LR
    ADR001["ADR-001<br/>Monólito Laravel + Blade"]
    ADR002["ADR-002<br/>PostgreSQL"]
    ADR003["ADR-003<br/>VPS única"]
    ADR004["ADR-004<br/>Schema por clínica"]
    ADR005["ADR-005<br/>Lembretes síncronos no cron"]
    ADR006["ADR-006<br/>Fila Redis + worker"]
    ADR007["ADR-007<br/>SMS Twilio + CanalLembrete"]
    ADR008["ADR-008<br/>API REST /api/v1"]
    ADR009["ADR-009<br/>Sanctum na API"]
    ADR010["ADR-010<br/>Migração para a AWS"]
    ADR011["ADR-011<br/>Anexos no S3"]
    ADR012["ADR-012<br/>Sessões no Redis"]
    ADR013["ADR-013<br/>Criptografia de campos"]
    ADR014["ADR-014<br/>Schema único + tenant_id"]
    ADR015["ADR-015<br/>WhatsApp + fallback SMS"]

    ADR010 -- supersedes --> ADR003
    ADR014 -- supersedes --> ADR004
    ADR006 -- supersedes --> ADR005
    ADR015 -- amends --> ADR007
    ADR004 -- depends on --> ADR002
    ADR007 -- depends on --> ADR006
    ADR009 -- depends on --> ADR008
    ADR011 -- depends on --> ADR010
    ADR012 -- depends on --> ADR010
    ADR014 -- depends on --> ADR013
    ADR008 -. relates to .-> ADR001
    ADR012 -. relates to .-> ADR011
    ADR014 -. relates to .-> ADR009

    classDef superseded fill:#e5e5e5,stroke:#8a8a8a,color:#555555
    class ADR003,ADR004,ADR005 superseded
```

## Candidatos avaliados que não viraram ADR

Cada candidato passou pela regra dos 3 Es. Para virar ADR, a decisão precisa ser:

- **estrutural**: afeta como o sistema é construído ou integrado;
- **evidente**: há um porquê que outras pessoas precisam conhecer;
- **estável**: dura meses ou anos, não semanas.

Quem falha em qualquer um dos três fica de fora.

| Candidato | Evidência | Por que não é ADR (3 Es) |
|---|---|---|
| Busca de pacientes com Laravel Scout e Meilisearch | `a08461f`, `0494bd3`, `8629f57` e os reverts `a9de541`, `307e564`, `c99efbb`; `contexto/slack/geral.md` [2023-05-09 11:00]–[2023-06-07 14:10] | **Não é estável.** Foi um experimento com prazo ("é teste. duas semanas e a gente decide"), revertido por completo três semanas depois. Não deixou nenhuma estrutura no sistema, e a busca continua no banco, como antes. |
| Troca do php-cs-fixer pelo Pint | `d179407`, `97ab0bf`; `contexto/slack/geral.md` [2023-01-10 10:00]–[2023-01-10 11:20] | **Não é estrutural.** É uma ferramenta de formatação do código-fonte e não muda como o sistema é construído, implantado ou integrado. Trata-se de guideline de engenharia, fora do escopo. |
| Upgrades de Laravel e PHP (6, 8, 9, 10) | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9`; `contexto/slack/arquitetura.md` [2023-07-05 10:00]–[2023-07-05 10:05] | **Não é evidente.** São manutenção da escolha já registrada na [ADR-001](ADR-001-monolito-laravel-com-blade.md), sem alternativa nem porquê novo a explicar ("nada, só dependência"). |
| Timeout, tries e backoff dos jobs de lembrete | `83763e2`; `contexto/slack/arquitetura.md` [2024-03-12 09:50]–[2024-03-13 11:20] | **Não é estrutural.** São valores de configuração dentro da decisão da fila ([ADR-006](ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md)), alteráveis sem impacto de estrutura. Estão citados como consequência naquela ADR. |
| Correção do fuso no `lembretes:enfileirar` | `81c9949`; `contexto/slack/geral.md` [2022-11-08 21:12]–[2022-11-09 09:25] | **Não é evidente.** É a correção de um bug introduzido na reescrita da unificação, sem escolha entre alternativas. Está registrada como consequência negativa da [ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md). |
| Remoção do canal de e-mail dos lembretes | `5b4aca3` (e `9ca4b39`, remoção do mailhog) | **Não é evidente.** O e-mail deixou de ser o canal padrão em 2020 (`ecca671`, [ADR-007](ADR-007-sms-twilio-como-canal-dos-lembretes.md)) e ficou fora da cadeia `['whatsapp', 'sms']` em 2023 (`16d93d2`, [ADR-015](ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md)). O commit apaga código já inalcançável, e não há porquê novo a registrar. |
| Paralelizar o `tenants:migrate` e registrar o tempo por schema | `6d40f5d`, `827eee1`, `d2bbdab`; `docs/postmortems/2022-04-12-deploy-travado.md`; `contexto/atas/2022-05-20-reuniao-tenancy.md`, opção (a) | **Não é estável.** O registro de tempo e o progresso são melhorias de operação de um comando que deixou de existir em 2022. O paralelismo foi uma opção avaliada e descartada dentro da [ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md), e não uma decisão própria. |
| Regras de deploy: sem deploy na sexta, janela fora do horário comercial, congelamento de fim de ano | `contexto/slack/arquitetura.md` [2020-02-14 15:31], [2020-11-27 16:51]; postmortem, "Ações"; `contexto/slack/geral.md` [2024-12-13 15:00] | **Não é estrutural.** É processo de operação do time e não muda a arquitetura do sistema. |
| Convenção de nomes de branch (feat/, fix/) | `contexto/slack/arquitetura.md` [2021-07-14 14:02]–[2021-07-14 14:06] | **Não é estrutural nem estável.** É guideline de trabalho, e "ninguém segue muito". |
| Separar a agenda num microsserviço | `docs/ARQUITETURA.md`, "Próximos passos"; `e3b2252` | **Não é evidente nem estável.** Foi um plano de 2019 que nunca foi decidido nem implementado. A agenda continua no monólito. Em 2025, a disponibilidade foi extraída para uma classe interna (`app/Agenda/Disponibilidade.php`), uma refatoração de design local. |
| Evento de mudança de status do agendamento e listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | **Não é estrutural.** É um padrão local, com poucos arquivos, sem alternativa registrada e sem efeito em contratos externos nem em outros containers. |
| Monitoramento de erros com Sentry | `2bc64ae` (2019-09-10), `4e03756` (sentry-laravel 4); `docs/postmortems/2022-04-12-deploy-travado.md`, "O que funcionou"; `contexto/slack/arquitetura.md` [2022-04-12 10:18] | **Não é estrutural.** É um SDK de relato de erros ligado ao `app/Exceptions/Handler.php`, com 4 arquivos em `2bc64ae`. Não muda como o sistema é construído, implantado ou integrado entre containers, e pode ser trocado sem mexer na arquitetura. As fontes também não registram escolha entre alternativas: o Sentry só aparece como ferramenta já em uso. Ele continua retratado como sistema externo no [HLD](../HLD.md#9-observabilidade) e no C4. |
| Canal de log: arquivo diário, depois `stderr` | `abd9fdd` (`LOG_CHANNEL=daily`), `69b2887` (`LOG_CHANNEL=stderr`) | **Não é estrutural.** É um valor de configuração no `.env.example`. A troca para `stderr` veio no commit que preparou a aplicação para o balanceador e está citada na [ADR-010](ADR-010-migracao-da-vps-para-a-aws.md). |
| Entrypoint que aguarda o banco e roda migrations e seed | `eff7ee9`; `contexto/slack/arquitetura.md` [2025-03-11 15:00] | **Não é estrutural.** É uma conveniência do ambiente de desenvolvimento, no `docker-compose.yml`, sem efeito na arquitetura de produção. |

## Rascunhos

- [mapeamento.md](mapeamento.md): fontes lidas, candidatos levantados, classificação e escolha de datas. É um artefato intermediário e não é avaliado como ADR.
