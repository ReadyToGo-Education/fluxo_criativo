# Estilo Cenário desenhado

No primeiro segundo, a sala onde a pessoa gravou vira uma ilustração pintada à mão: a tinta se espalha a partir dela, os móveis e enfeites pulam no lugar e a fala dela aparece gigante na parede, atrás da cabeça, crescendo palavra por palavra. Ela continua de verdade na frente. Depois volta a gravação normal, com uma legenda enorme de uma ou duas palavras. Vem da referência 06 (`referencias-edicao/ref-06-reel-cenario-vira-pintura.md`), e o resultado é para sair igual a ela.

**Quando recomendar:** câmera parada, pessoa sentada ou da cintura para cima, com espaço de parede em volta; vídeo que precisa segurar no primeiro segundo; roteiro com frases fortes. A parede pode ser lisa: o desenho traz os móveis. **Não combina** com o rosto colado na câmera (não sobra lugar para o título) nem com câmera na mão.

## Fundo, cor e letra

| Item | Padrão |
|---|---|
| Sala | Ilustração de cores chapadas, com contorno grosso e tremido e marca de pincel: parede rosa, móvel azul, almofada amarela, contorno vermelho. As cores são as da referência; `design.cenario` troca (`parede`, `movel`, `detalhe`, `traco`, `folha`, `titulo`, `titulo2`, `marca`). |
| Móveis | Sem dizer nada, sai um sofá atrás dela, uma mesa na frente, planta, quadro, abajur e, se sobra parede em cima, um lustre. **O certo é repetir os móveis de verdade dela**, no lugar em que estão: veja "Desenhar a sala dela", abaixo. |
| Título | As palavras da própria fala, em telas de 2 a 6 palavras, letra muito grossa e estreita, uma linha azul e outra vermelha. O número ganha um marca-texto amarelo. |
| Rabiscos | Raios em volta da planta, brilhos no sofá, uma seta e estrelas em volta do número. Tremem de leve, como desenho feito quadro a quadro. |
| Legenda | Fora do desenho: 1 ou 2 palavras enormes, coloridas (amarelo, rosa, azul-claro), com contorno preto grosso. Dentro do desenho não há legenda: o título faz esse papel. |

## Elementos

| Elemento | No plano | Quando |
|---|---|---|
| Cenário | `cenario`, sem precisar de texto: o título é a fala daquele trecho | O gancho (sempre), a virada, o nome do método, o número forte, o preço |
| Título fixo | `cenario` com `texto` | Quando a fala é comprida demais e uma frase curta resume |
| Oferta | `pilha`, `preco`, `garantia`, `botao` | Viram cenário sozinhos: o preço falado sai grande na parede, com marca-texto |

## Movimento e tempo

- A tinta cobre a sala em 0,9 s. Os enfeites pulam um depois do outro. O lustre balança.
- As letras do título crescem na palavra em que são ditas, e uma onda passa por elas quando a frase fecha.
- Cena sim, cena não, o desenho inteiro, com a última frase na parede, encolhe no fim e vira um cartão sobre fundo escuro (`"cartao": false` desliga).
- Cada cena dura de 5 a 12 s. Sai com a tinta recolhendo.
- **Comece no segundo 0.** O cenário mudando na primeira palavra é o que segura quem está passando.

## Quantidade

**Um na abertura, de 6 a 10 s, e mais 1 a cada 30 a 40 s.** Num vídeo de 30 s, só o da abertura já basta, como na referência. Entre um e outro, pelo menos 3 s de gravação normal: o contraste é que faz funcionar. Para emendar dois, comece um exatamente onde o outro acaba, e a sala continua desenhada.

## Desenhar a sala dela

É isto que faz parecer mágica, e não fundo trocado: o desenho tem as mesmas coisas, nas mesmas posições. Faça a primeira prévia sem o arquivo. Depois tire um quadro da gravação já cortada (`ffmpeg -ss 5 -i PASTA/cortado.mp4 -frames:v 1 PASTA/quadro.png`), olhe, escreva o `cenario.json` na pasta e rode o `montar.py` de novo: é ele que desenha a sala. Cada móvel vai no lugar em que aparece, em pixels do vídeo final (1080x1920; se o quadro saiu na metade do tamanho, dobre os números):

```json
{"moveis": [{"tipo": "estante", "x": 40, "y": 520, "w": 330, "h": 900},
            {"tipo": "mesa", "x": 0, "y": 1560, "w": 1080, "h": 360}],
 "enfeites": [{"tipo": "planta", "x": 780, "y": 900, "w": 230, "h": 300},
              {"tipo": "quadro", "x": 800, "y": 560, "w": 150, "h": 180}],
 "lustre": null}
```

- **Tipos:** `sofa`, `poltrona`, `mesa`, `estante`, `prateleira`, `janela`, `porta`, `cama`, `bancada`, `planta`, `plantaalta`, `quadro`, `espelho`, `relogio`, `tv`, `lousa`, `abajur`, `luminaria`, `microfone`, `xicara`, `livros`, `notebook`. Cada um aceita `cor` e `traco`.
- `moveis` ficam atrás dela e entram com a tinta; `enfeites` pulam depois; `frente` fica por cima dos móveis (a xícara e o notebook em cima da mesa).
- `lustre` é `{"x", "y", "w", "h"}`, ou `null` para tirar.
- **O que você escreve entra no lugar do padrão do mesmo tipo, e o resto do padrão fica.** Para tirar um móvel do padrão, `"sem": ["sofa", "abajur"]`. Um sofá, uma poltrona e uma cama contam como o mesmo tipo.
- Os raios, a seta e as estrelas se ajeitam sozinhos em volta do que está na sala. Não ponha móvel na área do título, que é acima da cabeça.
- **Cômodo sem nada de especial:** deixe sem o arquivo. O sofá, a planta e o quadro funcionam.
- **Ilustração feita fora:** uma imagem `cenario.png` na pasta (por exemplo, gerada pelo `/gerar-imagens-gpt` a partir do quadro do vídeo, no mesmo enquadramento e sem a pessoa) entra no lugar da sala.

## Evitar

- Texto fixo que muda a frase dita: o título é a fala.
- Duas cenas com 1 ou 2 s de gravação no meio: parece defeito. O `checar_teto.py` avisa.
- Texto atrás do rosto. O script mede a pessoa e põe o título onde cabe; se avisar que não sobra parede, a sala vira desenho, mas sem título: a fala segue na legenda gigante, na frente dela.

## Como a skill faz

1. `"estilo": "cenario"` no `plano.json`, com elementos `cenario` (`references/plano.md`).
2. O `montar.py` recorta a pessoa, mede onde ela está, compõe a sala e o título em volta e pinta. Precisa do arquivo de recorte: veja "Recorte da pessoa" no `SKILL.md`.
3. O título vai acima da cabeça.

## Gravação que combina

Câmera parada, da cintura para cima, com um palmo e meio de parede acima da cabeça. A pessoa pode se mexer; a câmera não.
