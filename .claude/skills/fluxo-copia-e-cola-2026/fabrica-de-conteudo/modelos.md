# Modelos da Fábrica de Conteúdo

Todos os caminhos são relativos a `meus-produtos/{ativo}/entregas/fabrica/`.

## As pastas

```
fabrica/
  1. Matéria-prima/
       Usadas/
  2. Textos-mãe/
  3. Peças-filhas/
       A fazer/
       Prontos/
       Publicados/
       Descartados/
       numeracao.txt
  Quadro.html
```

Os nomes são os das quatro etapas do método (Matéria-prima, Texto-mãe, Ângulo e Peças-filhas), para o aluno reconhecer no computador o que aprendeu. O Ângulo, a terceira etapa, fica dentro de cada texto-mãe e no nome de cada peça.

## Nome da pasta de cada peça

```
<ORG ou ADS> <número> · <tema da peça em até seis palavras> · <formato> · <tipo da Mandala>
```

- **ORG** é orgânico, **ADS** é anúncio. Cada um tem a sua numeração, sempre com três dígitos, que só cresce.
- O tema é o desta peça, para as pastas da mesma família não ficarem iguais.
- Tire do nome os caracteres que quebram pasta: `/ \ : * ? " < > |`.

## numeracao.txt

Duas linhas: `ORG 000` na primeira e `ADS 000` na segunda (numa Fábrica nova). Para numerar: leia, some 1 ao tipo da peça, grave de volta. Nunca reaproveite nem pule número, porque é por ele que o aluno acha a peça no quadro e nas pastas.

## Ideia guardada (`1. Matéria-prima/<assunto curto>.md`)

```markdown
# <assunto em poucas palavras>

> <a frase do jeito que chegou>

- Fonte: <uma das sete fontes>
- De onde veio: <comentário no Instagram, direct, reunião de DD/MM, link...>
- Data: DD/MM/AAAA
```

Print ou arquivo é copiado com o mesmo nome curto e ganha esse `.md` ao lado, para a fonte não se perder.

### As sete fontes da matéria-prima

| Fonte | O que é |
|---|---|
| 1.1 Urgências Ocultas | Dores, dúvidas e desejos que o resumo do produto já tem |
| 1.2 Pesquisa | Resposta de quiz, formulário ou pesquisa com leads e alunos |
| 1.3 Caixinha e dúvidas | Pergunta de seguidor, comentário, direct, caixinha de perguntas |
| 1.4 Caso real | Situação vivida com cliente, aluno ou nos bastidores. O que foi ruim de passar costuma ser bom de contar |
| 1.5 Notícia | O que está acontecendo no mercado do nicho |
| 1.6 Live e reunião | Trecho de live, reunião ou mentoria gravada, sempre com autorização de quem participou |
| 1.7 Banco de referências | Post, anúncio ou print de outra pessoa que valeu guardar (o formato inspira, o assunto vem do produto) |

## Texto-mãe (`2. Textos-mãe/<título>.md`)

```markdown
# <título que é uma frase>

Veio de: <ideia em 1. Matéria-prima, link ou "pedido direto">

## A dúvida
## A resposta curta
## O argumento inteiro
<seções com título em frase; cada uma se sustenta sozinha>
## O que fazer na prática
## Fontes
## Ângulos
```

- Dado, lei ou estudo sem fonte não entra. Se o texto não usa dado de fora, a seção `## Fontes` diz numa linha: "Sem dado externo: o texto se apoia na experiência de <nome do comunicador>".
- A seção `## Ângulos` fica vazia até a lista de peças ser aprovada. Depois, recebe a lista aprovada (tema, formato, ORG ou ADS).
- Texto trazido pronto pelo aluno (artigo publicado, arquivo, texto colado) entra neste modelo sem reescrever o conteúdo.

## post.md (dentro da pasta da peça)

```markdown
# ORG 012 · <gancho>

- Tipo: Orgânico
- Número: ORG 012
- Formato: <Reels, Carrossel, Estático ou outro>
- Texto-mãe: <título do texto-mãe, ou "post direto">
- Ângulo: <tipo da Mandala> (tipo da Mandala)
- Objetivo: <Descoberta, Relacionamento, Conversão ou Remarketing>
- Momento: <Prontidão, Urgência Oculta ou Oportunidade>
- Referência: <de onde veio: a ideia, o print, o link, a dúvida do seguidor>
- Criado em: DD/MM/AAAA

## Roteiro
<roteiro do vídeo, texto de cada slide no carrossel ou texto da arte no estático>

## Legenda
<só no orgânico>

## Texto principal
<só no anúncio: o texto acima da peça no Meta>

## Título
<só no anúncio>

## Descrição
<só no anúncio>

## Resultado
```

- No orgânico, tire Texto principal, Título e Descrição. No anúncio, tire Legenda e acrescente, logo abaixo de Momento, a linha `- Botão sugerido: <botão do Meta>`.
- Quando a peça ganhar arquivos produzidos, acrescente a linha `- Arquivos:` com a lista.
- Ao ir para Publicados, a seção `## Resultado` recebe `- Publicado em: DD/MM/AAAA` e o que o aluno contar (alcance, seguidores, vendas), nas palavras dele.

## Arquivos produzidos (dentro da pasta da peça)

| Arquivo | Nome |
|---|---|
| Arte ou imagem | `ORG 001 · arte.png` |
| Slides | `ORG 002 · slide 01.png`, `ORG 002 · slide 02.png` |
| Capa | `ADS 001 · capa.png` |
| Vídeo gravado | `ADS 001 · video.mp4` |
| Vídeo editado | `ADS 001 · video editado.mp4` |
| Áudio | `ORG 001 · audio.m4a` |
| Prompt de imagem | `ORG 001 · prompt da imagem.md` |
| Versão nova | `ORG 001 · arte v2.png`, sem apagar a anterior |
