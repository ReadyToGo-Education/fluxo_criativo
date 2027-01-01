# plano.json: o plano de edição

O Severino escreve o plano lendo `transcricao.txt` (palavras numeradas), `fala.txt` (a fala com o segundo de cada trecho) e o padrão do estilo. Cada elemento aponta a palavra em que entra, e por isso o plano continua certo depois dos cortes.

```json
{
  "titulo": "Reel do cachorro reativo",
  "estilo": "rabisco",
  "blocos": [
    {"n": 1, "nome": "Gancho", "palavra": 0},
    {"n": 2, "nome": "Por que acontece", "palavra": 21},
    {"n": 3, "nome": "Chamado", "palavra": 96}
  ],
  "elementos": [
    {"id": "e01", "tipo": "rabisco", "palavra": 4, "duracao": 6, "etapas": [4, 9, 14],
     "dados": {"lugar": "topo", "itens": [
       {"icone": "olho", "texto": "vê outro cão"},
       {"icone": "raio", "texto": "alerta", "liga": "seta"},
       {"icone": "alerta", "texto": "late", "liga": "seta", "circula": true}]},
     "motivo": "o que acontece com o cachorro, na ordem em que é dito"},
    {"id": "e02", "tipo": "letreiro", "palavra": 24, "duracao": 4,
     "dados": {"nome": "Carla Souza", "credencial": "adestradora há 12 anos"}},
    {"id": "e03", "tipo": "objeto", "palavra": 60, "texto": "Grave a guia frouxa na mão", "motivo": "mostra o passo 2"}
  ]
}
```

O vídeo sai sempre em pé (1080x1920), mesmo que a gravação seja deitada: o corte pega a parte da tela em volta do rosto (`--foco` do `cortar.py`).

`estilo` é obrigatório: `"rabisco"`, `"colagem"`, `"cenario"` ou `"sem-rosto"`. Ele muda o desenho, o fundo, a legenda, a saída das cenas e o teto conferido. Cada estilo está em `references/estilos/`.

Campos do plano que só valem em um estilo:

| Campo | Estilo | O que faz |
|---|---|---|
| `visual` | Sem rosto | `"luz"` (padrão), `"editorial"` ou `"blocos"`. |
| `barra` | Sem rosto, visual `luz` | `false` tira a barra de progresso. |
| `palavrasChave` | Sem rosto | Palavras que acendem na legenda do vídeo todo, ex. `["método", "calma"]`. Os números já acendem, e as palavras em `*asteriscos*` acendem enquanto a cena delas está na tela. |
| `cabeca` | Colagem | Só se o script não achar o rosto: `[x0, y0, x1, y1]`, da raiz do cabelo ao queixo e de orelha a orelha, em fração da tela (0 a 1). |
| `cabelo` | Colagem | Só se ele errar: `"longo"` ou `"curto"`. |

Os blocos são as partes do vídeo, em ordem. O comum é gancho, conteúdo (um bloco por passo ou ideia) e chamado; em anúncio, gancho, problema, solução, prova, oferta e chamado.

## Campos de cada elemento

| Campo | O que é |
|---|---|
| `id` | Curto e único (`e01`). Vira o nome do PNG. |
| `tipo` | Um dos tipos da tabela abaixo. |
| `palavra` | O índice da palavra (em `transcricao.txt`) em que o elemento entra. Escolha a palavra que o gráfico ilustra, não a frase anterior. |
| `duracao` | Em segundos. Veja em `fala.txt` quanto cada trecho dura no vídeo cortado. No Sem rosto e na Colagem dá para não escrever: vai até o próximo elemento entrar (na Colagem, no máximo 6 s). Tela cheia de 4 a 8; lista, pilha e cenas que se montam até 12; cenário de 5 a 12; colagem de 2 a 6; letreiro 4; palavra 2 a 3. No Sem rosto, até a palavra em que a próxima cena entra (de 3 a 14). |
| `ate` | Opcional, no lugar de `duracao`: o índice da última palavra em que o elemento fica na tela. |
| `bloco` | Opcional: o número do bloco (o script calcula pelo `blocos`). |
| `etapas` | Opcional, para `lista`, `pilha`, `comparacao`, `preco`, `linha`, `cartao`, `rabisco`, `colagem` e as cenas que se montam (no rabisco, na colagem e no Sem rosto, use sempre). No `cenario` não precisa: o título já é a fala. É a palavra em que cada parte entra, ex. `[74, 80, 88]` para três passos. Assim cada item aparece quando é falado. Sem isso, as partes entram em sequência rápida no começo. |
| `contar` | Para `numero` e para o total do `cartao` recibo: `false` desliga a contagem (ex. um ano, "2024", que não faz sentido contar). |
| `dados` | O conteúdo do gráfico. `*palavra*` entre asteriscos sai na cor de destaque. |
| `arquivo` | Para `broll`: a imagem ou o vídeo, relativo à pasta. |
| `texto` | Para os manuais (`som`, `dividida`, `objeto`): a instrução para quem grava ou edita. |
| `motivo` | Por que entra aqui. Aparece no mapa de edição para o aluno aprender. |

