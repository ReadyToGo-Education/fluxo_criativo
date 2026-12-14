# As 13 perguntas de gestão

Cada pergunta tem: o que ela responde, de onde vem o dado (na ordem de preferência), o que pedir ao aluno, como calcular, o que a resposta precisa trazer e o tempo do anúncio. Os caminhos de cada fonte estão em `fontes.md`; as fórmulas e os formatos de premissas, em `contas.md`; o que conta como venda em cada situação (Aprovada, Completa, Reclamada, Reembolsada, Cancelada...), em `situacao-das-vendas.md`. O script é `scripts/numeros.py` (nesta pasta); `numeros.py -h` mostra todos os subcomandos e a sintaxe do `--filtro`.

Regra comum: só pedir o que `meus-produtos/_gestao/fontes.md` e as respostas anteriores em `meus-produtos/_gestao/respostas/` ainda não têm. Arquivo que já foi entregue para o mesmo período é reaproveitado.

---

## Frente 1. Números

### 1. Fechar o mês

- **Responde:** quanto entrou, quanto saiu e se o mês deu lucro.
- **Fontes:** relatório de vendas exportado da plataforma, com todas as situações (o coletor do checkout só traz as vendas pagas, sem reembolsos nem chargebacks); gasto em anúncios pela Meta (`fontes.md` seção 1) ou pelo relatório exportado do Gerenciador; custos e impostos pagos pelo extrato da conta da empresa ou pelo sistema financeiro; planilha de gastos só para o que não passou pelo banco.
- **Pedir:** mês; extrato ou exportação do financeiro do mês; relatório de vendas com todas as situações; planilha ou fatura do que foi pago fora da conta da empresa, se houver.
- **Calcular:** `somar {relatório} --valor {preço} --data {data} --de ... --ate ... --situacao {situação}` dá receita bruta, reembolsos e chargebacks e o que está em risco, pela tabela de `situacao-das-vendas.md` (repetir com `--valor {taxa}` para as taxas). Nunca filtrar só "aprov": isso deixa as vendas Completas de fora. No extrato, `somar` por categoria (ou por tipo e por descrição, se não houver categoria). Com extrato e planilha, seguir "Fechamento com várias fontes" em `contas.md` seção 1 (o extrato é a base; `duplicados` acha o que está nos dois). Montar o fechamento no formato de `contas.md` seção 1.
- **Resposta:** o fechamento linha a linha, com a última linha "Resultado do mês"; o que merece atenção (até 3 itens, como um mês que depende de uma única data de venda ou uma conta com saldo que não fecha).
- **Imposto:** só o que foi pago e aparece nos arquivos. Nunca calcular imposto devido; se não aparecer, a linha fica "não encontrado nos arquivos, confirme com o seu contador".
- **Tempo:** Fechar o mês com os arquivos entregues.

### 2. Achar lançamentos errados

- **Responde:** quais lançamentos do financeiro estão na categoria errada, duplicados ou estranhos.
- **Fontes:** exportação do sistema financeiro ou planilha do aluno, com categoria; plano de contas salvo em `meus-produtos/_gestao/plano-de-contas.md`.
- **Pedir:** período; arquivo com data, descrição, categoria e valor.
- **Calcular:** `perfil` e `somar --por Categoria --mensal` para achar categorias que mudam muito de um mês para o outro; `duplicados --data ... --valor ...` para o mesmo valor na mesma data; `linhas --valor ... --acima ...` só para os grupos suspeitos (nunca o arquivo inteiro). Procurar: compra de equipamento em despesa (é investimento), gasto pessoal na conta da empresa, mesmo valor e mesma data duas vezes, receita sem origem, custo que varia com as vendas lançado como fixo.
- **Resposta:** lista de até 10 lançamentos para conferir, cada um com o motivo e a categoria sugerida; quanto o resultado do período muda se forem corrigidos.
- **Tempo:** Conferir lançamentos do financeiro.

### 3. Projetar o caixa semana a semana

