---
name: "source-command-rastreamento-servidor"
description: "Montar o rastreamento de vendas pelo servidor. Um robô na Cloudflare recebe a venda aprovada da Hotmart e manda a compra direto para a Meta pela API de Conversões, com a origem de cada venda. Começa pelos pré-requisitos (domínio próprio e conta na Cloudflare) e o custo de cada um, e só monta se o aluno quiser seguir."
---

# source-command-rastreamento-servidor

Use esta skill quando o usuário pedir o comando `/rastreamento-servidor` do workshop (ou `rastreamento-servidor`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/rastreamento-servidor.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Rastreamento no Servidor

Acione a skill `rastreamento-servidor` e siga o roteiro dela, a partir do Passo 0 (pré-requisitos e custos). Não pular o Passo 0, mesmo que o aluno diga que já tem tudo: mostrar a lista e pedir a confirmação.

Regras resumidas:
- Precisa de domínio próprio, conta na Cloudflare, pixel com token da API de Conversões e checkout na Hotmart (o único testado). Sem domínio próprio, não seguir.
- Roda só no Claude do computador (app, aba Code).
- O Claude executa tudo o que não pede login, senha ou clique em painel de terceiro, e guia o aluno no resto.
- Segredos só no `.env` e nos segredos do Worker, nunca em arquivo, comando exibido ou chat.
- Ligar em produção passa pelo bloco de confirmação 🛡️.