## Tipos e dados

| Tipo | `dados` | Quando usar |
|---|---|---|
| `numero` | `rotulo`, `numero`, `sub` | Quando um número é falado (dado, resultado, prova). |
| `frase` | `texto` (até 6 palavras), `sub`, `icone`, `cor` (true = fundo na cor de destaque) | A ideia que precisa ficar. |
| `passo` | `numero`, `texto` | A abertura de cada passo do método. |
| `comparacao` | `titulo`, `a: {valor, rotulo}`, `b: {valor, rotulo}` | Antes e depois, errado e certo, 1 contra 100. |
| `lista` | `titulo`, `itens` (até 5) | Enumeração. Os itens entram um por um. |
| `bolinhas` | `titulo`, `total` (até 40), `marcadas`, `sub` | Uma quantidade vista em unidades: "Quantas perguntas?" com 22 bolinhas. `marcadas` pinta só as primeiras ("3 de cada 10"). |
| `linha` | `titulo`, `itens` (até 5 rótulos), `icone` (padrão `pasta`) | Uma sequência no tempo: um ícone por etapa, ligados por um fio, entrando um por um. |
| `cartao` | `formato` (`recibo` ou `ficha`), `titulo`, `itens`, `total`, `icone` | No Sem rosto: o recibo de uma conta ou a ficha de um lado da história ("Empresa", "Clientes"). Veja abaixo. |
| `icone` | `icone`, `texto`, `cor` | Uma palavra com um símbolo. Ícones: alvo, relogio, calendario, carteira, pasta, grafico, pessoas, cadeado, escudo, raio, olho, alerta, coracao, play, presente, livro, check, x, e também os do rabisco (lista abaixo). |
| `metodo` | `rotulo`, `nome`, `sub` | O nome do mecanismo da solução. |
| `pilha` | `titulo`, `itens: [{nome, valor}]`, `total` | A oferta, item por item. |
| `preco` | `ancora` (`"R$ 397"`), `preco` (só o valor, `"47"`: o R$ já vem), `sub`, `titulo` | O momento do preço. No Sem rosto, sem `titulo` sai "Hoje, por apenas". |
| `garantia` | `dias`, `texto`, `titulo` | O selo da garantia. No Sem rosto, sem `titulo` sai "Risco zero para você". |
| `botao` | `texto` (o pedido) e `botao` (o que está escrito nele) | O chamado final para o botão. Sem `botao`, sai "Quero começar": troque pela frase do botão da página dela. |
| `letreiro` | `nome`, `credencial` | Uma vez, na apresentação. Fica embaixo, na altura do peito (no Cenário, em cima), e no Rabisco convive com o desenho. |
| `palavra` | `texto` (1 a 3 palavras) | Destaque por cima do rosto, sem tirar a pessoa da tela. |
| `rabisco` | `itens`, `lugar`, `titulo` | Desenho à mão, branco sobre degradê escuro, explicando o que é dito. Só no estilo Rabisco. Veja abaixo. |
| `mapa` | `principal`, `central`, `cenas` | No fim, junta as cenas de rabisco numa folha só: a câmera se afasta para mostrar todas e volta para a principal. Veja abaixo. |
| `cena` | `titulo`, `pecas` | Uma cena que se monta sozinha, com 1 a 3 peças. É a base do Sem rosto. Veja abaixo. |
| `janela`, `celular`, `curva`, `barras`, `chaves`, `medidor`, `confronto` | os da peça, mais `titulo` | Atalho para uma `cena` de uma peça só. |
| `rosto` | (nada) | No Sem rosto e na Colagem: a gravação aparece neste trecho. |
| `colagem` | `itens`, `papel`, `pessoa`, `lado` | No estilo Colagem: a cabeça da pessoa num corpinho de papel, com objetos em volta. Veja abaixo. |
| `cenario` | (nada), ou `texto`, `lugar`, `cartao` | No estilo Cenário desenhado: a sala vira ilustração, com a fala gigante atrás da pessoa. Veja abaixo. |
| `broll` | (usa `arquivo`) | Imagem ou vídeo do que está sendo dito. |
| `som`, `dividida`, `objeto` | (usa `texto`) | Manuais: entram na lista do que gravar ou editar à mão. |

