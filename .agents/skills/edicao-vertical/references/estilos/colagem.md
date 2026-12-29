# Estilo Colagem

O vídeo inteiro é uma colagem de papel. A cabeça da pessoa, recortada com borda branca e falando de verdade, fica sobre um corpinho de papel (ou sozinha, grande) num papel estampado. Em cima entram os objetos do que ela fala: telefone, calendário, lista, régua, carimbo. A cada 2 a 6 segundos troca o papel e o objeto. Vem da referência 05 (`referencias-edicao/ref-05-reel-colagem-de-papel.md`), e o resultado é para sair igual a ela.

**Quando recomendar:** produto leve ou do dia a dia (cozinha, artesanato, pet, casa, criança, beleza), pessoa expressiva, marca colorida. Também salva cenário feio, porque o fundo some. **Não combina** com assunto sério (dívida, doença, luto) nem com marca que vende sobriedade: a cabeça maior que o corpo diverte e tira um pouco da autoridade. Diga isso antes de o aluno escolher.

## Fundo, cor e letra

| Item | Padrão |
|---|---|
| Papel | Seis estampas que se revezam sozinhas: `quadriculado` (lilás), `pautado` (folha de caderno azul-clara), `listras` (verde-oliva), `riscas` (rosa), `noite` (azul-escuro com pontinhos de luz) e `bolinhas` (azul-claro). As cores são as da referência. |
| Pessoa | Três jeitos, que também se revezam: cabeça sobre o corpinho, cabeça grande sozinha, ou dentro da tela de um notebook. De cabelo comprido, a cabeça sozinha fica com as duas mechas caindo até o pé da tela, como na referência. O corpinho sai desenhado, com as cores da roupa dela. Com uma foto `corpo.png` na pasta (ela em pé, inteira, de frente), sai o corpo dela. |
| Objetos | Desenhados, com borda creme e sombra, levemente tortos. Foto sem fundo vira adesivo; foto com fundo vira polaroid com fita. |
| Cor da marca | `colagem` no `design.json` troca as três cores das peças: `tinta` (azul-escuro das letras e botões), `rosa` e `oliva`. O papel fica o da referência. |
| Letra | Serifada nos cartões; à mão, em maiúsculas, nas tiras de papel rasgado coladas nos objetos. |
| Legenda | Serifada, pequena, em 1 ou 2 linhas, entre o objeto e a cabeça, com um brilho amarelo-claro em volta. As palavras aparecem juntas da fala, todas na mesma cor. No papel `noite` ela fica mais discreta: não ponha ali a frase mais importante. |

## Elementos

Tudo é `colagem`, com 1 ou 2 `itens` (3 no máximo). A lista de peças e os campos estão em `references/plano.md`, na seção Colagem. As que mais aparecem:

| Fala | Peça |
|---|---|
| Uma coisa concreta | um objeto: `telefone`, `despertador`, `lampada`, `livro`, `presente`, `megafone`, `tv`..., ou a foto real dela |
| Prazo, quantidade, quanto falta | `regua`, `calendario`, `valor` |
| Lista, passos, o que vem junto | `lista`, `passo`, `chaves` |
| Apresentar a pessoa | `perfil`, `notebook` |
| Pesquisa, aplicativo, tela | `busca`, `apps`, `celular` |
| Uma palavra que bate | `carimbo`, `etiqueta` |
| Preço e chamado | `valor` com `"objeto": "caixa"` (a caixa registradora), `tecla` |

Os gráficos prontos também servem: `numero`, `lista`, `pilha`, `preco`, `garantia` e `botao` viram papel sozinhos.

**Foto do objeto vale mais que desenho.** Peça ao aluno fotos do produto, dos ingredientes, das ferramentas. Se ele tem ChatGPT, o `/gerar-imagens-gpt` gera o objeto "em fundo transparente" e salva na pasta.

## Movimento e tempo

- A cena entra num corte, com a pessoa já no papel. O objeto cola na palavra dele (`etapas`), chegando pequeno e passando um pouco do tamanho antes de assentar.
- As peças se montam com a fala: a régua enche, o calendário vai sendo riscado, a busca se digita, a chave liga, o preço conta.
- A cabeça mexe de verdade, porque é o vídeo dela. O corpinho fica parado.
- **Cada cena dura de 2 a 6 s.** O trecho sem elemento no plano sai sozinho, só com a pessoa e a legenda, trocando de papel a cada 4 ou 5 s.

## Quantidade

**Um objeto novo a cada 3 a 6 s**, do começo ao fim. Um vídeo de 60 s leva de 10 a 14 objetos; entre um e outro pode ficar só a pessoa no papel, trocando de estampa. Se o vídeo tem uma parte séria (uma confissão, o pedido final), marque `rosto`: ali aparece a gravação normal.

## Evitar

- Mais de 3 itens, ou etiqueta com frase: a frase já está na legenda.
- A mesma peça três vezes seguidas. Nos passos do método, ponha um objeto diferente ao lado de cada `passo`.
- Personagem ou marca famosa como adesivo.
- Colagem na hora da confissão: use `rosto`. No fechamento, o rosto na frase final e a `tecla` clicada na palavra em que manda clicar.

## Como a skill faz

1. `"estilo": "colagem"` no `plano.json`, com elementos `colagem`.
2. O `montar.py` acha o rosto, recorta a cabeça e aprende as cores da roupa sozinho. Precisa do arquivo de recorte: veja "Recorte da pessoa" no `SKILL.md`.
3. Se ele avisar que não achou o rosto, olhe um quadro de `cortado.mp4` e ponha no `plano.json` `"cabeca": [x0, y0, x1, y1]`: da raiz do cabelo ao queixo e de orelha a orelha, em fração da tela (0 a 1).
4. O cabelo comprido ou curto ele descobre. Se errar, `"cabelo": "longo"` ou `"curto"`.
5. **Olhe a primeira prévia com calma no recorte:** queixo, cabelo e pescoço. É o que faz parecer colagem bem feita.

## Gravação que combina

Uma pessoa só, de frente, rosto bem iluminado e de tamanho médio para grande no quadro, cabelo inteiro dentro da tela. Mão na frente do rosto e virada de perfil estragam o recorte. O fundo pode ser qualquer um, de preferência de cor diferente da do cabelo.
