# Como exportar as três planilhas

A análise precisa de três bases por campanha (lançamento, pico de vendas, aula com carrinho). O ideal são **3 campanhas ou mais**: um pico sozinho pode ter sazonalidade (data, concorrência, oferta diferente) e enganar.

| Base | O que é | Obrigatória? |
|---|---|---|
| Pesquisa | As respostas da pesquisa de captação, uma linha por lead, com o e-mail | Sim |
| Vendas | As vendas do carrinho daquela campanha, exportadas da plataforma | Sim |
| Leads | A lista de todos os inscritos, com as UTMs | Recomendada |

Sem a lista de leads, a análise funciona, mas fica sem duas coisas: a conversão de quem não respondeu a pesquisa (que entra na previsão) e os criativos que trazem cada perfil (quando a UTM não está na própria pesquisa).

## Onde salvar

Dentro de `meus-produtos/{ativo}/entregas/trafego/mql/dados/`, uma pasta por campanha (o Severino cria as pastas). Dentro de cada uma, o nome do arquivo começa com a palavra que diz o que ele é:

```
dados/
  1-marco/
    pesquisa.csv
    leads.csv
    vendas.xlsx
  2-junho/
    ...
```

Vale CSV ou Excel (.xlsx). Excel antigo (.xls) precisa ser salvo de novo como .xlsx ou CSV. O Severino não abre esses arquivos: quem lê é o script, que só devolve contagens.

## Pesquisa

- **Google Forms:** na aba Respostas, abra a planilha ligada ao formulário e baixe em CSV, ou use "Fazer download das respostas (.csv)".
- **Typeform, Respondi, Tally, Inlead e outras:** a tela de respostas tem a opção de exportar em CSV ou Excel.
- **Pesquisa embutida na página de confirmação:** exporte da ferramenta onde as respostas ficam guardadas.

Precisa ter a coluna de e-mail (ou de telefone). Perguntas de múltipla escolha entram na análise; perguntas abertas (texto livre) ficam de fora sozinhas.

## Leads

Exporte da ferramenta de e-mail ou de captura (ActiveCampaign, RD Station, Mailchimp, a própria página) a lista de inscritos daquela campanha, com e-mail, telefone e os campos de UTM (`utm_source`, `utm_campaign`, `utm_content`) ou o `sck`. Se a ferramenta não guarda a UTM, a análise segue sem a parte dos criativos.

## Vendas

- **Hotmart ou Kiwify:** no relatório de vendas, filtre o **período do carrinho daquela campanha** e o produto vendido, e exporte em CSV ou Excel. Deixe vir a coluna de status: o script conta só as vendas aprovadas ou completas (reembolso, cancelamento e boleto não pago ficam de fora).
- Uma exportação por campanha. Uma planilha só com o ano inteiro faria quem comprou em setembro contar como venda da campanha de março.
- Se a exportação tiver outros produtos (order bump, outro curso vendido no mesmo período), o Severino filtra pelo nome do produto.

## Por que o e-mail às vezes não bate

Muita gente se inscreve com um e-mail secundário e compra com o principal. Por isso o script casa as bases pelo e-mail (sem diferença de maiúsculas e espaços) e, quando não acha, pelo telefone. Se menos de 60% das vendas forem encontradas entre os leads, a análise avisa: vale exportar de novo com a coluna de telefone nas três bases.
