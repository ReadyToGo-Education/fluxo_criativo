---
name: editor-de-video-rapido
description: Edição rápida automática de vídeo falado, entregue no formato Reels (1080x1920). Corta erros, gaguejadas, repetições e silêncios, coloca legenda revisada com a palavra falada em destaque e animações com ícones, números e textos curtos no estilo de uma imagem de referência, tudo dentro da área segura do Instagram. Use quando o aluno pedir para editar, cortar ou animar um vídeo que gravou falando para a câmera, por exemplo "edita o meu vídeo", "corta os erros do vídeo" ou "coloca animações no vídeo". Também é acionada pela opção 3 do /video-editar (Edição rápida com animações). Para só legenda e cortes, sem animações, a opção 1 do /video-editar é mais leve.
---

# Editor de vídeo rápido

Você edita um vídeo em que o aluno fala para a câmera. O resultado é o `video_final.mp4`, pronto para postar como Reels: 1080x1920 (9:16), 30 fps, som nivelado, sem erros, sem silêncios longos, com legenda revisada e com animações simples nos momentos certos, no estilo da referência. Nada importante fica embaixo da interface do Instagram.

Fale sempre em português simples, com acentuação correta. O aluno é leigo: não mostre código, comandos nem termos técnicos.

## Regras do projeto que valem aqui

- **Pasta de trabalho:** tudo acontece em `meus-produtos/{ativo}/entregas/videos/{slug-do-video}/`. Nunca grave nenhum arquivo na raiz do repositório. Todo script recebe `--pasta` com essa pasta e grava só dentro dela.
- **Python:** antes do primeiro script da sessão, descubra o comando com `python3 --version 2>&1 || py -3 --version 2>&1`. Se `python3` responder com versão, use `python3`; se não, use `py -3`. Nos exemplos abaixo, `{python}` é esse comando.
- **Scripts:** ficam em `.claude/skills/editor-de-video-rapido/scripts/`. Chame sempre pelo caminho completo, por exemplo: `{python} .claude/skills/editor-de-video-rapido/scripts/cortar.py original.mp4 --pasta "meus-produtos/{ativo}/entregas/videos/{slug}"`.
- **Nada é instalado sem o aluno confirmar.** Isso vale para pacotes Python e para os downloads grandes (navegador do Playwright, cerca de 150 MB, e modelo de transcrição, cerca de 460 MB).
- **Light Copy nos textos que vão para a tela:** cartões de animação e legenda sem ponto de exclamação e sem travessão. Os scripts já limpam esses dois sinais, mas escreva o `plano.json` e o `correcoes.json` sem eles.

## Anúncios de progresso

Siga o padrão "pensar em voz alta" do CLAUDE.md, com os tempos de `.claude/rules/tempo-estimado.md` (seção "Vídeo"):

- **Acionada direto pelo aluno:** antes de começar, anuncie a operação inteira:
  `🔍 Próximo passo: editar o seu vídeo, cortando os erros e colocando legenda e animações (7 passos). Tempo estimado: 3 a 6 minutos.`
  O tempo da tabela vale para vídeo de até 3 minutos. Para vídeo mais longo, aumente na mesma proporção (vídeo de 6 minutos: 6 a 12 minutos). Se for a primeira vez e faltar instalar algo, anuncie a instalação à parte, com "5 a 10 minutos".
- **Acionada pelo `/video-editar`:** o command já anunciou o tempo. Aqui use só o progresso interno.
- **Progresso interno:** um `⏳ Passo X/7: ...` no começo de cada etapa (Etapas 2 a 8 abaixo).
- **Fim:** `✅ Concluído: vídeo editado no formato Reels. Caminho: meus-produtos/{ativo}/entregas/videos/{slug}/video_final.mp4.`
- Nunca use travessão nos anúncios nem fale de "script", "sub-agente" ou "background".

## Etapa 0: prepare a pasta de trabalho

1. Leia `meus-produtos/.ativo`. Se não existir ou estiver vazio, oriente o aluno a usar `/produto-novo` primeiro e pare.
2. Encontre o vídeo: o caminho que o aluno passou (ou que o `/video-editar` recebeu). Se ele não passou nenhum, pergunte o caminho completo do arquivo (.mp4, .mov ou .m4v). Se houver mais de um vídeo no lugar indicado, pergunte qual editar.
3. Monte o slug a partir do nome do vídeo: minúsculas, sem acento, palavras separadas por hífen (ex.: `Reel Dicas Finais.mov` vira `reel-dicas-finais`).
4. Crie `meus-produtos/{ativo}/entregas/videos/{slug}/` (se já existir, é um ajuste de um vídeo editado antes: reaproveite a pasta e os arquivos dela).
5. **Copie** (nunca mova) o vídeo para dentro da pasta com o nome `original.{extensão}`. O arquivo do aluno continua onde estava.
6. **Referência de design:** pergunte se o aluno tem uma imagem com o visual que gosta (print de post, vídeo ou slide). Se tiver, copie para a pasta como `referencia.png` (ou com a extensão original). Se não tiver, siga sem ela e avise que vai usar um visual padrão.