- **Responde:** se vai ter dinheiro em cada semana até a data que o aluno escolher.
- **Fontes:** saldo de hoje (o aluno diz); entradas a receber (vendas parceladas e assinaturas, pela plataforma ou pelo relatório de recebíveis); saídas fixas (extrato dos últimos 3 meses, `somar --por Categoria --mensal`); mídia planejada; ações novas que o aluno contar (pico de vendas, contratação, compra grande).
- **Pedir (uma por vez):** até quando projetar (menu de período para frente do Passo 3); saldo de hoje na conta da empresa; o saldo disponível para saque na Carteira da plataforma e o dia em que vai sacar; o prazo de liberação da conta na plataforma (aparece na Carteira; sem resposta, o maior entre a garantia e o prazo do meio de pagamento, com cartão em 30 dias, a hipótese mais segura); o ritmo do perpétuo no período (vendas por dia ou por semana e ticket líquido; sugerir a média dos últimos 30 dias sem pico, tirada do relatório de vendas, e o aluno confirma ou ajusta); o imposto de cada mês do período, como o contador informou (a skill não calcula imposto); ações planejadas no período (uma pergunta aberta, com exemplo, incluindo as datas da venda).
- **Calcular:** gravar as premissas em `meus-produtos/_gestao/arquivos/caixa-{AAAA-MM-DD}.json` (formato e regras em `contas.md` seção 2: `inicio` no dia do saldo, vendas pela `data_venda`, a janela até o dinheiro da ação entrar) e rodar `caixa`. As vendas já feitas que ainda vão cair (Aprovadas ou Completas, com data da venda + prazo de hoje em diante) saem do relatório da plataforma, pelo valor líquido; o saldo disponível na Carteira entra uma vez e já inclui as vendas liberadas. O perpétuo entra como venda recorrente (`liquido_por_dia` ou `liquido_por_semana`), nunca uma linha por semana. Com menos de 3 meses de extrato, usar os meses que houver e perguntar se foram normais.
- **Resposta:** tabela por semana, menor saldo, primeira semana negativa, a linha do efeito do prazo ("Com o prazo de liberação, o menor saldo cai de X para Y na semana Z") e o que muda se a ação planejada vender metade do esperado.
- **Tempo:** Projetar o caixa semana a semana.

### 4. Custo de cada venda por campanha

- **Responde:** quanto custou cada venda em cada campanha no período, com as vendas reais do checkout.
- **Antes de tudo:** se `meus-produtos/dashboard-trafego.md` tem dashboard com vendas do checkout ligadas, ele já mostra isso ao vivo. Entregar o link e responder aqui só se o aluno quiser o período fechado salvo.
- **Fontes:** gasto por campanha pela Meta (`fontes.md` seção 1); vendas com origem pelo coletor do checkout (`fontes.md` seção 2), que lê o rastreio `sck` de cada venda.
- **Pedir:** período.
- **Calcular:** `vendas` agrupa as vendas por fonte e campanha; dividir o gasto de cada campanha pelas vendas ligadas a ela. Com o relatório exportado da Meta, `somar {relatório} --valor "Valor usado" --por "Nome da campanha"`; com o relatório exportado da plataforma, contar só vendas pagas (`--filtro "{situação}=aprovad|complet|pago|paid"`) e só do produto principal: com `--por {produto}`, as linhas do principal são as vendas e o TOTAL é o líquido da campanha, com order bump e upsell (regra em `situacao-das-vendas.md`, "Regras das contas"). Vendas "sem rastreio" entram numa linha à parte, nunca distribuídas entre as campanhas.
- **Resposta:** tabela campanha, gasto, vendas, custo por venda, líquido, retorno sobre o gasto; percentual das vendas sem rastreio (acima de 20%, a conta por campanha fica fraca, e a próxima decisão é arrumar o rastreio pela regra `.claude/rules/rastreio/rastreio-de-vendas.md`).
- **Tempo:** Custo por venda por campanha (Meta e checkout).

### 5. Quanto cada operação deu: pico, perpétuo e datas especiais

- **Responde:** gasto, vendas e resultado separados por operação (perpétuo, cada pico de vendas, Black Friday, lançamento).
- **Fontes:** as mesmas da pergunta 4. A separação vem do nome da campanha.
- **Pedir:** período. Se os nomes das campanhas não dizem a operação, listar os nomes (só os nomes) e pedir ao aluno para classificar uma vez, por número; gravar em `meus-produtos/_gestao/operacoes.md` para as próximas vezes.
- **Calcular:** somar gasto, vendas e líquido por operação. Vendas só do produto principal; o líquido inclui order bump e upsell (regra em `situacao-das-vendas.md`, "Regras das contas").
- **Resposta:** tabela por operação, com a participação de cada uma no resultado; se uma única operação responde por mais da metade do ano, dizer isso.
- **Próxima decisão comum:** padronizar o nome das campanhas novas pelo `/trafego-criar-campanha` (tipo de funil ou nome da ação no começo do nome).
- **Tempo:** Custo por venda por campanha (Meta e checkout).

### 6. Clientes e recompra

