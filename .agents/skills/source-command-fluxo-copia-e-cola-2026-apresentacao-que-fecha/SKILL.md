---
name: "source-command-fluxo-copia-e-cola-2026-apresentacao-que-fecha"
description: "Monta a apresentação de fechamento em 9 partes da sessão estratégica (high ticket em call), com diagnóstico em PDF e as palavras do cliente."
---

# source-command-fluxo-copia-e-cola-2026-apresentacao-que-fecha

Use esta skill quando o usuário pedir o comando `/fluxo-copia-e-cola-2026:apresentacao-que-fecha` do workshop (ou `fluxo-copia-e-cola-2026:apresentacao-que-fecha`, sem a barra).

<!-- Gerado por scripts/exportar-para-codex.py a partir de .claude/commands/fluxo-copia-e-cola-2026/apresentacao-que-fecha.md. Não edite aqui: edite o original e rode o script de novo. -->

## Roteiro do comando

# A apresentação que fecha

Entrega as duas peças da sessão estratégica de venda em call:

1. **A apresentação em 9 partes** que o aluno projeta na chamada: acordo, número, depoimentos, solução, jornada, entrega, duas perguntas, custo, garantia com investimento e pacto. É um arquivo que abre no navegador, com uma sala de comando (onde se edita) e o modo Apresentar.
2. **O diagnóstico da sessão**, uma folha em PDF com quem é o cliente, faturamento e canais, mini DRE em três cenários e 3 ações práticas. A terceira ação é a ponte para a apresentação.

O trabalho tem duas partes: a **base** (uma vez por produto) e a **preparação de cada cliente** (diagnóstico e apresentação com as palavras dele).

Arquivos de apoio, em `.claude/skills/fluxo-copia-e-cola-2026/apresentacao-que-fecha/`:
- `modelo/apresentacao-que-fecha.html`: o modelo da apresentação.
- `modelo/diagnostico-da-sessao.html`: o modelo da folha do diagnóstico.
- `formato-dos-dados.md`: os campos de cada modelo, tamanhos e o que some quando fica vazio. Leia antes do Passo A3.
- `exemplo-preenchido.json`: exemplo neutro de estrutura e tamanho. Nunca copie os textos dele.

Os dois modelos são exceção ao design system de páginas do Severino: o visual é o do modelo, só as cores mudam. Não aplique o Checklist 2 neles.

A apresentação e o diagnóstico também viram artefato do Claude (um link privado na conta Claude do aluno), pelas regras de `.claude/skills/fluxo-copia-e-cola-2026/_comum/artefato.md`. O arquivo local continua sendo a fonte: é por ele que se imprime o PDF, porque imprimir não funciona dentro do artefato. Sem o conector, fica só o arquivo, como sempre.

---

## Passo 0. Contexto

1. Mostre, antes de qualquer pergunta:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

2. Leia `meus-produtos/.ativo` e `meus-produtos/{ativo}/resumo-produto.md` (se não existir, gere conforme "Contexto Persistente do Negócio" no CLAUDE.md).
3. **Confira se a venda é por call.** Veja o preço em `## Produto`. Com preço a partir de cerca de R$ 3.800, siga. Abaixo disso, pergunte:

```
Como você vende o {nome do produto} hoje?

1. Em chamada de vídeo, com sessão estratégica
2. Por WhatsApp ou direto pela página

Digite o número:
```

   - **1:** siga.
   - **2:** avise e deixe o aluno decidir:

```
Esta apresentação foi feita para a venda em chamada, em que você
conduz o cliente tela por tela até a decisão. Com o {nome do produto}
a {preço} vendido por mensagem, o caminho que costuma render mais é
o playbook de WhatsApp.

1. Criar o playbook de venda por WhatsApp com /comercial-playbook (recomendado)
2. Seguir com a apresentação mesmo assim

Digite o número:
```

   Com 1, encaminhe para `/comercial-playbook` e encerre. Com 2, siga.

