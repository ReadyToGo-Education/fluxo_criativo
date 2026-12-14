---
name: "source-command-fluxo-copia-e-cola-2026-youtube-que-vende"
description: "YouTube como canal de vendas em 7 modos. Pauta, roteiro com retenção, SEO, 3 capas, aba Postagens, live que vende e pós-live no WhatsApp."
---

# source-command-fluxo-copia-e-cola-2026-youtube-que-vende

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:youtube-que-vende` do workshop (ou `fluxo-copia-e-cola-2026:youtube-que-vende`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/youtube-que-vende.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# YouTube que vende

Transforma o canal do YouTube no meio do caminho até a venda: o vídeo atrai a pessoa certa, a aula ou a live aquece e o WhatsApp converte quem assistiu. São 7 modos independentes, que também funcionam em sequência. Todos partem do produto ativo.

Arquivos de apoio em `.claude/skills/fluxo-copia-e-cola-2026/youtube-que-vende/`:
- `estrategia-do-canal.md`: os 3 pilares (crescimento, retenção, vendas), os destinos de cada vídeo e a leitura dos números. Ler antes de qualquer modo.
- `modos/1-pauta.md` a `modos/7-pos-live.md`: o passo a passo de cada modo, com o número do modo no começo do nome do arquivo.
- `scripts/pos-live-whatsapp.py`: organiza a lista do pós-live e faz o envio seguro. A transcrição de vídeo do modo 3 usa outro script, o `scripts/transcrever-youtube.py` da raiz do projeto.

## Usage

```
/fluxo-copia-e-cola-2026:youtube-que-vende
```

Se o aluno já disser o que quer ("pacote de publicação deste vídeo", "roteiro da live de quinta"), pular o menu e abrir o modo correspondente.

---

## Passo 0. Contexto

1. Ler `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gerar conforme "Contexto Persistente do Negócio" no CLAUDE.md).
2. Ler `estrategia-do-canal.md`.
3. Listar o que já existe em `meus-produtos/{ativo}/entregas/youtube/` (pautas, roteiros, pacotes, capas, lives). Os modos reaproveitam esses arquivos em vez de perguntar de novo.

Público, produto, preço, Quadro, Furadeira, objeções, tom e Urgências Ocultas saem do resumo. Nenhum modo pergunta o que o resumo já responde.

---

## Passo 1. Menu dos modos

```
O que vamos fazer no seu canal hoje?

Antes de gravar
1. Pauta da semana: sobre o que gravar, com pesquisa do nicho
2. Roteiro com retenção: gancho, blocos com viradas e convite

Na hora de publicar
3. Pacote de publicação: 5 títulos, descrição, tags e capítulos
4. Capas: 3 capas diferentes para testar no YouTube

Entre um vídeo e outro
5. Aba Postagens: seus carrosséis viram uma semana de posts

Converter
6. Live que vende: roteiro, oferta, objeções e mensagens do chat
7. Pós-live no WhatsApp: mensagens por grupo e envio seguro

Digite o número:
```

Se `entregas/youtube/` estiver vazia, acrescentar uma linha depois do menu: "Primeira vez por aqui: siga a ordem dos números, de 1 a 4. Pauta, roteiro, gravação, pacote de publicação e capas."

Escolhido o modo, ler o arquivo dele em `modos/` e seguir à risca.

---

## Passo 2. O modo escolhido

Cada arquivo de modo traz: o que já vem do produto, as perguntas que faltam, como gerar, o formato da entrega, onde salvar e o próximo passo. Em todos:

- **Entrevista:** só as perguntas que o modo lista e que o contexto não respondeu, uma por vez, com opções numeradas. Antes de gerar, resumo com confirmação:
  ```
  Resumo do que vou criar:
  - Modo: {modo}
  - {2 a 4 linhas com o que foi decidido}

  1. Tudo certo, pode gerar
  2. Quero ajustar algo
  ```
- **Anúncio:** `🔍 Próximo passo` com o tempo de `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`, e `⏳ Passo X/Y` nos sub-passos.
- **Copy:** títulos, descrições, texto de capa, roteiros, postagens, oferta da live e mensagens de WhatsApp passam pelo Manual da Copy e pela revisora antes de aparecer (regra de auto-revisão do CLAUDE.md), com o filtro de copy no começo da peça (`.claude/skills/revisora/references/filtro-de-copy.md`).
- **Nada inventado:** número de busca, visualização, depoimento, resultado, prazo ou bônus só quando forem reais. O que não foi verificado aparece marcado como hipótese.
- **Links:** todo link de próximo passo leva o rastreio `sck` (`.claude/rules/rastreio/rastreio-de-vendas.md`), com fonte `youtube` (descrição, chat da live) ou `whatsapp` (pós-live).

---

## Passo 3. Aprovação e entrega

1. Mostrar a entrega e perguntar:
   ```
   1. Aprovar e salvar
   2. Quero ajustar algo
   ```
   No ajuste, mexer só no trecho pedido.
2. Salvar em `meus-produtos/{ativo}/entregas/youtube/`, com o nome indicado no modo, e mostrar o caminho absoluto.
3. Sugerir o próximo modo (indicado no fim de cada arquivo) e a skill do Severino que continua o trabalho quando fizer sentido:
   - números do canal: `/youtube-dashboard` (dados públicos do canal);
   - carrosséis para a aba Postagens: `/carrossel`;
   - edição do vídeo gravado: `/video-editar`;
   - captação para a live: `/copy-anuncio` ou `/criativo-estatico`;
   - live dentro de um pico de vendas: `/estrategia-lancamento`;
   - conversa de venda no WhatsApp: `/comercial-playbook`.

Se o aluno trouxer números da semana, ler pela tabela "O número só é útil quando muda uma decisão" de `estrategia-do-canal.md` e indicar o modo que resolve (poucos cliques: modos 3 e 4; saída rápida: modo 2; pouco cadastro: convite no modo 2; pouca venda: modos 6 e 7). Uma mudança por semana.
