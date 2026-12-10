# Modo 6. Live que vende

Planeja a live ou aula semanal: o ponto onde o público aquecido pelos vídeos encontra a oferta. Entrega conteúdo de verdade e vende no fim.

## O que já vem do produto (não perguntar)

Do `resumo-produto.md`: público, produto e preço, Quadro, Furadeira, Decorados principais, as 5 objeções com o argumento mais forte de cada e os Argumentos Incontestáveis. Provas: `meus-produtos/{ativo}/depoimentos.md`, só as entradas com `Pode usar na página: sim` (regra `.claude/rules/copy/depoimentos-do-produto.md`). Nenhum depoimento, número ou resultado é inventado.

## Perguntas (uma por vez, só as que faltam)

1. Tema:
   ```
   Qual o tema da live?
   (ex: "os 3 erros que travam a primeira venda")
   Se quiser, eu sugiro 3 temas a partir das suas pautas e Urgências Ocultas.
   ```
2. Duração:
   ```
   Quanto tempo de live?

   1. 60 minutos
   2. 90 minutos
   3. 2 horas ou mais

   Digite o número:
   ```
3. Condição da oferta:
   ```
   Qual a condição da oferta na live?
   (ex: "R$ 497 ou 12x, bônus da mentoria em grupo para quem comprar até domingo às 23h59")
   Só o que for verdade: prazo, bônus e desconto reais.
   ```
4. Para onde a pessoa vai comprar:
   ```
   Onde a pessoa compra ou conversa?

   1. Link do checkout (cole aqui)
   2. WhatsApp do comercial (cole o link ou o número)

   Digite o número:
   ```
   O link do checkout recebe o rastreio no padrão `sck` (`.claude/rules/rastreio/rastreio-de-vendas.md`): `sck=youtube|{slug-da-live}|live|chat` no chat fixado e `sck=youtube|{slug-da-live}|live|descricao` na descrição. O WhatsApp descarta o `sck`: no WhatsApp do comercial (`wa.me`), a origem vai na mensagem que já abre escrita (`?text=`), com um texto diferente no chat e na descrição (por exemplo "vim da live {código} pelo chat" e "vim da live {código} pela descrição"), como na seção "Rastreio do link do próximo passo" de `modos/3-seo.md`. Se o aluno passar só o número, montar o `wa.me` com ele.
5. Provas: se o `depoimentos.md` não existir ou estiver vazio, perguntar se o aluno quer colar depoimentos reais (e gravar no arquivo pela regra de depoimentos) ou seguir sem prova social na oferta.

## Como gerar

```
🔍 Próximo passo: montar o roteiro da live com a oferta, as objeções e as mensagens do chat. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

Aplicar o Manual da Copy e o filtro de copy na abertura.

1. **Abertura (cerca de 5 min):** promessa da live e motivo para ficar até o fim. Filtro de copy no começo; produto fora da abertura.
2. **Conteúdo (60 a 70% do tempo):** ensinar de verdade, em 3 partes, puxando o chat com perguntas.
3. **Ponte:** mostrar o que falta para a pessoa aplicar sozinha e onde o produto entra (Furadeira como o caminho).
4. **Oferta:** o que é, para quem é, o que recebe, preço, condição, prazo real, garantia. Quadro e Decorado defendidos.
5. **Objeções:** as 5 do resumo, com o argumento mais forte, preparadas para responder usando as perguntas do chat.
6. **Encerramento:** repetir o link, dizer até quando vale e o que acontece depois.
7. **Chat:** mensagens fixadas e textos para quem chegar atrasado.
8. **Título e descrição da live**, com as regras do modo 3.

Sem escassez falsa, sem depoimento inventado, sem resultado garantido.

## Formato da entrega

```
ROTEIRO COM TEMPOS
  00:00 Abertura · ...
TEXTO DA OFERTA
RESPOSTAS PARA AS OBJEÇÕES
MENSAGENS FIXADAS NO CHAT (e para quem chegar atrasado)
TÍTULO E DESCRIÇÃO DA LIVE
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/live-{AAAA-MM-DD}-{slug-da-live}.md`

## Próximo passo sugerido

- Captação para a live: anúncio de cadastro com `/copy-anuncio` ou `/criativo-estatico` (cadastro barato para a lista de presença, que depois alimenta o pós-live).
- Live dentro de um pico de vendas: `/estrategia-lancamento`.
- Depois da live: modo 7 (pós-live no WhatsApp).
