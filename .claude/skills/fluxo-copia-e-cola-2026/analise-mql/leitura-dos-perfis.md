# Como escrever a leitura dos perfis

A leitura transforma o `numeros-{data}.md` (gerado pelo script) em decisões. Leia só esse arquivo e o `resumo-produto.md`. Nunca abra as planilhas nem as listas.

## Regras de interpretação

1. **Régua de amostra.** Grupo com menos leads que a régua (marcado com ⚠) não muda a campanha sozinho, por mais alta que seja a conversão. Dez pessoas que compraram todas são acaso, não perfil. Cite esses grupos como "pista para conferir na próxima campanha".
2. **Volume não é conversão.** O grupo que mais aparece na base (ou entre os alunos) não é, por isso, o melhor público. O que decide é a conversão de cada grupo. Se o maior grupo converte abaixo da média, diga isso com os números.
3. **O padrão precisa se repetir.** Com 2 campanhas ou mais, use a tabela "O padrão se repete em cada campanha?". Ordem mantida em todas: o perfil é confiável. Só o Perfil A acima do último: confiável para separar o melhor do pior, fraco no meio. Ordem quebrada: trate como hipótese. Com 1 campanha: hipótese, sempre.
4. **Número com a fonte.** Toda afirmação cita a linha da tabela (leads, vendas, conversão). Nada de "parece", "provavelmente converte mais" sem o número.
5. **Lead mais caro pode valer mais.** Se o Perfil A converte 3x a média, ele pode custar até perto de 3x por lead e ainda sair mais barato por venda. Diga a conta: custo por venda = custo por lead ÷ conversão.

## O MQL em uma frase

Monte com as respostas que mais se destacam no Perfil A (seção "O que caracteriza cada perfil"), em linguagem de gente, com os cortes concretos que vieram das respostas:

> MQL do {produto}: {quem é, pelas respostas de perfil}, {corte de dinheiro ou de momento, se houver}, {situação que mais se destaca}. Converte {x}% contra {y}% da média.

Use só o que a pesquisa mostrou. Se uma característica não está nas respostas, ela não entra.

## Formato do `analise-mql-{data}.md`

```
# Análise de MQL: {produto}
Data: {data} | Campanhas: {lista} | Leads que responderam: {n} | Vendas entre eles: {n}
Confiança: {alta | média | baixa}, porque {motivo em uma linha: nº de campanhas, padrão repetido ou não, vendas}

## O MQL
{a frase}

## Os {4} perfis
| Perfil | Quem é (em uma linha) | Conversão | Faixa provável | Fatia da base |
Uma linha por perfil, do A ao último, com as respostas que mais se destacam nele.

## O que mais separa quem compra
As 2 ou 3 perguntas com maior diferença, com a resposta que mais e a que menos converte.

## Combinações que valem atenção
As 3 melhores acima da régua e as promissoras abaixo dela (como pista).

## Criativos
Os criativos que mais trazem Perfil A e os que mais trazem o último perfil, com a porcentagem. Sem UTM: dizer que falta e como resolver.

## Decisões para a próxima campanha
3 a 5 decisões numeradas, cada uma com o número que a sustenta. Exemplos de formato:
1. Escrever criativo e página para {corte do MQL}, com o mesmo corte nos dois.
2. Escalar {criativo}, que traz {x}% de Perfil A contra {y}% da média.
3. Aceitar custo por lead até {valor} na captação, porque o Perfil A converte {x}x a média (conta à vista).
4. Dar ao {último perfil} um funil próprio em vez de tentar convencê-lo no evento.

## A pesquisa de captação
- Manter: perguntas que mais separam (com a diferença).
- Tirar ou trocar: perguntas sem diferença entre as respostas (diferença perto de 1,0x).
- Testar: 1 ou 2 perguntas novas que poderiam separar melhor, tiradas do resumo do produto (momento, faixa de dinheiro ou tempo disponível, tentativa anterior). Opções fechadas, de 3 a 6 faixas.
- Lembretes: pesquisa na página de confirmação da inscrição, com o e-mail já preenchido, responde mais; UTM em todo link de anúncio e página.
```

## Confiança

| Nível | Quando |
|---|---|
| Alta | 3 campanhas ou mais, ordem dos perfis mantida em todas, 100 vendas ou mais entre quem respondeu |
| Média | 2 campanhas, ou ordem mantida só entre o Perfil A e o último, ou de 30 a 99 vendas |
| Baixa | 1 campanha, ou menos de 30 vendas, ou menos de 60% das vendas encontradas entre os leads |