### Rabisco

Use quando a fala encadeia coisas: causa e efeito ("acorda, a cabeça liga, olha a hora: o alarme está armado"), o que não funciona (palavras riscadas), uma conta simples ("isso + isso = aquilo"). Cada item se desenha traço a traço na palavra marcada em `etapas`, e o conector antes dele se desenha junto.

```json
{"id": "e09", "tipo": "rabisco", "palavra": 412, "duracao": 9, "bloco": 4, "etapas": [412, 418, 425, 431],
 "dados": {"lugar": "cheio", "itens": [
   {"icone": "despertador", "texto": "3h da manhã"},
   {"icone": "cerebro", "texto": "cabeça liga", "liga": "seta"},
   {"icone": "relogio", "texto": "olha a hora", "liga": "seta"},
   {"icone": "despertador", "texto": "alarme armado", "liga": "igual", "circula": true}]},
 "motivo": "o mecanismo do problema em quatro passos, desenhado enquanto ela conta"}
```

**Na cena** (em `dados`):

| Campo | O que é |
|---|---|
| `lugar` | `topo` (o normal: a faixa escura em cima, acima da cabeça; até 3 itens) ou `cheio` (escurece a tela toda e empilha os itens no meio; até 6, com no máximo 4 desenhos). |
| `titulo` | Opcional, escrito à mão em cima. |
| `itens` | Os desenhos, na ordem em que aparecem. |

**Em cada item:**

| Campo | O que é |
|---|---|
| `icone`, `texto` | O desenho e o rótulo (até 4 palavras). Só `texto` vira palavra escrita à mão. |
| `liga` | O que liga ao item anterior: `seta` (padrão), `vira` (seta reta), `voltas` (seta enrolada, o caminho difícil), `igual`, `mais`, `nao` (diferente), `maior`, `menor` ou `nada`. |
| `ligaTexto` | Uma palavra escrita em cima da seta ("motor"). |
| `numero` | O número do passo, numa bola feita à mão. Com `titulo`, escrever `"1 distância certa"` no `texto` dá no mesmo. |
| `quebra` | `true` começa uma linha nova na faixa de cima. Use em lista: lado a lado, a letra fica pequena. |
| `circula`, `caixa`, `marca`, `risca` | `true` faz um círculo em volta, uma caixa, um sublinhado ou um risco por cima. |
| `brilho` | `true` põe uns risquinhos em volta do desenho, como luz. |
| `grande`, `pequeno` | `true` muda o tamanho. `grande` é para o número ou a palavra da cena. |
| `divide` | Uma palavra embaixo de um traço, como numa fração: "lucro" sobre "horas". |
| `junto` | No `cheio`: `true` põe o item na mesma linha do anterior. |
| `escolha` | `{"nao": "bronca", "sim": "distância", "certo": "sim"}`: o `texto` vira uma pergunta num losango, com os dois caminhos. `certo` circula um deles. |
| `imagem` | Um print (notícia, resultado, depoimento), relativo à pasta, com uma moldura feita à mão. `texto` vira a legenda dele. Sem o arquivo, a moldura fica vazia, com "print" escrito. |
| `balao` | `true` escreve o `texto` (a palavra do chamado: "comenta", "clica") num balão com uma seta que desce para os comentários, embaixo à direita. |
| `pronto` | `true` mostra o item já desenhado, sem contar como etapa. Serve para a lista que volta com um item a mais: os `pronto` vêm sempre antes dos novos. |

