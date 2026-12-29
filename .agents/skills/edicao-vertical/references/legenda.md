# Legenda padrão

Obrigatória em todos os estilos: a maior parte assiste no celular e começa sem som. O `legenda.py` já gera no padrão certo; este arquivo diz o que ele faz e o que conferir. O Rabisco usa a legenda padrão. Sem rosto, Colagem e Cenário desenhado têm a legenda própria de cada referência (seção "Legenda própria").

## Letra

| Item | Padrão |
|---|---|
| Fonte | A `fonteLegenda` do design system: uma sans **grossa** (700 a 800). Nunca a letra de mão do rabisco. Sem a fonte instalada nem o .ttf em `fontes/`, sai Arial em negrito. |
| Tamanho | **76 px** num quadro de 1080x1920. `tamanhoLegenda` muda, mas não desça disso. |
| Cor | Branca, com contorno preto de cerca de 6 px e uma sombra leve. Sem caixa atrás. Fica legível em rosto, em gráfico escuro e em parede branca. |
| Destaque | A **palavra que está sendo falada** muda para a cor de destaque da marca, e a cor anda de palavra em palavra junto com a fala. Se o destaque é escuro (some no contorno), sai amarelo `#FFD43B`; para escolher outro, use `destaqueLegenda` no `design.json`. |
| Caixa | Como se fala: maiúscula só no começo de frase e em nome. Sem vírgula nem ponto no fim; "?" e "!" ficam. |

## Legenda própria

Nestes três estilos a legenda faz parte do desenho. Ela é feita no navegador, na letra do estilo, e gravada em `legenda/` e `legendas.json` (não há `legendas.ass`).

| Estilo | Como é | Onde fica |
|---|---|---|
| Sem rosto | Até 3 palavras numa pílula, na letra do visual. As palavras vão entrando na fala, e a palavra-chave sai na cor da marca. | Embaixo; no visual `blocos`, logo abaixo da cena. |
| Colagem | Serifada e pequena, 1 ou 2 linhas de até 8 palavras, azul-escura com um brilho claro em volta. | Entre o objeto e a cabeça. Muda de altura com a cena. |
| Cenário desenhado | 1 ou 2 palavras enormes, com contorno preto grosso, trocando de cor (amarelo, rosa, azul-claro). Dentro do desenho some, porque ali o título é a fala; só fica se o título for fixo (`texto`) ou não couber na parede. | Embaixo; em pé, acima da cabeça quando há parede. |

No Sem rosto, acendem na cor de destaque os números, as palavras em `*asteriscos*` enquanto a cena delas está na tela e as de `palavrasChave` do `plano.json`, no vídeo todo. Na Colagem e no Cenário desenhado nada acende, como nas referências.

Para mudar a cor da legenda da Colagem, `tintaLegenda` (a letra) e `brilhoLegenda` (o brilho em volta) no `design.json`.

## Quebra (legenda padrão)

- **Uma linha só**, de 2 a 4 palavras, com até 16 letras.
- Quebra na pontuação (fim de frase, vírgula) e em pausa da fala.
- Nenhuma legenda fica mais de 2,5 s na tela.
- **Não termina em palavra de ligação** ("de", "que", "com", "para", "o", "a", "um"...): ela passa para a legenda seguinte.
- **Número e unidade ficam juntos**: "R$ 197", "7 dias", "30 %", "10 mil".
- O que o transcritor escreveu errado (nome, marca, preço) se corrige antes, com o `corrigir.py`: a legenda sai do texto corrigido.

## Lugar e área segura

Base a 560 px do fim (por volta de 70% da altura, na altura do peito) e 150 px de margem de cada lado. Assim ela fica fora da faixa de baixo, que o Instagram cobre com o texto do post, e longe dos botões da direita. Nunca nos 250 px de cima.

Os desenhos nunca descem para a faixa da legenda: o Rabisco fica no alto, acima da cabeça.

## Tempo

Cada legenda aparece na primeira palavra dela e fica até a próxima entrar (no mínimo 0,4 s). Sem animação de entrada: o que se mexe é só a cor da palavra falada.

## O que conferir na prévia

Nos 6 a 10 quadros da prévia, olhe:
- a legenda inteira dentro da tela, numa linha só;
- a palavra em destaque batendo com a fala, e não uma palavra antes ou depois;
- nome, marca e preço escritos certo;
- nenhuma legenda em cima de um rabisco ou do letreiro.

Os campos do `design.json` que mexem na legenda são `fonteLegenda`, `tamanhoLegenda`, `destaqueLegenda`, `textoLegenda` e `contornoLegenda`. Valem para a legenda padrão. Só mude se a marca pedir.
