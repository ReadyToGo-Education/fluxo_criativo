# Modo 1. Pauta da semana

Decide sobre o que gravar. O assunto decide quem chega ao canal, então a pauta vem antes do roteiro, do título e da capa.

## O que já vem do produto (não perguntar)

Do `resumo-produto.md`: público, produto e preço, Quadro, Furadeira, as 70 Urgências Ocultas (fonte principal das dores, dúvidas e desejos, já com as palavras do público) e a síntese da pesquisa de mercado. Se a tarefa pedir os vídeos do nicho, ler só a seção de YouTube da `pesquisa-mercado.md` indicada na tabela "Onde está o detalhe completo" do resumo.

Se existir `meus-produtos/{ativo}/entregas/youtube-dashboard/insights.json` (do `/youtube-dashboard`), ler os vídeos do próprio canal que mais performaram e usar como sinal do que o público dele já responde.

## Perguntas (uma por vez, só as que faltam)

1. Canais de referência:
   ```
   Tem canais de referência no seu nicho (concorrentes ou inspirações)?
   Cole os nomes ou links, ou responda "não tenho" que eu procuro.
   ```
2. Perguntas reais que o público já faz:
   ```
   Quais perguntas o seu público mais faz nos comentários, no direct ou no WhatsApp?
   (ex: "quanto tempo leva para ver resultado", "serve para quem trabalha o dia todo")
   Se preferir pular, responda "pular": eu uso as dúvidas que já estão no seu produto.
   ```

## Como gerar

```
🔍 Próximo passo: pesquisar o nicho no YouTube e montar a lista de pautas da semana. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

1. Listar as dores e os desejos do público com as palavras dele (Urgências Ocultas + respostas do aluno), nunca com as palavras do especialista.
2. Pesquisar na web (WebSearch), com `⏳ Passo X/Y:` a cada frente:
   - sugestões de busca do YouTube para os termos do nicho;
   - vídeos com muita visualização em relação ao tamanho do canal, nos canais de referência ou nos que aparecerem;
   - assuntos novos ou sazonais do mercado (notícias, mudanças de regra, datas da época).
   Sem acesso à web, trabalhar só com o produto e com o que o aluno contou, e dizer isso em uma linha.
3. Agrupar em temas e gerar de 10 a 15 pautas.
4. Para cada pauta: a dor que resolve, o pilar (Crescimento, Retenção ou Vendas, de `estrategia-do-canal.md`), o tipo (busca, tendência ou permanente), o ângulo diferente do que já existe e o próximo passo que ela aquece (live, WhatsApp, grupo, reunião, página).
5. Priorizar as 3 primeiras: maior dor, mais perto da venda, mais fácil de gravar.

**Nada de número inventado.** Volume de busca e visualização só quando foram vistos na pesquisa. O resto entra marcado como hipótese.

O título provisório de cada pauta segue o Light Copy: afirmação, sem pergunta e sem promessa vaga.

## Formato da entrega

```
DORES DO PÚBLICO (com as palavras dele)
- ...

PAUTAS
| # | Pauta | Dor | Pilar | Tipo | Ângulo | Próximo passo |

AS 3 PARA GRAVAR PRIMEIRO
1. {pauta}: {por quê, em 1 linha}

PARA VOCÊ CONFERIR COM OS PRÓPRIOS OLHOS
- {hipóteses que a pesquisa não confirmou e onde olhar: comentários, busca do YouTube}
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/pautas-{AAAA-MM-DD}.md`

## Próximo passo sugerido

Modo 4 (roteiro com retenção) para a pauta número 1.
