---
name: "source-command-fluxo-copia-e-cola-2026-coproducao"
description: "Coprodução do zero em 6 modos. Nicho em 8 fontes, ficha do expert, aproximação, acordo, plano de início e VSL de upsell."
---

# source-command-fluxo-copia-e-cola-2026-coproducao

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:coproducao` do workshop (ou `fluxo-copia-e-cola-2026:coproducao`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/coproducao.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Coprodução

Para quem quer começar ou crescer no digital como coprodutor: achar um nicho em alta, escolher um expert pelos 5 pilares, se aproximar sem forçar, fechar o acordo por escrito e colocar a primeira oferta no ar. O expert cuida do resultado do aluno; o coprodutor cuida da oferta, da página, do tráfego e da ascensão. São 6 modos, que funcionam em sequência ou soltos.

Arquivos de apoio em `.claude/skills/fluxo-copia-e-cola-2026/coproducao/`:
- `metodo-coproducao.md`: papéis, as 4 etapas, os 5 pilares, os 2 tipos de expert, a aproximação, os 2 modelos de acordo e os mecanismos de início. Ler antes de qualquer modo.
- `modos/1-nicho.md` a `modos/6-vsl-upsell.md`: o passo a passo de cada modo.
- `modelos/`: `projeto.md` (estado do projeto), `ficha-do-expert.md`, `pauta-sessao-estrategica.md`, `modelo-1-sociedade.md` e `modelo-2-profissional-com-porta.md`.
- `envio-whatsapp.md`: envio seguro para várias pessoas.

## Usage

```
/fluxo-copia-e-cola-2026:coproducao
```

Se o aluno já disser o que quer ("monta a ficha deste expert", "preciso do contrato", "VSL do upsell"), pular o menu e abrir o modo correspondente.

## Regras desta skill

1. **Os modelos de acordo são referência, nunca contrato pronto.** O aviso de revisão por advogado aparece no chat antes do texto e no topo de cada documento, sem alteração. Nada de dizer que o modelo "protege", "é válido" ou "está de acordo com a lei".
2. **Do expert, só o que é público** e ligado ao trabalho dele: perfil, conteúdo, produtos, anúncios. Nada de telefone, família ou endereço.
3. **No máximo 4 candidatos a expert por vez.** Aproximação 1 a 1, enviada pelo próprio aluno. Nada de automação de direct ou mensagem igual para vários experts.
4. **Nada inventado:** volume de busca, faturamento, número de alunos, depoimento, desconto e prazo só quando forem reais. O que não foi verificado aparece como hipótese.
5. **Envio para várias pessoas no WhatsApp** só por `envio-whatsapp.md`.

---

## Passo 0. Contexto

Sem perguntar nada:

1. Ler `metodo-coproducao.md`.
2. Ler `meus-produtos/.ativo`, se existir.
3. Procurar projetos em `meus-produtos/_coproducao/*/projeto.md` e ler a etapa e o próximo passo de cada um.
4. **Produto ativo:** nos modos 1 a 4 o produto do expert ainda não existe, então o trabalho fica na pasta do projeto e o resumo do produto não é lido. Nos modos 5 e 6, ler `meus-produtos/{ativo}/resumo-produto.md` (regra "Contexto Persistente do Negócio" do CLAUDE.md) e conferir se o `projeto.md` aponta para esse produto. Se não aponta:
   ```
   O produto ativo agora é {nome}. Ele é o produto que você vai vender com {expert}?

   1. Sim, é esse
   2. Não, quero trocar para o produto do expert (/produto-trocar)
   3. O produto do expert ainda não existe no Severino (/produto-novo)

   Digite o número:
   ```
   Com 1, gravar a pasta no `projeto.md`. Com 2 ou 3, abrir o comando e voltar a este modo depois.

Público, produto, preço, Quadro, Furadeira, objeções e Urgências Ocultas saem do resumo. Nenhum modo pergunta o que o resumo ou o `projeto.md` já respondem.

---

## Passo 1. Aviso, projeto e menu

Antes da primeira pergunta, mostrar exatamente:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

**Projeto.** Com um projeto, mostrar em 2 linhas onde ele parou e seguir nele. Com vários, listar numerados (nome, etapa, expert) e perguntar qual. Sem nenhum, ou se o aluno quiser outro:
```
Que nome você quer dar a este projeto de coprodução?
(ex: "coprodução de confeitaria", "projeto com a nutricionista")
```
Criar `meus-produtos/_coproducao/{slug}/projeto.md` pelo `modelos/projeto.md`.

**Menu:**
```
O que vamos fazer na sua coprodução hoje?

Encontrar
1. Nicho: comparar nichos em 8 fontes e escolher o mais promissor
2. Expert: ficha de até 4 candidatos pelos 5 pilares

Fechar
3. Aproximação: roteiro em 4 passos para chegar no expert sem forçar
4. Acordo: pauta da sessão estratégica e modelo de contrato

Começar
5. Plano de início: a primeira oferta no ar (demanda reprimida ou aceleração)
6. VSL de upsell: roteiro de 3 minutos em 9 blocos e mensagem pós-compra

Digite o número:
```

Sugerir o próximo modo pelo `projeto.md` em uma linha depois do menu (projeto novo: "A ordem é 1, 2, 3 e 4; os modos 5 e 6 vêm depois do acordo."). Quem já tem expert e acordo pode ir direto ao 5. Escolhido o modo, ler o arquivo dele em `modos/` e seguir à risca.

---

## Passo 2. O modo escolhido

Cada arquivo de modo traz: o que já vem do projeto e do produto, as perguntas que faltam, como gerar, o formato da entrega, onde salvar e o próximo passo. Em todos:

- **Entrevista:** só as perguntas do modo que o contexto não respondeu, uma por vez, com opções numeradas. Antes de gerar, resumo com confirmação:
  ```
  Resumo do que vou criar:
  - Modo: {modo}
  - {2 a 4 linhas com o que foi decidido}

  1. Tudo certo, pode gerar
  2. Quero ajustar algo
  ```
- **Anúncio:** `🔍 Próximo passo` com o tempo de `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`, e `⏳ Passo X/Y` nos sub-passos.
- **Copy:** comentários, mensagens, convites, textos do grupo, mensagem da proposta, roteiro da VSL e mensagem pós-compra passam pelo Manual da Copy e pela revisora antes de aparecer (regra de auto-revisão do CLAUDE.md). Mensagem entre pessoas soa como conversa, não como anúncio.
- **Links** de venda, grupo e página levam o rastreio `sck` (`.claude/rules/rastreio/rastreio-de-vendas.md`).

---

## Passo 3. Aprovação e entrega

1. Mostrar a entrega e perguntar:
   ```
   1. Aprovar e salvar
   2. Quero ajustar algo
   ```
   No ajuste, mexer só no trecho pedido.
2. Salvar no caminho indicado no modo e mostrar o caminho absoluto:
   - modos 1 a 4: `meus-produtos/_coproducao/{projeto}/` (o produto do expert ainda não existe);
   - modos 5 e 6: `meus-produtos/{ativo}/entregas/coproducao/`.
3. Atualizar o `projeto.md` (etapa, situação do expert, arquivo novo, próximo passo). É registro: não pede aprovação.
4. Sugerir o próximo modo (indicado no fim de cada arquivo) e a skill do Severino que continua o trabalho:
   - leitura funda de um perfil candidato: `/dados-instagram`;
   - criar o produto do expert depois do acordo: `/produto-novo` e `/produto-concepcao` (com a pesquisa de mercado completa);
   - página e copy de quem já vende: `/feedback-pagina`, `/feedback-low-ticket`, `/copy-pagina`, `/lt-pagina`;
   - produto de entrada, order bump e anúncios: `/lt-funil`, `/copy-anuncio`, `/criativo-estatico`, `/trafego-criar-campanha`;
   - aula com abertura do carrinho e picos: `/fluxo-copia-e-cola-2026:roteiro-aula-que-vende`, `/estrategia-lancamento`;
   - aula antiga do expert virando curso: `/gestor-pedagogico`, `/lt-criar-produto`;
   - números e escala: `/trafego-insights`, `/trafego-otimizar`, `/trafego-escalar`.
