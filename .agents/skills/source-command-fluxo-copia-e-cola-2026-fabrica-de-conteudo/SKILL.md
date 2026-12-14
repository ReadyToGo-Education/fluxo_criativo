---
name: "source-command-fluxo-copia-e-cola-2026-fabrica-de-conteudo"
description: "Transforma uma ideia num texto-mãe e, pela Mandala, em cerca de 20 peças (Reels, carrossel, estático), com quadro de acompanhamento."
---

# source-command-fluxo-copia-e-cola-2026-fabrica-de-conteudo

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:fabrica-de-conteudo` do workshop (ou `fluxo-copia-e-cola-2026:fabrica-de-conteudo`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/fabrica-de-conteudo.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Fábrica de Conteúdo

Uma ideia boa vira uma peça. Um texto-mãe bom vira uma família inteira de peças. A Fábrica faz isso em quatro etapas: **Matéria-prima** (a ideia guardada), **Texto-mãe** (a ideia escrita por inteiro), **Ângulo** (a Mandala sorteada para cada peça) e **Peças-filhas** (cerca de 20 peças prontas para gravar ou postar). Tudo fica em pastas do produto ativo e num quadro que o aluno abre no navegador.

A Fábrica **produz**. Planejar o calendário (quando postar cada peça, frequência, metas do mês) e medir os resultados por período ficam fora dela.

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/fabrica-de-conteudo/`:
- `modelos.md`: pastas, numeração, as sete fontes da matéria-prima e os modelos da ideia, do texto-mãe e do `post.md`.
- `mandala-na-fabrica.md`: o sorteio de objetivo, momento de consumo e tipo, e a chamada no fim de cada peça.
- `quadro.md`, `quadro.html` e `atualizar_quadro.py`: o quadro de acompanhamento e o script que o atualiza.

O quadro também é publicado como artefato do Claude (um link na conta Claude do aluno, para acompanhar as peças de qualquer lugar), pelas regras de `.claude/skills/fluxo-copia-e-cola-2026/_comum/artefato.md`. O link mostra a foto das pastas; arrastar cards continua no `Quadro.html` do computador. Sem o conector, fica só o `Quadro.html`, como sempre.

## Usage

```
/fluxo-copia-e-cola-2026:fabrica-de-conteudo
```

O aluno também pode falar do jeito dele: "guarda essa ideia", "faz conteúdo disso", "transforma esse artigo em posts", "faz a arte do ORG 16", "publiquei o ORG 3", "me mostra o quadro".

---

## Passo 0. Contexto

