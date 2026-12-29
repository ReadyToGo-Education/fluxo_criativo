---
name: edicao-vertical
description: >
  Base de conhecimento e scripts da edição de vídeo em pé (Reels, Stories e anúncio 9:16) em quatro
  estilos animados: Rabisco (desenho branco que corre com a fala), Colagem (a pessoa recortada num
  papel, com objetos), Cenário desenhado (a sala vira ilustração) e Sem rosto (só a voz, com cenas).
  Corta pausas e erros, legenda no padrão do estilo e monta o vídeo no computador do aluno.
  Consultada pelo comando /video-estilos e pelo agente video-maker.
---

# Edição vertical em quatro estilos

Transforma a gravação bruta num vídeo em pé (1080x1920) editado num estilo animado, em que as imagens acompanham a fala. O comando `/video-estilos` conduz a conversa com o aluno; este arquivo diz como cada etapa é feita.

**O que é de cada comando:** `/video-editar` corta e legenda rápido, sem animação. `/video-efeitos` põe uma animação solta em cima de um vídeo pronto. Aqui o vídeo inteiro é refeito numa linguagem visual, a partir da fala.

## Os estilos

Cada um tem o padrão em `references/estilos/` (fundo, cor, letra, elementos, tempo e o que evitar) e o vídeo que o inspirou, medido, em `referencias-edicao/`.

| Estilo | `estilo` | Como é | Pede da gravação |
|---|---|---|---|
| **Rabisco** | `rabisco` | Desenho branco feito na hora, numa faixa escura acima da cabeça. Cada cena se monta com a fala e sai correndo para o lado. | Cabeça no meio da tela, espaço em cima, fundo médio ou escuro |
| **Colagem** | `colagem` | O vídeo todo em papel estampado: a cabeça da pessoa, falando, num corpinho de papel, e um objeto novo a cada poucos segundos. | Uma pessoa só, de frente, rosto bem iluminado. Qualquer fundo |
| **Cenário desenhado** | `cenario` | No primeiro segundo a sala vira uma ilustração pintada, com a fala gigante na parede atrás da pessoa. Depois volta a gravação, com legenda enorme. | Câmera parada, parede livre acima da cabeça |
| **Sem rosto** | `sem-rosto` | Só a voz. Cenas em tela cheia emendadas, que se montam com a fala. Três visuais: `luz` (escuro), `editorial` (claro) e `blocos` (um fundo por parte). | Só o áudio já basta |

## Ferramentas

- **FFmpeg** (`ffmpeg -version`): o mesmo do `/video-editar`.
- **Python 3** com `faster-whisper` e `numpy` (`pip install faster-whisper`). Na primeira vez baixa o modelo de transcrição, cerca de 500 MB.
- **Chrome ou Edge**, que desenha as cenas sem abrir janela.
- **Recorte da pessoa, só para Colagem e Cenário desenhado.** Um programa de código aberto (Robust Video Matting) que separa a pessoa do fundo no computador do aluno, sem enviar o vídeo para lugar nenhum e sem placa de vídeo. É um arquivo de 15 MB, baixado uma vez só, do GitHub do projeto. Diga o que é e o tamanho, espere o ok e rode `recortar.py --baixar`. Não copie o arquivo para dentro do projeto. Sem o ok, use Rabisco ou Sem rosto.

Instalar programa ou baixar modelo muda o computador do aluno: peça o ok antes. Tudo roda no processador, sem API paga.

## Etapas

Nos comandos, `S` é `.claude/skills/edicao-vertical/scripts`, `PASTA` é a pasta de trabalho do vídeo (`meus-produtos/{ativo}/entregas/videos/estilo_{nome}/`) e `python3` é o Python da sessão, descoberto como manda o `CLAUDE.md`.

### 1. Transcrição

```bash
python3 S/transcrever.py VIDEO --saida PASTA
```

Aceita vídeo ou só o áudio. Gera `palavras.json` (o tempo de cada palavra) e `transcricao.txt` (palavras numeradas). Leia inteira e corrija nome, marca, número e preço errados:

```bash
python3 S/corrigir.py PASTA "4=late" "103-106=R$ 197"
```

### 2. Cortes

