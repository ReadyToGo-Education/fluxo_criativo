# Métrica por objetivo: como medir e ler o mês

Cada objetivo tem o seu número. Post de Relacionamento não é julgado pelo alcance, e post de Descoberta não é julgado pelos comentários. Por isso o calendário guarda o objetivo de cada post: sem ele, não dá para analisar o resultado.

## 1. O número de cada objetivo

| Objetivo | Número principal | Números de apoio | Onde o aluno vê |
|---|---|---|---|
| Descoberta | Contas alcançadas que não seguem o perfil | Seguidores ganhos com o post | Insights do post no Instagram |
| Relacionamento | Comentários | Salvamentos e compartilhamentos | Insights do post |
| Conversão | Cliques no link ou pedidos do material (comentário com a palavra combinada, mensagem no direct) | Cadastros feitos | Insights do post ou do story, e a lista de cadastros |
| Remarketing | Vendas com o rastreio do post | Pedidos de link no direct | Relatório de vendas do checkout pelo `sck` (o `/trafego-dashboard` mostra por origem) |

Nos **stories**, o número que mais importa é o **compartilhamento**, porque é o mais raro: story compartilhado está funcionando. Depois dele, respostas e cliques no link.

## 2. De onde vêm os números

Na ordem, sem pedir ao aluno o que já existe:

1. **Fábrica de Conteúdo:** a seção `## Resultado` do `post.md` das peças em `meus-produtos/{ativo}/entregas/fabrica/3. Peças-filhas/Publicados/` (a coluna `Peça` do calendário liga as duas).
2. **Dashboard do Instagram:** `meus-produtos/{ativo}/entregas/instagram-dashboard/insights.json`, quando existir. Ele traz dados públicos (curtidas, comentários, visualizações dos Reels), então serve para Relacionamento (comentários) e como aproximação de Descoberta (visualizações). Avise em uma linha quando usar visualização no lugar de não seguidores alcançados.
3. **O aluno cola:** para o que faltar, mostre a lista dos posts publicados sem número, cada um com a métrica que precisa, e peça tudo numa mensagem só, um post por linha (`03/02: 12.400 não seguidores, 85 seguidores`).

## 3. Como ler

- Compare cada post só com posts do **mesmo objetivo** e, se possível, do mesmo formato base.
- **Destaque do objetivo:** o post com o maior número principal dentro do objetivo. Vira repost do mês seguinte.
- **Bom tema, gancho fraco:** número de apoio alto e principal baixo (muitos salvamentos e pouco alcance, por exemplo). Vira regravação com gancho novo.
- **Tipo que não pegou:** o mesmo tipo abaixo da média do objetivo em dois posts. No mês seguinte, troque o tipo antes de trocar o tema.
- **Candidato a anúncio:** o destaque de Conversão ou Remarketing. Sugira testar no pago (lembrete "orgânico no pago"), sem prometer resultado.
- Com menos de 3 posts publicados num objetivo, não tire conclusão: diga que ainda é cedo para aquele objetivo.

## 4. Leitura semanal e leitura do mês

- **Semanal (curta):** escolher o repost e a regravação da semana seguinte e atualizar os status. É a que alimenta os posts fixos.
- **Mês (completa):** tabela por objetivo, destaques, o que repetir, o que trocar e os candidatos a anúncio. Salva em `mes-{aaaa-mm}-leitura.md` e é lida no planejamento do mês seguinte.
