# Pedidos do mês

Os pedidos que a base faz no grupo são Urgências Ocultas ditas pela própria cliente. Escutar não quer dizer fazer tudo: cada pedido passa pelos 4 critérios antes de virar entrega.

## De onde vêm os pedidos

Uma das duas, à escolha do aluno:

1. **Conversa exportada do grupo** (no WhatsApp: abrir o grupo, menu, Mais, Exportar conversa, Sem mídia). O aluno salva o `.txt` em `meus-produtos/{ativo}/entregas/comunidade/pedidos/` e avisa. O script separa só as mensagens do período da chamada, sem autor, telefone nem e-mail:
   ```
   python3 .claude/skills/fluxo-copia-e-cola-2026/comunidade-que-renova/scripts/comunidade-whatsapp.py pedidos \
     --conversa "<pasta>/{arquivo}.txt" --de AAAA-MM-DD --ate AAAA-MM-DD \
     --seu-nome "{nome do aluno como aparece na conversa}" \
     --saida "<pasta>/brutos-{AAAA-MM}.txt"
   ```
   Ler só o arquivo `brutos-{AAAA-MM}.txt`, nunca a conversa inteira.
2. **Pedidos colados no chat**, sem nome de quem pediu.

## O que já existe no produto

O critério 1 precisa da lista do que o produto já tem. Ler `meus-produtos/{ativo}/entregas/comunidade/o-que-ja-tem.md`. Se não existir, montar um rascunho a partir da Furadeira do resumo e pedir ao aluno para completar (módulos, materiais, aulas, bônus, com o lugar de cada um na plataforma). Aprovado, salvar para os próximos meses e atualizar a cada entrega nova.

## Os 4 critérios

Agrupar pedidos parecidos (mesmo assunto com palavras diferentes) e, para cada grupo:

1. **Já tenho isso no produto?** Se sim, não criar: responder no grupo dizendo onde está. É mais uso do que já foi pago.
2. **Muita gente pediu?** Contar quantas mensagens pedem a mesma coisa.
3. **O pedido se repete há meses?** Comparar com os arquivos `pedidos/{AAAA-MM}.md` dos meses anteriores.
4. **Serve para a maioria ou para uma pessoa só?** Pedido de um caso muito particular não entra.

Classificação:
- **Criar este mês:** passou nos critérios 2 a 4 e não existe.
- **Enquete:** dois ou mais pedidos empatados, ou dúvida de formato.
- **Mostrar onde está:** já existe.
- **Guardar:** pedido isolado; volta a ser olhado se repetir.
- **Fora do produto:** pedido repetido que não cabe no produto atual. Vira ideia de produto novo ou de bônus.

## Formato (`pedidos/{AAAA-MM}.md`)

```
# Pedidos de {mês}

Mensagens lidas: {N} · Grupos de pedido: {N}

| Pedido | Quantos pediram | Meses em que apareceu | Já existe? | Decisão |

## Criar este mês
## Enquete (com o texto pronto, modelo 11)
## Mostrar onde está (com a resposta pronta para o grupo)
## Guardar
## Fora do produto (ideias de produto novo ou bônus)
## Para as Urgências Ocultas
{pedidos que trazem uma dor, dúvida ou desejo que não está nas 70 do resumo, nas palavras do público}
```

Depois da aprovação, oferecer as mensagens do mês já preenchidas: enquete (11), bastidor (12) e aviso da entrega (13), marcando o que veio de pedido. As Urgências novas não são gravadas no `perfil.md` por esta skill: sugerir ao aluno incluí-las pelo `/produto-concepcao`.
