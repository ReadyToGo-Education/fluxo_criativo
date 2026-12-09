# Modo relatório

É o que a tarefa agendada roda todo dia (ou o aluno, à mão). Lê as respostas novas, separa os depoimentos, propõe o suporte das notas baixas e manda os lembretes. Configuração em `meus-produtos/_depoimentos/configuracao.md`.

Lista de compradores e respostas nunca aparecem inteiras no chat. Nome e e-mail só de quem está numa decisão (depoimento para aprovar, nota baixa para responder).

Ao começar, quando o aluno chamou o modo direto (fora da tarefa agendada):

```
🔍 Próximo passo: ler as respostas novas e separar depoimentos e notas baixas. Tempo estimado: cerca de 90 segundos.
```

## Passos

1. **Ler as respostas novas,** depois de `Última leitura` da configuração, sem os registros de teste, separadas por produto.
   - **Lovable:** pelo conector, consulte `respostas` com `not teste` e data de envio depois da última leitura.
   - **Manual:** rode o cruzamento de `caminho-manual.md` e leia `dados/respostas-novas.json`.
2. **Conferir a sincronização (Lovable).** Leia `sincronizacao_ultima` e `sincronizacao_status` em `configuracao`. Mais de dois dias sem sincronizar ou com erro: avise em uma linha (sem ela, compradores novos não recebem o presente) e siga `erros-sincronizacao.md`.
3. **Resumir por produto:** quantas respostas, nota média, distribuição das notas e o que se repetiu sobre perfil e renda.
4. **Depoimentos (notas 4 e 5).** Para cada um, monte a entrada no formato da regra `.claude/rules/copy/depoimentos-do-produto.md`:
   - Nome: primeiro e último nome do cadastro da compra (a regra aceita primeiro nome e inicial, se o aluno preferir).
   - Antes: profissão ou momento de vida, se a pessoa respondeu. Resultado: o que mudou, com número ou prazo, se ela contou. Nada inventado.
   - Frase literal: prefira a resposta de "o que mudou para você"; se vier vazia ou fraca, "o que mais te surpreendeu". Pode cortar, nunca reescrever (só corrigir erro de digitação que atrapalhe a leitura).
   - Fonte: `formulário nota {n} · {data}`. Pode usar na página: `sim` quando a caixa de autorização foi marcada (no Lovable, a data fica gravada; no Forms, a opção marcada); senão, `não`.
   - Marque com destaque os que trazem número ou resultado concreto: são os que abrem a seção de depoimentos da página.
5. **Notas baixas (1 a 3).** Para cada uma, diga em uma linha onde a pessoa travou e redija o e-mail de suporte por `resposta-nota-baixa.md`, chamando pelo primeiro nome. Ao lado, uma linha de **ideia de melhoria do produto**: o que mudar no material para o próximo comprador não travar no mesmo ponto (aula, passo da Furadeira, entregável).
6. **Críticas de qualquer nota.** O que veio em "o que faltou ou poderia ser melhor", mesmo com nota 4 ou 5, também vai para "Para melhorar o produto".
7. **Lembretes.**
   - Canal `gmail` (Lovable): selecione com exatamente esta consulta, sem mudar nenhuma condição (contar de cabeça erra):
     ```sql
     select c.email, split_part(c.nome, ' ', 1) as primeiro_nome, f.nome as produto, f.slug, f.dias_garantia
     from compradores c
     join formularios f on f.produto_id = c.produto_id and f.ativo
     where c.situacao = 'ativa' and not c.teste and c.lembrete_enviado_em is null
       and c.data_compra <= now() - f.dias_garantia * interval '1 day'
       and c.data_compra >= now() - (f.dias_garantia + 7) * interval '1 day'
       and c.data_compra >= f.primeira_sincronizacao_em - f.dias_garantia * interval '1 day'
       and not exists (select 1 from respostas r
                       where lower(r.email) = lower(c.email) and r.produto_id = c.produto_id)
     ```
     Para cada um, envie pelo Gmail o modelo aprovado, com o link do formulário daquele produto, e grave `lembrete_enviado_em`. No máximo 100 por dia. Se o conector só criar rascunho, crie os rascunhos e diga que estão em Rascunhos.
   - Canal `mailchimp`: só confira `lembrete_status`.
   - Caminho manual: use `dados/lembrete-a-enviar.csv` como em `caminho-manual.md`.
8. **Medição de reembolso.** Se existir `meus-produtos/{ativo}/entregas/depoimentos/medicao-reembolso.md` e já passaram 60 dias desde que o formulário foi ligado, rode a medição de `anti-reembolso.md` e mostre antes e depois, com o aviso de volume pequeno quando couber.
9. **Entregar no formato abaixo e esperar.**
10. **Depois das respostas do aluno:**
    - Depoimentos aprovados ("1. Aprovar e salvar"): acrescente a `meus-produtos/{slug do produto}/depoimentos.md` (criar se não existir), na seção "Para usar na página", sem repetir entrada que já existe e sem apagar nenhuma.
    - Notas baixas e críticas: acrescente em "Para melhorar o produto" do mesmo arquivo, no formato `- {data} · formulário nota {n} · {o que a pessoa criticou, nas palavras dela} · Ideia: {ideia de melhoria}`. Nota baixa nunca vai para a página.
    - E-mail de suporte com "aprovo": envie pelo Gmail ao e-mail do comprador, em mensagem nova, com o assunto do modelo. Só rascunho no conector: crie e avise. Sem Gmail: entregue o texto pronto para copiar.
    - Mostre o caminho absoluto do `depoimentos.md`.
11. **Gravar a última leitura** (data e hora desta leitura) na configuração, só depois que o aluno respondeu aos depoimentos e às notas baixas.

## Formato da resposta

**Respostas novas:** {n} desde {data}, por produto. Nota média {x,x}. Notas: 5: {n} | 4: {n} | 3: {n} | 2: {n} | 1: {n}.
**Compradores novos:** {n} desde a última leitura (ou o aviso do passo 2).
**Lembretes:** {n} enviados (ou criados em Rascunhos, ou o resultado do Mailchimp, ou a lista do caminho manual).
**O que o público disse de si:** duas ou três linhas com o que se repetiu.
**Depoimentos para a página:** por produto, lista numerada de entradas no formato da regra; as que têm resultado concreto vêm marcadas.
```
1. Aprovar e salvar todos no depoimentos.md
2. Escolher quais entram
3. Quero ajustar algo
```
**Suporte para quem deu nota baixa:** para cada um, onde a pessoa travou (uma linha), o que ela escreveu, o e-mail proposto, a ideia de melhoria e "aprovo, ajusto ou pulo".

Sem resposta nova, uma linha: "Nenhuma resposta nova desde {data}.", mais a linha dos lembretes.

Quando rodar pela tarefa agendada, sem ninguém para responder, entregue o relatório e pare: nada é gravado no `depoimentos.md`, nenhum e-mail de suporte sai e a última leitura não avança. O aluno responde na própria conversa da tarefa; se não responder, as mesmas respostas voltam no relatório do dia seguinte, junto com as novas. Os lembretes saem, porque o modelo já foi aprovado na montagem.