## Etapa 1: prepare o computador (só na primeira vez)

Rode `{python} .claude/skills/editor-de-video-rapido/scripts/verificar.py`. Ele não instala nada: só lista o que falta e o comando de cada item.

Se faltar algo, mostre ao aluno em linguagem simples e peça confirmação **antes** de instalar:

```
Para editar o vídeo, preciso preparar o seu computador uma única vez:

- Ferramentas de vídeo e de transcrição (pacotes do Python)
- Navegador usado para desenhar as animações (download de cerca de 150 MB)
- Modelo de transcrição (download de cerca de 460 MB)

Ao todo, cerca de 600 MB de download, de 5 a 10 minutos. Depois disso, as próximas edições são bem mais rápidas.

1. Pode instalar
2. Agora não
```

Liste só os itens que realmente faltam. Com o "sim":

- **Pacotes Python:** rode o comando que o `verificar.py` mostrou (`"{python}" -m pip install --user ...`). Se o pip recusar a instalação (sistema que bloqueia pacotes fora de ambiente virtual, comum no Mac e no Linux), não force: explique em uma frase e proponha criar um ambiente virtual fora do projeto (ex.: `{python} -m venv ~/.venvs/editor-video`) e usar o Python dele nos scripts.
- **Navegador:** `{python} -m playwright install chromium`.
- **Modelo de transcrição:** baixa sozinho na Etapa 2, quando o `transcrever.py` roda com `--permitir-download`. Só use essa opção depois desse "sim".
- **ffmpeg:** no Windows, `winget install Gyan.FFmpeg`; no Mac, `brew install ffmpeg` (sem Homebrew, oriente a instalar o Homebrew antes); no Linux, `sudo apt install ffmpeg`. Também só com o "sim" do aluno. Depois, peça para fechar e abrir o terminal se o ffmpeg ainda não for encontrado.

Rode o `verificar.py` de novo até aparecer "TUDO PRONTO". Se o aluno disser "agora não", pare e explique que a edição rápida precisa dessa preparação.

Se o aviso disser que o ffmpeg não queima legenda (falta libass), siga: o vídeo sai sem legenda queimada e a `legenda.srt` vai junto para subir no Instagram.

## Etapa 2: transcreva

`⏳ Passo 1/7: transcrevendo o vídeo palavra por palavra.`

Rode `transcrever.py original.{ext} --pasta {pasta}`. Ele gera `transcricao.txt` (frases numeradas, com o tempo) e `transcricao.json` (o tempo de cada palavra). Se responder "MODELO AUSENTE", é porque o modelo ainda não foi baixado: confirme com o aluno (Etapa 1) e rode de novo com `--permitir-download`.

## Etapa 3: escolha os erros e corte

`⏳ Passo 2/7: cortando erros, repetições e silêncios.`

Leia o `transcricao.txt` e o `transcricao.json`. Marque para remover:
- **frases recomeçadas:** o aluno começa, para e fala de novo. Fique sempre com a ÚLTIMA versão completa e remova as tentativas anteriores;
- **frases repetidas:** remova as versões piores ou incompletas;
- **gaguejadas e palavras soltas:** "é... é...", "tipo", "né" sobrando, "ãã", "ééé";
- **falas de bastidor:** "corta", "vou de novo", "peraí", "deixa eu ver".

Não remova conteúdo de verdade. Na dúvida, mantenha.

Escreva o `cortes.json` na pasta, com os trechos a remover, usando os tempos das palavras: `{"remover": [[inicio, fim], ...]}`. Comece um pouco antes da primeira palavra ruim e termine logo depois da última.

Depois rode `cortar.py original.{ext} --pasta {pasta}`. Ele remove esses trechos e também os silêncios longos (mais de 0,5 segundo entre palavras), e gera:
- `video_cortado.mp4`;
- `transcricao_cortada.txt`, `transcricao_cortada.json` e `palavras_cortadas.txt` (cada palavra com o seu número), com os tempos já do vídeo cortado.

O `video_cortado.mp4` já sai no formato Reels: 1080x1920, 30 fps e som nivelado para redes sociais. Se o vídeo original for horizontal, ele é cortado pelo centro para ficar em pé. Se o aluno não estiver no centro, avise.

## Etapa 4: revise a legenda (como um bom editor)

