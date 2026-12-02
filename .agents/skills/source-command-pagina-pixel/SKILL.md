---
name: "source-command-pagina-pixel"
description: "Instalar Meta Pixel (Facebook Pixel) numa página HTML pronta. Configura os eventos certos pro tipo de página (vendas, captura, obrigado, inscrição C10X) e suporta Conversions API opcional. Skill de infraestrutura, roda depois da página estar pronta."
---

# source-command-pagina-pixel

Use esta skill quando o usuário pedir o comando `/pagina-pixel` do workshop (ou `pagina-pixel`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/pagina-pixel.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Página Pixel. Instalação de Meta Pixel

Instala Meta Pixel num arquivo HTML existente, sem mexer na copy. Configura PageView + eventos específicos do tipo de página.

## Usage

```
/pagina-pixel
```

## O Que Fazer

Acione a skill `pagina-pixel` do plugin `workshop-marketing` e siga o roteiro:

1. Ler `meus-produtos/.ativo` e checar `META_PIXEL_ID` no `.env` sem abrir o arquivo (`grep "^META_PIXEL_ID=" .env | cut -d= -f2-`; o ID não é segredo). Se a página estiver numa plataforma (checkout Hotmart, Kiwify, Cartpanda, WordPress, Hotmart Pages, Elementor, Lovable), seguir `references/pixel-plataformas.md` da skill.
2. Coletar (uma pergunta por vez): qual página, Pixel ID, tipo de página, se quer Conversions API.
3. Tipos de página suportados:
   - Vendas: PageView + ViewContent + InitiateCheckout no clique do CTA.
   - Captura: PageView + Lead no submit.
   - Obrigado de venda: PageView + Purchase.
   - Obrigado de captura: PageView + CompleteRegistration.
   - Inscrição C10X: PageView + Lead no submit.
4. Verificar se já existe pixel instalado. Se existir, perguntar antes de substituir.
5. Editar o HTML: bloco principal logo após `<head>`, eventos extras antes de `</body>`.
6. Salvar o Pixel ID em `META_PIXEL_ID` no `.env` pelo comando de gravação simples (item 4 da "LEITURA SEGURA DO .env" do CLAUDE.md), para as próximas páginas e para o `/trafego-criar-campanha`.
7. Backup em `meus-produtos/{ativo}/entregas/paginas/.backup-pixel-{timestamp}.html` antes de sobrescrever.
8. Mostrar resumo final + instruções de teste com Meta Pixel Helper.
9. Sugerir próximos passos: `/pagina-checkout`, `/pagina-lovable`, `/copy-anuncio`.

## Regras Resumidas

- Nunca pedir login do Facebook Business. Só Pixel ID e Access Token (se CAPI), colados no chat.
- Nunca duplicar pixel sem perguntar, e nunca instalar o mesmo pixel duas vezes no mesmo funil (código no `<head>` e plugin ao mesmo tempo).
- Sempre criar backup antes de sobrescrever.
- Pixel ID vai para `META_PIXEL_ID` e Test Event Code para `META_PIXEL_TEST_EVENT_CODE` no `.env` (não são segredo, gravação simples do item 4).
- Access Token da API de Conversões vai para `META_PIXEL_CAPI_TOKEN` no `.env` (sensível). Presença: só `grep -q "^META_PIXEL_CAPI_TOKEN=." .env`, mostrando "presente" ou "ausente", nunca o valor. Gravação em duas chamadas (item 4 da "LEITURA SEGURA DO .env"): a primeira apaga a linha antiga e garante a quebra de linha, a segunda só faz o `printf` com o valor colado. Depois, confirmar só com "salvo".
- Nunca abrir o `.env` com Read, Edit ou Write, nem com `cat` ou `grep` que imprima linha de token.
- Não usar travessão em nenhum texto exibido.
