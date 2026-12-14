# O quadro da Fábrica: como ele funciona e o que a skill atualiza

Leia este arquivo na criação da Fábrica e sempre que for atualizar o `Quadro.html`.

O quadro é ferramenta de trabalho do aluno, não material de venda. Por isso ele tem visual próprio e fica fora do design system do Severino e do design system do produto. Não troque as cores nem a estrutura dele.

## Como ele conversa com as pastas

O `Quadro.html` é um arquivo fixo. Na criação, o script copia o `quadro.html` desta pasta para a raiz da Fábrica (`meus-produtos/{ativo}/entregas/fabrica/Quadro.html`). Nunca reescreva o HTML dele, porque é ele que faz a ligação com as pastas.

- **No Chrome ou no Edge**, o aluno clica em "Conectar à minha Fábrica" e escolhe a pasta `fabrica` do produto uma vez. A partir daí o quadro lê as pastas ao vivo: o que a skill gravar aparece quando ele volta para a aba ou clica em Atualizar.
- **Arrastar um card** para outra coluna move a pasta da peça no computador, com tudo o que tiver dentro (imagens, vídeos). Soltar em Publicados anota a data no `post.md`. O quadro só tira a pasta do lugar antigo depois de conferir que a cópia chegou inteira.
- **No Safari, no Firefox ou antes de conectar**, o quadro mostra a última foto que a skill gravou dentro dele, sem arrastar.
- **Cada produto tem o seu quadro.** A ligação com a pasta é guardada pelo endereço do arquivo, então o quadro de um produto não abre as pastas de outro.

Como o aluno pode mover cards pelo quadro, as pastas são sempre a verdade. Antes de qualquer ação, leia as pastas, nunca a memória da conversa.

## O que a skill atualiza

Depois de qualquer mudança (ideia guardada, texto-mãe aprovado, peça criada, peça movida, resultado anotado), rode o atualizador com o comando Python verificado na sessão (`python3` ou `py -3`, regra do CLAUDE.md), passando o caminho da Fábrica:

```bash
python3 ".claude/skills/fluxo-copia-e-cola-2026/fabrica-de-conteudo/atualizar_quadro.py" "meus-produtos/{ativo}/entregas/fabrica"
```

Na primeira vez, acrescente `--criar`: o script cria as pastas, o `numeracao.txt` (`ORG 000` e `ADS 000`) e o `Quadro.html`.

Para publicar como artefato do Claude, acrescente `--artefato`: o script grava também o `Quadro-artefato.html`, feito do modelo desta pasta com a mesma foto e marcado com `data-modo="artefato"`. Nesse modo, o quadro esconde o botão de conectar e avisa que arrastar é no `Quadro.html` do computador (a página publicada não alcança as pastas). Publicação e registro do link em `../_comum/artefato.md`.

Ele lê as pastas do mesmo jeito que o quadro conectado e troca **só o conteúdo do bloco** `<script id="dados" type="application/json">...</script>` do `Quadro.html`, que é a foto para quem não está conectado. Se o Python não estiver disponível, troque o bloco à mão seguindo o formato abaixo.

```json
{
  "atualizado": "DD/MM/AAAA",
  "posts": [
    {
      "pasta": "ORG 001 · <tema> · Reels · Mito",
      "coluna": "A fazer",
      "numero": "ORG 001",
      "tipo": "org",
      "formato": "Reels",
      "gancho": "<gancho da peça>",
      "familia": "Sem texto-mãe",
      "angulo": "Mito",
      "objetivo": "Relacionamento",
      "momento": "Urgência Oculta",
      "referencia": "ideia \"<nome da ideia>\"",
      "secoes": { "Roteiro": "...", "Legenda": "..." }
    }
  ],
  "ideias": ["<nome da ideia>"]
}
```

- `pasta` é o nome exato da pasta da peça.
- `coluna` é `A fazer`, `Prontos` ou `Publicados`, conforme a pasta onde a peça está.
- `tipo` é `org` ou `ads`. No `org`, `secoes` traz Roteiro e Legenda. No `ads`, traz Roteiro, Texto principal, Título e Descrição.
- `gancho` é o título do `post.md` sem o número.
- `familia` é o título do texto-mãe, ou `Sem texto-mãe` para post direto.
- `angulo` é o tipo da Mandala, sem o "(tipo da Mandala)".
- `momento` é o momento de consumo: Prontidão, Urgência Oculta ou Oportunidade.
- `ideias` são os arquivos de `1. Matéria-prima/` fora de `Usadas/`, sem a extensão.
- O JSON precisa ser válido: escape aspas e quebras de linha. Troque `</` por `<\/` dentro dos textos para não quebrar a página.
