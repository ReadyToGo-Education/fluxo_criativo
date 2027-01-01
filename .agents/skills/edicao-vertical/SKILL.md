---
name: edicao-vertical
description: >
  Base de conhecimento e scripts dos estilos animados do /video-editar, para vídeo em pé (Reels,
  Stories e anúncio 9:16): Rabisco (desenho branco que corre com a fala), Colagem (a pessoa recortada
  num papel, com objetos), Cenário desenhado (a sala vira ilustração) e Sem rosto (só a voz, com cenas).
  Aproveita a transcrição e os cortes que o /video-editar já fez e monta o vídeo no computador do aluno.
  Consultada pelo comando /video-editar (seção A8) e pelo agente video-maker.
---

# Estilos animados do /video-editar

Refaz o vídeo do aluno em pé (1080x1920), num estilo em que as imagens se montam junto com a fala. É a continuação do `/video-editar`: a transcrição, os cortes de erro e de pausa e as correções de palavra **já estão prontos** em `temp_auto_{nome}` e são aproveitados. Não transcreva de novo nem procure os erros outra vez.

## Os estilos

Cada um tem o padrão em `references/estilos/` (fundo, cor, letra, elementos, tempo e o que evitar) e o vídeo que o inspirou, medido, em `referencias-edicao/`.

| Estilo | `estilo` | Como é | Pede da gravação |
|---|---|---|---|
| **Rabisco** | `rabisco` | Desenho branco feito na hora, numa faixa escura acima da cabeça. Cada cena se monta com a fala e sai correndo para o lado. | Cabeça no meio da tela, espaço em cima, fundo médio ou escuro |
| **Colagem** | `colagem` | O vídeo todo em papel estampado: a cabeça da pessoa, falando, num corpinho de papel, e um objeto novo a cada poucos segundos. | Uma pessoa só, de frente, rosto bem iluminado. Qualquer fundo |
| **Cenário desenhado** | `cenario` | No primeiro segundo a sala vira uma ilustração pintada, com a fala gigante na parede atrás da pessoa. Depois volta a gravação, com legenda enorme. | Câmera parada, parede livre acima da cabeça |
| **Sem rosto** | `sem-rosto` | Só a voz. Cenas em tela cheia emendadas, que se montam com a fala. Três visuais: `luz` (escuro), `editorial` (claro) e `blocos` (um fundo por parte). | Só o áudio já basta |

## Ferramentas

Além do que o `/video-editar` já usa (FFmpeg, Python e whisper.cpp):

- **Chrome ou Edge**, que desenha as cenas sem abrir janela.
- **Recorte da pessoa, só para Colagem e Cenário desenhado.** Um programa de código aberto (Robust Video Matting) que separa a pessoa do fundo no computador do aluno, sem enviar o vídeo para lugar nenhum e sem placa de vídeo. São duas partes, instaladas uma vez só: dois pacotes do Python (`pip install onnxruntime numpy`, cerca de 30 MB) e um arquivo de 15 MB, do GitHub do projeto (`python3 S/recortar.py --baixar`). Não copie o arquivo para dentro do projeto.

Instalar muda o computador do aluno: diga o que é e o tamanho, e espere o ok. Sem o ok, use Rabisco ou Sem rosto. Confira o que falta **antes** de oferecer o estilo, não no meio da montagem:

```bash
python3 S/recortar.py --verificar
```

## Conversa com o aluno

São só duas paradas: a escolha do estilo e a aprovação da prévia. O resto é direto, como no resto do `/video-editar`.

**1. O estilo.** Se ele já disse qual quer, não pergunte. Senão, tire um quadro do vídeo (`ffmpeg -ss 3 -i VIDEO -frames:v 1 quadro.png`), abra e olhe o fundo, o espaço acima da cabeça e o tamanho do rosto. Recomende um, com o motivo ligado ao que você viu, e só liste o que a gravação permite:

