# Visual do produto

A edição usa as cores, a fonte e os ícones do produto, para não sair a animação genérica. Tudo vira um arquivo `design.json` na pasta do vídeo.

## De onde tirar (nesta ordem)

Comece pela regra `.claude/rules/design/design-system-do-produto.md`: se o produto ativo já tem `meus-produtos/{ativo}/design-system.md`, use as cores e a fonte dele e pule o resto.

1. **Export de design system** (pasta ou .zip do Claude Design, com `_ds_manifest.json`, `tokens/*.css`, `assets/icons/*.svg`): leia os tokens de cor e a fonte da marca (`brandFonts`). Procure:
   - um tom de marca escuro para o fundo;
   - a cor de marca mais viva para o destaque;
   - a fonte em `--font-sans`.

   Ignore as cores de interface (cinzas, status, gráfico). Copie os ícones que fizerem sentido para `design.icones` (o conteúdo de dentro do `<svg>`, com traço `currentColor`).
2. **Slides que aparecem no próprio vídeo.** Se a gravação mostra uma apresentação, ela é a melhor referência que existe: já é o visual que o aluno escolheu para aquele conteúdo, e os gráficos da edição vão parecer parte da mesma aula. Sugira usar os slides e, com o ok dele, tire 2 ou 3 quadros em tamanho cheio (`ffmpeg -ss <segundos> -i VIDEO -frames:v 1 quadro.png`) de slides diferentes. Olhe os quadros e anote:
   - a cor de fundo e a cor do texto;
   - a cor de destaque (a que marca número ou palavra-chave);
   - o formato dos cartões (cantos, borda, sombra);
   - a letra dos títulos. Se não der para saber qual é, escolha uma do Google Fonts com o mesmo desenho (por exemplo, "a" de dois andares ou de um, letra mais redonda ou mais estreita).

   Para conferir as cores, conte as mais frequentes na área do slide com o PIL (`quantize`). Se o slide é claro, use o tom mais escuro dele como fundo dos gráficos e mantenha o mesmo destaque. Mesmo sem slides no vídeo, pergunte se ele tem uma apresentação da marca: o arquivo serve do mesmo jeito.
3. **Arquivo de marca** (PDF, Figma, guia de marca, Canva): as mesmas três escolhas, mais o logo.
4. **Site ou Instagram**: abra, olhe as 2 ou 3 cores que se repetem e a fonte dos títulos. Diga o que achou e peça confirmação.
5. **Nada disso**: pergunte a cor da marca. Sem resposta, fundo quase preto, destaque verde-água e fonte Poppins.

No Rabisco o desenho é branco, e a marca aparece na legenda e nos gráficos da oferta. No Sem rosto, a cor de destaque aparece em tudo: luz do fundo, palavra-chave, peças e legenda. Na Colagem e no Cenário desenhado, as cores são as da referência, que são o que dá a cara do estilo; para puxar para a marca, use `colagem` e `cenario` no `design.json` (abaixo). O `design.json` é o mesmo em todos os estilos.

## design.json

```json
{
  "fundo": "#102422",
  "fundo2": "#1b3632",
  "texto": "#ffffff",
  "suave": "#a9bdb9",
  "destaque": "#BFF47B",
  "sobreDestaque": "#102422",
  "fonte": "Figtree",
  "fonteUrl": "https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700;800&display=block",
  "fonteArquivo": "fontes/Figtree-Bold.ttf",
  "fonteLegenda": "Figtree",
  "logo": "logo.png",
  "raio": "24px",
  "icones": {"alvo": "<circle .../>"},
  "origem": "de onde vieram as escolhas, ex. slides do próprio vídeo (quadros de 0:05 e 2:05)"
}
```

| Campo | Para quê |
|---|---|
| `fundo` | O fundo dos gráficos. Escuro funciona melhor por cima do rosto: o gráfico entra e sai sem dar clarão. Se a marca é clara, use o tom mais escuro dela. |
| `fundo2` | Cartões e itens dentro do gráfico, um pouco mais claro que o fundo. |
| `destaque` | Uma cor só. Vai na palavra-chave, nos números e nos ícones, e é o fundo das viradas de seção. |
| `sobreDestaque` | O texto em cima do destaque (normalmente o próprio fundo). Confira o contraste. |
| `suave` | Rótulos e textos de apoio. |
| `fonte`, `fonteUrl`, `fonteArquivo` | A fonte dos gráficos. Pode vir do Google Fonts (`fonteUrl`) ou de um arquivo na pasta (`fonteArquivo`). No Sem rosto, na Colagem e no Cenário desenhado a letra faz parte do estilo e fica a da referência. Só no Sem rosto (visuais `luz` e `blocos`) dá para trocar pela da marca, com `"fonteNoEstilo": true`. |
| `fonteLegenda` | A fonte da legenda queimada: sans grossa, nunca a de mão. Precisa estar instalada ou com o .ttf na pasta `fontes/`. Peça permissão antes de baixar o .ttf. Sem ela, use Arial em negrito. O resto da legenda segue `references/legenda.md`. |
| `tamanhoLegenda`, `destaqueLegenda`, `textoLegenda`, `contornoLegenda` | Opcionais. Tamanho (padrão 76), cor da palavra falada (padrão: o `destaque`; se ele for escuro, amarelo), cor do texto (branco) e do contorno (preto). Só mude se a marca pedir. |
| `tinta` | Opcional: a cor do traço do rabisco. Padrão branco. |
| `papel` | Opcional: a cor do papel do recibo. |
| `fonteMao`, `fonteMaoUrl` | Opcionais: a letra de mão do rabisco. Padrão Gochi Hand. |
| `apoio` | Opcional, no Sem rosto: as 4 cores de apoio das pessoas, etiquetas e cartões. |
| `colagem` | Opcional: as três cores das peças de papel, ex. `{"tinta": "#16385a", "rosa": "#ee8fab", "oliva": "#b4b554"}`. |
| `cenario` | Opcional: as cores da sala desenhada: `parede`, `movel`, `detalhe`, `traco`, `folha`, `vaso`, `titulo`, `titulo2`, `marca`. Troque uma ou duas (por exemplo, `movel` pela cor da marca) e mantenha o contraste do título com a parede. |
| `logo` | Opcional: aparece pequeno no canto dos gráficos. Não use se poluir. |

## Contraste

O texto sobre o fundo e o texto sobre o destaque precisam ser legíveis no celular. Se o destaque da marca é claro (amarelo, limão, verde-água), o `sobreDestaque` é escuro. Se o destaque é escuro, use texto branco.
