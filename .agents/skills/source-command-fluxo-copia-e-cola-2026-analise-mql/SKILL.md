---
name: "source-command-fluxo-copia-e-cola-2026-analise-mql"
description: "Cruza pesquisa de captação, leads e vendas. Mostra a conversão por resposta, os 4 perfis de lead e a previsão do próximo carrinho."
---

# source-command-fluxo-copia-e-cola-2026-analise-mql

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:analise-mql` do workshop (ou `fluxo-copia-e-cola-2026:analise-mql`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/analise-mql.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# Análise de MQL: quem compra de verdade

Cruza as respostas da pesquisa de captação com os leads e as vendas das campanhas passadas para mostrar quem converte (não quem chega mais, nem quem já é aluno). Entrega a conversão de cada resposta, os perfis de lead do que mais ao que menos converte, a frase do MQL (o lead mais qualificado) e a previsão de vendas e faturamento do próximo carrinho, ainda durante a captação.

## Usage

```
/fluxo-copia-e-cola-2026:analise-mql          análise completa (planilhas, perfis, leitura e usos)
/fluxo-copia-e-cola-2026:analise-mql prever   só a previsão da captação em andamento
```

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/analise-mql/`: `como-exportar.md`, `leitura-dos-perfis.md`, `mensagens-por-perfil.md` e `scripts/analise-mql.py`. O painel dos números é montado por `.claude/skills/fluxo-copia-e-cola-2026/_comum/montar_painel.py` e publicado como artefato do Claude pelas regras de `.claude/skills/fluxo-copia-e-cola-2026/_comum/artefato.md`.

Pasta de trabalho: `meus-produtos/{ativo}/entregas/trafego/mql/` (chamada de `{mql}` abaixo).

## Regras desta skill

1. **Planilha nunca no chat.** Pesquisa, leads e vendas têm nome, e-mail e telefone. Quem lê é o script, que só devolve contagens. Não abra com Read, `cat`, `head` ou equivalente nada de `{mql}/dados/`, `{mql}/captacao-atual/` nem `{mql}/listas/`. Os únicos arquivos que você lê são o `numeros-*.md` e o `previsao-*.md`, que não têm dado pessoal.
2. **Régua de amostra.** Grupo com menos leads que a régua não muda a campanha sozinho. A régua padrão é 1.000 leads por grupo, ou 10% dos leads que responderam a pesquisa quando a base é menor (mínimo de 100).
3. **Previsão é faixa, nunca promessa.** Sempre com a conta à vista e o cenário baixo e alto.
4. **Os dados da pesquisa são para decisão interna.** Nada do que o lead respondeu vai para anúncio, depoimento ou mensagem com o nome dele.
5. **Python:** use o comando detectado na sessão (`python3` ou `py -3`, regra do CLAUDE.md). Os comandos abaixo partem da raiz do projeto.

## Passo 0. Contexto

Sem perguntar nada:

1. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (regra "Contexto Persistente do Negócio"). Do resumo saem produto, tipo, preço, público, objeções e Urgências Ocultas.
2. Veja se existe `{mql}/modelo-perfis.json` (análise anterior) e de quando é (`gerado_em`).
3. Mostre o aviso, antes de qualquer pergunta:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

4. Com `prever` e um modelo existente, vá direto ao Passo 5. Com `prever` e sem modelo, diga que a previsão usa a análise das campanhas passadas e siga pelo Passo 1. Sem argumento e com modelo existente:

```
Você já tem uma análise de {data}. O que quer fazer?

1. Nova análise (campanha nova ou planilhas novas)
2. Prever o faturamento da captação em andamento
3. Usar a análise de {data} (públicos, pesquisa, mensagens por perfil)

Digite o número:
```

Com 2, Passo 5. Com 3, Passo 6.

```
🔍 Próximo passo: cruzar pesquisa, leads e vendas e montar os perfis de lead (6 passos). Tempo estimado: 3 a 5 minutos, sem contar a exportação das planilhas.
```

## Passo 1. As planilhas

```
⏳ Passo 1/6: organizar as planilhas das campanhas.
```

Explique em 3 linhas as três bases (pesquisa, leads com UTM, vendas aprovadas), que o ideal são 3 campanhas ou mais e que o Severino não abre as planilhas: o script lê no computador e mostra só os números. Depois, uma pergunta por vez:

**1.1 Campanhas.**

```
Quais campanhas com pesquisa de captação você vai usar? Escreva um nome curto para cada, da mais antiga para a mais nova.
(ex: "março, junho, setembro")
```

Crie `{mql}/dados/1-{nome}/`, `{mql}/dados/2-{nome}/`... (nome sem acento, minúsculo, com hífen) e mostre o caminho absoluto de cada pasta. Com uma campanha só, siga, mas avise que o resultado sai como hipótese.

**1.2 Exportar.** Mostre o resumo de `como-exportar.md` (o que exportar de cada ferramenta, como nomear: o arquivo começa com `pesquisa`, `leads` ou `vendas`; uma exportação de vendas por campanha, só o período do carrinho) e peça para o aluno avisar quando os arquivos estiverem nas pastas.

