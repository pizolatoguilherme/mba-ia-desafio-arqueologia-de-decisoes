# ADR-001: Monólito em PHP com Laravel e telas renderizadas no servidor com Blade

- **Status:** Accepted
- **Data:** 2019-04-01
- **relates to:** [ADR-008: API REST versionada na URL, dentro do monólito](ADR-008-api-rest-versionada-na-url.md)

## Contexto e problema

Em abril de 2019 a Horalis precisava colocar um MVP em produção em **três meses** para três clínicas parceiras. O prazo era inegociável porque a primeira mensalidade começava a contar em julho. O escopo cabia em formulários e listagens:

- agenda por profissional;
- cadastro de pacientes;
- marcação, remarcação e cancelamento;
- lembrete por e-mail;
- relatório do mês.

O time técnico eram duas pessoas, Rafael (CTO) e Juliana. Fonte: `contexto/atas/2019-04-02-kickoff-tecnico.md`, seções 1 e 2.

O problema era escolher a stack e a forma de construir o sistema.

## Fatores de decisão

- O time domina PHP e Laravel e já entregou projetos assim (ata, seção 2).
- Com três meses, não há espaço para aprender uma stack nova nem para manter dois projetos (API + front).
- As telas do MVP não pedem interface muito dinâmica.

## Opções consideradas

1. **Monólito em PHP com Laravel, telas em Blade, sem front-end separado.**
2. **Back-end em Node com uma SPA em React.** Descartada porque ninguém do time tinha experiência real com essa combinação e o prazo não comportava a curva de aprendizado (ata, seção 2).

## Decisão

Opção 1.

O commit `c5c258b` cria o projeto em Laravel 5.8 em 2019-04-01. No mesmo dia, o `92b00f0` remove o front-end do skeleton (`package.json`, `webpack.mix.js`, `resources/js`, `resources/sass`) com a mensagem "remove frontend do skeleton, vamos de blade puro". O kickoff do dia seguinte registra a decisão e os motivos. O `docs/ARQUITETURA.md` de 2019 descreve o resultado: "monólito Laravel (5.8) com as telas renderizadas no servidor em Blade. Não existe front-end separado nem build de JavaScript".

**Sobre a data:** os dois commits são de 2019-04-01, um dia antes do kickoff. A ADR usa a data do commit porque é o primeiro registro da decisão. A ata de 2019-04-02 não marca o início dela: confirma e justifica o que já estava no repositório.

## Consequências

### Positivas

- O MVP entrou no ar para as três parceiras em 2019-07-01 (`contexto/slack/arquitetura.md`, [2019-07-01 09:00]).
- Um único projeto e um único deploy. Em 2021, a API do app do paciente foi colocada no mesmo monólito, em `routes/api.php`, sem um segundo serviço ([ADR-008](ADR-008-api-rest-versionada-na-url.md); Slack, [2021-02-17 10:03]).

### Negativas

- O próprio Rafael registrou que a escolha "pode fazer sentido rever no futuro se houver app ou front mais rico" (ata, seção 2). Quando o app veio, o monólito passou a ter duas interfaces para manter: o painel em Blade e a API em /api/v1.
- O framework precisou de atualizações sucessivas:
  - 5.8 → 6 (`5f57d55`);
  - 8 (`2069974`);
  - 9 (`9cae2ef`);
  - 10 (`40d1dc9`).

  Cada uma teve commit de ajuste em seguida: `607f9c8`, `110855e`, `d83fcc2` e `9e96e89`.

## Evidências

- **Commits:**
  - `c5c258b`: projeto inicial (Laravel 5.8);
  - `92b00f0`: remove o frontend do skeleton;
  - `5a498bb`: layout base do painel em Blade;
  - `40d1dc9`: upgrade para Laravel 10 e PHP 8.2, o estado atual.
- **Arquivos:**
  - `composer.json`;
  - `webpack.mix.js` (removido em `92b00f0`);
  - `resources/views/layouts/painel.blade.php`;
  - `routes/web.php`.
- **Rastros:**
  - `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2);
  - `docs/ARQUITETURA.md` ("Visão geral");
  - `contexto/slack/arquitetura.md` ([2019-07-01 09:00], [2021-02-17 10:03]).