4. **Escolha da parte.** Procure `meus-produtos/{ativo}/entregas/comercial/apresentacao-que-fecha/dados-da-apresentacao.json`.
   - Não existe: vá para a Parte A.
   - Existe: pergunte:

```
Você já tem a base da apresentação do {nome do produto}.

1. Preparar a sessão de um cliente (diagnóstico e apresentação com as palavras dele)
2. Refazer a base da apresentação

Digite o número:
```

---

## Parte A. A base da apresentação (uma vez por produto)

### A1. O que já existe

Antes de perguntar, aproveite o que o produto tem:

| No produto | Vira na apresentação |
|---|---|
| Quadro | O resultado, na parte "A solução", e o fecho |
| Furadeira | "A jornada" (macroetapas, de 3 a 6) e o método da solução |
| Decorados | Base de "O que você ganha" (na preparação do cliente, ganha as palavras dele) |
| Urgências Ocultas e pesquisa de mercado | "Um número que assusta" e a base de "O custo de deixar como está" |
| Objeções principais | Garantia e pacto |
| Identidade do Comunicador (nome) | Quem apresenta e a assinatura |
| `meus-produtos/{ativo}/depoimentos.md` | "Quem já fez a virada" (só entradas com `Pode usar na página: sim`, as de resultado concreto primeiro) |

**Cores.** Siga `.claude/rules/design/design-system-do-produto.md`. Com design system do produto, a cor principal vira `cor1`, a de destaque vira `cor2` e o fundo define o tema (escuro ou claro), sem perguntar. Sem design system, faça a pergunta 9 da entrevista.

### A2. Entrevista, uma pergunta por vez

Pule o que o produto já respondeu. Ordem:

1. Qual é o nome do negócio que aparece no rodapé das telas? (ex: o seu nome ou o nome da empresa)
2. Qual número mostra o tamanho do problema do seu cliente, e de onde ele vem? (ex: "7 em cada 10 {público} não sabem {dado}, pesquisa própria com 300 {público}")
   - Se a pesquisa de mercado do produto tiver um dado com fonte, proponha esse dado e peça confirmação.
   - Se o aluno não souber, ajude: o que o cliente dele descobre na primeira conversa e se assusta? Sem fonte, o número não entra.
   - Vindo dois números, o mais forte vai em destaque e o outro entra na frase de baixo.
3. Depoimentos: se o `depoimentos.md` tiver entradas liberadas, mostre quantas são e pergunte "1. Usar estes", "2. Usar estes e colar mais", "3. Escolher quais entram". Sem arquivo, peça até três depoimentos reais com nome, cidade e a frase da pessoa. Grave os novos no `depoimentos.md` (regra de `.claude/rules/copy/depoimentos-do-produto.md`). Depoimento que só elogia não entra; nenhum é inventado.
4. O que você entrega e como entrega? (três itens de cada; ex: "2 encontros por semana", "ao vivo, por vídeo")
5. Quanto custa, por mês, um cliente típico continuar como está, e qual é a conta por trás? (ex: "R$ 3.000 por mês em margem perdida"; se a conta for sua, mostre e só use depois que o aluno confirmar). Na preparação de cada cliente, esse valor é refeito com os números dele.
6. Qual é a sua garantia? (dias e o que cobre; divida em até três itens usando só o que o aluno disse, sem prazo nem condição nova)
7. Qual é o investimento? (sinal, quantidade de parcelas e valor da parcela; a tela mostra o parcelado e o total, o preço à vista fica para a fala)
8. Existe uma condição especial para quem fecha na própria chamada? (sinal, parcelas e valor; some o total e compare: se não sair mais barata que o investimento normal, avise e confirme antes de usar)
9. Só sem design system: quais são as duas cores da sua marca, a principal e a de apoio? E o fundo é escuro ou claro? (se o aluno descrever em palavras, proponha os dois códigos e confirme; na dúvida, fundo escuro)

Resumo com confirmação antes de escrever:

