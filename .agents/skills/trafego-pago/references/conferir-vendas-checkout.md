# Conferir as vendas no checkout antes de decidir

> Lido pelo `/trafego-otimizar` (antes de pausar, desligar ou reduzir por custo), pelo `/trafego-escalar` (antes de aumentar verba) e pelo `/trafego-analise` (antes do diagnóstico final). Só leitura: nada aqui mexe na conta Meta nem no checkout.

A Meta conta as compras que o pixel conseguiu ligar a um anúncio. O checkout (Hotmart ou Kiwify) conta as vendas que entraram de verdade. Os dois números quase nunca batem, e decidir só pelo da Meta pode desligar uma campanha que vende ou escalar uma que não vende.

## Quando rodar

- **Antes de recomendar pausar, desligar ou reduzir por custo** (CPA, ROAS ou lucro). Pausa por criativo cansado ou saturação não depende desta conferência.
- **Antes de recomendar aumentar verba** (escala vertical, horizontal, consolidação, carteira).
- **Só em campanha de venda** (evento de Compra). Campanha de captação de leads não passa por aqui.
- Uma vez por sessão e por janela: o resultado vale para todas as decisões da mesma janela.

## 1. De onde vêm as vendas do checkout (nesta ordem)

1. **Credenciais no `.env`.** Confira sem mostrar valor:
   ```bash
   grep -q "^HOTMART_CLIENT_ID=." .env && echo hotmart || true
   grep -q "^KIWIFY_CLIENT_ID=." .env && echo kiwify || true
   ```
   Com credencial, use os scripts do dashboard de tráfego (`.claude/skills/trafego-dashboard/scripts/hotmart-vendas.py` ou `kiwify-vendas.py`):
   - Se já existe dashboard com vendas (`meus-produtos/_dashboard-trafego/{slug}/config.json`), rode com esse `config.json` e uma pasta de conferência: `--config meus-produtos/_dashboard-trafego/{slug}/config.json --pasta meus-produtos/{ativo}/entregas/trafego/conferencia-checkout --dias {janela + 2}`.
   - Se não existe, rode `--listar-produtos`, pergunte qual é o produto da campanha e grave `meus-produtos/{ativo}/entregas/trafego/conferencia-checkout/config.json` com `{"checkout": {"principais": ["{id}"]}}`. Depois rode como acima.
   - Leia o `vendas.json` da pasta: conte os pedidos com `"p": true` (produto principal) dentro da mesma janela da Meta (campo `t`). Separe os que têm rastreio de anúncio (`rt` começando com `meta|`, ou com `meta_` nos links antigos) dos demais. Anote também `pendentes` (Pix ou boleto gerado e não pago).
2. **Sem credencial, com Claude in Chrome:** abra o relatório de vendas da plataforma na conta já logada do aluno, filtre pelo produto e pela janela e leia o total de vendas aprovadas. Não clique em nada que altere a conta.
3. **Sem as duas:** pergunte ao aluno, uma vez: "Quantas vendas do {produto} entraram na Hotmart ou na Kiwify entre {data} e {data}? Esse número está no relatório de vendas da plataforma."
4. **Sem resposta:** não trave. Siga o diagnóstico, marque `checkout: nao_conferido` e coloque no topo da recomendação: "As vendas do checkout não foram conferidas. A Meta pode estar contando menos vendas do que entraram. Antes de pausar campanha no limite, conecte as vendas com o `/trafego-dashboard`."

## 2. O que comparar

- **Base preferida:** vendas do checkout com rastreio de anúncio (`sck=meta|...`, ou `src=meta_...` nos links antigos). É comparação justa: os dois lados falam só de vendas vindas de anúncio.
- **Sem rastreio de anúncio:** use o total do produto principal, mas avise que ele inclui vendas do orgânico, do comercial e de outros canais. Mostre o resultado como faixa (entre o número da Meta e o do checkout), nunca como número único.
- **Mesma janela** da análise, no fuso do checkout. Reembolsos e chargebacks já ficam fora das vendas aprovadas.

`cobertura = compras na Meta ÷ vendas no checkout`

## 3. O que decidir

| Situação | Leitura | Decisão |
|---|---|---|
| Cobertura de 80% a 120% | A Meta está contando bem. | Segue as regras normais da skill. |
| Cobertura abaixo de 80% | A Meta está contando menos do que entrou (pixel ou rastreio falhando). | **Não pausar nem reduzir pelo custo da Meta.** Recalcular o custo por venda com o checkout (gasto ÷ vendas do checkout de origem anúncio). Pausar ou reduzir só se o custo real também passar do máximo. Mandar conferir o rastreio: `/trafego-pixel` e `/pagina-pixel`. Na escala, usar o custo real; sem base de origem anúncio, escalar só pela velocidade conservadora. |
| Cobertura acima de 120% | A Meta está contando mais do que entrou. | Ver as causas abaixo. Se o excesso não se explica por Pix ou boleto pendentes, o custo real é pior que o da Meta: **reforça** pausar ou reduzir e **bloqueia** escala até o rastreio ser conferido. |

**Causas comuns de a Meta contar mais:**
- **Pix ou boleto gerado e não pago:** algumas configurações disparam Compra quando o Pix ou o boleto é gerado. Compare com os `pendentes` do checkout: se o excesso é parecido com os pendentes, o número da Meta deve cair para perto do real conforme os pagamentos vencem. Não é motivo para pausar; é motivo para ajustar o evento de compra para disparar só na aprovação (`/pagina-pixel`).
- **Compra contada duas vezes** (pixel e API de Conversões sem deduplicação): `/trafego-pixel` mostra a taxa de deduplicação.
- **Reembolso ou chargeback:** a Meta não desconta.

## 4. Como mostrar ao aluno

Um bloco curto, antes da recomendação:

```
Conferência com o checkout (últimos 7 dias):
  Compras na Meta: 42
  Vendas na Hotmart vindas de anúncio: 61   (total do produto: 88)
  Pix ou boleto aguardando pagamento: 9
  Cobertura: 69%. A Meta está contando menos do que entrou.
  Custo por venda pela Meta: R$ 95 · pelo checkout: R$ 65
```

Sem rastreio de anúncio, troque a segunda linha por "Vendas na Hotmart (todas as origens): 88" e diga que o custo real fica entre os dois números.

Na saída YAML das skills, registrar em `confiabilidade_do_dado.checkout`: `fonte` (env | chrome | aluno | nao_conferido), `base` (origem_anuncio | total), `vendas_meta`, `vendas_checkout`, `pendentes`, `cobertura` e `leitura` (ok | meta_conta_menos | meta_conta_mais).