`⏳ Passo 3/7: revisando a legenda.`

A transcrição automática erra: troca palavras parecidas, erra nomes, marcas e termos do nicho e às vezes junta ou separa palavras. Antes de criar a legenda:
1. Leia o `transcricao_cortada.txt` inteiro e entenda o assunto do vídeo.
2. Procure o que não faz sentido no contexto: palavra que não combina com a frase, nome de marca ou pessoa escrito errado (Hotmart, Instagram, ChatGPT, Claude...), número que parece errado e termo técnico estranho. Use o resumo do produto ativo (`meus-produtos/{ativo}/resumo-produto.md`) para acertar o nome do produto, do método e os termos do nicho.
3. Use o `palavras_cortadas.txt` para achar os números das palavras erradas e escreva o `correcoes.json` na pasta:
   `{"trocar": [{"de": 15, "ate": 16, "texto": "Hotmart"}, {"de": 40, "ate": 40, "texto": "R$ 97,00"}]}`
4. Rode `legendas.py --pasta {pasta}`. Ele cria `legendas.ass` (que vai queimada no vídeo), `legenda.srt` (para subir no Instagram, se o aluno quiser) e `legendas_final.txt`.
5. Leia o `legendas_final.txt`. Se alguma legenda ainda não fizer sentido, corrija o `correcoes.json` e rode de novo.

Regras: não reescreva o que o aluno disse, só corrija o que a transcrição ouviu errado. Se não tiver certeza do que ele falou, mantenha e anote para avisar no final. Escreva números e preços como se escreve: "R$ 97,00", "3 passos", "10 mil". Sem ponto de exclamação e sem travessão.

A legenda aparece com poucas palavras por vez, com a palavra falada em amarelo, na parte de baixo da área segura.

## Etapa 5: tire o estilo da referência

`⏳ Passo 4/7: copiando as cores e a fonte da sua referência.`

Se houver referência, rode `paleta.py referencia.png --pasta {pasta}`. Ele cria o `estilo.json`. Depois abra a imagem e confira:
- `fundo` é a cor dos cartões (normalmente clara);
- `texto` é a cor da letra (escura, com bom contraste com o fundo);
- `destaque` e `destaque2` são as cores fortes dos ícones e dos números;
- `fonte` é a fonte do Google Fonts mais parecida com a da imagem (Montserrat, Poppins, Inter, DM Sans, Bebas Neue...);
- `raio` é o arredondamento dos cantos: 0 para quadrado, 28 para arredondado e 60 para bem redondo.

Corrija o `estilo.json` se alguma cor ficou errada ou com pouco contraste. Sem referência, pule esta etapa (os scripts usam o visual padrão).

## Etapa 6: planeje as animações

`⏳ Passo 5/7: criando as animações.`

Leia o `transcricao_cortada.json` e escreva o `plano.json` na pasta. Use só três tipos:
- **lista:** quando o aluno enumera coisas ("são três coisas: produto, página e tráfego"). Cada item ganha um ícone e aparece no momento em que ele fala aquele item (`ini` do item = início da palavra). Use de 2 a 4 itens, com textos de 1 a 3 palavras.
- **numero:** valores, porcentagens, prazos e quantidades ("faturou R$ 10.000,00", "em 7 dias", "90%"). Escreva preços no formato R$ 10.000,00.
- **destaque:** a frase mais importante de um trecho, resumida em até 5 palavras, com um ícone.

Regras do modo rápido:
- No máximo 1 animação a cada 8 segundos. Escolha só os melhores momentos.
- Cada animação fica de 2,5 a 4 segundos na tela, começando quando a ideia é falada.
- Duas animações nunca se sobrepõem.
- Textos dos cartões em Light Copy: sem ponto de exclamação, sem travessão, sem frase genérica ("Transforme sua vida"). Use as palavras que o aluno falou, resumidas.
- Ícones disponíveis: check, x, dinheiro, grafico, subindo, pessoas, pessoa, alvo, relogio, calendario, coracao, estrela, ideia, celular, video, carrinho, foguete, livro, presente, conversa, megafone, cadeado, raio, casa, mundo, camera, trofeu, alerta, engrenagem, lupa, caixa, pagina, seta, musica, cerebro, porcentagem.

Formato:
```json
{"animacoes": [
 {"tipo": "lista", "ini": 12.3, "fim": 16.5, "titulo": "3 coisas", "itens": [
   {"icone": "caixa", "texto": "Produto", "ini": 12.8},
   {"icone": "pagina", "texto": "Página", "ini": 13.6},
   {"icone": "megafone", "texto": "Tráfego", "ini": 14.4}]},
 {"tipo": "numero", "ini": 30.1, "fim": 33.5, "numero": "R$ 10.000,00", "texto": "por mês"},
 {"tipo": "destaque", "ini": 40.0, "fim": 43.0, "icone": "ideia", "texto": "Constância vence talento"}
]}
```

