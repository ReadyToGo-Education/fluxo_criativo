# Modo 2. Roteiro com retenção

Escreve ou revisa o roteiro de um vídeo longo para segurar quem clicou e fazer voltar. Título e capa trazem a pessoa; o roteiro faz ela ficar.

## O que já vem do produto (não perguntar)

Público e nível de conhecimento, Quadro, Furadeira, Urgências Ocultas, tom do comunicador e Argumentos Incontestáveis, do `resumo-produto.md`. Se a pauta veio do modo 1, ler o arquivo de pautas e usar a dor, o ângulo e o próximo passo dela.

## Perguntas (uma por vez, só as que faltam)

1. O ponto de partida:
   ```
   O que vamos fazer?

   1. Escrever um roteiro novo (me diga o tema ou o número da pauta)
   2. Revisar um roteiro que você já tem (cole aqui)

   Digite o número:
   ```
2. O que a pessoa precisa saber ou fazer ao final do vídeo:
   ```
   Ao terminar o vídeo, o que a pessoa precisa saber ou conseguir fazer?
   (ex: "montar a primeira planilha de gastos da semana")
   ```
3. O próximo passo (pular se veio da pauta):
   ```
   Para onde esse vídeo precisa levar a pessoa?

   1. Live ou aula ao vivo
   2. Conversa no WhatsApp
   3. Grupo de WhatsApp ou comunidade
   4. Reunião com o comercial
   5. Lista de e-mail
   6. Página de vendas

   Digite o número:
   ```
   É a mesma lista de destinos do modo 1 e do modo 3.
4. Duração e estilo:
   ```
   Duração e formato do vídeo:

   1. Até 10 minutos, falando para a câmera
   2. 10 a 20 minutos, falando para a câmera
   3. Aula com tela (slides ou demonstração)
   4. Entrevista ou conversa

   Digite o número:
   ```
5. Opcional, só perguntar uma vez:
   ```
   Tem a curva de retenção ou a transcrição de um vídeo anterior parecido?
   Se tiver, cole ou mande o print. Se não, responda "não".
   ```

## Como gerar

```
🔍 Próximo passo: escrever o roteiro com retenção do vídeo. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

Antes de escrever, aplicar o Manual da Copy (`.claude/skills/revisora/references/manual-copy.md`) e o filtro de copy (`.claude/skills/revisora/references/filtro-de-copy.md`).

1. **Gancho dos primeiros 30 segundos:** confirma a promessa do título e da capa, mostra o que vem e por que ficar até o fim. Afirmação, paradoxo ou revelação, nunca pergunta. Filtro de copy nos 3 primeiros segundos: ambiente, objetos, palavras ou frases que só o público reconhece. O produto não aparece no gancho. Se o tom do comunicador pedir abertura com pergunta, vale o Light Copy no gancho, e a pergunta pode vir depois dele, no primeiro bloco.
2. **Sem introdução:** nada de "fala, pessoal, antes de começar".
3. **Blocos curtos:** cada bloco abre uma questão e responde. Copy com tese: explica por que o problema existe, não só descreve.
4. **Virada a cada 60 a 90 segundos:** exemplo, história, demonstração, mudança de plano. Histórias e números só se forem reais (do resumo, do `depoimentos.md` com uso autorizado, ou ditos pelo aluno); sem eles, o roteiro marca `[sua história aqui: ...]` para o aluno preencher.
5. **Convite para o próximo passo** no meio (leve) e no fim (claro), sempre ligado ao assunto do vídeo.
6. **Fim apontando para o próximo vídeo, aula ou live,** nunca com despedida longa.
7. De 1 a 3 elementos literários na peça.
8. Com curva de retenção, apontar onde as pessoas saíram e o que mudar naquele trecho.

Na revisão de um roteiro existente, aplicar os mesmos 8 pontos e devolver o roteiro reescrito, com uma lista curta do que mudou e por quê.

## Formato da entrega

```
GANCHO (texto falado, 0 a 30 s)
ROTEIRO EM BLOCOS
  Bloco 1 · {tempo estimado} · questão que abre · virada
  ...
CONVITES PARA O PRÓXIMO PASSO (meio e fim)
SUGESTÕES DE CORTE PARA SHORTS (2 a 3 trechos, com o começo e o fim de cada um)
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/roteiro-{slug-do-video}.md`

## Próximo passo sugerido

Gravar. Depois, modo 3 (pacote de publicação) com a transcrição do vídeo gravado, e modo 4 (capas). Quem quiser o pacote antes de gravar usa o modo 3 com o roteiro já salvo, e o pacote sai marcado para conferir depois da gravação. Para editar com legenda e corte de silêncios: `/video-editar`.
