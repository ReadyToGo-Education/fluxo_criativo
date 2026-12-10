# Modelos dos arquivos do mês

Todos ficam em `meus-produtos/{ativo}/entregas/conteudo-social/`, com o mês no nome (`aaaa-mm`). O script `montar_calendario.py` lê o calendário `.md` e gera o `.html` e o `.csv` ao lado dele. Mantenha os títulos das seções e os nomes das colunas exatamente como estão aqui, porque o script procura por eles.

## mes-{aaaa-mm}-calendario.md

```markdown
# Calendário de conteúdo: {mês por extenso} de {aaaa}

- Produto: {nome do produto}
- Mês: {aaaa-mm}
- Feed: {N} posts por semana
- Stories: todos os dias
- Foco do mês: {Crescer | Equilíbrio | Vender}
- Data de venda: {DD/MM e o que acontece, ou "nenhuma"}
- Jeito de comunicar: {1 ou 2 jeitos escolhidos}
- Gerado em: {DD/MM/AAAA}

## Equilíbrio do mês

| Objetivo | Posts no feed | Número que mede |
|---|---|---|
| Descoberta | {n} | Contas alcançadas que não seguem o perfil |
| Relacionamento | {n} | Comentários |
| Conversão | {n} | Cliques no link ou pedidos do material |
| Remarketing | {n} | Vendas com o rastreio do post |

## Calendário

| Data | Conteúdo | Status | Objetivo | Tipo | Formato | Momento | Gancho | Número que mede | Resultado | Peça |
|---|---|---|---|---|---|---|---|---|---|---|
| 03/02/2027 | {tema} ({estilo}) | Não iniciado | Descoberta | Mito | Reels | Urgência Oculta | Falado: {...} / Tela: {...} | Não seguidores alcançados | | |
| 03/02/2027 | {tema do story} ({recurso}) | Não iniciado | Relacionamento | Dilema | Stories | Urgência Oculta | {texto do primeiro story} | Compartilhamentos | | |
| 05/02/2027 | {tema} · Repost | Não iniciado | Conversão | História | Reels | Prontidão | (o mesmo do post original) | Cliques no link | | |

## Legendas

### 03/02/2027 · {tema}
{legenda de até 5 linhas, com a chamada do objetivo no fim}

## Banco de temas que sobraram
- {tema} · origem: {Urgência Oculta: Dores | pergunta do público | notícia | ideia que defendo | Furadeira, etapa N | referência} · gancho: {até 8 palavras}
```

Regras da tabela:
- **Data** sempre `DD/MM/AAAA`. Um post por linha: dia com feed e stories tem duas linhas.
- **Status:** `Não iniciado`, `Em produção`, `Pronto`, `Publicado` ou `Descartado`.
- **Conteúdo:** o tema e, entre parênteses, o estilo de `formatos.md` ou o recurso do story. Repost e regravação levam `· Repost` ou `· Regravação` no fim e citam a data do post original.
- **Resultado:** os números nas palavras do aluno (`12.400 não seguidores, 85 seguidores`).
- **Peça:** o número da peça na Fábrica de Conteúdo (`ORG 012`), quando o post for produzido por lá.
- Nada de barra vertical `|` dentro das células.
- A seção `## Legendas` só existe se o aluno pediu as legendas. Sem ela, o calendário continua válido.

## mes-{aaaa-mm}-temas.md

```markdown
# Temas e referências: {mês por extenso} de {aaaa}

## Referências analisadas
| Referência | Objetivo | Tipo | Formato | Gancho dos 3 primeiros segundos | Como adaptar ao produto |
|---|---|---|---|---|---|

Padrões que se repetem nas que tiveram mais visualizações:
1. ...
2. ...
3. ...

## Notícias do nicho usadas
- {título} · {veículo} · {DD/MM/AAAA} · {link}

## Banco de temas
| Tema | Origem | Gancho |
|---|---|---|
```

Sem referências ou sem notícias, a seção diz em uma linha: "Nenhuma neste mês."

## mes-{aaaa-mm}-leitura.md

```markdown
# Leitura do mês: {mês por extenso} de {aaaa}

- Posts planejados: {n} · publicados: {n}
- Lido em: {DD/MM/AAAA}

## Por objetivo
| Objetivo | Publicados | Número que mede | Média | Destaque |
|---|---|---|---|---|

## O que repetir
- Repostar: {data · tema} (motivo em uma linha)
- Regravar: {data · tema} (motivo)

## O que trocar
- {tipo ou formato que não pegou, com o número}

## Candidatos a anúncio
- {data · tema} · {número} · teste sugerido: {formato do anúncio}

## Para o mês que vem
- {2 a 4 decisões, uma linha cada}
```
