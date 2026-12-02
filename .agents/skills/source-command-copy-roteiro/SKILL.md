---
name: "source-command-copy-roteiro"
description: "Criar roteiros de vídeo nos formatos principais. Avatar IA (HeyGen), Reels 60 segundos, VVV (vídeo de vendas completo) e anúncio com você falando para a câmera (Gancho, Desenvolvimento, CTA). Salva em meus-produtos/{ativo}/entregas/criativos/."
---

# source-command-copy-roteiro

Use esta skill quando o usuário pedir o comando `/copy-roteiro` do workshop (ou `copy-roteiro`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/copy-roteiro.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Roteiro de Vídeo

Cria roteiros nos 4 formatos principais do marketing VTSD, seguindo Light Copy.

## O Que Fazer

### 1. Contexto

Leia `meus-produtos/.ativo`, depois `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme o CLAUDE.md).

Extraia internamente: Quadro, Furadeira, Urgências Ocultas, tom do público.

### 2. Entrevista (UMA pergunta por vez)

**Bloco 1/3 — Formato:**

```
Qual formato de vídeo?

1. Avatar IA (roteiro para HeyGen, até 90s)
2. Reels 60 segundos (Instagram/TikTok)
3. VVV completo (vídeo de vendas, 12-20 min)
4. Anúncio com você falando para a câmera (gancho, desenvolvimento e CTA)

Digite o número:
```

**Bloco 2/3 — Objetivo:**

```
Qual o objetivo?

1. Vender produto
2. Educar e gerar valor
3. Captar leads
4. Engajar audiência

Digite o número:
```

**Bloco 3/3 — Plataforma:**

```
Onde será publicado?

1. Instagram
2. TikTok
3. YouTube
4. Página de vendas
5. Anúncio pago (Meta Ads)

Digite o número:
```

**Pergunta extra (só no formato 4, Anúncio com você falando para a câmera):**

```
O anúncio vai para quem já conhece você ou para quem ainda não conhece?

1. Quem ainda não conhece (público frio)
2. Quem já conhece ou já viu a oferta (público quente, remarketing)

Digite o número:
```

A resposta define o CTA pela regra da temperatura da skill `anuncios-video` (seção "CTAs por Objetivo"): público frio recebe CTA leve ("Saiba mais", "Descubra", "Entenda", "Ver detalhes"); público quente recebe CTA direto ("Compre agora", "Garanta sua vaga", "Entre agora", "Assine hoje"). Se o aluno não souber, trate como frio.

**Confirmação:**

```
Resumo do que vou criar:
- Formato: [formato]
- Objetivo: [objetivo]
- Plataforma: [plataforma]
- Público: [frio ou quente] (só no formato 4)

1. Tudo certo, pode gerar
2. Quero ajustar algo
```

### 3. Geração por Formato

#### Avatar IA (HeyGen)

- Script até 90 segundos
- Frases curtas, máximo 15 palavras
- Indicações de expressão entre colchetes: [sorriso], [pausa], [ênfase]
- Sem travessão, sem reticências múltiplas
- Linguagem natural, tom de conversa
- Produto não aparece nos primeiros 20 segundos

#### Reels 60 segundos

```
[0-3s]   GANCHO    — Afirmação contra-intuitiva ou revelação. NUNCA pergunta.
[4-15s]  TEASE     — Expande o gancho, contextualiza o problema.
[16-42s] ENTREGA   — Ensina ou revela algo real e concreto.
[43-48s] REGANCHO  — Texto síntese da ideia central (âncora para quem assiste sem som).
[49-55s] CTA       — Convite direto e leve.
```

#### Anúncio com você falando para a câmera

Antes de escrever, leia a skill `anuncios-video` (alavancas de gancho, ferramentas de desenvolvimento e regra da temperatura do CTA). O roteiro é o texto que a pessoa vai falar, de 30 a 60 segundos, em três partes:

```
GANCHO (0 a 3s)
Para o scroll. Uma afirmação com uma alavanca (curiosidade, choque, identificação,
polêmica, contraste, dor ou surpresa) ligada ao tipo da Mandala escolhido.
Nunca pergunta, nunca clickbait vazio. Filtro de copy nos primeiros segundos.

DESENVOLVIMENTO (3 a 45s)
Faz a pessoa desejar: o problema, por que ele existe, a solução e o mecanismo.
Pelo menos uma ferramenta: prova, demonstração, comparação ou quebra de objeção.
Sempre que couber, fale em lista ("são três coisas: a primeira..."), porque
na edição rápida cada item vira animação na tela.

CTA (últimos 5 a 10s)
Diz claramente o próximo passo, na temperatura do público:
leve para quem ainda não conhece, direto para quem já conhece.
```

Entregue o texto corrido de cada parte, em frases curtas, do jeito que se fala. Marque `[pausa]` entre uma ideia e outra.

No fim do roteiro, inclua sempre este bloco (adaptando os exemplos ao produto):

```
COMO GRAVAR

1. Leia o roteiro em voz alta algumas vezes até ficar natural. Não precisa decorar.
2. Grave com o celular em pé (vertical), num lugar silencioso e bem iluminado.
3. Faça uma pausa curta entre uma ideia e outra. Isso deixa os cortes limpos.
4. Errou? Respire e repita a frase inteira. A edição fica com a última versão e corta o resto.
5. Quando o roteiro tiver uma lista, fale como lista ("são três coisas: a primeira..."). Na edição, cada item vira animação na tela.
6. Capriche no gancho: os primeiros segundos decidem se a pessoa continua assistindo.
```

#### VVV Completo (8 blocos)

1. Abertura: gancho sem pergunta, premissa forte
2. Conexão: história que gera identificação
3. Problema: dor amplificada com Urgências Ocultas
4. Paliativo: por que as soluções atuais do mercado resolvem parcialmente
5. Solução: apresentação da Furadeira
6. Prova: resultados e depoimentos
7. Oferta: entregáveis, bônus, garantia, preço
8. CTA: chamada direta

### 4. Regras de Estilo

Antes de escrever, leia `.claude/skills/revisora/references/manual-copy.md` e aplique.

- Gancho nos primeiros 3 segundos: afirmação, paradoxo ou revelação. NUNCA pergunta.
- **Filtro de copy no começo:** pelo menos um sinal que só o público reconhece (ambiente, palavras, objetos, frases ou sons do nicho) nos 3 primeiros segundos, na primeira imagem ou na primeira linha, para quem não é do público passar reto. Regra e exemplos em `.claude/skills/revisora/references/filtro-de-copy.md`.
- Entregar valor real dentro do vídeo: quem assiste aprende ou se reconhece.
- Produto não aparece nos primeiros blocos.
- Argumento antes de oferta.
- Sem travessão em nenhuma frase.

Toda peça passa pela skill `revisora` antes de ir ao usuário.

### 5. Aprovação e Salvar

Mostrar o roteiro gerado e perguntar:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Após aprovação, salvar em:
`meus-produtos/{ativo}/entregas/criativos/roteiro-[formato]-[produto].md`

### 6. Próximo Passo

- Avatar: "Use `/video-heygen` para gerar o vídeo automaticamente com o avatar."
- Reels: "Grave seguindo o roteiro. Use `/criativo` para criar os criativos estáticos da campanha."
- VVV: "Use `/criativo` para criar os anúncios que vão direcionar para este vídeo."
- Anúncio com você falando para a câmera: "Grave seguindo o bloco Como gravar. Depois use `/video-editar` e escolha a opção 1 (Edição automática da fala) para legenda e cortes, ou a opção 3 (Edição rápida com animações) para também colocar ícones, números e textos curtos no estilo de uma imagem de referência."