**Banco de desenhos:** `pessoa`, `feliz`, `triste`, `pessoas`, `acordo`, `cachorro`, `aviao`, `fabrica`, `loja`, `casa`, `turbina`, `roda`, `relogio`, `moeda`, `dinheiro`, `moedas`, `grafico`, `sobe`, `desce`, `site`, `celular`, `livro`, `prancheta`, `lampada`, `alvo`, `escudo`, `cadeado`, `coracao`, `trofeu`, `bandeira`, `presente`, `calendario`, `funil`, `gargalo`, `lupa`, `megafone`, `gangorra`, `degraus`, `olho`, `raio`, `alerta`, `pergunta`, `check`, `x`, `carta`, `carrinho`, `play`, `mapa`, `bomba`. Os da lista do `icone` também servem, e mais: `despertador`, `lua`, `sol`, `cama`, `nuvem`, `cafe`, `remedio`, `cerebro`. Se a fala pede um que não existe, desenhe: em `design.json`, `"desenhos": {"coleira": ["M10 50C...", "M..."]}`, um traço por item, num quadro de 100 x 100, na ordem em que a mão faria.

**Os outros gráficos saem à mão.** No Rabisco, `numero`, `lista`, `metodo`, `passo`, `comparacao`, `pilha`, `preco`, `garantia`, `botao` e os demais viram desenho na faixa de cima, sem você mudar nada no plano.

**Letra e tinta.** Gochi Hand, baixada uma vez por vídeo. Sem internet, cai na letra de mão do sistema. Para trocar: `fonteMao`, `fonteMaoUrl` e `tinta` no `design.json`.

A cena sai deslizando para a esquerda, e a próxima começa vazia.

Prova e chamado no rabisco, sem sair do desenho:

```json
{"id": "e11", "tipo": "rabisco", "palavra": 530, "duracao": 7, "etapas": [530, 541],
 "dados": {"lugar": "topo", "itens": [
   {"imagem": "prints/noticia.png", "texto": "saiu no jornal"},
   {"texto": "+180 mil", "liga": "seta", "circula": true}]}},
{"id": "e31", "tipo": "rabisco", "palavra": 1630, "duracao": 4, "etapas": [1630],
 "dados": {"lugar": "topo", "itens": [{"texto": "comenta", "balao": true}]}}
```

### Cartão (estilo Sem rosto)

Dois formatos. **Recibo:** papel claro com a borda de baixo picotada e um código de barras; o papel entra primeiro, cada linha de item e valor entra na sua palavra e o total conta até o valor, como o número grande. **Ficha:** um título com ícone e de 2 a 4 linhas, cada uma com ícone ou com um ponto na cor de destaque; se os itens só têm ícone, eles ficam lado a lado.

```json
{"id": "e06", "tipo": "cartao", "palavra": 190, "duracao": 7, "etapas": [190, 196, 201, 207, 212],
 "dados": {"formato": "recibo", "titulo": "Seu mês de anúncio", "total": "R$ 2.150",
   "itens": [{"nome": "Anúncio", "valor": "R$ 900"}, {"nome": "Cliques", "valor": "R$ 1.250"}, {"nome": "Vendas", "valor": "0"}]}},
{"id": "e07", "tipo": "cartao", "palavra": 260, "duracao": 6, "etapas": [260, 263, 267],
 "dados": {"formato": "ficha", "titulo": "Empresa", "icone": "casa",
   "itens": [{"icone": "pessoas", "texto": "12 vendedores"}, {"icone": "grafico", "texto": "meta batida"}]}}
```

| Campo | O que é |
|---|---|
| `formato` | `recibo` (padrão) ou `ficha`. |
| `titulo` | Recibo: o cabeçalho do papel, em maiúsculas (padrão "Recibo"). Ficha: o título grande ("Empresa", "Clientes"). |
| `itens` | Recibo: até 6 linhas `{nome, valor}`. Ficha: de 2 a 4 linhas, texto ou `{icone, texto}`, ou só `{icone}`. |
| `total` | Só no recibo: o valor final, que conta até o número e ganha um marca-texto na cor de destaque. `rotuloTotal` troca a palavra "Total". |
| `icone` | Só na ficha: o ícone do título. |

