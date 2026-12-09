# Presente que segura o comprador até o fim da garantia (variação)

Só entra quando o aluno escolhe, no Passo 2, usar o presente para reduzir pedidos de reembolso. Antes de qualquer outra linha desta parte, mostre exatamente:

> Esta é uma estratégia apresentada no Fluxo Copia e Cola, fora da recomendação padrão do Severino. Se o seu analisador orientou outro caminho, siga o analisador.

## A ideia

O melhor do produto não precisa sair dentro do prazo de garantia. Quem chega ao dia em que o presente abre já usou o produto e ganha uma ferramenta que melhora o resultado dele. O presente certo é uma ferramenta que o comprador não quer perder depois de usar, e não um conteúdo a mais para ler.

## Como sugerir o presente

Leia a Furadeira e o Quadro no resumo do produto. Proponha 3 opções, cada uma presa a uma macroetapa da Furadeira, e diga qual etapa ela acelera:

1. **Agente de IA do produto**, criado com `/criar-agente`: faz por ele a parte mais trabalhosa de uma etapa (na Hotmart, vira o Agente de IA da plataforma; em outra plataforma, o plugin do ChatGPT).
2. **Planilha ou calculadora** que aplica o método aos números da pessoa.
3. **Modelo pronto** (roteiro, checklist, documento preenchível) de uma etapa que todo comprador repete.

Critérios para as três:
- Melhora o resultado de quem já usou o produto; não serve para quem nunca abriu.
- O produto entrega o que a página de vendas promete sem o presente. O presente é a mais, nunca uma parte do que foi vendido segurada até depois do prazo.
- Entregue por link (área de membros, página ou arquivo no Google Drive com "qualquer pessoa com o link").

Depois que o aluno escolher, siga para a pergunta do link do presente (Passo 2 do comando). Se ele escolher o agente e ainda não tiver criado, ofereça rodar `/criar-agente` depois que o formulário estiver pronto e volte para colar o link no cartão do /admin.

## Cuidados obrigatórios (diga ao aluno, nesta ordem, antes de seguir)

1. **O direito de arrependimento não muda.** O prazo de 7 dias do Código de Defesa do Consumidor (art. 49) e o prazo de garantia da plataforma continuam iguais. O presente não muda nada disso, e nenhum texto, e-mail ou atendimento pode dar a entender o contrário, dificultar o pedido ou tentar convencer quem pediu a desistir.
2. **O presente é um bônus de quem fica e usa.** Com o comprador, ele aparece como "um presente que abre no dia {data} para quem responder o formulário". Nunca "se você não pedir reembolso", nunca uma troca. As palavras reembolso, garantia e devolução não aparecem para o comprador. Se o presente for citado na página de vendas, a página diz em que dia ele abre e que é liberado a quem responder o formulário.
3. **Sem promessa de queda com número.** Não diga ao aluno que o reembolso dele vai cair para um percentual. Nenhum número de outro produto vale para o dele: público, preço e promessa mudam o reembolso. Para o aluno, isto é um teste.
4. **Medir no próprio produto.** Antes de ligar o formulário, registre a taxa de reembolso atual do produto; 60 dias depois, compare só as compras cujo prazo de garantia já venceu.

## Como medir

- **Com o aplicativo no Lovable:** a sincronização traz até 5 anos de compras, com a situação de cada uma. Na hora de ligar, consulte pelo conector:
  ```sql
  select count(*) filter (where situacao = 'cancelada') as canceladas, count(*) as total
  from compradores c join formularios f on f.produto_id = c.produto_id
  where not c.teste and f.produto_id = '{id}'
    and c.data_compra >= f.primeira_sincronizacao_em - interval '90 days'
    and c.data_compra <  f.primeira_sincronizacao_em
  ```
  Para o depois, a mesma consulta com `c.data_compra >= f.primeira_sincronizacao_em and c.data_compra <= now() - (f.dias_garantia + 1) * interval '1 day'`.
- **No caminho manual:** `cruzar-compradores.py --reembolso {data em que ligou}` (ver `caminho-manual.md`), que mostra as duas taxas.
- **Sem nenhum dos dois:** o aluno lê a taxa de reembolso do produto no relatório de vendas da plataforma, no mesmo período.

Grave em `meus-produtos/{ativo}/entregas/depoimentos/medicao-reembolso.md`:

```markdown
# Medição de reembolso. {produto}

- Ligado em: {data}
- Prazo de garantia: {N} dias
- Presente: {o que é}
- Antes (90 dias antes de ligar): {canceladas} de {total} ({x}%)
- Depois (compras desde que ligou, com o prazo vencido): a medir a partir de {data + 60 dias}
```

O modo relatório lembra a medição quando passar de 60 dias e preenche o "Depois". Na leitura, avise que volume pequeno (menos de 50 compras em cada lado) não permite conclusão.
