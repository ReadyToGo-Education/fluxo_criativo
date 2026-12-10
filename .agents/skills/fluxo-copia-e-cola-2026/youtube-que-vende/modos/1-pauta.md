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
3. Caminhos que o aluno já tem para levar o público (pular se o resumo já disser quais existem):
   ```
   Para onde você já consegue levar quem assiste aos seus vídeos?
   Pode digitar mais de um número.

   1. Live ou aula ao vivo
   2. Conversa no WhatsApp
   3. Grupo de WhatsApp ou comunidade
   4. Reunião com o comercial
   5. Lista de e-mail
   6. Página de vendas

   Digite os números (ou "nenhum", se ainda não tem):
   ```
   É a mesma lista de destinos do modo 2 e do modo 3.

## Como gerar

```
🔍 Próximo passo: pesquisar o nicho no YouTube e montar a lista de pautas da semana. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

1. Listar as dores e os desejos do público com as palavras dele (Urgências Ocultas + respostas do aluno), nunca com as palavras do especialista. Se o termo que o público digita na busca for um termo que o resumo manda evitar, ele entra no título e na descrição (é onde a busca acontece) e o roteiro segue com o vocabulário do produto.
2. Pesquisar, com `⏳ Passo X/3:` a cada frente:
   - **Sugestões de busca do YouTube** (o que o público digita): abrir pelo WebFetch o endereço público do autocompletar, `https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=pt-BR&q={termo}`, com os espaços do termo trocados por `+`. A resposta traz o termo consultado e a lista de buscas sugeridas. Fazer de 4 a 8 consultas: os termos centrais do nicho, as dores com as palavras do público e variações com "como", "por que", "funciona" e "para iniciantes". Guardar as buscas com as palavras exatas. O WebSearch não devolve essas sugestões.
   - **Vídeos do nicho:** WebSearch com `site:youtube.com {termo}` e com os canais de referência, para ver os títulos e os ângulos que já existem. Se o Apify estiver configurado (conferir só a presença com `grep -q "^APIFY_API_TOKEN=." .env && echo "presente" || echo "ausente"`, sem mostrar o valor), oferecer a busca pelo ator do YouTube que o `/youtube-dashboard` já usa (`streamers~youtube-scraper`), com os mesmos termos: ela traz visualizações, data e inscritos do canal de cada vídeo, o que permite achar os vídeos com muita visualização em relação ao tamanho do canal. Avisar em uma linha que a busca usa um pouco do crédito do Apify e só rodar com o "sim" do aluno. O token entra só dentro da chamada, pela regra "LEITURA SEGURA DO .env" do CLAUDE.md. Sem Apify, seguir pela web e dizer em uma linha que o `/configurar-apify` libera esses números numa próxima vez.
   - **Assuntos novos ou sazonais** do mercado (notícias, mudanças de regra, datas da época), pelo WebSearch.

   Sem acesso à web, trabalhar só com o produto e com o que o aluno contou, e dizer isso em uma linha.

   **Web sem o número:** o autocompletar mostra o que as pessoas digitam, mas não quantas; o WebSearch quase nunca traz visualização nem tamanho de canal. Quando faltar volume de busca ou visualização, a pauta entra mesmo assim, com a coluna "Sinal" marcada como hipótese, e o aluno recebe uma linha de explicação: "Estas pautas vieram do que o público digita na busca, mas a pesquisa não mostrou quantas pessoas buscam nem quanto os vídeos parecidos tiveram de visualização. Confira na busca do YouTube antes de gravar, como está em PARA VOCÊ CONFERIR."
3. Agrupar em temas e gerar de 10 a 15 pautas.
4. Para cada pauta: a dor que resolve, o pilar (Crescimento, Retenção ou Vendas, de `estrategia-do-canal.md`), o tipo (busca, tendência ou permanente), o ângulo diferente do que já existe, o sinal que a sustenta (o que foi visto na pesquisa ou "hipótese") e o próximo passo que ela aquece. O próximo passo usa só os caminhos que o aluno tem (resposta da pergunta 3 ou resumo). Com "nenhum", o próximo passo é o vídeo seguinte do canal, e as 3 primeiras pautas ganham, cada uma, uma linha sugerindo o caminho mais simples de criar para o produto (página pelo `/lt-pagina` no low ticket ou pelo `/pagina-de-vendas` nos outros, ou um grupo de WhatsApp).
5. Priorizar as 3 primeiras: maior dor, mais perto da venda, mais fácil de gravar.

**Nada de número inventado.** Volume de busca e visualização só quando foram vistos na pesquisa. O resto entra marcado como hipótese.

O título provisório de cada pauta segue o Light Copy: afirmação, sem pergunta e sem promessa vaga.

## Formato da entrega

```
DORES DO PÚBLICO (com as palavras dele)
- ...

O QUE A PESQUISA MOSTROU
- Buscas reais do autocompletar: {termos exatos}
- {o que os vídeos do nicho e os assuntos do momento mostraram, em 2 a 4 linhas}

PAUTAS
| # | Pauta | Dor | Pilar | Tipo | Ângulo | Sinal | Próximo passo |

AS 3 PARA GRAVAR PRIMEIRO
1. {pauta}: {por quê, em 1 linha}

PARA VOCÊ CONFERIR COM OS PRÓPRIOS OLHOS
- {hipóteses que a pesquisa não confirmou e onde olhar: comentários, busca do YouTube}

FONTES (consultadas em {AAAA-MM-DD})
- Autocompletar do YouTube: {termos consultados}
- {título da página ou do vídeo} · {site ou canal} · {data de publicação, quando houver} · {link}
- Apify, se usado: {termos buscados}
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/pautas-{AAAA-MM-DD}.md`

## Próximo passo sugerido

Modo 2 (roteiro com retenção) para a pauta número 1.