As etapas são: o papel (ou o título), uma por linha e, no recibo, o total. Para mostrar "Empresa" e "Clientes", use duas fichas em seguida. A cor do papel vem de `papel` no `design.json`.

### Mapa das cenas (estilo Rabisco)

Um elemento no fim (no recap ou antes do chamado) que junta as cenas de rabisco já desenhadas numa folha só, lado a lado e na ordem em que apareceram. A câmera:

1. começa perto da última cena, com os desenhos no mesmo lugar em que estavam;
2. se afasta em cerca de 1,5 s até mostrar a folha inteira;
3. segura um instante;
4. volta para a cena principal, que reaparece sobre o rosto, e a ideia central ganha um círculo desenhado na hora.

```json
{"id": "e29", "tipo": "mapa", "palavra": 1540, "duracao": 8,
 "dados": {"principal": "e09", "central": 3},
 "motivo": "o recap: o caminho todo numa folha e a volta para o mecanismo"}
```

| Campo | O que é |
|---|---|
| `principal` | O `id` da cena para onde a câmera volta. Sem ele, vale a primeira cena com um item `circula`, senão a primeira. |
| `central` | A posição (a partir de 0) do item da cena principal que ganha o círculo. Sem ele, o item com `circula`, senão o último. |
| `cenas` | Opcional: a lista de `id` das cenas que entram, em ordem. Sem ela, entram todas as de rabisco antes do mapa, até as 9 últimas. |

Duração de 6 a 12 s; precisa de 2 cenas de rabisco ou mais antes dele. Conta como uma cena no teto. O `graficos.py` monta a folha depois de desenhar as cenas (rode sem `--so`), e o `montar.py` faz o movimento da câmera.

### Cenas que se montam (Sem rosto)

```json
{"id": "e02", "tipo": "cena", "palavra": 12, "duracao": 8, "etapas": [14, 30],
 "dados": {"titulo": "75% dos cães *reagem*", "pecas": [
   {"peca": "publico", "total": 24, "marcadas": 18},
   {"peca": "destaque", "texto": "não é culpa sua"}]},
 "motivo": "o dado chocante, visto em pessoas"}
```

| Campo de `dados` | O que é |
|---|---|
| `titulo` | Até 6 palavras, em cima, com uma em `*destaque*`. |
| `pecas` | De 1 a 3 peças da tabela abaixo, de cima para baixo. |
| `numero`, `sub` | O número grande de um passo ("01") e uma linha embaixo do título. |
| `rodape` | Uma frase curta embaixo das peças. |
| `carimbo` | Até 3 palavras, que batem por cima no fim e contam como a última etapa. |
| `fundo` | Só no Sem rosto: a cor desta cena. No editorial, `azul`, `creme`, `verde`, `lilas`; nos blocos, `noite`, `papel`, `marca`; em qualquer um, `alerta`. Sem isso, troca sozinho. |

`etapas` segue as peças na ordem: primeiro as partes da primeira, depois as da segunda. O título entra com a cena e não conta.

**As peças.** A última coluna diz quantas etapas cada uma tem.

