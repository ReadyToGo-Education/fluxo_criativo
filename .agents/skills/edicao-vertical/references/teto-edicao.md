# Ritmo e teto da edição em pé

Vale para Reels, Stories e anúncio de 15 s a 3 min, nos quatro estilos (`references/estilos/`). A edição mostra a ideia que está sendo falada e segura quem está passando o dedo. Todo elemento tem motivo, e o plano passa pelo `checar_teto.py` antes de virar vídeo.

## Por estilo

| | Rabisco | Colagem | Cenário desenhado | Sem rosto |
|---|---|---|---|---|
| Ritmo | 1 cena a cada 5 a 8 s | 1 objeto novo a cada 3 a 6 s | 1 na abertura e 1 a cada 30 a 40 s | cenas emendadas, com algo mudando a cada 2 a 5 s |
| Teto por minuto | 12 | 16 (18 no 1º minuto) | 5 (6 no 1º minuto) | 12; o erro é sobrar mais de 1 s de tela vazia |
| Primeiros 30 s | até 6 cenas | até 10 | até 3 | até 6 cenas |
| Duração de cada um | 4 a 8 s | 2 a 6 s | 6 a 10 s | 3 a 14 s |
| Vídeo de 60 s | 8 a 11 cenas | 10 a 14 objetos | 2 ou 3 | 8 a 12 cenas |
| A pessoa aparece | sempre, embaixo do desenho | sempre, recortada no papel | sempre, na frente da sala | não (só nos trechos de `rosto`) |

O `checar_teto.py` lê o `estilo` do `plano.json` e confere estes números. Também avisa quando a tela passa de 20 s sem mudar, quando há peças iguais seguidas, quando o Sem rosto vira slide (mais de 40% só com frase) e quando o Cenário não abre o vídeo.

## Por parte do vídeo

| Parte | O que entra |
|---|---|
| Gancho (0 a 3 s) | Já em ação na primeira palavra, sem logo nem vinheta. No Cenário, a sala vira desenho; na Colagem, a pessoa já está no papel; no Sem rosto, a primeira cena já se monta. |
| Conteúdo | Uma imagem por ideia, na palavra em que ela é dita. Passo, lista, número e comparação sempre ganham elemento. |
| Prova | O print, a foto ou o vídeo real, em `broll` (ou `imagem` no Rabisco). |
| Oferta, se houver | O preço quando é falado, com a âncora riscada. O selo da garantia. |
| Chamado | A palavra do comentário ou o botão, na hora em que é pedido: `balao` no Rabisco, `tecla` na Colagem, `comentario` ou `botao` no Sem rosto. |

Nome e credencial aparecem uma vez, no `letreiro`, de preferência fora dos 3 primeiros segundos.

## Regras que valem para todos

- **Um elemento por vez.** A legenda é a única que fica sempre.
- **O elemento ilustra a frase daquele segundo.** Se dá para tirar sem perder nada, ele não entra.
- **Na tela só vai o que é falado.** Número, nome e prova saem da fala, nunca inventados. Depoimento nunca é simulado: entra como print real.
- **Até 6 palavras por tela**, com uma palavra-chave em `*destaque*`.
- **Fala de emoção fica no rosto.**
- **Efeito sonoro: no máximo 3 por minuto.**
- **Proibido:** transição que gira ou pisca, emoji voando, segunda cor de destaque, imagem de banco que não mostra o que está sendo dito.

## A tela do Instagram

Nada importante nos 250 px de cima nem nos 340 px de baixo: o Instagram cobre com nome, texto do post e botões. A legenda e os desenhos já respeitam essa faixa. Os gráficos ficam em coluna: prefira 3 a 4 palavras por tela.

**Gravação deitada** também sai em pé: o corte pega a parte da tela em volta do rosto. Confira o `--foco` do `cortar.py`. No Rabisco e no Cenário, o rosto precisa ficar no meio da altura, com espaço em cima; gravação deitada quase nunca tem esse espaço, então prefira a Colagem ou o Sem rosto.

## Movimento

Já vem pronto na montagem:

| Movimento | Estilo | Como é |
|---|---|---|
| Traço que se desenha | Rabisco | Cada desenho se faz traço a traço em 0,6 s, na palavra. |
| Folha que corre | Rabisco | A cena sai deslizando para a esquerda em 0,35 s; a próxima começa vazia. |
| Adesivo que cola | Colagem, Sem rosto | A peça chega pequena, passa um pouco do tamanho e assenta em 0,17 s. |
| Cena que se monta | Sem rosto | O texto se digita, a linha se desenha, a barra cresce, em 0,2 a 1,2 s. |
| Fundo vivo | Sem rosto | Luzes e círculos passeiam devagar; a troca de cena é um desfoque de 0,2 s. |
| Tinta que se espalha | Cenário | A sala é pintada em 0,9 s, a partir da pessoa, e os enfeites pulam um depois do outro. |
| Letra que cresce | Cenário | Cada palavra do título cresce quando é dita, e uma onda passa quando a frase fecha. |

## O que a edição faz sozinha

| Elemento | Tipo no `plano.json` | Automático? |
|---|---|---|
| Legenda e corte de respiro | (não vai no plano) | sim |
| Desenho, colagem, cenário e cenas | `rabisco`, `colagem`, `cenario`, `cena` e as peças | sim |
| Letreiro com nome, palavra na tela | `letreiro`, `palavra` | sim |
| Oferta | `pilha`, `preco`, `garantia`, `botao` | sim |
| Mapa das cenas | `mapa` (só no Rabisco) | sim |
| Rosto | `rosto` (Sem rosto e Colagem) | sim |
| B-roll | `broll`, com `arquivo` | sim, se o arquivo existir; senão vai para a lista do que gravar |
| Efeito sonoro, tela dividida, objeto na mão | `som`, `dividida`, `objeto` | não: entram na lista do que gravar ou editar à mão |
