---
name: "source-command-app-saas"
description: "Lê o perfil do produto ativo, sugere 10 ideias de mini-SaaS relevantes para os alunos do infoprodutor e, após a escolha, gera o PRD completo com schema, telas, user stories e prompt técnico pronto para colar no Lovable.dev. No modo \"App do material\", monta o app de acompanhamento do e-book de implementação aprovado (PWA, mesmo visual do material), sem as 10 ideias."
---

# source-command-app-saas

Use esta skill quando o usuário pedir o comando `/app-saas` do workshop (ou `app-saas`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/app-saas.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# App SaaS. Gerador de Épicos para Alunos

Acione a skill `app-saas` do plugin `workshop-marketing` e siga o roteiro.

## Escolha do modo

- Veio do `/lt-criar-produto` ou o aluno pediu o app do material ou do e-book: **modo App do material**, direto.
- Existe `meus-produtos/{slug}/entregas/produto/ebook-*.md` e o aluno só chamou `/app-saas`: perguntar uma vez, com opções numeradas, se quer o app do material ou uma ferramenta nova (10 ideias).
- Nos outros casos: **modo Ideias**.

## Modo Ideias

1. Ler `meus-produtos/.ativo` para pegar o slug do produto ativo.
2. Ler `meus-produtos/{slug}/resumo-produto.md` (resumo do produto; se não existir, gerar conforme "Contexto Persistente do Negócio" no CLAUDE.md).
3. Listar arquivos em `meus-produtos/{slug}/` para ver o que já existe.
4. Gerar 10 ideias de mini-SaaS relevantes para o público do produto (tracker, diagnóstico, planner, gerador, checklist interativo, simulador, comparador, dashboard, calculadora, biblioteca de recursos).
5. Perguntar qual ideia o usuário quer desenvolver (aceitar número, mistura ou pedido de novas ideias).
6. Gerar o PRD completo: visão geral, problema resolvido, público-alvo, user stories, schema do banco (máximo 5 tabelas), telas na ordem de navegação, regras de negócio, identidade visual puxada do resumo-produto.md e prompt técnico para o Lovable.dev.
7. Mostrar tudo e pedir aprovação.
8. Salvar em `meus-produtos/{slug}/entregas/apps/{slug-do-epic}.md` após aprovação.
9. Orientar os próximos passos no Lovable.

## Modo App do material

1. Ler o resumo do produto, o e-book aprovado (`entregas/produto/ebook-{slug}.md`) e o bloco IDENTIDADE VISUAL do `entregas/produto/prompt-imagens-{slug}.md` (se faltar o prompt das imagens, montar o bloco perguntando só o estilo).
2. Perguntar uma vez se a área do dono vai ligar à plataforma de pagamento ou mostrar só dados de uso.
3. Montar o PRD e o prompt com missões, calendário, hábitos, níveis e medalhas, consulta rápida e diário preenchidos a partir do e-book, satisfação dentro do app, PWA e a área do dono.
4. Copiar o bloco IDENTIDADE VISUAL palavra por palavra e acrescentar a paleta em HEX, a fonte aprovada e os ícones Lucide do nicho.
5. Manter os blocos de autenticação, rotas, segurança e perfis.
6. Mostrar, pedir aprovação e salvar em `meus-produtos/{slug}/entregas/apps/app-material-{slug}.md`.

## Regras

- No modo Ideias, nunca gerar o PRD sem o usuário ter escolhido uma ideia. O modo App do material é a única exceção.
- Schema simples, máximo 5 tabelas de negócio.
- Nunca entregar código. Apenas especificação + prompt.
- Carregar `.claude/rules/seguranca/checklist-seguranca.md` antes de gerar o prompt e conferir o PRD contra os 10 itens antes de mostrar.
- Receita, cancelamentos e valor por cliente só com integração real de pagamento. Chaves só nos segredos do backend, nunca no prompt nem no código do navegador. Nunca número inventado.
- Prompt para o Lovable sempre em português do Brasil, direto e sem markdown interno.
- Identidade visual puxada do `resumo-produto.md` (modo Ideias) ou do bloco IDENTIDADE VISUAL do material (modo App do material).
- Não usar travessão em nenhum texto exibido.
- Não usar ponto de exclamação.