1. Leia `meus-produtos/.ativo`. Sem produto ativo, oriente o `/produto-novo` e encerre: as peças saem do produto, não do nada.
2. Leia `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme "Contexto Persistente do Negócio" no CLAUDE.md; sem Quadro no `perfil.md`, oriente o `/produto-concepcao` e encerre).
3. Do resumo, use: Quadro, Furadeira, Decorados, público, objeções, Urgências Ocultas e a **Identidade do Comunicador**, que é a voz do aluno. Leia só a seção indicada de `idconsumidor.md` (frases que o público diz) ou de `pesquisa-mercado.md` (números com fonte) quando a peça precisar.
4. Descubra o comando Python da sessão (`python3 --version 2>&1 || py -3 --version 2>&1`, regra do CLAUDE.md).
5. Confira se a Fábrica existe: `meus-produtos/{ativo}/entregas/fabrica/3. Peças-filhas/`. Se não existir, vá ao Passo 1. Se existir, leia as pastas (ideias em `1. Matéria-prima/` fora de `Usadas/`, títulos em `2. Textos-mãe/`, os campos `Objetivo` das peças mais recentes) para não repetir assunto e para o sorteio da Mandala.
6. Se a mensagem do aluno já diz o que ele quer, vá direto ao passo correspondente (tabela do Passo 2). Senão, mostre o menu do Passo 2.

**As pastas são a verdade.** O aluno pode mover cards pelo quadro, então leia as pastas antes de cada ação, nunca a memória da conversa.

---

## Passo 1. Primeira vez: montar a Fábrica

```
🔍 Próximo passo: montar a sua Fábrica de Conteúdo, com as pastas e o quadro de acompanhamento. Tempo estimado: cerca de 15 segundos.
```

1. Rode o script com `--criar`, passando o caminho da Fábrica do produto ativo (detalhes em `quadro.md`):
   ```bash
   python3 ".claude/skills/fluxo-copia-e-cola-2026/fabrica-de-conteudo/atualizar_quadro.py" "meus-produtos/{ativo}/entregas/fabrica" --criar
   ```
2. Pergunte:
   ```
   Você já numera seus posts em algum outro lugar?

   1. Não, pode começar do 001
   2. Sim, quero continuar a numeração que já uso

   Digite o número:
   ```
   Com a opção 2, pergunte o último número de orgânico e, depois, o último de anúncio, uma pergunta por vez, e grave em `3. Peças-filhas/numeracao.txt` (formato em `modelos.md`).
3. Com o conector de artefatos, publique o quadro (Passo 13).
4. Confirme em poucas linhas:
   ```
   ✅ Concluído: Fábrica de Conteúdo montada. Caminho: {caminho absoluto}\meus-produtos\{ativo}\entregas\fabrica

   Para acompanhar: abra o Quadro.html dessa pasta no Chrome ou no Edge, clique em "Conectar à minha Fábrica" e escolha a pasta fabrica. É só na primeira vez.
   ```
   Com o quadro publicado, acrescente:
   ```
   Para ver as peças de qualquer lugar: {URL}
   A página é privada (só você vê) e mostra a última foto das pastas. Para arrastar os cards, use o Quadro.html.
   ```

O quadro é ferramenta de trabalho, não material de venda: ele tem visual próprio e fica fora do design system do Severino e do design system do produto.

---

## Passo 2. O que fazer agora

```
O que você quer fazer na Fábrica?

1. Guardar uma ideia para depois
2. Transformar uma ideia em uma peça (post direto)
3. Transformar uma ideia ou um texto numa família de peças (texto-mãe)
4. Fazer mais peças de um texto-mãe que já existe
5. Produzir a arte ou o vídeo de uma peça
6. Mudar uma peça de coluna (pronta, publicada, descartada)
7. Ver o quadro

Digite o número:
```

| O aluno diz | Vá para |
|---|---|
| "Guarda essa ideia" e cola um print, texto, link ou transcrição | Passo 3 |
| "Faz conteúdo disso" | Passo 4 |
| "Faz um Reels disso", "faz um carrossel", "faz um anúncio disso" | Passo 5, com o que ele já disse |
| "Transforma esse artigo em posts" ou manda um texto longo | Passo 6 |
| "Faz mais posts do texto X" | Passo 10 |
| "Faz a arte do ORG 16", "vou gravar o ORG 8" | Passo 11 |
| "Publiquei", "marca como pronto" | Passo 12 |
| "O que eu tenho pra postar?", "me mostra o quadro" | Passo 13 |

---

## Passo 3. Guardar ideia

1. Receba como vier: print, texto, link, áudio transcrito, transcrição de reunião.
2. Salve em `1. Matéria-prima/` no modelo de `modelos.md`, com a linha `- Fonte:` preenchida por uma das sete fontes. Deduza a fonte pela forma como a ideia chegou e só pergunte se não der para saber.
3. **A frase real, do jeito que o aluno ouviu, é o ouro.** O melhor gancho costuma sair dela. Nunca corrija nem resuma a fala original.
4. Transcrição longa (live, reunião, mentoria): separe em várias ideias, uma por arquivo, e mostre a lista numerada antes de salvar, com `1. Aprovar e salvar` e `2. Quero ajustar algo`. Trecho de reunião só entra se quem participou autorizou a gravação.
5. Atualize o quadro (Passo 13) e responda em uma linha: "Guardei em {caminho absoluto}. Quer transformar em conteúdo agora?"

Se o aluno não tiver ideia, ofereça as fontes que ele já tem no Severino: uma Urgência Oculta do resumo do produto, a transcrição de uma reunião ou as notícias do nicho na semana (busca na web).

---

## Passo 4. Escolher o assunto e o caminho

Uma pergunta por vez, pulando o que o aluno já respondeu na mensagem.

```
Qual assunto vamos transformar em conteúdo?

