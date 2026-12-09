# Formato dos dados. Apresentação que fecha e diagnóstico da sessão

Referência do `/fluxo-copia-e-cola-2026:apresentacao-que-fecha`. Os dois modelos HTML ficam em `modelo/`, nesta pasta, e recebem os dados numa única linha do script. Nada mais no arquivo é alterado.

Regras comuns aos dois:

- Chaves sem acento, exatamente as listadas abaixo. Valores em dinheiro são números, sem "R$". Texto sem informação fica vazio e número sem informação fica 0.
- O JSON entra em uma linha só.
- Os totais não entram: as páginas calculam sozinhas.
- Nada inventado: número, depoimento, resultado, garantia e condição só entram se o aluno informou ou confirmou.

---

## 1. A apresentação (`modelo/apresentacao-que-fecha.html`)

Na cópia, troque a linha `var DADOS_INICIAIS = null;` inteira por `var DADOS_INICIAIS = { ... };`.

```json
{
  "versao": 1,
  "exemplo": false,
  "marca": { "negocio": "", "produto": "", "apresentador": "", "cor1": "#1fb6a6", "cor2": "#f2b84b", "tema": "escuro" },
  "cliente": { "nome": "" },
  "acordo": { "titulo": "Acordo de Sinceridade", "apoio": "" },
  "numero": { "chamada": "Quero te mostrar um número.", "rotulo": "", "valor": "", "frase": "", "fonte": "" },
  "depoimentos": [
    { "foto": "", "nome": "", "cidade": "", "frase": "" },
    { "foto": "", "nome": "", "cidade": "", "frase": "" },
    { "foto": "", "nome": "", "cidade": "", "frase": "" }
  ],
  "solucao": { "formato": "", "metodo": "", "resultado": "" },
  "jornada": [
    { "nome": "", "descricao": "" },
    { "nome": "", "descricao": "" },
    { "nome": "", "descricao": "" }
  ],
  "entrega": { "entrego": ["", "", ""], "como": ["", "", ""], "ganha": ["", "", ""] },
  "perguntas": { "p1": "O que mais fez sentido para você?", "p2": "O que falta para você começar?" },
  "custo": { "frase": "", "mensal": 0 },
  "garantia": { "dias": 0, "itens": ["", "", ""] },
  "investimento": { "pergunta": "Quanto você está disposto a investir?", "sinal": 0, "parcelas": 0, "valor_parcela": 0 },
  "pacto": { "titulo": "Nosso pacto", "frase": "" },
  "condicao": { "sinal": 0, "parcelas": 0, "valor_parcela": 0, "validade": "o final desta chamada de vídeo" },
  "fecho": { "frase": "", "assinatura": "" }
}
```

Regras do formato:

- `tema` é "escuro" ou "claro". As cores são em `#rrggbb`.
- `depoimentos` tem sempre 3 posições. Posição vazia não vira slide. `foto` fica vazio: a foto entra pela sala de comando.
- `jornada` tem de 3 a 6 itens.
- `numero.valor` é texto livre ("91%", "7 em 10").
- Os textos que já vêm preenchidos (título do acordo, chamada do número, primeira pergunta, pergunta do investimento, título do pacto e validade da condição) ficam como estão, salvo pedido do aluno.

O que vai em cada campo:

| Campo | O que é | Tamanho |
|---|---|---|
| `marca.negocio` | Nome do negócio (ou o nome do aluno). Vira o rodapé das telas | curto |
| `marca.produto` | Nome do produto ou serviço vendido na chamada | curto |
| `marca.apresentador` | Quem apresenta | curto |
| `cliente.nome` | Nome do cliente da chamada. Base: vazio. Por cliente: preenchido | curto |
| `acordo.apoio` | A frase do acordo, abaixo do título | 1 frase, até 20 palavras |
| `numero.rotulo` | Linha pequena ACIMA do número: de quem ele fala | até 6 palavras |
| `numero.valor` | O número grande | até 8 caracteres |
| `numero.frase` | Linha ABAIXO do número: o que ele significa | 1 frase |
| `numero.fonte` | De onde o número vem | curto |
| `depoimentos[].frase` | Antes, resultado e número ou prazo, nas palavras da pessoa | até 35 palavras |
| `solucao.formato`, `.metodo`, `.resultado` | Como funciona, o método e aonde a pessoa chega | até 20 palavras cada |
| `jornada[].nome` / `.descricao` | Nome curto da etapa / o que acontece nela | 4 palavras / até 15 palavras |
| `entrega.entrego`, `.como`, `.ganha` | 3 itens cada | até 8 palavras cada |
| `perguntas.p2` | "O que falta para você começar" adaptada ao produto | 1 frase |
| `custo.frase` | A frase acima do valor do custo. Não repete o número | 1 frase, até 20 palavras |
| `custo.mensal` | Quanto custa por mês continuar como está. O ano é calculado | número |
| `garantia.itens` | Até três linhas do que a garantia cobre | até 8 palavras cada |
| `pacto.frase` | O compromisso dos dois lados | 1 frase, até 20 palavras |
| `fecho.frase` | A última frase da apresentação | 1 frase, até 20 palavras |
| `fecho.assinatura` | O nome de quem apresenta | curto |

O que não aparece quando fica vazio (avise o aluno de cada item, antes de entregar):

- Depoimento vazio não vira tela. Sem nenhum depoimento, a parte "Quem já fez a virada" some.
- `marca.negocio` vazio tira o rodapé de todas as telas.
- `garantia.dias` em 0 tira a tela da garantia. Com dias e sem itens, aparece só o selo dos dias.
- `investimento.sinal` em 0 esconde a linha do sinal. Com `parcelas` ou `valor_parcela` em 0, a tela do investimento some.
- `condicao` com valores em 0 tira a tela da condição para fechar na chamada.
- `cliente.nome` vazio só tira a linha "Preparado para" da capa.
- `numero.valor` vazio tira a tela do número. Valor sem fonte não entra: deixe o valor vazio.
- `custo.mensal` em 0 mostra só a frase do custo. Sem frase e sem valor, a tela some.
- Item de `entrega` vazio não aparece na lista.

A ordem das telas é fixa: acordo, capa, chamada do número, número, depoimentos, solução, jornada, entrega, as duas perguntas, custo, pergunta do investimento, garantia, investimento, pacto, condição e fecho.

O exemplo neutro de tamanho e de estrutura está em `exemplo-preenchido.json`, nesta pasta. Os textos entre colchetes mostram o que vai em cada campo: nunca copie o exemplo.

---

## 2. O diagnóstico da sessão (`modelo/diagnostico-da-sessao.html`)

Na cópia, troque a linha `var DIAGNOSTICO = null;` inteira por `var DIAGNOSTICO = { ... };`. A folha calcula as porcentagens, a soma dos canais, a margem de contribuição, o resultado operacional e o resultado financeiro de cada cenário, e encolhe o conteúdo para caber em uma folha A4.

### Cliente empresa (`"tipo": "empresa"`)

