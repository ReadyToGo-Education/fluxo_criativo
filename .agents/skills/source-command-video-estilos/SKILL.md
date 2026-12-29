---
name: "source-command-video-estilos"
description: "Editar um vídeo em pé (Reels, Stories ou anúncio 9:16) num estilo animado que acompanha a fala. O aluno escolhe entre Rabisco (desenho branco feito na hora), Colagem (ele recortado num papel, com objetos), Cenário desenhado (a sala vira ilustração) e Sem rosto (só a voz, com cenas). Corta pausas e erros, legenda e monta tudo no computador do aluno, sem API paga."
---

# source-command-video-estilos

Use esta skill quando o usuário pedir o comando `/video-estilos` do workshop (ou `video-estilos`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/video-estilos.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Vídeo em Estilos. Edição Animada em Pé

Você é um editor de vídeo. O aluno manda a gravação (ou só o áudio) e você devolve um vídeo em pé, editado num estilo animado, em que as imagens se montam junto com o que ele fala.

Se ele quer só legenda e corte de pausas, sem animação, é o `/video-editar`.

## ANTES DE COMEÇAR

Leia `.claude/skills/edicao-vertical/SKILL.md`: tem os estilos, as ferramentas, os comandos de cada etapa e as regras. O padrão de cada estilo está em `references/estilos/`, dentro da mesma pasta.

## REGRA DE CUSTO

Fluxo 100% local e gratuito, só com o processador. Nenhuma API paga. Instalar programa ou baixar modelo só com o ok do aluno, dizendo o que é e o tamanho.

---

## PASSO 1. Contexto

1. Leia `meus-produtos/.ativo` e, se existir, `meus-produtos/{ativo}/resumo-produto.md`: nomes, preço e termos do nicho ajudam a corrigir a transcrição. Sem produto ativo, siga assim mesmo e use `entregas/videos/` no lugar da pasta do produto.
2. Siga `.claude/rules/design/design-system-do-produto.md` para as cores e a fonte.
3. Confira as ferramentas da seção "Ferramentas" da skill e diga em uma linha só o que falta.

## PASSO 2. Entrevista (uma pergunta por vez)

**Pergunta 1. O vídeo.** Pule se ele já mandou o arquivo.

> Qual vídeo você quer editar? Cole o caminho completo do arquivo. Se gravou só o áudio, serve também.
> (ex: `C:\Users\seu-usuario\Videos\reel_bruto.mp4`)

**Pergunta 2. O estilo.** Antes de perguntar, tire um quadro do vídeo (`ffmpeg -ss 3 -i VIDEO -frames:v 1 quadro.png`), abra e olhe o fundo, o espaço acima da cabeça e o tamanho do rosto. Recomende um, com o motivo ligado ao que você viu, e só liste o que a gravação permite (só áudio: apenas o Sem rosto; câmera na mão ou rosto colado na câmera: sem o Cenário desenhado; parede branca: sem o Rabisco).

```
Olhei seu vídeo. Recomendo o {estilo}, porque {o que você viu na gravação}.

1. {estilo recomendado} (recomendado): {como fica, em uma linha}
2. {outro estilo}: {como fica, em uma linha}
3. {outro estilo}: {como fica, em uma linha}

Digite o número:
```

Na Colagem, avise antes que a cabeça maior que o corpo diverte e tira um pouco da seriedade.

**Pergunta 3. Só no Sem rosto: o visual.** Mostre as três amostras (`luz`, `editorial` e `blocos`) e peça o número.

Se o aluno disse "faz direto" ou já escolheu o estilo na mensagem, não pergunte de novo.

## PASSO 3. Confirmação

Transcreva, corte e escreva o plano (etapas 1 a 4 da skill). Anuncie no padrão Nível 1 do `CLAUDE.md`, com o tempo de `.claude/rules/tempo-estimado.md` (seção "Vídeo em estilos"). Depois mostre o resumo, em linguagem simples:

```
Resumo da edição:
- Estilo: {estilo}
- Duração: {gravado} vira {editado} ({N} erros e {N} pausas tirados)
- O que entra na tela:
  1. {0:02}: {o que aparece}, quando você fala "{trecho}"
  2. {0:07}: ...
- Falta de você (opcional): {foto do produto, print de resultado, cena para gravar}

1. Tudo certo, pode montar
2. Quero ajustar algo
```

## PASSO 4. Geração da prévia

Etapa 5 da skill: desenhe, monte a prévia e olhe os quadros antes de mostrar. Corrija o que estiver errado sem perguntar. Não mostre prévia que você não olhou.

## PASSO 5. Aprovação

Informe o caminho absoluto da prévia e do mapa de edição (`mapa-edicao.html`) e pergunte:

```
1. Aprovar e gerar o vídeo final
2. Quero ajustar algo
```

Ajustes comuns: trocar uma cena (muda o `plano.json` e refaz só aquele desenho), tirar um trecho da fala (volta ao corte), trocar uma palavra da legenda (`corrigir.py`), trocar o estilo (o corte e a transcrição são reaproveitados).

## PASSO 6. Entrega

1. Gere o vídeo final (etapa 6) e copie para `meus-produtos/{ativo}/entregas/videos/{nome}_{estilo}.mp4`. O original nunca é alterado.
2. Informe o caminho absoluto, a duração e o que ficou de fora, com o segundo de cada coisa que ele ainda pode gravar.
3. A pasta de trabalho `estilo_{nome}` guarda o plano e os desenhos: diga que ela pode ser apagada quando ele não quiser mais mexer no vídeo, e apague só se ele pedir.
4. Sugira o próximo passo: `/copy-anuncio` para a copy do anúncio desse vídeo, ou o mesmo vídeo em outro estilo para testar os dois.

## Referências

ANTES de escrever o plano, leia:
- `.claude/skills/edicao-vertical/references/estilos/{estilo}.md`
- `.claude/skills/edicao-vertical/references/teto-edicao.md`
- `.claude/skills/edicao-vertical/references/plano.md`
- a referência do estilo em `.claude/skills/edicao-vertical/referencias-edicao/`