1. {ideia mais recente da Matéria-prima}
2. {segunda ideia}
3. {terceira ideia}
4. Uma Urgência Oculta do produto
5. Vou te passar agora

Digite o número:
```

Sem ideias guardadas, troque as opções 1 a 3 por três Urgências Ocultas do resumo. Depois:

```
Como você quer usar esse assunto?

1. Uma peça só (post direto)
2. Um texto-mãe que vira uma família de peças (cerca de 20)

Digite o número:
```

Opção 1 vai ao Passo 5. Opção 2 vai ao Passo 6.

---

## Passo 5. Post direto

1. Pergunte o que faltar, uma pergunta por vez, pulando o que o pedido já disse ("faz um Reels disso" já é o formato; "faz um anúncio disso" já é o tipo):
   ```
   Qual formato?

   1. Reels
   2. Carrossel
   3. Estático
   4. Outro (me diga qual)

   Digite o número:
   ```
   ```
   É orgânico ou anúncio?

   1. Orgânico (ORG)
   2. Anúncio (ADS)

   Digite o número:
   ```
2. Se a ideia ainda não estava guardada, guarde em `1. Matéria-prima/` (Passo 3).
3. ```
   🔍 Próximo passo: escrever a peça completa, com o ângulo sorteado na Mandala. Tempo estimado: cerca de 90 segundos.
   ```
4. Sorteie a Mandala (`mandala-na-fabrica.md`) e escreva a peça (Passo 8).
5. Mostre a peça inteira (linha da Mandala, gancho, roteiro, legenda ou textos do anúncio, referência) e termine com:
   ```
   1. Aprovar e salvar
   2. Quero ajustar algo
   ```
6. Com a aprovação, guarde (Passo 9) e mova a ideia de origem para `Usadas/`.

---

## Passo 6. Texto-mãe

O texto-mãe é a ideia escrita por inteiro, com argumento e fonte. É a etapa que merece mais carinho: um texto raso gera filhos rasos.

**Texto trazido pronto** (artigo publicado, arquivo, texto colado): leia inteiro e guarde em `2. Textos-mãe/<título>.md` no modelo de `modelos.md`, sem reescrever o conteúdo. Ele já foi aprovado quando o aluno publicou. Siga para o Passo 7.

**Texto a escrever:**

```
🔍 Próximo passo: escrever o texto-mãe completo, com argumento e fontes. Tempo estimado: 2 a 3 minutos.
```

1. Escreva no modelo de `modelos.md`, na voz da Identidade do Comunicador, com tese (por que o problema existe), argumento e o que fazer na prática. Dado, lei ou estudo sem fonte não entra.
2. Aplique a auto-revisão de copy do CLAUDE.md antes de mostrar.
3. Mostre o texto inteiro e termine com `1. Aprovar e salvar` / `2. Quero ajustar algo`.
4. Com a aprovação, salve em `2. Textos-mãe/`, mova a ideia de origem para `1. Matéria-prima/Usadas/`, atualize o quadro e mostre o caminho absoluto.

---

## Passo 7. O que dá para tirar do texto-mãe

```
🔍 Próximo passo: listar as peças que o texto-mãe rende, separadas por formato. Tempo estimado: cerca de 60 segundos.
```

Sem perguntar nada antes, leia o texto-mãe e procure os pedaços que se sustentam sozinhos: cada passo ou erro, cada caso, cada analogia, cada dado com fonte, cada frase forte, cada comparação.

| O pedaço | Combina com |
|---|---|
| Lista, passo a passo, comparação, conta | Carrossel |
| Caso vivido, confissão, opinião forte, cena | Reels |
| Uma frase de impacto que se sustenta sozinha | Estático |

Mostre assim:

```
Dá para tirar {N} peças desse texto: {x} carrosséis, {y} Reels e {z} estáticos.