- só áudio: apenas o Sem rosto, e não precisa perguntar;
- câmera na mão ou rosto colado na câmera: sem o Cenário desenhado;
- parede branca, ou rosto que enche a tela: sem o Rabisco.

```
Olhei seu vídeo. Recomendo o {estilo}, porque {o que você viu na gravação}.

1. {estilo recomendado} (recomendado): {como fica, em uma linha}
2. {outro estilo}: {como fica, em uma linha}
3. {outro estilo}: {como fica, em uma linha}

Digite o número:
```

Na Colagem, avise que a cabeça maior que o corpo diverte e tira um pouco da seriedade. Se a gravação é deitada, avise que o vídeo sai em pé. No Sem rosto, mostre as três amostras de visual e peça o número (etapa 2).

**2. A prévia.** Anuncie no padrão Nível 1 do `CLAUDE.md`, com o tempo de `.claude/rules/tempo-estimado.md`. Faça as etapas 1 a 4 sem parar e mostre:

```
Prévia pronta: {caminho absoluto}
Mapa da edição (o que entra, quando e por quê): {caminho absoluto}

- Estilo: {estilo}
- O que entra na tela:
  1. {0:02}: {o que aparece}, quando você fala "{trecho}"
  2. {0:07}: ...
- Falta de você (opcional): {foto do produto, print de resultado, cena para gravar}

1. Aprovar e gerar o vídeo final
2. Quero ajustar algo
```

Ajustes comuns: trocar uma cena (muda o `plano.json` e refaz só aquele desenho), tirar um trecho da fala (`cortar.py --remover`), trocar uma palavra da legenda (`corrigir.py`), trocar o estilo (volte à etapa 1 com outra pasta: a transcrição e os cortes continuam valendo).

**3. A entrega.** Gere o vídeo final (etapa 5), copie para `meus-produtos/{ativo}/entregas/videos/{nome}_{estilo}.mp4` e informe o caminho absoluto, a duração e o que ele ainda pode gravar, com o segundo de cada coisa. O original e o vídeo da edição automática continuam salvos. Diga que a pasta `estilo_{nome}` guarda os desenhos e pode ser apagada quando ele não quiser mais mexer no vídeo; apague só se ele pedir. A `temp_auto_{nome}` sai agora, como no A6 do comando. Sugira `/copy-anuncio`, ou o mesmo vídeo em outro estilo para testar os dois.

## Etapas

Nos comandos, `S` é `.claude/skills/edicao-vertical/scripts`, `TEMP_AUTO` é a pasta de trabalho que o `/video-editar` criou (`temp_auto_{nome}`), `PASTA` é `meus-produtos/{ativo}/entregas/videos/estilo_{nome}/` e `python3` é o Python da sessão, descoberto como manda o `CLAUDE.md`.

### 1. Fala e cortes

```bash
python3 S/aproveitar.py TEMP_AUTO --saida PASTA
python3 S/cortar.py PASTA --foco 0.5,0.4
```

O primeiro traz a transcrição, já corrigida, e os cortes. O segundo monta os trechos e alterna o enquadramento a cada corte. Sem opções, os cortes são **exatamente os do vídeo que o aluno já viu**.

- `transcricao.txt`: as palavras numeradas; as que saíram nos cortes vêm com "(sai)".
- `fala.txt`: a fala como ficou, com o número das palavras, o segundo e a duração de cada trecho. **É por ele que se escreve o plano.**
- `--foco x,y` (de 0 a 1) é onde está o rosto: olhe um quadro antes de decidir. Em gravação deitada ele é obrigatório, porque diz qual parte da tela fica no vídeo em pé.
- `--remover "51-60,212-230"` tira mais palavras, pelo número; `--pausa 0.3` aperta as pausas que o ritmo escolhido tinha deixado (bom para Rabisco e Sem rosto).
- Palavra que ainda saiu errada: `python3 S/corrigir.py PASTA "4=late" "103-106=R$ 197"`.

