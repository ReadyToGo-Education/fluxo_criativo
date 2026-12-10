# De onde vem cada dado

Ordem de preferência em toda fonte: **conector já ligado no Claude**, depois **credencial no `.env`** lida por script, por último **arquivo exportado** que o aluno salva no computador. Nada disso pede ao aluno para colar número, senha ou planilha no chat.

Pasta dos arquivos do aluno: `meus-produtos/_gestao/arquivos/`. O aluno salva ali (ou diz onde salvou) e responde "pronto". O Severino lê só pelo `scripts/numeros.py`, nunca abrindo a planilha inteira na conversa.

---

## 1. Anúncios (Meta)

- Ler antes `.claude/skills/trafego-pago/references/regras-meta-api.md` (Passo 0 de conexão), como em toda leitura da Meta.
- Buscar pelo `trafego-insights` (modo conta completa, nível campanha, período pedido, sem filtro de status, para incluir campanhas pausadas e encerradas). Só leitura: sem bloco de confirmação.
- Campos usados: nome da campanha, id, gasto, compras e valor de compra que a Meta atribuiu (só para comparar com o checkout).
- Mais de uma conta de anúncios em `FB_AD_ACCOUNT_IDS`: perguntar se a resposta é de uma conta ou de todas somadas.
- Sem conexão: oferecer o `/trafego-conexao` ou o relatório exportado do Gerenciador de Anúncios (Relatórios, exportar em .csv, com as colunas nome da campanha, valor usado e datas).

## 2. Vendas do checkout (Hotmart ou Kiwify)

Reaproveita o coletor do `/trafego-dashboard`, sem mexer no dashboard.

1. Conferir as credenciais sem mostrar valores: `grep -q "^HOTMART_CLIENT_ID=." .env` (ou `KIWIFY_CLIENT_ID`). Sem nenhuma: oferecer ligar pela seção 6.4 de `.claude/skills/trafego-dashboard/SKILL.md` (o aluno cola cada valor quando pedido, o Severino grava e responde só "salvo") ou seguir com o relatório exportado.
2. Na primeira vez, gravar `meus-produtos/_gestao/checkout.json` com `{"checkout": {}, "fuso": "America/Sao_Paulo"}` (todos os produtos entram).
3. Rodar:
   ```bash
   {python} .claude/skills/trafego-dashboard/scripts/{hotmart-vendas.py|kiwify-vendas.py} --config meus-produtos/_gestao/checkout.json --pasta meus-produtos/_gestao/vendas --dias {dias desde o início do período}
   ```
   A Kiwify aceita até 89 dias por busca; para períodos maiores, usar o relatório exportado.
4. Resumir com `numeros.py vendas meus-produtos/_gestao/vendas/vendas.json --de ... --ate ...`.

O coletor traz só vendas pagas (Aprovada e Completa), sem nome nem e-mail de quem comprou. Para **fechar o mês, reembolsos, chargebacks, recompra e assinaturas**, pedir o relatório exportado com todas as situações (o que conta como venda em cada uma: `situacao-das-vendas.md`):

- **Hotmart:** menu Vendas, Relatórios de vendas (ou Minhas vendas), filtro de período e todas as situações marcadas, botão de exportar em .csv ou .xlsx. Assinaturas: menu Assinaturas, exportar.
- **Kiwify:** menu Vendas, filtro de período, exportar.
- **Outra plataforma:** o relatório de vendas do período, com data, produto, valor, situação e e-mail.

Se o aluno não achar o botão, pedir um print da tela e guiar por ele.

## 3. Financeiro

| Onde está o financeiro | Como ler |
|---|---|
| Sistema financeiro com conector no Claude | Usar o conector, só leitura. Se o aluno não sabe se existe, sugerir procurar "{nome do sistema} MCP" ou "{nome do sistema} conector Claude" |
| Sistema financeiro sem conector | Exportar lançamentos do período em .csv ou .xlsx, com data, descrição, categoria e valor |
| Planilha própria | O próprio arquivo (.xlsx ou .csv) |
| Só o banco | Extrato da conta da empresa em .ofx (de preferência) ou .csv: no site ou aplicativo do banco, Extrato, escolher o período, Exportar |
| Nada organizado | Começar pela pergunta 8 (montar o plano de contas) e pelo extrato do banco |

Fatura de cartão de crédito da empresa entra como arquivo à parte (.csv ou .ofx), porque o extrato mostra só o pagamento da fatura.

Com mais de uma fonte (extrato, planilha, cartão pessoal), o extrato é a base e a planilha entra só para o que não passou pelo banco: regras em `contas.md` seção 1, "Fechamento com várias fontes". Do mesmo extrato, pedir um formato só (.ofx de preferência); se vierem .ofx e .csv, usar um e avisar o aluno.

## 4. Base de clientes, pesquisas e depoimentos

- Clientes: relatório de vendas exportado (seção 2), com e-mail. Processado só pelo `numeros.py clientes`.
- Pesquisas e formulários com alunos: exportação em .csv. Para respostas abertas, ler por `numeros.py perfil` e pedir ao aluno os trechos que quer considerar, nunca a planilha inteira.
- `meus-produtos/{ativo}/depoimentos.md`, quando existir.

## 5. Página, quiz, vídeo e comercial

- Página e quiz no Lovable: conector do Lovable, quando ligado (consultar as tabelas de eventos do projeto, só leitura).
- Google Analytics, Clarity ou outra ferramenta sem conector: exportação em .csv ou print da tela com os números.
- Comercial (CRM ou planilha do time): exportação com leads, respondidos e vendas por vendedor, sem nome de lead.

---

## Casa arrumada (conferir na primeira vez e quando a resposta sair estranha)

Dado bagunçado dá resposta errada. Antes de confiar num número, conferir:

1. **Conta da empresa separada da pessoal.** Gasto pessoal na conta da empresa (ou o contrário) estraga o lucro do mês.
2. **Nome das campanhas diz a operação** (perpétuo, pico de vendas, Black Friday, lançamento). Sem isso, a pergunta 5 depende da classificação à mão.
3. **Rastreio das vendas.** Links e anúncios com `sck` (regra `.claude/rules/rastreio/rastreio-de-vendas.md`). Mesma fonte sempre escrita do mesmo jeito (nunca "facebook" num link e "meta" em outro).
4. **Mesmo produto com o mesmo nome** na plataforma, mesmo quando há mais de um código (versão por assinatura, sinal e saldo, turma nova).
5. **Plano de contas** com receita, deduções, custo de vendas, despesas fixas, impostos e investimentos separados (`plano-de-contas.md`).
6. **Menos lugares guardando o mesmo dado.** Quando duas fontes dão números diferentes, o checkout vale para vendas e o banco vale para dinheiro que entrou e saiu.