- **Responde:** quantos clientes o negócio tem, quantos compraram de novo e em que mês entraram os que mais voltam.
- **Fontes:** relatório de vendas exportado da plataforma com e-mail do comprador (o coletor não guarda quem comprou).
- **Pedir:** o relatório de vendas do maior período possível, com a coluna de situação.
- **Calcular:** `clientes --id {coluna do e-mail} --data ... --valor ... --filtro "{situação}=aprovad|complet|pago|paid"` (vendas pagas, pela tabela de `situacao-das-vendas.md`; filtrar só "aprov" deixa as Completas de fora), com `--filtro "{produto}={nome do principal}"` para o order bump não contar como compra a mais. O valor médio por cliente usa o líquido de todas as linhas pagas (com o bump) dividido pelos clientes. O e-mail é embaralhado pelo script e nunca aparece.
- **Resposta:** total de clientes, percentual que comprou mais de uma vez, valor médio por cliente e a tabela por mês da primeira compra.
- **Tempo:** Clientes, recompra e safras.

### 7. Assinaturas e parcelamentos: quem segue pagando

- **Responde:** dos que entraram em cada mês, quantos seguem ativos e quanto do valor contratado de fato entrou. Responde também se vale manter a cobrança recorrente ou recuperação de parcelas ligada, ou exigir o cartão à vista.
- **Fontes:** relatório de assinaturas ou de parcelamento exportado da plataforma (data de entrada, situação, parcelas pagas, total de parcelas, valor contratado, valor recebido).
- **Pedir:** o relatório; se a pergunta é a da recuperação, quantos desses compradores o aluno acha que comprariam no cartão se a opção não existisse (estimativa dele, marcada como estimativa).
- **Calcular:** `safras` com as colunas que existirem; regra de decisão em `contas.md` seção 4.
- **Resposta:** tabela por safra; percentual recebido do contratado; a decisão com a conta escrita. Safras recentes ainda estão pagando: comparar só as que já tiveram tempo de terminar.
- **Tempo:** Clientes, recompra e safras.

### 8. Plano de contas: montar ou revisar

- **Responde:** se as categorias do financeiro deixam ver o lucro de verdade e o que mudar.
- **Fontes:** lista de categorias do sistema financeiro ou da planilha; os valores do último ano por categoria (`somar --por Categoria`), se houver.
- **Pedir:** a exportação das categorias ou do financeiro com a coluna de categoria. Sem nada, montar do zero a partir de `plano-de-contas.md`, com o tipo de produto e o modelo de venda do resumo.
- **Calcular:** comparar com `plano-de-contas.md`. Apontar o que está fora do lugar e o efeito no número: custo variável lançado como fixo infla a projeção de custo fixo; investimento lançado como despesa derruba o lucro do mês da compra.
- **Resposta:** plano sugerido (no formato de `plano-de-contas.md`) e a lista de mudanças com o efeito de cada uma. Mudança que mexe em imposto ou em obrigação fiscal vai com "confirme com o seu contador antes de mudar".
- **Salvar também:** a versão aprovada em `meus-produtos/_gestao/plano-de-contas.md`.
- **Tempo:** Revisar ou montar o plano de contas.

---

## Frente 2. Vendas

### 9. Resultado dos testes e próximos testes

- **Responde:** o que os testes do período mostraram, qual lado ganhou com segurança e o que testar em seguida.
- **Fontes:** testes de anúncio na Meta pelo `/trafego-testes` (opção 11, que lê o resultado e registra o aprendizado); testes de página, quiz, checkout, preço ou vídeo pela exportação da ferramenta onde rodaram (análise do Lovable, Google Analytics, Clarity, relatório do checkout) ou por um print da tela quando não houver exportação; o registro `meus-produtos/_gestao/testes.md`.
- **Pedir:** quais testes rodaram (ou ler o registro); para cada um, os números de cada lado (visitas, quem começou, quem terminou, quem comprou).
- **Calcular:** regra de veredito e de duração em `contas.md` seção 5.
- **Resposta:** por teste: hipótese, números de cada lado, veredito (ganhou, perdeu, sem dado suficiente), o que fica. Depois, até 3 próximos testes, cada um com hipótese, métrica, quanto tempo dura com o volume atual e como montar.
- **Banco de hipóteses** (usar as que fazem sentido para o funil do produto ativo): um campo a menos no formulário; página curta x longa; vídeo de vendas curto x longo (o curto costuma ter mais gente até o fim; o longo, conversão maior entre quem termina); checkout direto x conversa no WhatsApp com o comercial antes; preço acima x abaixo; order bump diferente; upsell logo depois x dias depois; repassar ou absorver os juros do parcelamento; garantia mais longa; bônus diferente; título, gancho do vídeo e botão.
- **Registro:** cada teste novo combinado entra em `meus-produtos/_gestao/testes.md` (hipótese, início, fim previsto, métrica, mínimo por lado).
- **Tempo:** Ler o resultado dos testes e sugerir os próximos.

### 10. Qual alavanca do funil mexe mais no resultado