**1.3 Produto das vendas.**

```
A planilha de vendas tem só o produto do carrinho?

1. Sim, só ele
2. Tem outros produtos junto (order bump, outro curso vendido no mesmo período)

Digite o número:
```

Com 2, use o nome do produto do resumo como filtro (`--produto "{nome}"`) e confirme em uma linha que é esse o nome que aparece na plataforma.

## Passo 2. Conferir o que chegou

```
⏳ Passo 2/6: conferir as planilhas de cada campanha.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/analise-mql/scripts/analise-mql.py inspecionar --pasta "{mql}" [--produto "{nome}"]
```

Mostre por campanha: arquivos encontrados, leads, quantos responderam, vendas aprovadas e quantas foram encontradas entre os leads, e a lista de perguntas que vão entrar (com o número de opções). Diga quais colunas ficaram de fora por serem abertas.

Trate antes de seguir:
- **Arquivo faltando ou sem coluna de e-mail e telefone:** peça para exportar de novo.
- **Menos de 60% das vendas encontradas:** a pessoa se inscreveu com um e-mail e comprou com outro. Peça a coluna de telefone nas três bases.
- **Coluna não reconhecida** (ex.: o e-mail da planilha de vendas tem outro nome): rode de novo com `--coluna email="Nome da coluna"`.
- **Sem UTM:** avise que a parte dos criativos vai ficar de fora.

```
Estas são as perguntas que vão entrar na análise. Está certo?

1. Está certo
2. Quero tirar alguma pergunta
3. Falta uma pergunta

Digite o número:
```

Com 2, use `--ignorar "{pergunta}"`; com 3, `--pergunta "{cabeçalho}"`.

## Passo 3. Calcular

```
⏳ Passo 3/6: calcular a conversão de cada resposta e os perfis.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/analise-mql/scripts/analise-mql.py analisar --pasta "{mql}" [--produto ...] [--ignorar ...] [--regua N] [--perfis 3]
```

- Padrão: 4 perfis e a régua automática. Use `--perfis 3` só se o aluno pedir ou se o script avisar que cada perfil ficaria abaixo da régua.
- **Saída 2 (amostra pequena):** com menos de 5 vendas entre quem respondeu, não há perfil para separar. Diga os números, recomende manter a pesquisa em toda captação e voltar com mais campanhas, e encerre.
- Repasse os avisos do script em linguagem simples.

## Passo 4. A leitura

```
⏳ Passo 4/6: escrever a leitura dos perfis e o MQL.
```

Leia `{mql}/numeros-{data}.md` e escreva a leitura seguindo `leitura-dos-perfis.md`: o MQL em uma frase, os perfis, o que mais separa quem compra, combinações, criativos, decisões para a próxima campanha, a pesquisa de captação (manter, tirar, testar) e o nível de confiança. Todo número com a linha de onde veio.

Mostre a leitura inteira e peça aprovação:

```
1. Aprovar e salvar
2. Quero ajustar algo
```

Salve em `{mql}/analise-mql-{data}.md` e mostre o caminho absoluto dele e do `numeros-{data}.md`.

### 4.1 Painel dos números

Com a leitura aprovada, ofereça o painel. Com o conector de artefatos:

```
Quer os números da análise num painel na sua conta Claude? A página é
privada e só traz números somados, sem nome, e-mail ou telefone.

1. Sim, publicar o painel
2. Não, só os arquivos

Digite o número:
```

Sem o conector, a mesma pergunta com "1. Sim, montar o painel para abrir no navegador".

Com 1, monte o painel só com arquivos sem dado pessoal (nunca nada de `dados/`, `captacao-atual/` ou `listas/`):

```
python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/montar_painel.py --titulo "Análise de MQL" --rotulo "Quem compra de verdade" \
  --destaque "{MQL em uma frase}" --entrada "{mql}/numeros-{data}.md" [--entrada "{mql}/previsao-{data}.md"] \
  --saida "{mql}/painel-mql-{data}.html" [--acento "{cor}" --cta "{cor}" --fonte-titulo "{fonte}" --fonte-texto "{fonte}"]
```

Cores e fontes pelo `.claude/rules/design/design-system-do-produto.md`; sem design system, rode sem essas opções. Com `ERRO_DADO_PESSOAL`, não publique: siga a seção 6 de `_comum/artefato.md`. Publique (ou republique no mesmo link do registro, nome "Painel de MQL", ícone `chart`, sem banco) e mostre o link; sem o conector, mostre o caminho absoluto do HTML. Depois de uma previsão (Passo 5) com o painel já publicado, monte de novo com o `previsao-{data}.md` e republique no mesmo link.

## Passo 5. Previsão do próximo carrinho

Fora do modo `prever`:

```
Você está com uma captação em andamento?

1. Sim, quero a previsão do carrinho
2. Ainda não (pulo esta parte)

Digite o número:
```