### 2. Visual

Monte o `design.json` na pasta, seguindo `references/design-system.md` e a regra `.claude/rules/design/design-system-do-produto.md`. No Sem rosto, mostre os três visuais antes de seguir: crie `PASTA/amostras/luz/`, `editorial/` e `blocos/`, cada uma com o `design.json` e um `plano.json` com a mesma cena, `"em": 0` no lugar de `palavra` e o `visual`, e rode `python3 S/graficos.py` em cada uma. A imagem de número mais alto é a cena pronta.

### 3. Plano

Leia o padrão do estilo (`references/estilos/<estilo>.md`), `references/teto-edicao.md` (ritmo e o que vai em cada parte), `references/plano.md` (o formato e todas as peças) e a referência do estilo em `referencias-edicao/`. Escreva o `plano.json` com `estilo`, `blocos` e `elementos`:

- cada elemento aponta a palavra que ele mostra, e as partes dele entram nas `etapas`;
- cada um tem um `motivo` de uma frase, que aparece no mapa de edição e ensina o aluno a editar;
- o que não dá para fazer sozinho (cena para gravar, som) vai como `objeto` ou `som`, e vira a lista do que falta.

Confira:

```bash
python3 S/checar_teto.py PASTA
```

Com **ERRO**, ajuste o plano e rode de novo. Os **avisos** você lê e decide.

### 4. Desenho e prévia

```bash
python3 S/graficos.py PASTA
python3 S/legenda.py PASTA
python3 S/montar.py VIDEO PASTA --rapido
python3 S/mapa.py PASTA
```

`VIDEO` é a gravação original, não o vídeo já editado. Gera `video-previa.mp4`, na metade do tamanho, e `mapa-edicao.html`. Para refazer um elemento só: `graficos.py PASTA --so e03`. Na Colagem e no Cenário, a primeira montagem recorta a pessoa e demora mais ou menos o tempo do próprio vídeo; depois ela é reaproveitada.

**Olhe antes de mostrar.** Tire de 6 a 10 quadros da prévia com o FFmpeg e abra cada um. Confira o elemento na hora certa, a legenda dentro da tela e sem cobrir nada, nome e preço certos e, na Colagem e no Cenário, o recorte (queixo, cabelo e pescoço). Compare com a descrição do estilo: a cena tem de parecer a da referência, cheia, sem buraco nem peça pequena perdida no meio. Corrija o que estiver errado sem perguntar.

Se você usou `--remover` ou `--pausa`, confira os cortes novos. O script transcreve o resultado e compara com o que devia ter ficado:

```bash
python3 S/conferir.py PASTA
```

No Cenário, com a primeira prévia pronta, escreva o `cenario.json` com os móveis de verdade do aluno, no lugar em que aparecem ("Desenhar a sala dela", em `references/estilos/cenario.md`) e monte de novo. É o que faz parecer mágica, e não fundo trocado.

### 5. Vídeo final

```bash
python3 S/montar.py VIDEO PASTA
```

Gera `video-editado.mp4` em 1080x1920. `--musica trilha.mp3` põe a trilha que o aluno mandar, baixa. Nunca baixe música: direito autoral derruba anúncio. `--pular-corte` reaproveita os cortes se só o plano mudou (não use na Colagem nem no Cenário se uma cena mudou de lugar).

## Regras

- Na tela só vai o que é falado. Número, nome e prova saem da fala, nunca inventados.
- Depoimento nunca é simulado: a conversa da peça `celular` é ilustração; prova entra como print real, com autorização.
- Não edite o rosto nem o corpo da pessoa. O corpinho da Colagem é um desenho com as cores da roupa, ou uma foto que o aluno mandar.
- As referências servem de medida de ritmo e de visual. Não copie a marca, a fala nem o nome de quem aparece nelas.
- Não mostre prévia que você não olhou.