- **Responde:** entre visitas, conversão, ticket, order bump, upsell e recompra, qual melhoria dá mais dinheiro, e se um plano (ex.: mais tráfego com público mais frio) fecha a conta.
- **Fontes:** visitas e gasto pela Meta; vendas, ticket, bump e upsell pelo coletor do checkout (`vendas`); recompra pela pergunta 6.
- **Pedir:** só o que não vier das fontes; o cenário que o aluno quer testar, se houver.
- **Calcular:** premissas em `meus-produtos/_gestao/arquivos/alavancas-{AAAA-MM-DD}.json` (formato em `contas.md` seção 3) e `alavancas`.
- **Resposta:** resultado de hoje, ranking das alavancas com +10% em cada uma, o cenário do aluno e a próxima decisão (qual alavanca atacar primeiro e com qual skill: `/trafego-oferta-funil` para conversão da página, `/pagina-checkout` para bump e upsell).
- **Tempo:** Simular as alavancas do funil.

### 11. Onde está a minha próxima venda

- **Responde:** de onde deve vir a próxima receita: vender mais do mesmo produto, vender de novo para quem já comprou ou criar outro produto.
- **Fontes:** clientes e recompra (pergunta 6); produtos comprados juntos (relatório de vendas, `somar --por Produto --filtro "{situação}=aprovad|complet|pago|paid"`: taxa de order bump = linhas do bump ÷ vendas do produto principal; ticket médio = líquido de todas as linhas ÷ vendas do principal); `meus-produtos/{ativo}/depoimentos.md` (parte "Para melhorar o produto") e respostas de pesquisas com alunos, se o aluno tiver; o resumo do produto (Urgências Ocultas e objeções) e a pesquisa de mercado.
- **Pedir:** pesquisa ou formulário com respostas de alunos, se houver.
- **Resposta:** até 3 caminhos, cada um com a evidência nos dados, o tamanho estimado (com a conta) e o teste mais barato para validar antes de produzir. Quando o caminho for produto novo, o próximo passo é `/produto-novo`; produto de entrada, `/lt-criar-produto`.
- **Tempo:** Apontar a próxima venda.

---

## Frente 3. Contratação

### 12. Contratar ou não

- **Responde:** se a vaga precisa existir, se pode ser resolvida de outro jeito e quanto ela custa de verdade.
- **Fontes:** o próprio dono. Nada de arquivo.
- **Pedir (uma por vez):**
  1. Qual é a vaga ou a tarefa que quer passar adiante.
  2. Para onde vão as horas da sua semana (as 3 ou 4 atividades que mais tomam tempo, com horas aproximadas).
  3. Quanto você quer ganhar por mês com o negócio (base para o valor da sua hora).
  4. Como seria a contratação: CLT, prestador ou PJ, estágio (e, se for CLT, o regime da empresa: Simples Nacional e anexo, Lucro Presumido, Lucro Real ou MEI).
  5. O salário ou o valor do contrato, e os benefícios (vale-transporte, refeição, plano de saúde).
- **Calcular:** valor da hora e custo real da vaga em `contas.md` seção 6. Passar pelos 4 degraus, nesta ordem, cada um com resposta sim ou não e o motivo:
  1. Precisa mesmo? A tarefa se repete toda semana e trava receita?
  2. Se eu parar algumas semanas e resolver isso de forma estrutural (processo, automação, um projeto pontual), ainda preciso de alguém o ano todo?
  3. A IA já faz essa tarefa com a qualidade de que preciso? Qual skill do Severino cobre?
  4. Dá para terceirizar ou contratar sob demanda, pagando por entrega?
- **Tarefas que costumam valer contratar cedo:** as que geram receita e se pagam pelo próprio resultado (comercial com comissão, por exemplo). As que costumam dar para delegar: suporte, edição de vídeo, tarefas que se repetem. As difíceis de delegar: estratégia, oferta, parcerias, gravar os próprios criativos.
- **Resposta:** os 4 degraus respondidos, o custo real por mês, quantas horas suas a vaga libera e o que essas horas precisam gerar para a vaga se pagar. O custo da pessoa vem calculado com encargos e benefícios, com o aviso de confirmar com o contador.
- **Tempo:** Avaliar uma contratação.

---

## Frente 4. Planejamento

### 13. Sócio que discorda

- **Responde:** os furos de um plano antes de investir nele (produto novo, mudança de preço, estratégia do ano).
- **Fontes:** o plano contado pelo aluno; resumo do produto; `meus-produtos/{ativo}/pesquisa-mercado.md` (seções de concorrentes e preços, pela tabela "Onde está o detalhe completo" do resumo); respostas salvas das perguntas 1 a 11, se houver.
- **Pedir:** o plano, numa pergunta aberta com exemplo.
- **Como conduzir:** `socio-que-discorda.md`.
- **Tempo:** Rodar o sócio que discorda sobre um plano.