```
Resumo do que vou montar:
- Produto: {nome} · {preço}
- Número: {valor} ({fonte})
- Depoimentos: {quantidade}
- Jornada: {n} etapas da Furadeira
- Investimento: {sinal} + {parcelas}x {valor} · Condição na chamada: {sim/não}
- Cores: {cor1} e {cor2}, fundo {tema}

1. Tudo certo, pode escrever
2. Quero ajustar algo
```

### A3. Escrever as 9 partes

```
🔍 Próximo passo: escrever os textos das 9 partes da sua apresentação. Tempo estimado: 2 a 3 minutos.
```

Leia `formato-dos-dados.md` (seção 1) e escreva, para cada parte, o texto e uma linha dizendo para que ela serve na venda:

1. **Acordo de sinceridade.** Combina que o cliente pode dizer sim ou não. Tira a pressão e abre a conversa.
2. **Um número que assusta.** Mostra o tamanho do problema antes da solução.
3. **Quem já fez a virada.** Depoimentos com antes, resultado e número ou prazo, na frase da pessoa.
4. **A solução.** Formato, método (Furadeira) e resultado (Quadro), uma linha cada.
5. **A jornada.** As macroetapas da Furadeira, nome curto e descrição de até 15 palavras.
6. **O que entrego e o que você ganha.** Três grupos de três itens. O "ganha" sai dos Decorados.
7. **Duas perguntas.** Quem fala é o cliente. Mantenha "O que mais fez sentido para você?" e adapte a segunda ao produto ("O que falta para você começar a mentoria?"). **Regra da parte 7: enquanto o cliente não responder as duas perguntas, a apresentação não avança. Se ele não responder, ela termina ali.** É a mesma lógica da moldura DEF do `/comercial-playbook`: sem a resposta do cliente, não há fechamento.
8. **O custo de deixar como está.** Uma frase e o valor por mês. O ano é calculado sozinho.
9. **Garantia, investimento e pacto.** Na tela: a pergunta "Quanto você está disposto a investir?", a garantia, o investimento, o pacto, a condição para fechar na chamada e o fecho (frase final e assinatura).

Antes de mostrar, aplique a rotina "AUTO-REVISÃO OBRIGATÓRIA DE COPY" do CLAUDE.md em todos os textos, inclusive nos que o aluno trouxe (se algum usar "Não é X. É Y.", reescreva e avise). As perguntas das telas 7 e 9 são a exceção do item 3 do checklist: elas fazem parte do método e não são gancho.

Mostre em dois blocos (partes 1 a 5, depois 6 a 9). No fim:

```
1. Aprovar e gerar a apresentação
2. Quero ajustar algo
```

### A4. Gerar o arquivo

```
🔍 Próximo passo: gerar o arquivo da apresentação com os seus textos. Tempo estimado: cerca de 30 segundos.
```

1. Pasta: `meus-produtos/{ativo}/entregas/comercial/apresentacao-que-fecha/`. Se já houver apresentação ali, pergunte antes de substituir.
2. Copie `modelo/apresentacao-que-fecha.html` para `apresentacao-que-fecha.html` nessa pasta. Na cópia, troque a linha `var DADOS_INICIAIS = null;` inteira pelos dados (com `cliente.nome` vazio). É a única alteração permitida no arquivo.
3. Grave o mesmo JSON em `dados-da-apresentacao.json`, na mesma pasta.
4. Com o conector de artefatos, publique `apresentacao-que-fecha.html` (ou republique no mesmo link, se a base já foi publicada), com o nome "Apresentação (base)" e o ícone `slides` (`_comum/artefato.md`).
5. Feche com uma mensagem só:
   - o que ficou de fora por falta de informação, um item por linha, e o que o aluno precisa mandar para completar;
   - `✅ Concluído: base da apresentação salva. Caminho: {caminho absoluto do .html}` e, com o artefato, `Link (privado, só você vê): {URL}`;
   - "Dê dois cliques no arquivo: ele abre no navegador (de preferência o Chrome) já com os seus dados. Clique em **Apresentar**. A seta para a direita avança e a tecla Esc volta para a sala de comando.";
   - a sugestão de ensaio: passar a apresentação inteira em voz alta uma vez, com cronômetro, antes da primeira chamada, e parar de verdade nas duas perguntas;
   - a pergunta: "Quer preparar agora a sessão de um cliente? 1. Sim 2. Depois".