Carrosséis
1. {tema em uma frase} · ORG
...
Reels
10. {tema} · ADS
...

1. Aprovar a lista
2. Quero ajustar algo (tirar, trocar ou mudar o formato de qualquer uma)
```

Um texto bom rende perto de 20. Um texto curto rende menos: proponha o que ele aguenta. Marque ORG em quase todas e ADS nas duas ou três que puxam direto para o produto. Com a aprovação, grave a lista na seção `## Ângulos` do texto-mãe.

---

## Passo 8. Escrever as peças

**Em família (depois do Passo 7):** entregue em blocos de 5 peças, cada uma inteira na conversa. Antes de cada bloco:

```
🔍 Próximo passo: escrever o bloco {X} de {total}, com 5 peças completas. Tempo estimado: 3 a 5 minutos.
```

Misture formatos dentro do bloco (nada de cinco carrosséis seguidos), para o aluno ter peças diferentes para gravar e postar logo. O formato e o ORG ou ADS já vêm da lista, sem nova pergunta. Termine cada bloco com `1. Aprovar e salvar` / `2. Quero ajustar algo`. Com a aprovação, guarde as cinco (Passo 9) e siga para o próximo bloco.

**Como cada peça é escrita (vale para família e post direto):**

1. **Ângulo:** sorteie objetivo, momento de consumo e tipo pela `mandala-na-fabrica.md` e abra a peça com a linha do que saiu.
2. **Conteúdo base:** leia o que ensinam e aplique, sem rodar o fluxo de perguntas delas:

   | Para | Use o que diz |
   |---|---|
   | Reels, carrossel, linha de conteúdo | a skill `conteudo` e o `/copy-social` |
   | Roteiro de vídeo | o `/copy-roteiro` (estrutura do Reels 60 segundos) |
   | Anúncio | as skills `anuncios` e `anuncios-video` e o `/copy-anuncio` |
   | Tempero do texto | a skill `elementos-literarios`, de 1 a 3 por peça |

   A Fábrica manda no formato da entrega: dessas skills, ignore as perguntas da entrevista (a Fábrica já tem as respostas), as várias versões da mesma peça (sai uma só, a melhor) e o lugar onde salvam (a peça vai só para a pasta da Fábrica). Sem hashtag.
3. **Gancho:** nasce da fala do público (a frase guardada na matéria-prima, as frases do `idconsumidor.md`) e leva o filtro de copy de `.claude/skills/revisora/references/filtro-de-copy.md`.
4. **Tudo pronto, nada inventado.** A peça sai completa, sem lacuna para o aluno preencher (nada de `[seu caso aqui]`). Caso, número ou depoimento só entra se estiver nos arquivos do produto, na Fábrica ou em `meus-produtos/{ativo}/depoimentos.md` com uso autorizado. Faltou exemplo pessoal: a peça se apoia no dado real, na fala do público ou numa situação comum descrita como comum.
5. **Assunto sensível** (saúde física ou mental, dinheiro, direito, espiritualidade): a peça nunca promete resultado nem substitui profissional. Quando tocar em sofrimento real, acolha sem diagnosticar e, se fizer sentido, oriente procurar um profissional da área.
6. **Revisão:** aplique a auto-revisão de copy do CLAUDE.md em cada peça antes de mostrar.

---

## Passo 9. Guardar a peça

