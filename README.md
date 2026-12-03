# Horalis: arqueologia de decisões com IA

Esta é a entrega do desafio "Arqueologia de Decisões: Reconstruindo o Porquê de um Legado com IA". O enunciado original está no [README do repositório base](https://github.com/devfullcycle/mba-ia-desafio-arqueologia-de-decisoes/blob/683762ff17c93179b597bb06c703a80d82d82d06/README.md).

O trabalho reconstrói, a partir do código, do histórico do git e dos rastros (`contexto/`, `docs/ARQUITETURA.md` e `docs/postmortems/`), três coisas:

- as decisões arquiteturais da Horalis de 2019 a 2025;
- o retrato do sistema de hoje;
- tudo isso sem inventar nada. O que as fontes não respondem está marcado como **Needs Input**.

## Como navegar a entrega

Ordem sugerida de leitura:

1. **[docs/adrs/README.md](docs/adrs/README.md)**: índice das 15 ADRs. Traz a linha do tempo, o diagrama Mermaid das relações e os 14 candidatos avaliados que não viraram ADR, com a justificativa pela regra dos 3 Es.
2. **As ADRs, em ordem** ([ADR-001](docs/adrs/ADR-001-monolito-laravel-com-blade.md) a [ADR-015](docs/adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md)). Para um resumo rápido, há três trilhas:
   - **Tenancy:** [004](docs/adrs/ADR-004-isolamento-por-schema-por-clinica.md) → [013](docs/adrs/ADR-013-criptografia-de-cpf-e-notas-clinicas-em-nivel-de-campo.md) → [014](docs/adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md). Inclui a divergência de motivo registrada.
   - **Lembretes:** [005](docs/adrs/ADR-005-lembretes-sincronos-por-comando-agendado.md) → [006](docs/adrs/ADR-006-fila-redis-com-worker-dedicado-para-lembretes.md) → [007](docs/adrs/ADR-007-sms-twilio-como-canal-dos-lembretes.md) → [015](docs/adrs/ADR-015-whatsapp-cloud-api-como-canal-principal-com-fallback-sms.md).
   - **Infraestrutura:** [003](docs/adrs/ADR-003-hospedagem-em-vps-unica.md) → [010](docs/adrs/ADR-010-migracao-da-vps-para-a-aws.md) → [011](docs/adrs/ADR-011-anexos-no-s3-com-url-pre-assinada.md) e [012](docs/adrs/ADR-012-sessoes-no-redis.md).
3. **[docs/HLD.md](docs/HLD.md)**: a Horalis no HEAD. Cobre objetivo técnico, arquitetura, componentes, fluxos, modelo de dados, interfaces, escalabilidade, segurança, observabilidade e riscos. A seção 11 lista o que o `docs/ARQUITETURA.md` de 2019 descreve e não existe mais.
4. **[docs/c4/](docs/c4/)**: [C1, contexto](docs/c4/horalis-c1.puml), [C2, containers](docs/c4/horalis-c2.puml) e [C3, componentes da aplicação](docs/c4/horalis-c3.puml), todos em C4-PlantUML e com o mesmo sistema do HLD.
5. **Material de apoio em `docs/adrs/`:**
   - [mapeamento.md](docs/adrs/mapeamento.md): o rascunho com as fontes lidas, a tabela de candidatos e o raciocínio das datas;
   - [validar_adrs.py](docs/adrs/validar_adrs.py): o script que confere as ADRs com as mesmas regras do avaliador.

Para conferir:

```bash
python3 docs/adrs/validar_adrs.py .                     # nomes, numeração, datas, seções, hashes, caminhos, relações, Mermaid
java -jar plantuml.jar -checkonly "docs/c4/*.puml"      # os três diagramas compilam (exit 0)
```

Restrições respeitadas:

- só mudaram `docs/adrs/`, `docs/HLD.md`, `docs/c4/` e este `README.md`;
- o histórico do base está intacto: o commit `683762f` é ancestral da `main`, sem rebase nem force push.

## Ferramentas de IA e o papel de cada uma

| Ferramenta | Papel |
|---|---|
| **Claude Code** (modelo Claude Opus 5.5, na extensão do VS Code) | Agente principal. Leu os rastros e o `git log` completo pelo terminal, levantou candidatos, redigiu ADRs, HLD e C4 e escreveu os scripts de verificação. Trabalhou sob as regras que eu passei: só afirmar com fonte, marcar Needs Input, citar hash e caminho em cada ADR. |
| **Plugins do professor** ([devfullcycle/claude-mkt-place](https://github.com/devfullcycle/claude-mkt-place)) | Não instalei. Li os prompts e adaptei: `adr-analyzer`, para os 3 Es e os "red flags"; `adr-generator`, para o formato MADR; `adr-linker`, para os tipos de relação; `c4-diagram-generator`, para a estrutura dos níveis. As adaptações estão nos prompts abaixo. |
| **git + gh CLI** | Fork, clone completo (sem `--depth`) e conferência de cada hash (`git cat-file -e`) e caminho (`git log main -- <caminho>`). |
| **PlantUML 1.2026.10** (jar oficial, rodando num contêiner `eclipse-temurin:21-jre`, porque a máquina não tinha Java) | `-checkonly` igual ao do avaliador, rodado logo depois do primeiro diagrama, além de renderização em PNG para revisar o layout. |

## Como organizei o trabalho

1. **Preparação.** Fiz o fork, o clone completo e confirmei o commit base (`683762f`). Baixei o `plantuml.jar` e testei o `-checkonly` antes de escrever qualquer diagrama, com um arquivo válido (exit 0) e um quebrado (exit 200).
2. **Rastros, na ordem do LEIA-ME.** Li `contexto/LEIA-ME.md`, `docs/ARQUITETURA.md` (2019), as duas atas, o e-mail da DPO, o postmortem e os dois canais do Slack. Usei o LEIA-ME para calibrar a confiança: "tratem este material como fonte, não como verdade absoluta".
3. **Histórico.** Li o `git log --reverse` com os 163 commits, os corpos das mensagens (só os reverts têm corpo) e o `git show --stat` de cada commit candidato. Cruzei cada decisão com a primeira menção nos rastros e com o último commit que a implementa.
4. **Código do HEAD.** Li rotas, middlewares, `app/Tenancy`, `app/Lembretes`, jobs, comandos, migrations, `docker-compose.yml`, `.env.example` e `composer.json`. Foi aqui que confirmei o que existe hoje e o que só existe no histórico.
5. **Mapeamento.** Montei a tabela de candidatos com o primeiro registro, os commits e a classificação ([mapeamento.md](docs/adrs/mapeamento.md)). Cada candidato passou pelos 3 Es. Na dúvida, o candidato ficou fora e foi para a lista justificada.
6. **ADRs, em ordem cronológica.** Escrevi uma por decisão, com as relações nos dois lados para supersedes e amends. Depois veio o índice, com o Mermaid gerado a partir dos metadados.
7. **Verificação automática.** O `validar_adrs.py` confere tudo o que o fluxo do avaliador confere: nomes, numeração, faixa, status, data e ordem; seções; hashes e caminhos; data igual a um commit ou rastro citado; reciprocidade; Superseded; índice x metadados x Mermaid. Ele também confere uma coisa a mais: todo timestamp de Slack citado precisa existir no export.
8. **HLD e C4.** Escrevi a partir do código do HEAD, não do `docs/ARQUITETURA.md`. O C4 seguiu o HLD, que fez o papel do FDD que o gerador do professor espera e que este repositório não tem. Rodei o `-checkonly` e revisei os PNGs.
9. **Revisão afirmação por afirmação.** Cada frase do HLD que dizia "existe", "registra" ou "garante" foi conferida no código ou no rastro. As correções estão na seção de erros abaixo.
10. **Revisão final de aderência.** Conferi a entrega critério a critério contra o enunciado: restrições, validador, hashes, caminhos, `-checkonly` e leitura de cada ADR contra as fontes. Dois commits do histórico não tinham sido avaliados em lugar nenhum: a adoção do Sentry (`2bc64ae`) e o canal de log (`abd9fdd`, depois `69b2887`). Os dois entraram na lista de candidatos que não viraram ADR, com a justificativa. Também alinhei o C2 ao HLD, que marca o servidor web de produção como Needs Input.

## Prompts que escrevi ou adaptei

**1. Pedido inicial ao agente.** Colei o enunciado inteiro e escrevi:

```text
Este projeto é deste desafio
<enunciado completo colado>
```

Antes de começar, o agente perguntou onde guardar o trabalho, porque a pasta aberta era de outro desafio, e se podia fazer fork público e push na main. Decidi: pasta `desafio-12`, fork e push autorizados, sem rebase nem force push.

**2. Classificação de candidatos.** Adaptado do `adr-analyzer`: troquei a pontuação por um veredito com fonte e acrescentei a regra de assimetria.

```text
Para cada candidato a decisão (commit, mensagem de Slack, ata, e-mail ou postmortem):
1. Aplique os 3 Es: Estrutural (afeta como o sistema é construído ou integrado),
   Evidente (há um porquê que outra pessoa precisa conhecer), Estável (dura meses/anos).
   Falhou em um, fica FORA, com a evidência (hash ou rastro) e o E que falhou.
2. Aplique os red flags: entidade de domínio, regra de negócio, valor de configuração,
   implementação local (1-2 arquivos, sem contrato externo), parte de decisão maior.
3. Registre: primeiro registro nas fontes (data + arquivo + timestamp) e último commit
   que implementa. A data da ADR tem que cair entre os dois e coincidir com um commit
   ou rastro citado.
4. Na dúvida entre "é ADR" e "não é ADR", deixe fora e justifique: uma ADR indevida
   reprova o critério; um candidato fora só reduz a cobertura.
Não aceite motivo que não esteja escrito numa fonte. Sem fonte = Needs Input.
```

**3. Geração de cada ADR.** Adaptado do `adr-generator`. Mudei o que o enunciado avisa que vem errado: status traduzido, Needs Input traduzido, formato de data e ausência de commits.

```text
Escreva a ADR-NNN em português, formato MADR, para UMA decisão.
Cabeçalho (em bullets): Status em inglês (Proposed|Accepted|Rejected|Deprecated|Superseded),
Data AAAA-MM-DD, e as relações com os termos exatos supersedes / superseded by / amends /
amended by / depends on / relates to, cada uma com link relativo para o arquivo da outra ADR.
Seções: Contexto e problema; Fatores de decisão; Opções consideradas; Decisão;
Consequências (### Positivas, ### Negativas); Evidências.
Regras:
- toda afirmação de motivo, alternativa ou consequência cita a fonte (arquivo e, no Slack,
  o timestamp [AAAA-MM-DD HH:MM] exatamente como está no export);
- Evidências: pelo menos um hash de commit e um caminho de arquivo, ambos conferidos
  com git cat-file -e e git log main -- <caminho>;
- onde a fonte não responde, escreva "**Needs Input:**" e diga o que falta saber e a quem perguntar;
- se as fontes divergem sobre o motivo, crie a seção de divergência, cite as duas e
  justifique qual foi adotada (contemporaneidade, quem participou da decisão);
- não escreva opinião sobre a decisão nem sugestão de mudança: isso vai para os riscos do HLD;
- não use crases em coisas que não são arquivos do repositório (rotas, pacotes, imagens),
  para não parecerem caminhos citados.
```

**4. C4 sem FDD.** Adaptado do `c4-diagram-generator`. No lugar do FDD, entreguei o HLD já conferido.

```text
Gere C1, C2 e C3 em C4-PlantUML (!include <C4/C4_Context|C4_Container|C4_Component>),
um arquivo por nível em docs/c4/horalis-cN.puml, usando como única entrada o docs/HLD.md
(tabela de containers e de componentes). Regras: só o que existe no HEAD (nada de VPS,
schema por clínica, mailhog, MinIO, canal de e-mail); no C2 toda Rel() tem o 4º argumento
com tecnologia/protocolo; no C3, componentes do container da aplicação Laravel, com
scheduler e worker como containers externos que executam o comando e o job.
Depois de cada arquivo: java -jar plantuml.jar -checkonly "docs/c4/*.puml".
```

## Erros da IA que eu peguei

1. **Uma ADR que não era decisão.**
   - **Erro:** no primeiro mapeamento, o agente classificou a remoção do canal de e-mail (`5b4aca3`, 2023-12-05) como decisão sem motivo, a virar ADR com Needs Input.
   - **Evidência:** o histórico da configuração mostrou outra coisa. Em `ecca671` (2020) o padrão de `LEMBRETES_CANAL` já tinha passado de `email` para `sms`. Em `16d93d2` (2023-09-12) a cadeia virou `['whatsapp', 'sms']`, sem e-mail. O commit de dezembro só apagou código inalcançável.
   - **Correção:** o item foi para a lista de candidatos que não viraram ADR, com a justificativa (não é evidente: não há porquê novo). Ele aparece como consequência na ADR-015.
2. **Timestamp inventado.**
   - **Erro:** o rascunho da ADR-015 citava a opção "ficar só no SMS" com a referência `[2023-09-15]`. Não existe mensagem nessa data.
   - **Evidência:** o `validar_adrs.py` cruza cada `[AAAA-MM-DD HH:MM]` citado com os exports do Slack e acusou a referência.
   - **Correção:** a mensagem certa é a pergunta do Thiago, em `[2023-09-12 10:15]`. A partir daí, o script recusa qualquer data sem hora.
3. **Fatos do HLD que pareciam verdade.**
   - **Erro:** o rascunho do HLD afirmava três coisas que não se sustentavam:
     - que "desde o postmortem existe alerta no Sentry" para 500 eventos em 5 minutos;
     - que o `lembretes:enfileirar` registrava o total no log;
     - que `DB::transaction` era um caso de consulta fora do escopo de tenant.
   - **Evidência:** o postmortem só lista o alerta como ação, e nenhuma fonte confirma que ele foi feito. O comando usa `$this->info`, que vai para a saída do console. O caso real de SQL fora do Eloquent é o `DB::raw` do `RelatorioFaltas`, que tem filtro explícito por `tenant_id`.
   - **Correção:** o alerta virou Needs Input, a frase do log foi corrigida e o risco 2 do HLD foi reescrito com os dois usos reais.
4. **Data que cairia fora da janela.**
   - **Erro:** o plano datava a ADR-001 (monólito) e a ADR-002 (PostgreSQL) pela ata do kickoff, 2019-04-02.
   - **Evidência:** os commits `c5c258b` e `92b00f0` ("vamos de blade puro") são de 2019-04-01. A própria ata diz que o Postgres "já" estava configurado. A data da ata ficaria depois do último commit que implementa as duas decisões.
   - **Correção:** as duas foram datadas pelo commit, com a explicação na ADR.
5. **Coisas que pareciam caminhos.**
   - **Erro:** as ADRs tinham entre crases rotas (`/api/v1`, `GET /anexos/{id}`), um pacote (`tymon/jwt-auth`), uma imagem Docker (`adobe/s3mock`) e uma pasta fora do git (`storage/app/anexos`).
   - **Evidência:** a extração dos caminhos citados com `git log main -- <caminho>` voltou vazia para esses cinco tipos. Um avaliador automático contaria isso como "caminho inventado".
   - **Correção:** tirei as crases de tudo o que não é arquivo do repositório e repeti a checagem até nenhum caminho ficar sem histórico.

Também evitei duas armadilhas das fontes, que não foram erros do agente porque ele as apontou antes de virarem texto:

- O `#geral` de 2023 diz que a unificação do banco "foi pra economizar no RDS". A ata da decisão diz explicitamente que não foi. Isso está registrado como divergência na [ADR-014](docs/adrs/ADR-014-schema-unico-com-tenant-id-e-escopo-global.md).
- O Slack de 2021 fala em "minio no compose de dev", mas o compose de hoje usa adobe/s3mock (`23ac85a`, 2025). O HLD descreve o HEAD, não o Slack.
