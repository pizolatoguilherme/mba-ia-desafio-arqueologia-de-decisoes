# ADR-013: Criptografia em nível de campo para CPF e notas clínicas, com hash com chave para a busca por CPF

- **Status:** Accepted
- **Data:** 2022-05-04

## Contexto e problema

Depois do deploy travado de abril de 2022, a equipe começou a avaliar unificar os dados das clínicas, hoje separados por schema ([ADR-004](ADR-004-isolamento-por-schema-por-clinica.md)), e consultou a DPO, Paula Mendes. Em 2022-05-03 ela respondeu por escrito. A unificação "não é proibida, mas muda o nível de proteção que hoje vem 'de graça' pela separação" (`contexto/emails/2022-05-03-dpo-criptografia.md`).

O problema era proteger dados sensíveis, como CPF e notas clínicas, num cenário sem separação física entre clínicas, sem perder a busca por CPF que a recepção usa o tempo todo.

## Fatores de decisão

- Quem olhar diretamente a tabela deve ver só texto embaralhado. Só a aplicação, com a chave, consegue ler (e-mail, item 1).
- Uma consulta mal escrita que traga registros de outra clínica não pode expor os dados em texto claro (e-mail, item 2).
- A busca por CPF precisa continuar funcionando (e-mail, item 3).
- As chaves ficam separadas do banco (e-mail, item 3).

## Opções consideradas

1. **Confiar só na criptografia em repouso do banco gerenciado.** Insuficiente segundo a DPO: protege contra o roubo do disco ou de um backup, "não protege contra acesso pela aplicação nem contra consultas" (e-mail, item 2).
2. **Criptografia campo a campo de CPF e notas clínicas pela aplicação, com uma "impressão digital" do CPF (hash com chave) para a busca.** Recomendada pela DPO (itens 1 e 3).
3. **Unificar primeiro e "criptografar depois".** A DPO não recomenda (item 4).

## Decisão

Opção 2. Rafael responde em 2022-05-04: "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu". Ele encaminha a resposta ao time no mesmo dia (`contexto/emails/2022-05-03-dpo-criptografia.md`, mensagens de 2022-05-04).

A implementação teve quatro partes:

- cast `encrypted` do Laravel em `pacientes.cpf` e `agendamentos.notas_clinicas` (`1be1d22`);
- coluna `cpf_hash`, um HMAC-SHA256 com a chave própria `CPF_HASH_KEY`, para a busca (`98ff77d`, `app/Criptografia/HashCpf.php`);
- comando para criptografar os dados existentes em todos os schemas (`1896d92`);
- testes (`0b019de`).

A ata de 2022-05-20 registra que os casts e o `cpf_hash` estavam em produção desde 17/05 e põe a conversão completa como condição para a unificação ([ADR-014](ADR-014-schema-unico-com-tenant-id-e-escopo-global.md)).

## Consequências

### Positivas

- Quem olha a tabela diretamente vê CPF e notas clínicas criptografados (e-mail, item 1).
- A busca exata por CPF continua funcionando pelo `cpf_hash` (`PacienteController::busca`). O cadastro também usa o hash para recusar CPF duplicado (`PacienteController::store`).
- A unificação dos schemas ficou possível com a condição da DPO cumprida (`contexto/atas/2022-05-20-reuniao-tenancy.md`, "Condição para a migração").

### Negativas

- O CPF criptografado "não pode ser pesquisado diretamente" (e-mail, item 3). A busca passa a depender do hash com chave, que só encontra o CPF completo.
- Há mais uma chave secreta para guardar fora do banco (`CPF_HASH_KEY`, `config/app.php`), além da chave de criptografia da aplicação (e-mail, item 3).
- Os dados existentes precisaram de conversão em todos os schemas, e a ata deixou a confirmação como pendência para 2022-05-27 (`1896d92`; ata, "Responsáveis e próximos passos").

## Evidências

- **Commits:**
  - `1be1d22`: criptografia de CPF e notas clínicas;
  - `98ff77d`: busca por CPF com hash;
  - `1896d92`: criptografar dados existentes;
  - `0b019de`: testes.
- **Arquivos:**
  - `app/Models/Paciente.php`;
  - `app/Models/Agendamento.php`;
  - `app/Criptografia/HashCpf.php`;
  - `app/Console/Commands/CriptografarDadosPacientes.php`;
  - `tests/Feature/CriptografiaTest.php`.
- **Rastros:**
  - `contexto/emails/2022-05-03-dpo-criptografia.md`;
  - `contexto/atas/2022-05-20-reuniao-tenancy.md` ("Condição para a migração").