Com 2, siga para o Passo 6. Com 1 (ou no modo `prever`), uma pergunta por vez:

1. Crie `{mql}/captacao-atual/` e peça a pesquisa e a lista de leads da captação atual até agora (mesmos nomes de arquivo, sem vendas). Se a pasta já tiver arquivos de outra captação, peça para trocar.
2. Preço:
   ```
   Qual vai ser o preço no próximo carrinho?

   1. R$ {preço do resumo}
   2. Outro valor

   Digite o número:
   ```
3. Volume:
   ```
   A captação já terminou?

   1. Sim, os leads de hoje são todos
   2. Ainda vai entrar gente (me diga quantos leads você espera no total)

   Digite o número:
   ```

```
⏳ Passo 5/6: prever as vendas e o faturamento do próximo carrinho.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/analise-mql/scripts/analise-mql.py prever --pasta "{mql}" --preco {preço} [--leads-esperados N]
```

Leia `{mql}/previsao-{data}.md` e mostre a conta à vista: a tabela por perfil (leads, conversão das campanhas passadas, vendas esperadas, cenário baixo e alto), o total, o faturamento esperado e a faixa, e os avisos. Feche com o que decidir agora, em até 3 linhas: os criativos da captação que mais trazem Perfil A (escalar) e os que mais trazem o último perfil (rever); se o cenário baixo não paga o investimento previsto, ajustar a captação antes de abrir o carrinho. Diga que a previsão vale para a mesma oferta e forma de vender das campanhas passadas e que não é promessa de resultado.

## Passo 6. Usar o resultado no Severino

```
⏳ Passo 6/6: escolher como usar os perfis.
```

```
Como você quer usar a análise? Pode escolher mais de um, separando por vírgula.

1. Público semelhante ao Perfil A nos anúncios
2. Mensagens de aquecimento diferentes para cada perfil
3. Criativo e página de captura com o filtro do MQL
4. Funil próprio para o perfil que menos converte
5. Por enquanto, só a análise

Digite os números:
```

- **1. Públicos:** a lista `{mql}/listas/publico-perfil-a.csv` (e-mail e telefone dos leads do Perfil A, gravada pelo script) vira público de lista de clientes no `/trafego-publicos` (opção "Lista de clientes", com o caminho desse arquivo) e, dele, um semelhante de 1% (opção "Público semelhante"). A do último perfil (`publico-perfil-{x}.csv`) pode servir de exclusão na captação. O envio para a Meta segue o bloco de confirmação daquele comando.
- **2. Mensagens:** siga `mensagens-por-perfil.md`. As mensagens são copy: passam pelo Manual da Copy e pela revisora antes de aparecer. Esta skill não envia mensagens: a lista `{mql}/listas/perfis-captacao-atual.csv` (só existe depois da previsão) leva o perfil de cada lead para a ferramenta de lembretes do evento.
- **3. Filtro de copy:** leve a frase do MQL para o `/copy-anuncio` (gancho e fala do criativo com o corte do MQL, repetido ao longo da peça) e para o `/copy-pagina` (página de captura com o mesmo corte na headline e na subheadline). O criativo e a página falam com a mesma pessoa, com o mesmo corte.
- **4. Funil próprio:** quem menos converte no evento pode estar em outro momento. Sugira o `/lt-funil` com uma oferta de entrada para esse perfil, em vez de tentar convencê-lo no mesmo evento.

### Gravar o MQL na Identidade do Consumidor

Nunca gravar sozinho. Depois de salvar a leitura, procure em `{mql}/` as análises anteriores (`analise-mql-*.md`). Só quando duas leituras, incluindo a de agora, tiverem o mesmo MQL em uma frase e confiança alta, ofereça:

```
As duas últimas análises chegaram ao mesmo lead que mais compra: "{MQL em uma frase}".
Quer gravar isso na Identidade do Consumidor do produto? Todas as copys passam a usar.

1. Sim, gravar
2. Ainda não
```

Com "sim", acrescente ao `idconsumidor.md` uma seção `## Lead que mais compra (análise de MQL)` com a frase, os 3 sinais mais fortes e as datas das duas análises. Nada mais do arquivo muda.

## Entrega

```
✅ Concluído: análise de MQL com {n} perfis{e a previsão do próximo carrinho}. Caminho: meus-produtos/{ativo}/entregas/trafego/mql/analise-mql-{data}.md.
```

Mostre o caminho absoluto de cada arquivo criado: `analise-mql-{data}.md`, `numeros-{data}.md`, `previsao-{data}.md` (se houve), `mensagens-por-perfil-{data}.md` (se houve), `painel-mql-{data}.html` e o link do painel (se houve) e a pasta `listas/`, com a observação de que as listas têm dados pessoais e não devem ser compartilhadas.

Próximo passo sugerido: rodar `/fluxo-copia-e-cola-2026:analise-mql prever` a cada poucos dias da próxima captação, e repetir a análise completa depois de cada carrinho, com a campanha nova somada às anteriores.