| Peça | Campos | Etapas |
|---|---|---|
| `janela` | `nome` (a barra da janela), `linhas` (até 5, de até 7 palavras); `abas` e `aba` (a que está aberta, a partir de 0); `enviar: true` põe o botão | uma por linha, digitada |
| `celular` | `nome` (o contato), `itens` (até 5): texto, ou `{"de": "eu", "texto"}` para a resposta. Com `"modo": "menu"`, uma lista de `{icone, texto}`, e `toque` é a posição da que é tocada | uma por mensagem |
| `pilulas` | `itens` (até 5): `{icone, texto, valor, risca}` ou só o texto, que sai numerado | uma por item |
| `pessoas` | `itens` (até 4): `{nome, texto, tom, icone}`. `tom` `bom` ou `ruim` põe o polegar | uma por pessoa |
| `cartoes` | `itens` (2): `{titulo, texto, icone, tom}`. O primeiro sai com X e o segundo com o visto | uma por cartão |
| `confronto` | `a` e `b`: `{nome, itens}` (até 3 cada) | uma por item, primeiro todos os do `a`, depois os do `b` |
| `opcoes` | `itens` (até 3): `{nome, texto, valor, imagem}`, com a barra enchendo até `valor` (0 a 100). `marcada` é a escolhida | uma por opção |
| `icones` | `itens` (até 12): `{icone, texto}` | uma |
| `orbita` | `centro` (um ícone), `itens` (até 7 ícones) girando em volta | uma |
| `publico` | `total` (até 42 pessoas), `marcadas` (as pintadas), `moldura: true` | uma |
| `curva` | `sentido` (`sobe` ou `desce`) ou `pontos` (números reais), `de` e `ate` (as pontas do eixo), `texto` (a etiqueta) | a linha; a etiqueta |
| `barras` | `itens` (2 a 5): `{nome, valor, texto}`. `marcada` é a em destaque (padrão: a última) | uma por barra |
| `medidor` | `valor` (0 a 100), `min`, `max`, `texto` | o ponteiro; o texto |
| `relogio` | `valor` (quanto da volta pinta, 0 a 100), `texto` | uma |
| `chaves` | `itens` (até 4): `{texto, liga}`. `"liga": false` desliga e risca. `nome` põe numa janela | uma por chave |
| `interruptor` | `liga` (`false` desliga), `texto` | a chave; o texto |
| `envelope` | `itens` (até 3): `{texto, icone}` ou `{texto, chave: true/false}`, que saem de dentro dele | o envelope; uma por item |
| `documentos` | (nada): duas folhas e um brilho | as folhas; o brilho |
| `notebook` | `tela`: `trava`, `video` ou `sobe`; `texto` | a tela; o texto |
| `calendario` | `nome`, `dias` (7 a 31), `marcados` (quantos riscados) | uma |
| `busca` | `texto`, digitado | uma |
| `riscado` | `texto`, que leva um risco | o texto; o risco |
| `destaque` | `texto`, `sub`, `icone`. O texto já sai na cor da marca; `*palavra*` ali volta para a cor normal | uma |
| `aviso` | `texto` (padrão "Atenção"), `itens` (até 3): `{icone, texto}` | o aviso; uma por item |
| `bilhete` | `nome`, `texto` (letra de máquina de escrever; `"letra": "normal"` troca) | uma |
| `comentario` | `texto` (a palavra pedida, digitada), `nome` | uma |
| `perfil` | `nome`, `texto`, `foto` | uma |
| `numero` | `valor` (aparece na palavra dele e conta até lá), `sub` | o número; o texto |
| `texto` | `icone`, `sub` | uma |
| `recibo` | `itens` (até 6): `{nome, valor}`, `total`, `rotuloTotal` | uma por linha; o total |
| `vagas` | `total` (até 24), `cheias` | uma |
| `etiquetas` | `itens` (até 6 palavras) | uma |
| `pilha`, `preco`, `garantia`, `botao` | os mesmos dos tipos com esse nome | como neles |

**Ícones** que valem aqui, além dos do `icone` e do rabisco: texto, imagem, documento, balao, busca, ideia, enviar, aviaozinho, elo, gosta, naogosta, troca, brilho, envelope, caminhao, rosto, menos, certo, errado, megafone, video. O `checar_teto.py` diz se algum não existe.

A conversa do `celular` é ilustração. **Nunca simule ali o depoimento de um aluno:** prova é o print real, em `broll`. Curva, barras e número só com valor dito na fala.

### Colagem

```json
{"id": "e04", "tipo": "colagem", "palavra": 210, "duracao": 4, "etapas": [212],
 "dados": {"itens": [{"peca": "telefone", "texto": "Tocou!"}]}},
{"id": "e05", "tipo": "colagem", "palavra": 221, "duracao": 5, "etapas": [223, 226, 230],
 "dados": {"papel": "noite", "itens": [{"peca": "lista", "titulo": "Três passos", "itens": ["Distância", "Olhar", "Prêmio"]}]}},
{"id": "e06", "tipo": "colagem", "palavra": 240, "duracao": 3, "etapas": [242],
 "dados": {"itens": [{"imagem": "objetos/guia.png", "texto": "guia"}]}}
```