1. **Número:** leia `3. Peças-filhas/numeracao.txt`, some 1 ao tipo da peça e grave de volta (regras em `modelos.md`).
2. **Pasta:** crie `3. Peças-filhas/A fazer/<nome no padrão de modelos.md>/`.
3. **`post.md`** dentro dela, no modelo de `modelos.md`.
4. **Ideia de origem:** se a peça veio de uma ideia de `1. Matéria-prima/`, mova a ideia para `Usadas/`.
5. **Quadro:** atualize (Passo 13) e diga o número e o caminho absoluto de cada peça guardada.

---

## Passo 10. Mais peças de um texto-mãe

Abra o texto-mãe, mostre os temas da seção `## Ângulos` que ainda não viraram peça e proponha temas novos no mesmo formato do Passo 7. Com a aprovação da lista, siga o Passo 8.

---

## Passo 11. Produzir a peça

O card já carrega o conteúdo base inteiro. A partir dele, o aluno escolhe:

- **Gravar do jeito que está**, lendo o roteiro no card ou no `post.md`. Para cortar os respiros e as tomadas repetidas e colocar legenda, use o `/video-editar` (Edição automática da fala).
- **Pedir a peça final**, por exemplo "faz a arte do ORG 16". Leia o `post.md` daquele número e passe tudo para a skill de produção: `/carrossel` para carrossel e `/criativo-estatico` para estático. Não pergunte de novo o que já está no card. A imagem segue o modo de imagem do Severino (`.claude/rules/imagem/modo-de-imagem.md`) e o design system do produto (`.claude/rules/design/design-system-do-produto.md`), como essas skills já fazem.
- **Subir um anúncio (ADS)** na conta da Meta: use o `/trafego-criar-campanha`, que já cuida do rastreio e da confirmação antes de mexer na conta.

Tudo o que for produzido vai **para a pasta da peça**, com o nome no padrão de `modelos.md`, para a família continuar junta. Se a skill de produção salvar em outro lugar, copie para a pasta da peça com o nome certo. Arquivo que o aluno mandar (um vídeo que gravou, uma foto) entra no mesmo padrão. Liste os arquivos na linha `- Arquivos:` do `post.md` e atualize o quadro.

---

## Passo 12. Mudar a peça de coluna

Mova a pasta da peça entre `A fazer`, `Prontos` e `Publicados`. Ao ir para `Publicados`, anote a data em `## Resultado` e, se o aluno contar como foi (alcance, seguidores, vendas), anote nas palavras dele. Peça descartada vai para `3. Peças-filhas/Descartados/`: **a Fábrica nunca apaga nada.**

A peça que performa pode virar a próxima mãe: se uma peça foi muito bem, sugira um texto-mãe novo a partir dela (Passo 6).

---

## Passo 13. Quadro

Depois de qualquer mudança, sem o aluno pedir, atualize o quadro com o comando Python da sessão:

```bash
python3 ".claude/skills/fluxo-copia-e-cola-2026/fabrica-de-conteudo/atualizar_quadro.py" "meus-produtos/{ativo}/entregas/fabrica"
```

**Quadro publicado.** Com o conector de artefatos (`_comum/artefato.md`), rode o atualizador com `--artefato` no lugar do comando acima: ele grava também o `Quadro-artefato.html`, que é o que vai para o artefato. Publique (primeira vez) ou republique no mesmo link do registro (nome "Quadro da Fábrica", ícone `board`, sem banco). Republique uma vez no fim de cada pedido do aluno, não a cada arquivo gravado. Sem o conector, só o comando acima.

Se o aluno disser "me mostra o quadro", atualize, abra o `Quadro.html`, mostre o caminho absoluto e, com o quadro publicado, o link. Funcionamento completo em `quadro.md`.

---

## Próximo passo sugerido

- Depois de guardar peças: "Quer que eu produza a arte de alguma delas? É só dizer o número, por exemplo ORG 004."
- Depois de gravar um Reels: `/video-editar` para cortar respiros e tomadas repetidas e legendar.
- Depois de publicar: "Me conta como foi a peça que eu anoto no card."
