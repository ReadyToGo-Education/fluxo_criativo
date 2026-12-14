# Modo 6. VSL de upsell em 9 blocos

Roteiro de um vídeo de cerca de 3 minutos, falado em primeira pessoa pelo expert, para a página que abre logo depois da compra do produto de entrada. Vem junto a mensagem de WhatsApp que leva o comprador até essa página. É um roteiro curto e próprio do upsell: a VSL longa de página de vendas continua no comando de VSL do Severino.

## O que já vem do produto (não perguntar)

Do `resumo-produto.md` do produto ativo (o produto de entrada): nome, o que resolve (Quadro e Furadeira), público, tom do comunicador, objeções. Do `meus-produtos/{ativo}/depoimentos.md`: depoimentos com `Pode usar na página: sim`, para a autoridade. Do plano de início (modo 5), se existir: o upsell já escolhido.

## Perguntas (uma por vez, só as que faltam)

1. Produto oferecido agora:
   ```
   Qual produto entra como upsell?

   {lista numerada dos outros produtos em meus-produtos/, se houver}
   {N}. Outro (vou descrever)

   Digite o número:
   ```
   Se for produto do Severino, ler o resumo dele. Se for "Outro": nome e o que ele resolve, em 1 mensagem.
2. Entregáveis do upsell (só se o resumo dele não disser):
   ```
   O que a pessoa recebe no {upsell}?
   (ex: "8 aulas, 2 bônus de planilha, grupo de suporte por 60 dias")
   ```
3. Autoridade (só se o resumo e os depoimentos não trouxerem número real):
   ```
   Quais números reais mostram a autoridade de {expert}?
   (ex: "12 anos de experiência", "1.300 alunos", "atende em consultório desde 2015")
   Se não tiver número, responda "não tenho" que eu uso a história dele.
   ```
4. Preço e condição:
   ```
   Qual o preço cheio do {upsell} e o preço com desconto só nesta página?
   (ex: "R$ 297 por R$ 147")
   ```
5. Garantia:
   ```
   Qual o prazo de garantia do {upsell}?

   1. 7 dias
   2. 15 dias
   3. 30 dias
   4. Outro

   Digite o número:
   ```

## Como gerar

```
🔍 Próximo passo: escrever a VSL de upsell em 9 blocos e a mensagem pós-compra. Tempo estimado: cerca de 90 segundos.
```

Fala de cerca de 140 palavras por minuto (3 minutos, perto de 430 palavras). Os 9 blocos, nesta ordem:

| # | Bloco | Minuto | Palavras | O que diz |
|---|---|---|---|---|
| 1 | Abertura | 0:00 | cerca de 35 | Parabéns, acesso liberado e um motivo concreto para não fechar a página agora |
| 2 | Reforço | 0:15 | cerca de 60 | O que o produto de entrada já resolve e por que a pessoa já está na frente de quem não comprou |
| 3 | Tese | 0:40 | cerca de 70 | O limite que o primeiro produto deixa e por que esse limite existe, com uma analogia |
| 4 | Problema nomeado | 1:10 | cerca de 60 | A cena real em que a pessoa trava, com as palavras do público (Urgências Ocultas) |
| 5 | Ponte | 1:35 | cerca de 35 | O primeiro resolve {X}, o segundo resolve {Y}, e a ligação entre os dois |
| 6 | Entregáveis e autoridade | 1:50 | cerca de 70 | O que recebe e por que o expert pode ensinar isso, com números reais |
| 7 | O que muda na vida | 2:20 | cerca de 35 | O Decorado: o que muda depois do resultado (tempo, dinheiro, reconhecimento) |
| 8 | Oferta | 2:35 | cerca de 45 | Preço cheio e o desconto que só existe nesta página |
| 9 | Garantia e chamada | 2:55 | cerca de 30 | O prazo de garantia e o que clicar agora |

Regras do roteiro, além do Light Copy:
- Linguagem simples e frases curtas, para ser falado. Primeira pessoa, na voz do expert.
- O upsell continua de onde o primeiro produto parou. Nunca diminuir o produto que a pessoa acabou de comprar: ele resolve o que prometeu, e o upsell resolve o passo seguinte.
- Sem promessa vaga: cada promessa com prazo, número ou situação concreta.
- Desconto e prazo só se forem reais. A condição "só nesta página" vale apenas se a plataforma de venda mostrar essa página só a quem comprou.
- Depoimento, número de alunos e resultado só do `depoimentos.md` ou da resposta do aluno. Sem dado, a autoridade vem da história do expert; nunca inventar.
- 1 a 3 elementos literários (`/elementos-literarios`), com a analogia do bloco 3 contando como um deles.

A **mensagem de WhatsApp pós-compra** (2 versões curtas): parabéns pela compra, acesso liberado, um motivo honesto para ver o vídeo antes de começar, e o link da página do upsell com o rastreio `sck=whatsapp%7Cupsell-{slug}%7Cpos-compra%7Cmsg-1` (`.claude/rules/rastreio/rastreio-de-vendas.md`). Sem alarme falso ("preciso que confirme", "atenção", "urgente"): o acesso já está liberado e a mensagem diz isso.

Roteiro e mensagem passam pelo Manual da Copy e pela revisora antes de aparecer.

## Formato da entrega

```
VSL DE UPSELL: {produto de entrada} para {upsell}
Duração: cerca de 3 minutos · Voz: {expert}, primeira pessoa

| Minuto | Bloco | Fala | Texto na tela (opcional) |

MENSAGEM PÓS-COMPRA NO WHATSAPP
Versão A: ...
Versão B: ...

PÁGINA DO UPSELL (o que precisa ter)
- Vídeo no topo, sem distração
- Botão de compra de um clique da plataforma: "{texto do botão}"
- Link de recusa: "{texto}"
- Garantia em 1 linha
```

## Salvar

`meus-produtos/{ativo}/entregas/coproducao/vsl-upsell-{slug-do-upsell}.md` e cada versão aprovada da mensagem em `meus-produtos/{ativo}/entregas/coproducao/mensagens/pos-compra-{a | b}.txt`.

## Depois de salvar

- **Gravar:** o expert grava com o roteiro; se ele preferir avatar, `/video-heygen`. Edição com `/video-editar`.
- **Página:** a página do upsell é simples (vídeo, oferta, botão de um clique, recusa). Montar pelo `/pagina-lovable` ou no editor de página de upsell da própria plataforma de venda.
- **Mensagem pós-compra:** o melhor caminho é automático, uma mensagem por compra, disparada pela integração de WhatsApp da plataforma de venda ou da ferramenta que o expert já usa: o aluno cola a versão aprovada lá. Para compradores que já existem, envio em levas pelo `envio-whatsapp.md`.
- **Medir:** taxa de upsell (compras do upsell divididas pelas compras do produto de entrada) na primeira semana; se ficar baixa, testar a versão B da mensagem antes de mexer no vídeo.