Ache as tomadas erradas: frase repetida, frase abandonada, "peraí", "de novo". Na repetição fica sempre a última tomada. Repetição de propósito não sai.

```bash
python3 S/cortar.py PASTA --remover "51-60,212-230" --foco 0.5,0.4
```

O script também tira toda pausa acima de 0,3 s e alterna o enquadramento a cada corte. Ele grava o `fala.txt`: a fala como ficou, com o índice das palavras, o segundo e a duração de cada trecho. **É por ele que se escreve o plano.**

`--foco x,y` (de 0 a 1) é onde está o rosto. Tire um quadro do vídeo e olhe antes de decidir. Em gravação deitada ele é obrigatório: diz qual parte da tela fica no vídeo em pé.

### 3. Visual

Monte o `design.json` na pasta, seguindo `references/design-system.md`. No Sem rosto, mostre os três visuais antes de seguir: crie `PASTA/amostras/luz/`, `editorial/` e `blocos/`, cada uma com o `design.json` e um `plano.json` com a mesma cena, `"em": 0` no lugar de `palavra` e o `visual`, e rode `python3 S/graficos.py` em cada uma. A imagem de número mais alto é a cena pronta.

### 4. Plano

Leia o padrão do estilo (`references/estilos/<estilo>.md`), `references/teto-edicao.md` (ritmo e o que vai em cada parte), `references/plano.md` (o formato e todas as peças) e a referência do estilo em `referencias-edicao/`. Escreva o `plano.json` com `estilo`, `blocos` e `elementos`:

- cada elemento aponta a palavra que ele mostra, e as partes dele entram nas `etapas`;
- cada um tem um `motivo` de uma frase, que aparece no mapa de edição e ensina o aluno a editar;
- o que não dá para fazer sozinho (cena para gravar, som) vai como `objeto` ou `som`, e vira a lista do que falta.

Confira:

```bash
python3 S/checar_teto.py PASTA
```

Com **ERRO**, ajuste o plano e rode de novo. Os **avisos** você lê e decide.

### 5. Desenho e prévia

```bash
python3 S/graficos.py PASTA
python3 S/legenda.py PASTA
python3 S/montar.py VIDEO PASTA --rapido
python3 S/mapa.py PASTA
```

Gera `video-previa.mp4`, na metade do tamanho, e `mapa-edicao.html`. Para refazer um elemento só: `graficos.py PASTA --so e03`. Na Colagem e no Cenário, a primeira montagem recorta a pessoa e demora mais ou menos o tempo do próprio vídeo; depois ela é reaproveitada.

**Olhe antes de mostrar.** Tire de 6 a 10 quadros da prévia com o FFmpeg e abra cada um. Confira o elemento na hora certa, a legenda dentro da tela e sem cobrir nada, nome e preço certos e, na Colagem e no Cenário, o recorte (queixo, cabelo e pescoço). Compare com a descrição do estilo: a cena tem de parecer a da referência, cheia, sem buraco nem peça pequena perdida no meio.

Depois confira os cortes, que o script transcreve de novo e compara:

```bash
python3 S/conferir.py PASTA
```

No Cenário, com a primeira prévia pronta, escreva o `cenario.json` com os móveis de verdade do aluno, no lugar em que aparecem ("Desenhar a sala dela", em `references/estilos/cenario.md`) e monte de novo. É o que faz parecer mágica, e não fundo trocado.

### 6. Vídeo final

```bash
python3 S/montar.py VIDEO PASTA
```

Gera `video-editado.mp4` em 1080x1920. `--musica trilha.mp3` põe a trilha que o aluno mandar, baixa. Nunca baixe música: direito autoral derruba anúncio. `--pular-corte` reaproveita os cortes se só o plano mudou (não use na Colagem nem no Cenário se uma cena mudou de lugar).

## Regras

- Na tela só vai o que é falado. Número, nome e prova saem da fala, nunca inventados.
- Depoimento nunca é simulado: a conversa da peça `celular` é ilustração; prova entra como print real, com autorização.
- Não edite o rosto nem o corpo da pessoa. O corpinho da Colagem é um desenho com as cores da roupa, ou uma foto que o aluno mandar.
- As referências servem de medida de ritmo e de visual. Não copie a marca, a fala nem o nome de quem aparece nelas.