```json
{
  "versao": 1,
  "tipo": "empresa",
  "marca": { "negocio": "", "subtitulo": "", "apresentador": "", "cargo": "", "contato": "", "frase": "", "cor1": "#1f3a5f", "cor2": "#e0a13a" },
  "cliente": { "nome": "", "negocio": "", "cidade": "", "data": "", "detalhe": "" },
  "destaques": [
    { "rotulo": "Faturamento médio mensal", "valor": 0 },
    { "rotulo": "Resultado médio mensal", "valor": 0 }
  ],
  "canais": { "titulo": "Canais de venda", "base": 0, "itens": [ { "nome": "", "percentual": 0 } ] },
  "dre": {
    "titulo": "Mini DRE em três cenários",
    "cenarios": ["Relatado", "Com os custos reais", "Com o método"],
    "receita": { "nome": "Faturamento bruto", "valores": [0, 0, 0] },
    "deducoes": [
      { "nome": "Impostos", "valores": [0, 0, 0] },
      { "nome": "Taxas de cartão e plataformas", "valores": [0, 0, 0] },
      { "nome": "Custo direto", "valores": [0, 0, 0] }
    ],
    "despesas": [
      { "nome": "Despesas gerais", "valores": [0, 0, 0] },
      { "nome": "Mão de obra", "valores": [0, 0, 0] },
      { "nome": "Marketing", "valores": [0, 0, 0] },
      { "nome": "Pró-labore", "valores": [0, 0, 0] }
    ],
    "financeiro": [ { "nome": "Empréstimos e dívidas", "valores": [0, 0, 0] } ],
    "nota": "Os cenários 2 e 3 são projeções feitas na sessão, a partir dos números informados."
  },
  "acoes": [
    { "titulo": "", "linha": "" },
    { "titulo": "", "linha": "" },
    { "titulo": "", "linha": "" }
  ]
}
```

- `destaques`: até 2 cartões. `valor` número vira reais; texto aparece como está.
- `canais.base`: o faturamento mensal. A folha calcula o valor de cada canal pelo percentual. Os percentuais somam 100.
- `dre.cenarios`: sempre 3, nesta lógica: (1) o que o cliente relatou; (2) o mesmo negócio com os custos que ficaram de fora (imposto do regime, pró-labore, taxas); (3) a meta com o método do aluno. O nome do terceiro pode levar a marca do Quadro (ex.: "Cenário {Quadro em 2 ou 3 palavras}").
- Linhas do DRE: os nomes se adaptam ao nicho ("Custo direto" vira "CMV" num comércio, "Custo do serviço" numa agência). Linha que não existe no negócio sai da lista. Linha que o cliente não informou fica fora do cenário 1 e vira pergunta, nunca número inventado.
- `dre.financeiro` é opcional: vazio, a linha "Resultado financeiro" some.
- `acoes`: 3 itens. Título de até 7 palavras e uma linha de até 15 palavras. A terceira é a ponte para a proposta e aparece destacada.
- `marca.contato`: site, e-mail ou telefone profissional que o aluno informou, um por linha (`\n`). Vazio se ele não quiser.

### Cliente pessoa (`"tipo": "pessoa"`)

Para quem vende a pessoas (saúde, carreira, relacionamento, estudos), o DRE dá lugar a indicadores do Quadro. Troque `canais` por `contexto` e `dre` por `indicadores`:

```json
{
  "tipo": "pessoa",
  "destaques": [ { "rotulo": "{indicador principal hoje}", "valor": "" }, { "rotulo": "{segundo indicador}", "valor": "" } ],
  "contexto": { "titulo": "O que você contou", "itens": [ { "rotulo": "", "valor": "" } ] },
  "indicadores": {
    "titulo": "Três cenários",
    "cenarios": ["Hoje", "Daqui a 12 meses, sem mudar", "Com o método"],
    "linhas": [ { "nome": "", "valores": ["", "", ""], "destaque": false } ],
    "nota": "Os cenários 2 e 3 são projeções feitas na sessão, a partir do que você contou."
  },
  "acoes": [ { "titulo": "", "linha": "" }, { "titulo": "", "linha": "" }, { "titulo": "", "linha": "" } ]
}
```

- `indicadores.linhas`: de 3 a 6 indicadores ligados ao Quadro (dinheiro, tempo, peso, horas, nota, número de clientes). Valor número vira reais; texto aparece como está ("12 horas", "3 vezes por semana"). `destaque: true` pinta a linha principal.
- O resto (`marca`, `cliente`, `acoes`) segue o formato de empresa. `cliente.negocio` fica vazio.
