# Mapeamento das decisões (artefato intermediário)

Este arquivo é o rascunho de trabalho que antecedeu as ADRs. Não é avaliado como ADR. Ele registra:

- o que foi lido;
- quais candidatos apareceram;
- como cada um foi classificado.

## Fontes lidas, em ordem

1. `contexto/LEIA-ME.md`: o que foi exportado e o que se perdeu.
2. `docs/ARQUITETURA.md`: retrato de julho de 2019. Serve como ponto de partida e não como estado atual.
3. `contexto/atas/2019-04-02-kickoff-tecnico.md` e `contexto/atas/2022-05-20-reuniao-tenancy.md`.
4. `contexto/emails/2022-05-03-dpo-criptografia.md`.
5. `docs/postmortems/2022-04-12-deploy-travado.md`.
6. `contexto/slack/arquitetura.md` e `contexto/slack/geral.md`.
7. `git log --reverse` completo: 163 commits, de 2019-04-01 a 2026-11-26. Os commits de 2026 são do export e do enunciado e ficam fora da janela 2019–2025.
8. `git show --stat` de cada commit candidato e leitura do código no HEAD: rotas, middlewares, `app/Tenancy`, `app/Lembretes`, jobs, comandos, migrations, `docker-compose.yml`, `.env.example` e `composer.json`.

## Candidatos e classificação

Legenda:

- **ADR**: virou ADR.
- **Fora**: avaliado e descartado pela regra dos 3 Es (estrutural, evidente, estável). A justificativa está em [README.md](README.md#candidatos-avaliados-que-não-viraram-adr).
- **Dentro de**: faz parte de outra decisão e não é uma decisão própria.

| Candidato | Primeiro registro | Commits | Classificação |
|---|---|---|---|
| Monólito Laravel com Blade | `c5c258b` (2019-04-01), ata 2019-04-02 | `c5c258b`, `92b00f0` | ADR-001 |
| PostgreSQL | `c5c258b` (`.env.example` com `pgsql`), ata 2019-04-02 | `c5c258b` | ADR-002 (Needs Input) |
| Hospedagem numa VPS | ata 2019-04-02 | `48fa4b5` | ADR-003 (Needs Input) |
| Schema por clínica | ata 2019-04-02 | `3b304c1`, `7a4da6a`, `797ec44`, `47031f4` | ADR-004 |
| Envio síncrono dos lembretes pelo cron | ata 2019-04-02, Slack 2019-06-03 | `2187466` | ADR-005 |
| Fila no Redis com worker | Slack 2020-02-11 | `e4cf1d5`, `2fb26b9`, `d79772d`, `8142e75` | ADR-006 |
| SMS pela Twilio + interface `CanalLembrete` | Slack 2020-03-10 | `850b301`, `8aad430`, `ecca671` | ADR-007 |
| API REST versionada na URL | `docs/ARQUITETURA.md` (plano GraphQL), Slack 2021-02-17 | `e75f608` … `4f09b9c` | ADR-008 |
| Sanctum na API | Slack 2021-02-17 | `4381c6b`, `e75f608` | ADR-009 |
| Migração para a AWS | Slack 2020-02-12 (menção), 2021-06-07 | `69b2887`, `cad4e26`, `d93c79b` | ADR-010 (Needs Input) |
| Anexos no S3 | Slack 2021-08-10 | `72295a3`, `1eec607`, `220dd2e` | ADR-011 |
| Sessões no Redis | Slack 2021-08-10 | `4e96d46` | ADR-012 |
| Criptografia de CPF e notas clínicas | e-mail 2022-05-03 | `1be1d22`, `98ff77d`, `1896d92` | ADR-013 |
| Schema único com `tenant_id` | postmortem 2022-04-14, ata 2022-05-20 | `396964c` … `827b1b7`, `9356b12` | ADR-014 (divergência registrada) |
| WhatsApp (Cloud API) + fallback SMS | Slack 2020-03-10 (pedido), #geral 2023-09-12 | `174d1ba`, `e1dc55f`, `16d93d2` | ADR-015 |
| Busca com Scout + Meilisearch | #geral 2023-05-09 | `a08461f`, `0494bd3`, `8629f57` e 3 reverts | Fora |
| Pint no lugar do php-cs-fixer | #geral 2023-01-10 | `d179407`, `97ab0bf` | Fora |
| Upgrades de Laravel e PHP | Slack 2023-07-05 | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9` | Fora |
| Timeout, tries e backoff dos jobs | Slack 2024-03-12 | `83763e2` | Fora (dentro da ADR-006) |
| Fuso no `lembretes:enfileirar` | #geral 2022-11-08 | `81c9949` | Fora |
| Remoção do canal de e-mail | sem rastro | `5b4aca3`, `9ca4b39` | Fora |
| Paralelizar `tenants:migrate` e log por schema | postmortem, ata 2022-05-20 | `d2bbdab`, `6d40f5d`, `827eee1` | Fora (opção avaliada na ADR-014) |
| Regras de deploy (sexta, horário comercial, fim de ano) | Slack 2020-02-14, postmortem, #geral 2024-12-13 | n/a | Fora |
| Convenção de nomes de branch | Slack 2021-07-14 | n/a | Fora |
| Microsserviço da agenda | `docs/ARQUITETURA.md` (próximos passos) | `e3b2252` (extração interna) | Fora |
| Evento de status e listeners | sem rastro | `8aad4ed`, `9c5c3ab`, `3f24942` | Fora |
| Monitoramento de erros com Sentry | sem rastro da escolha (postmortem 2022-04-14 só o cita em uso) | `2bc64ae`, `4e03756` | Fora |
| Canal de log (diário, depois `stderr`) | sem rastro | `abd9fdd`, `69b2887` | Fora (troca para `stderr` citada na ADR-010) |
| Entrypoint que migra e semeia no dev | Slack 2025-03-11 | `eff7ee9` | Fora |

## Como a data de cada ADR foi escolhida

A data é a do registro que sustenta a decisão e precisa cair entre o primeiro registro e o último commit que a implementa. Duas armadilhas apareceram:

- **ADR-001 e ADR-002:** os commits `c5c258b` e `92b00f0` são de 2019-04-01, um dia antes do kickoff que registra a decisão. A ata diz "o Rafael já deixou configurado". Datar pela ata (2019-04-02) colocaria a data depois do último commit que as implementa. Por isso a data é a do commit.
- **ADR-010:** não existe registro do dia em que a migração foi decidida. A ADR usa a mensagem de 2021-06-07, que registra a migração concluída, e marca a data da decisão como Needs Input.