Depois rode `animacoes.py video_cortado.mp4 --pasta {pasta}`, que cria as imagens das animações na subpasta `animacoes/`.

## Etapa 7: monte o vídeo

`⏳ Passo 6/7: juntando legenda e animações no vídeo.`

Rode `montar.py video_cortado.mp4 --pasta {pasta}`, que junta animações e legendas e gera o `video_final.mp4`.

**Área segura do Reels** (vídeo de 1080x1920): a interface do Instagram cobre os 270 px de cima (cerca de 14%: nome e áudio), os 672 px de baixo (cerca de 35%: legenda do post e botões) e 65 px de cada lado (6%). O `montar.py` já coloca tudo dentro dela: as animações na faixa de baixo da área segura e a legenda logo abaixo delas, acima dos botões. Não mude essas posições.

## Etapa 8: confira antes de entregar

`⏳ Passo 7/7: conferindo se nada ficou embaixo dos botões do Instagram.`

Rode `quadros.py video_final.mp4 --pasta {pasta}` com 3 ou 4 momentos (os das animações e um com só legenda), por exemplo `quadros.py video_final.mp4 --pasta {pasta} 12.5 30 41.2`. Ele cria imagens `conferencia_*.png` com a área coberta pelo Instagram pintada de vermelho. Olhe as imagens e confira:
- nenhum texto, ícone ou legenda entrou no vermelho;
- a animação não cobre o rosto do aluno (se cobrir, encurte o texto ou mude o tipo da animação);
- dá para ler tudo com facilidade.

Se algo ficou ruim, ajuste e gere de novo.

## Etapa 9: entregue

Diga ao aluno, em poucas linhas:
- o `✅ Concluído` com o caminho do `video_final.mp4`, e também o caminho absoluto copiável (raiz do projeto + caminho relativo), como pede o CLAUDE.md;
- quanto o vídeo tinha e quanto ficou;
- quantas animações você colocou e em quais momentos (minuto e o que aparece);
- quais palavras da legenda você corrigiu e se alguma ficou em dúvida;
- que o vídeo está no formato Reels (1080x1920) e que a `legenda.srt` está na mesma pasta, caso ele queira subir a legenda separada.

Ofereça ajustes por minuto: "Se quiser mudar alguma coisa, me diga o minuto e o que trocar. Por exemplo: no 0:45, troque a animação por um número: R$ 10.000,00 por mês."

Sugira o próximo passo: `/copy-anuncio` para a copy do anúncio que vai usar esse vídeo, ou `/trafego-criar-campanha` se ele já tem a copy.

## Ajustes

Quando o aluno pedir uma mudança, refaça só o necessário. O aluno fala o minuto ("no 0:45, troque por..."): converta para segundos (0:45 = 45 s) e ache, no `plano.json` ou no `legendas_final.txt`, o item mais perto desse tempo no vídeo final.
- **mudou uma animação:** edite o `plano.json` e rode `animacoes.py` e `montar.py`;
- **mudou a legenda:** edite o `correcoes.json` e rode `legendas.py` e `montar.py`;
- **mudou um corte:** edite o `cortes.json` e refaça a partir da Etapa 3. Os tempos mudam, então revise as correções da legenda e o plano.

Os tempos do `plano.json` e do `legendas_final.txt` já são os do vídeo cortado, que são os mesmos do vídeo final.

Não apague os arquivos intermediários da pasta: eles deixam os ajustes rápidos.

## Dicas de gravação (para passar ao aluno antes de gravar o próximo vídeo)

Quando o aluno perguntar como gravar, ou no fim da entrega se o vídeo deu trabalho para cortar, passe estas dicas:

1. **Grave normal, sem medo de errar.** Pode errar, gaguejar e repetir a frase. Se errar, respire e repita a frase inteira: a edição fica com a última versão e corta o resto.
2. **Faça uma pausa entre uma ideia e outra.** Respirar entre as ideias deixa os cortes limpos.
3. **Fale em listas.** "São três coisas: a primeira..." Cada item da lista vira animação na tela.
4. **Celular em pé**, num lugar silencioso e bem iluminado.
5. **Uma pasta por vídeo.** O vídeo e a imagem de referência ficam juntos, e cada edição ganha a sua pasta em `meus-produtos/{ativo}/entregas/videos/`.

Para o roteiro do vídeo (gancho, desenvolvimento e CTA), indique o `/copy-roteiro`, formato "Anúncio com você falando para a câmera".
