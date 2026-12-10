# Modo 2. Pacote de publicação (SEO)

Monta o que vai no YouTube na hora de publicar: títulos, descrição, termos de busca, tags e capítulos. O objetivo é atrair a pessoa certa e levar ela para o próximo passo do negócio, não só ser encontrado.

## O que já vem do produto (não perguntar)

Público, produto, tom do comunicador (`## Identidade do Comunicador`) e Urgências Ocultas, do `resumo-produto.md`. Se o roteiro do vídeo foi feito no modo 4, ler o arquivo salvo em `entregas/youtube/` em vez de pedir de novo.

## Perguntas (uma por vez, só as que faltam)

1. O conteúdo do vídeo:
   ```
   Me passe o conteúdo do vídeo:

   1. Link do vídeo no YouTube (eu busco a legenda)
   2. Vou colar a transcrição ou o roteiro
   3. Usar o roteiro que fizemos no modo de roteiro

   Digite o número:
   ```
   - **1:** anunciar `🔍 Próximo passo: buscar a transcrição do vídeo no YouTube. Tempo estimado: cerca de 30 segundos.` e rodar `scripts/transcrever-youtube.py "<link>" --out "meus-produtos/{ativo}/entregas/youtube/_transcricao-{slug}.txt"`, tratando os códigos de saída como o `gestor-pedagogico` faz (sem legenda, vídeo privado ou fora do ar: pedir a transcrição colada). Vídeo ainda não publicado: o aluno pega a legenda no YouTube Studio, em Legendas, ou cola o roteiro.
2. O próximo passo do vídeo:
   ```
   Para onde esse vídeo precisa levar a pessoa?

   1. Lista de presença da live ou aula semanal
   2. WhatsApp
   3. Grupo ou comunidade
   4. Reunião com o comercial
   5. Página de vendas

   Digite o número:
   ```
3. O link do próximo passo (e outros links que o aluno queira na descrição). Nunca inventar endereço. O link recebe o rastreio no padrão `sck` (`.claude/rules/rastreio/rastreio-de-vendas.md`): `sck=youtube|{slug-do-video}|descricao|`, com a barra codificada como `%7C`.

## Como gerar

```
🔍 Próximo passo: montar o pacote de publicação do vídeo. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

1. Resumir em 2 linhas a promessa que o vídeo realmente cumpre.
2. Identificar a dúvida central que alguém digitaria na busca para chegar nesse vídeo.
3. Listar até 5 termos de busca coerentes com o conteúdo, sem inventar volume de busca nem tendência.
4. Escrever 5 títulos com ângulos diferentes: dúvida direta (escrita como afirmação ou "como...", sem ponto de interrogação), resultado, erro comum, comparação e notícia ou atualidade (só quando fizer sentido). Até 60 caracteres, termo principal no começo quando possível. Filtro de copy: palavras que só o público usa.
5. Marcar os 2 melhores e explicar por que cada um traz o clique do público certo.
6. Descrição pronta para colar:
   - 2 primeiras linhas com o benefício e o termo principal (é o que aparece antes do "mais");
   - resumo do que a pessoa aprende;
   - convite para o próximo passo com o link rastreado;
   - links aprovados pelo aluno.
7. De 8 a 15 tags relevantes, sem repetição artificial.
8. Capítulos só quando a transcrição tiver tempos reais. Sem tempos, entregar a estrutura sem minutos.
9. Conferir se título, capa, abertura do vídeo e convite contam a mesma história.

Só fatos que estão no material. Resultado financeiro só com número e contexto dados pelo aluno. Depoimento nunca é alterado.

## Formato da entrega

```
PROMESSA E PÚBLICO
5 TÍTULOS (os 2 recomendados marcados, com o motivo)
DESCRIÇÃO PRONTA PARA COLAR
TERMOS DE BUSCA E TAGS
CAPÍTULOS (ou estrutura sem minutos)
O QUE REVISAR ANTES DE PUBLICAR
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/seo-{slug-do-video}.md`

## Próximo passo sugerido

Modo 3 (capas) com os 2 títulos recomendados. No YouTube: escolher 1 dos 5 títulos, colar a descrição e as tags.
