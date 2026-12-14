# Modelo do arquivo do projeto

Cada projeto de coprodução tem um arquivo de estado em `meus-produtos/_coproducao/{slug-do-projeto}/projeto.md`. Todo modo lê esse arquivo no começo e atualiza no fim (sem pedir aprovação: é registro, não entrega). Nunca apagar linha antiga: o que muda ganha data.

```markdown
# Projeto de coprodução: {nome do projeto}

- Criado em: {AAAA-MM-DD}
- Etapa atual: {nicho | expert | aproximação | acordo | início}
- Próximo passo: {uma linha}

## Nicho
- Escolhido: {nicho} ({AAAA-MM-DD}) | ainda não escolhido
- Arquivo: nichos-{AAAA-MM-DD}.md

## Experts (no máximo 4 ativos)
| Expert | Onde | Tipo | Situação | Atualizado em |
|---|---|---|---|---|
| {nome ou @perfil} | {Instagram, YouTube} | {já vende | tem audiência | a confirmar} | {em avaliação | aproximação passo {1 a 4} | sessão marcada | acordo fechado | descartado: {pilar ou motivo}} | {data} |

## Acordo
- Expert: {nome}
- Modelo: {1. Sociedade | 2. Profissional com porta para a sociedade}
- Percentual combinado: {preencher}
- Revisado por advogado: {sim | não}
- Assinado em: {data | não}

## Produto no Severino
- Pasta: meus-produtos/{slug} | ainda não criado

## Arquivos
- {data} · {arquivo} · {o que é}
```
