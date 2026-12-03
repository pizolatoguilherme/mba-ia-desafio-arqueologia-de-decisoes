# ADR-011: Anexos no S3, com download por URL pré-assinada

- **Status:** Accepted
- **Data:** 2021-08-10
- **depends on:** [ADR-010: Migração da produção da VPS para a AWS](ADR-010-migracao-da-vps-para-a-aws.md)
- **relates to:** [ADR-012: Sessões no Redis](ADR-012-sessoes-no-redis.md)

## Contexto e problema

Desde 2019, exames e documentos enviados pela recepção ficavam no disco local do servidor, em storage/app/anexos. O download passava pelo Laravel em GET /anexos/{id} (`docs/ARQUITETURA.md`, "Anexos"; `33e9bfb`).

Em 2021-08-09 subiu a segunda instância da aplicação atrás do balanceador. No dia seguinte, a Clínica Movimento reportou que "o anexo sumiu": o exame enviado de manhã dava 404, uma vez sim e outra não. Juliana: "upload caiu numa instância e o download na outra" (`contexto/slack/arquitetura.md`, [2021-08-10 09:12]–[2021-08-10 10:45]).

O problema era guardar os anexos de forma que qualquer instância os servisse, sem expor dados de saúde.

## Fatores de decisão

- Qualquer instância precisa ler o que outra gravou ([2021-08-10 10:45]).
- O arquivo nunca pode ficar público ([2021-08-10 11:05]).
- A aplicação deve ter só o acesso de que precisa, `put` e `get` no bucket ([2021-08-10 11:08]).

## Opções consideradas

1. **Voltar para uma única instância.** Foi a medida imediata, "por enquanto", até resolver ([2021-08-10 10:50]–[2021-08-10 10:51]).
2. **Anexos no S3, com download por URL pré-assinada (`temporaryUrl`) que expira em poucos minutos.** Escolhida ([2021-08-10 11:05]).

**Needs Input:** as fontes não registram outras alternativas avaliadas, como um volume de arquivos compartilhado entre as instâncias ou afinidade de sessão no balanceador.

## Decisão

Opção 2. Rafael: "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo nunca fica público" ([2021-08-10 11:05]).

Thiago criou o bucket com bloqueio de acesso público e criptografia, e uma role para a aplicação só com `put` e `get` ([2021-08-10 11:08]). Os arquivos existentes, cerca de 41 mil, foram copiados pelo comando `anexos:migrar-para-s3` ([2021-08-12 11:40], [2021-08-18 08:50]). Os locais foram apagados depois da conferência das contagens ([2021-08-19 11:40]).

No HEAD, `app/Anexos/ArmazenamentoAnexos.php`:

- grava em tenants/{tenant}/agendamentos/{id}/{uuid}.{ext} no disco `s3`;
- gera URLs temporárias válidas por 10 minutos.

GET /anexos/{id} responde com um redirecionamento para essa URL (`app/Http/Controllers/AnexoController.php`).

## Consequências

### Positivas

- As duas instâncias voltaram ao balanceador, e upload e download funcionaram alternando de instância ([2021-08-18 08:50]–[2021-08-18 10:02]).
- O arquivo não fica público. O acesso exige um link assinado de validade curta ([2021-08-10 11:05]).

### Negativas

- O desenvolvimento local precisa de um S3 emulado:
  - MinIO, em 2021 (`72295a3`);
  - adobe/s3mock, desde `23ac85a` (2025-07-08).
- O download passou a depender do serviço de armazenamento da AWS. Houve também ajustes de `content-type` (`6ac7756`) e da camada de arquivos no upgrade do Flysystem (`d83fcc2`).
- Uma migração de dados foi necessária. O comando foi removido depois de executado (`d7a7363`).

## Evidências

- **Commits:**
  - `72295a3`: disco S3 e S3 local no compose;
  - `1eec607`: anexos no S3 com URL temporária;
  - `220dd2e`: comando de migração dos anexos;
  - `d7a7363`: remoção do comando.
- **Arquivos:**
  - `app/Anexos/ArmazenamentoAnexos.php`;
  - `app/Http/Controllers/AnexoController.php`;
  - `config/filesystems.php`;
  - `app/Console/Commands/MigrarAnexosParaS3.php` (removido em `d7a7363`).
- **Rastros:**
  - `contexto/slack/arquitetura.md` ([2021-08-10 09:12]–[2021-08-10 11:13], [2021-08-12 11:40], [2021-08-18 08:50]–[2021-08-19 11:40]);
  - `docs/ARQUITETURA.md` ("Anexos").
