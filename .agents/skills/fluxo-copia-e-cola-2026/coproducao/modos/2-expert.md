# Modo 2. Ficha do expert em 5 pilares

Avalia até 4 candidatos pelos 5 pilares de `metodo-coproducao.md` e diz o tipo de cada um (já vende ou tem audiência). Seguidor não decide.

## O que já vem do projeto (não perguntar)

Nicho escolhido, palavras de busca e narrativa do nicho (do `nichos-*.md`), e os experts já listados no `projeto.md` com a situação de cada um. Se o projeto ainda não tem nicho, perguntar o nicho em uma linha ou oferecer o modo 1.

## Perguntas (uma por vez, só as que faltam)

1. Candidatos:
   ```
   Você já tem candidatos a expert?

   1. Sim, vou colar os perfis (até 4)
   2. Não, quero que você procure candidatos no nicho

   Digite o número:
   ```
   - Com 1: pedir os links ou @ na mensagem seguinte. Se vierem mais de 4, mostrar a lista e pedir que o aluno escolha 4: "No máximo 4 candidatos por vez. Uma lista longa é sinal de que o filtro ainda não foi feito."
   - Com 2: procurar no YouTube pela web e no Instagram pelas palavras do modo 1, e mostrar de 6 a 8 perfis com 1 linha cada (o que ensina, tamanho aproximado, sinal de venda). O aluno escolhe até 4 pelos números.
2. Relação prévia (uma vez, para todos):
   ```
   Você já conhece algum desses experts, comprou algo dele ou já conversou com ele?
   (ex: "comprei o curso do segundo", "sigo o primeiro há dois anos")
   Se não, responda "não".
   ```

## Como gerar

```
🔍 Próximo passo: montar a ficha de {N} experts pelos 5 pilares. Tempo estimado: 3 a 5 minutos.
```

Para cada candidato, um `⏳ Passo X/{N}: ficha de {perfil}.`:

1. Ler o que é público: bio, últimos posts ou vídeos, frequência de postagem, comentários (o que o público pergunta, se o expert responde), link da bio, anúncios ativos na Biblioteca da Meta, produtos à venda. Para leitura mais funda do Instagram, oferecer o `/dados-instagram @perfil` (usa a Apify, se estiver configurada).
2. Preencher o modelo de `modelos/ficha-do-expert.md`. Cada pilar com a evidência vista e o link. O que não dá para ver de fora fica "a confirmar", nunca "passa".
3. Veredito por candidato. Pilar que falha com evidência clara descarta o expert, com o motivo em uma linha.
4. Ordem de prioridade dos que seguem, com o porquê: quem tem mais pilares confirmados e onde o coprodutor mais soma.

**Nada inventado.** Número de seguidores com a data da consulta; faturamento, número de alunos e resultado de aluno só se estiverem públicos e com link.

## Formato da entrega

```
RESUMO
| Expert | Tipo | Pilares que passam | A confirmar | Veredito |

{uma ficha por candidato, no modelo}

ORDEM PARA A APROXIMAÇÃO
1. {expert}: {por quê, em 1 linha}
```

## Salvar

`meus-produtos/_coproducao/{projeto}/fichas-expert-{AAAA-MM-DD}.md`. Atualizar a tabela de experts do `projeto.md` (descartados com o motivo).

## Próximo passo sugerido

Modo 3 (roteiro de aproximação) para o primeiro da ordem.
