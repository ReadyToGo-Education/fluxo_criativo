# Estilo Sem rosto

Ninguém aparece: só a voz, com cenas em tela cheia emendadas do começo ao fim. O título fica em cima, a cena se monta no meio enquanto a pessoa fala e a legenda acompanha embaixo. Vem da referência 04 (`referencias-edicao/ref-04-reels-sem-rosto-cenas-emendadas.md`), quatro vídeos com três visuais diferentes, e o resultado é para sair igual a eles.

**Quando recomendar:** o aluno não quer ou não pode aparecer; gravou só o áudio; a gravação ficou com imagem ruim e som bom; ou o vídeo explica uma ideia. Se ele topa aparecer um pouco, misture: as cenas no vídeo todo e o rosto na abertura ou no fechamento (`rosto`).

## Os três visuais

Escolha um para o vídeo inteiro, em `"visual"` no `plano.json`. Mostre os três ao aluno antes de seguir.

| Visual | Como é | Combina com |
|---|---|---|
| `luz` (padrão) | Quase preto, com dois feixes de luz na cor da marca passando devagar e cartões de vidro. Título grosso. Barra de progresso fina embaixo, um pedaço por bloco. | Tecnologia, dinheiro, negócio, alerta |
| `editorial` | Claro e calmo: fundo pastel que troca a cada duas cenas, com dois círculos grandes passeando. Título serifado azul-marinho com a palavra-chave em itálico na cor da marca. | Saúde, educação, bem-estar, público 40+ |
| `blocos` | Cada bloco do roteiro num fundo: escuro com pontinhos ligados por linhas, papel creme, e a cor da marca bem escura. No escuro, título grosso em maiúsculas; no papel, serifado. | Conteúdo com passos e capítulos |

| Item | Padrão |
|---|---|
| Destaque | Uma cor, a da marca, na palavra entre `*asteriscos*` do título e nas peças. |
| Letra | A do visual, como na referência. Para usar a `fonte` da marca no lugar dela, `"fonteNoEstilo": true` no `design.json` (nos visuais `luz` e `blocos`). |
| Legenda | Até 3 palavras, dentro de uma pílula, com a palavra-chave na cor da marca. |

## Elementos

A unidade é a `cena`: um `titulo` de até 6 palavras e de 1 a 3 `pecas`. São mais de 30 peças que se montam sozinhas, todas em `references/plano.md`. Escolha pela ideia:

| Ideia | Peças |
|---|---|
| Muita coisa na cabeça, tentou de tudo | `orbita`, `envelope`, `etiquetas` |
| Um dado, uma parte das pessoas | `publico`, `numero`, `barras`, `medidor`, `relogio` |
| Sobe, desce, muda com o tempo | `curva`, `calendario`, `notebook` com `"tela": "sobe"` |
| O que ela pensa, pesquisa, escreve | `janela`, `busca`, `bilhete` |
| O que os outros dizem | `celular`, `pessoas` |
| Travou, deu errado | `notebook`, `aviso`, `riscado`, `interruptor` |
| Escolher, comparar | `opcoes`, `cartoes`, `confronto`, `chaves` |
| Lista, passos, o que tem dentro | `pilulas`, `icones`, `passo`, `documentos` |
| Quem fala | `perfil` |
| Oferta e chamado | `recibo`, `vagas`, `pilha`, `preco`, `garantia`, `botao`, `comentario` |

Os gráficos prontos (`numero`, `lista`, `passo`, `pilha`, `preco`...) funcionam do mesmo jeito e saem no visual escolhido. `carimbo` (até 3 palavras) bate por cima da cena pronta, na última etapa: no máximo 2 por vídeo.

## Movimento e tempo

- **O vídeo inteiro é coberto.** Cada cena vai até a próxima começar. Sem tela vazia: o `checar_teto.py` dá erro se sobrar mais de 1 s.
- **Algo muda a cada 2 a 5 s:** uma cena nova ou uma parte nova na mesma cena (`etapas`). Passou de 8 s parado, o script avisa.
- Cada cena dura de 3 a 14 s. O título entra na hora, e as partes entram na palavra delas, com um pulinho.
- A troca de cena é um desfoque rápido, e o fundo não para nunca.

## Quantidade

Um vídeo de 60 s leva de 8 a 12 cenas, cada uma com 2 a 4 partes que entram na fala. Varie a peça: no máximo 3 iguais seguidas, e menos de 40% só com frase escrita, senão vira slide.

## Evitar

- **Depoimento inventado no `celular`.** A conversa ali é ilustração. Prova de aluno entra só como print real, em `broll`, com a autorização dele.
- Número ou curva que não foi dito na fala. Sem dado real, a `curva` vai sem números, só com o sentido.
- Título que só repete a legenda.
- Barra de progresso em vídeo de mais de 3 min: ela mostra quanto falta. Desligue com `"barra": false`.

## Como a skill faz

1. `"estilo": "sem-rosto"` e `"visual"` no `plano.json`. Com áudio em vez de vídeo, o `/video-editar` analisa o arquivo de áudio do mesmo jeito, e o `montar.py` recebe ele no lugar do vídeo.
2. Um elemento atrás do outro, com `etapas` em quase todos. Sem `duracao`, a cena vai sozinha até a próxima entrar.
3. O fundo troca sozinho. Para escolher, `"fundo"` em `dados`: no editorial, `azul`, `creme`, `verde` ou `lilas`; nos blocos, `noite`, `papel` ou `marca`. Em qualquer visual, `alerta` deixa a cena vermelho-escura.
4. `"palavrasChave": ["método", "calma"]` no `plano.json` acende essas palavras na legenda, além dos números e das que estão em `*asteriscos*`.

## Gravação que combina

Só o áudio já basta: microfone perto, quarto sem eco, sem música de fundo. Sem o rosto, a voz carrega tudo: peça para gravar em pé e com energia, um bloco por vez.
