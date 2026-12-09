---
paths:
  - "meus-produtos/**/entregas/criativos/**"
  - "meus-produtos/**/entregas/conteudo-social/**"
  - "meus-produtos/**/entregas/furadeira/**"
---

# Modo de Imagem: como o Severino gera as imagens

> Vale para todo fluxo que termina numa imagem: criativo estático (29 formatos), carrossel, imagem da Furadeira, banner, imagens de página.

O aluno escolhe uma vez, no `/configurar-imagens`, como as imagens são geradas. A escolha fica no `.env`, na variável `IMAGEM_MODO` (não é segredo, pode ser lida com `grep "^IMAGEM_MODO=" .env | cut -d= -f2-`).

| IMAGEM_MODO | O que o fluxo faz depois que o aluno aprova o prompt |
|---|---|
| `codex` | Gera direto pela skill `gerar-imagens-gpt` (o Codex, com o plano do ChatGPT do aluno), sem perguntar como gerar. Salva a imagem na pasta da entrega e mostra o caminho. |
| `openrouter` | Segue o caminho da API do próprio fluxo (OpenRouter), sem perguntar como gerar. |
| `manual` | Entrega o prompt para colar no ChatGPT ou no Gemini, sem perguntar como gerar. |
| vazio ou ausente | Mantém o menu atual do fluxo ("Como você quer gerar a imagem?") e, no fim, avisa em uma linha que dá para deixar isso automático com o `/configurar-imagens`. |

Regras:

- O prompt continua sendo montado e aprovado como hoje. O modo só troca o que acontece depois da aprovação.
- O arquivo `.md` do criativo e os prompts continuam salvos em todos os modos.
- No modo `codex`, o pedido ao Codex usa o prompt aprovado do fluxo, sem reescrever, e grava a imagem com o nome que o fluxo já usa (ex.: `criativo-caixinha-{numero}-feed.png`). Uma versão Stories ou outras variações só depois que o aluno pedir, como no caminho da API.
- Se o modo `codex` falhar (Codex sem login, plano gratuito, limite do plano), diga em uma linha o motivo e ofereça o prompt para colar, sem trocar o `IMAGEM_MODO` sozinho.
- O aluno pode pedir outro caminho só naquela vez ("dessa vez me dá o prompt"). Atenda sem mudar o `.env`.
- Esta regra é do Claude. No Codex, a imagem é gerada pela ferramenta do próprio Codex, e o `IMAGEM_MODO` não se aplica.
