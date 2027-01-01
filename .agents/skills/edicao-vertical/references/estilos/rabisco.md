# Estilo Rabisco

Desenho branco, feito à mão na hora, numa faixa escura por cima do vídeo, enquanto a pessoa fala: ícone, seta, palavra, conta. Cada cena monta um pequeno esquema, fica alguns segundos e sai correndo para o lado, e a próxima começa vazia. É o **desenho que fica se mexendo**. Vem da referência 02 (`referencias-edicao/ref-02-reel-vertical-rabisco-branco.md`).

**Quando recomendar:** roteiro que explica (causa e efeito, "como funciona por dentro", história de um negócio); cenário médio ou escuro (estante, parede colorida); quem quer cara de conteúdo e não de propaganda. Não serve para parede branca: o traço branco some.

## Fundo, cor e letra

| Item | Padrão |
|---|---|
| Fundo | O próprio vídeo, sempre visível. Só onde vão os desenhos entra uma faixa escura em degradê (preto a 94%, sumindo até transparente), com uma grade bem fraca (5%). |
| Onde fica | O terço de cima, acima da cabeça (de 300 a 800 px num quadro de 1920). |
| Cor | Só branco. O destaque não é cor: é um círculo branco em volta, um sublinhado ou um risco. |
| Traço | Redondo, de caneta (8,5 px num quadro de 1080), com um leve tremido de mão. |
| Letra | De mão, redonda e minúscula (Gochi Hand). De 1 a 4 palavras por rótulo. Números e a palavra principal podem ser maiores. |
| Desenhos | Um banco de mais de 45, feitos com o mesmo traço: pessoa feliz e triste, aperto de mão, cachorro, avião, fábrica, loja, relógio, dinheiro, gráfico subindo, funil, megafone, escudo... A lista está em `references/plano.md`. O que não existir, o Claude desenha (`desenhos` no `design.json`). |

## Elementos

Tudo é `rabisco`, com 1 a 3 itens por cena (até 6 quando `lugar` é `cheio`, com no máximo 4 desenhos):

| Parte | No plano | Exemplo de uso |
|---|---|---|
| Ícone com rótulo | `icone` + `texto` | O personagem da frase ("cliente", "fábrica"). |
| Conector | `liga`: `seta`, `voltas`, `igual`, `mais`, `nao`, `maior`, `menor` | Causa e efeito, conta simples ("isso + isso = aquilo"). `voltas` é a seta enrolada do caminho difícil. |
| Palavra na seta | `ligaTexto` | O que faz uma coisa virar a outra ("1 segundo"). Uma palavra só: a seta é curta em pé. |
| Lista numerada | `titulo` + itens com `numero` e `quebra` | Os passos, um por linha, com o número numa bola feita à mão. |
| Escolha | `escolha` | Uma pergunta num losango com o caminho do "não" e o do "sim". Use com `cheio`. |
| Palavra escrita | só `texto` | Um número ("+180 mil"), um nome, uma porcentagem. |
| Palavra riscada | `risca: true` | O que não funciona, o jeito antigo. |
| Círculo | `circula: true` | A ideia principal da cena, ou o preço certo. |
| Título | `titulo` | O nome da cena, escrito em cima (opcional). |
| Print na faixa | `imagem` (+ `texto` embaixo) | Prova real: print de notícia, resultado ou depoimento, pequeno dentro da faixa, com moldura branca desenhada à mão em volta. Entra na palavra, como os outros desenhos. |
| Balão do chamado | `balao: true` + `texto` | A palavra do chamado ("comenta", "clica") escrita dentro de um balão, com uma seta para os comentários (embaixo à direita). |

Além das cenas, há um elemento próprio, o **mapa das cenas** (`mapa`): no fim, todas as cenas já desenhadas aparecem juntas numa folha. Veja em Movimento e tempo.

Um print que precisa ser lido inteiro (depoimento longo, tela do produto) ainda vai melhor como `broll`, em tela cheia.

**Oferta no Rabisco.** A linguagem não muda no fim: `pilha`, `preco`, `garantia` e `botao` podem ser escritos no plano com os tipos de sempre e **saem à mão**, na faixa de cima. O preço vira a âncora riscada, uma seta e o valor circulado; a garantia, o escudo com os dias; o botão, o balão com a seta para baixo. Vale também para `numero`, `lista`, `metodo`, `passo` e os outros gráficos. Com mais de 3 itens, a cena usa a tela toda.

**Nome da pessoa.** O `letreiro` aparece embaixo, na altura do peito, e convive com os desenhos.

## Movimento e tempo

- Cada desenho **começa na palavra que ele mostra** (`etapas`) e se faz traço a traço em cerca de 0,6 s. O conector se desenha logo antes do item.
- A cena fica enquanto a ideia dura: de 4 a 8 s.
- **Saída:** a cena inteira desliza para a esquerda em 0,35 s, como uma folha que corre, e a próxima começa vazia. É o que dá a sensação de que o desenho não para.
- Entre uma cena e outra pode ficar só o rosto por um instante. Fala de emoção fica sem desenho.
- **Mapa final** (no recap ou antes do chamado, de 6 a 12 s): a câmera começa perto da última cena, se afasta em cerca de 1,5 s até mostrar todas as cenas lado a lado numa folha só, segura um instante e volta para a cena principal (`principal`), que reaparece sobre o rosto. Ali a ideia central ganha um círculo desenhado na hora. Mostra que tudo o que foi dito era um caminho só. Um mapa por vídeo; ele conta como uma cena no teto.

## Quantidade

**1 cena a cada 5 a 8 s, do começo ao fim**, cada uma com 2 ou 3 desenhos. É o ritmo da referência, um reel de 2 min com cerca de 20 cenas. Um vídeo de 60 s fica com 8 a 11 cenas; um de 30 s, com 4 a 6. O `checar_teto.py` aceita até 12 por minuto.

## Evitar

- Cor no traço, mais de uma espessura, ícone colorido ou preenchido.
- Mais de 4 desenhos numa cena; rótulo com mais de 4 palavras; frase inteira escrita.
- Desenho por cima do rosto. A cabeça precisa ficar no meio da tela, com espaço em cima: rosto que enche a tela fica coberto pela faixa.
- Desenho que não corresponde à fala daquele segundo; cena parada mais de 12 s.
- Parede branca ou muito clara atrás da faixa: o branco some. Recomende outro estilo.

## Como a skill faz

1. `"estilo": "rabisco"` no `plano.json`.
2. Elementos `rabisco` com `etapas` sempre, e `"lugar": "topo"` (a faixa de cima). `cheio` escurece a tela toda e põe os desenhos em coluna no meio: só para a cena principal.
3. Prova com `imagem` (o print na pasta do projeto) e o chamado com `balao`; no fim, um `mapa` com a cena `principal`.
4. `graficos.py` desenha cada passo do traço e monta a folha do mapa; `montar.py` faz a saída deslizando (só neste estilo) e o movimento da câmera do mapa.
5. Para outra letra ou outra tinta: `fonteMao`, `fonteMaoUrl` e `tinta` no `design.json`.

Campos de cada item: `references/plano.md`, seção Rabisco.

## Gravação que combina

Câmera um pouco mais aberta, com a cabeça no meio da tela e o terço de cima livre (sem nada importante ali). Cenário médio ou escuro.