| Campo de `dados` | O que é |
|---|---|
| `itens` | De 0 a 3. Sem item, sai só a pessoa e a legenda. O trecho sem elemento nenhum já sai assim, sozinho. |
| `papel` | Opcional: `quadriculado`, `pautado`, `listras`, `riscas`, `noite` ou `bolinhas`. Sem isso, reveza. |
| `pessoa` | Opcional: `corpo` (cabeça no corpinho), `cabeca` (só a cabeça, grande) ou `nenhuma`. Sem isso, reveza. |

Cada item é um **objeto solto** ou uma **peça de papel**:

| Item | Campos |
|---|---|
| Objeto desenhado | `peca`: `telefone`, `despertador`, `lampada`, `dinheiro`, `caixa` (registradora), `celular`, `livro`, `xicara`, `presente`, `megafone`, `lupa`, `carta`, `tv`, `cadeado`, `coracao`, `alvo`. `texto` (até 3 palavras) sai numa tira de papel rasgado por cima. |
| Foto dela | `imagem` (arquivo na pasta) e `texto`. PNG sem fundo vira adesivo; foto com fundo vira polaroid. |
| Outro desenho | `icone` (qualquer um da skill, num disco) ou `emoji`, com `texto` |
| `etiqueta` | `texto`, `sub`: um bilhete com fita |
| `carimbo` | `texto`, `sub`: um selo com letra de carimbo |
| `polaroid` | `imagem`, `texto` |
| `regua` | `texto` (o que conta), `de`, `ate`, `valor` (até onde enche, de 0 a 100): o rosto dela anda na barra |
| `valor` | `valor` (conta até ele), `ancora` (riscado em cima), `sub`, `objeto`: `caixa` põe a caixa registradora embaixo |
| `lista` | `titulo`, `itens` (até 5 textos), `total`: folha com vistos |
| `passo` | `numero`, `texto`, `sub` |
| `perfil` | `nome`, `numeros` (de 1 a 3 de `{valor, nome}`), `botao`, `botao2` (padrão "Seguir" e "Mensagem"): cartão de rede social, com o rosto dela |
| `notebook` | `nome` (sai só o primeiro nome, no canto): ela falando dentro da tela. Com `imagem`, a tela mostra a imagem |
| `busca` | `texto`, digitado |
| `apps` | `itens` (até 6 ícones) |
| `chaves` | `itens` (até 4): `{texto, liga}` |
| `calendario` | `nome`, `dias`, `marcados` |
| `tecla` | `texto`: o botão do chamado, com o cursor clicando |
| Peças da `cena` | As da tabela de cima também entram, num cartão de papel: `curva`, `medidor`, `barras`, `publico`... |

As etapas são uma por item; `lista` e `chaves` têm uma por linha. Um seguidor, número de alunos ou preço só entra se for verdadeiro.

**Corpo da pessoa:** sem nada, sai desenhado com as cores da roupa dela. Com uma foto `corpo.png` (ou `.jpg`) na pasta, ela em pé e inteira, o corpo é o da foto.

### Cenário desenhado

```json
{"id": "e01", "tipo": "cenario", "palavra": 0, "duracao": 8, "dados": {}, "motivo": "a sala vira desenho na primeira palavra"},
{"id": "e07", "tipo": "cenario", "palavra": 340, "duracao": 6, "dados": {"texto": "*Bronca* não resolve", "cartao": true}, "motivo": "a virada do mecanismo"}
```

| Campo de `dados` | O que é |
|---|---|
| (nada) | O caso normal: o título são as palavras da fala, em telas de 2 a 6, cada uma na hora em que é dita. |
| `texto` | Opcional: um título fixo de 2 a 6 palavras no lugar da fala. Se for dito igual, cada palavra entra na hora dela; senão, o título se monta logo no começo da cena e a legenda continua embaixo. |
| `cartao` | Opcional: `true` faz a cena encolher num cartão no fim; `false` impede. Sem isso, uma cena sim, outra não. |

A sala é uma só no vídeo inteiro. O `cenario.json` na pasta repete os móveis de verdade da pessoa (seção "Desenhar a sala dela", em `references/estilos/cenario.md`), e um `cenario.png` troca o desenho todo.