---

## Parte B. A sessão de cada cliente

Na sessão, o diagnóstico vem primeiro. A terceira ação dele é a ponte para a apresentação.

### B1. O material da sessão

```
Me passe o material da sessão com o cliente: a transcrição da chamada
ou as suas anotações. Pode colar aqui ou me dar o caminho do arquivo.
(ex: "C:\Users\voce\Downloads\transcricao-sessao.txt")
```

Leia o material inteiro. Se faltar, pergunte uma coisa por vez: o nome do cliente e, quando não ficar claro, se ele é empresa ou pessoa:

```
O diagnóstico de {nome do cliente} é de:

1. Empresa ou negócio (com faturamento, custos e canais de venda)
2. Pessoa (o resultado é na vida dela: saúde, carreira, renda, relacionamento)

Digite o número:
```

Na primeira vez, pergunte também o que vai no rodapé da folha: cargo de quem apresenta e o contato profissional (site, e-mail ou telefone). Grave em `meus-produtos/{ativo}/entregas/comercial/apresentacao-que-fecha/assinatura-do-diagnostico.json` e não pergunte de novo.

### B2. O diagnóstico

```
🔍 Próximo passo: montar o diagnóstico da sessão de {nome do cliente} (quem é, números, três cenários e 3 ações). Tempo estimado: 2 a 3 minutos.
```

Siga `formato-dos-dados.md` (seção 2). As quatro partes:

1. **Quem é o cliente:** nome, negócio, cidade, tempo de mercado ou outro detalhe que ele contou.
2. **Faturamento e canais** (empresa) ou **onde ele está hoje** (pessoa): os números que ele disse.
3. **Três cenários:**
   - Empresa: mini DRE com (1) o que o cliente relatou, (2) o mesmo negócio com os custos que ficaram de fora (imposto do regime, pró-labore, taxas) e (3) a meta com o método do aluno. Use as metas que a Furadeira e os Argumentos Incontestáveis do produto sustentam.
   - Pessoa: de 3 a 6 indicadores ligados ao Quadro em (1) hoje, (2) daqui a 12 meses sem mudar nada e (3) com o método.
   - Os cenários 2 e 3 são projeção e aparecem assim na folha. Cada ajuste vem com o motivo em uma linha, para o aluno conferir.
4. **3 ações práticas:** as duas primeiras o cliente consegue começar sozinho, já nesta semana. A terceira é a ponte para a proposta: o que o método do aluno resolve e que o cliente não resolve sozinho.

Mostre o que extraiu em tabela, com os números que o cliente não informou marcados como "não informado", e pergunte uma vez só:

```
Confira os números da sessão. O que estiver errado ou faltando,
me diga na mesma mensagem.

1. Está certo, pode montar
2. Quero corrigir
```

Nenhum número é inventado: linha sem informação do cliente sai do cenário relatado. Os títulos e linhas das 3 ações passam pela auto-revisão de copy antes de aparecer. Mostre as ações e os cenários e pergunte `1. Aprovar e salvar` / `2. Quero ajustar algo`.

Com a aprovação: copie `modelo/diagnostico-da-sessao.html` para `meus-produtos/{ativo}/entregas/comercial/apresentacao-que-fecha/clientes/{slug-do-cliente}/diagnostico-{slug-do-cliente}.html`, troque a linha `var DIAGNOSTICO = null;` inteira pelos dados (cores iguais às da apresentação) e grave o mesmo JSON em `dados-do-diagnostico.json`, na mesma pasta.

### B3. A apresentação com as palavras do cliente

```
🔍 Próximo passo: ajustar a apresentação de {nome do cliente} com as palavras que ele usou na sessão. Tempo estimado: cerca de 90 segundos.
```

Parta de `dados-da-apresentacao.json` (a base) e mude só:

- `cliente.nome`.
- **"O que você ganha"** (`entrega.ganha`, 3 itens de até 8 palavras): reescritos com as expressões que o cliente usou para dizer o que quer. Sem expressão dele no material, mantenha o item da base.
- **"O custo de deixar como está"** (`custo.frase` e `custo.mensal`): a frase com as palavras dele; o valor vem dos números da sessão. Empresa: a diferença por mês entre o resultado operacional do cenário 3 e o do cenário 2. Pessoa: o valor que ele mesmo disse perder por mês. Mostre a conta e só use depois que o aluno confirmar.

Aplique a auto-revisão de copy. Mostre as duas partes, com o trecho do material de onde saiu cada expressão, e pergunte `1. Aprovar e salvar` / `2. Quero ajustar algo`.

Com a aprovação: copie a `apresentacao-que-fecha.html` da base para `clientes/{slug-do-cliente}/apresentacao-{slug-do-cliente}.html`, troque a linha `var DADOS_INICIAIS = ...;` inteira pelos dados deste cliente e grave o mesmo JSON em `dados-da-apresentacao.json` na pasta do cliente. A base não muda.

### B4. Entrega

Com o conector de artefatos, pergunte uma vez por cliente, antes da entrega:

```
Quer que eu publique o diagnóstico e a apresentação de {nome do cliente}
na sua conta Claude? Os dois ficam privados: só você vê, e você decide
se manda o link para o cliente.

1. Sim, publicar os dois
2. Não, só os arquivos no computador

Digite o número:
```

Com 1, publique os dois arquivos do cliente (nomes "Diagnóstico {nome do cliente}", ícone `report`, e "Apresentação {nome do cliente}", ícone `slides`), sem telefone, e-mail ou documento do cliente, e acrescente à entrega abaixo, antes de "Na sessão:":

```
Links (privados, só você vê):
Diagnóstico: {URL}
Apresentação: {URL}
Para mandar ao cliente, abra o link e use o botão Compartilhar. O PDF
sai do arquivo no seu computador: dentro do link, imprimir não funciona.
```

Uma mensagem só:

```
✅ Concluído: diagnóstico e apresentação de {nome do cliente} salvos.

Diagnóstico: {caminho absoluto do diagnostico-{slug}.html}
Apresentação: {caminho absoluto do apresentacao-{slug}.html}

Na sessão:
1. Abra o diagnóstico, clique em Imprimir em PDF e, em Destino,
   escolha "Salvar como PDF". Ele sai em uma folha.
2. Passe o diagnóstico com o cliente. Termine na terceira ação:
   ela é a ponte para a apresentação.
3. Abra a apresentação e clique em Apresentar.
4. Nas duas perguntas, pare de falar e espere a resposta. Enquanto
   ele não responder as duas, não avance. Se não responder, encerre
   a apresentação ali.
5. O diagnóstico fica com o cliente: mande o PDF depois da chamada.
```

Se o aluno for mandar o link de pagamento depois do "sim", lembre que ele sai com rastreio `sck=comercial|{campanha}|whatsapp|{vendedor}`, pelo gerador de link do `/trafego-dashboard` (regra de `.claude/rules/rastreio/rastreio-de-vendas.md`).

---

## Próximo passo

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔭 Próximo passo recomendado: /comercial-playbook
Para o follow-up por WhatsApp de quem não fechou na chamada.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Para a próxima sessão, rode o comando de novo e escolha "Preparar a sessão de um cliente".

---

## Regras

1. Nada inventado: número, fonte, depoimento, resultado, garantia, condição e linha do DRE só com dado do aluno ou do cliente. Os cenários 2 e 3 aparecem como projeção.
2. Nos modelos HTML, a única alteração é a linha de dados. Nunca mexer no resto do arquivo.
3. Nunca mostrar código nem o JSON no chat. Se o aluno não tiver acesso aos arquivos, explique o botão **Colar dados** da sala de comando e só então mostre o JSON, em um bloco.
4. O material da sessão é do cliente do aluno: não repita no chat mais do que o trecho que justifica cada expressão usada.
