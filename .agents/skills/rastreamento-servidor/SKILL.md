---
name: rastreamento-servidor
description: >
  Rastreamento de vendas pelo servidor: um robô na Cloudflare (Worker) recebe a venda aprovada da
  Hotmart e manda a compra direto para a Meta pela API de Conversões, sem depender do navegador.
  Guarda a origem de cada venda (sck) e casa a compra com a visita do anúncio. Começa pelos
  pré-requisitos (domínio próprio e conta na Cloudflare), com o custo de cada um, e só monta se o
  aluno quiser seguir. Use quando o aluno pedir rastreamento no servidor, API de Conversões, CAPI,
  "a Meta não conta minhas vendas", "compra em dobro no pixel", trocar GTM ou Stape, ou quando o
  /pagina-pixel ou a conferência com o checkout indicarem esse caminho.
---

# Rastreamento no servidor. A venda aprovada vai direto para a Meta

## O que resolve

Hoje a compra chega à Meta pelo navegador: o pixel dispara na página de obrigado ou no checkout. Isso perde venda (bloqueador de anúncio, navegador do iPhone, pessoa que fecha a aba antes) e conta venda que não existiu (Pix ou boleto gerado e não pago, compra contada duas vezes). Com o robô no servidor:

- a Hotmart avisa o robô quando a venda é **aprovada**, e só então a compra vai para a Meta;
- o robô junta à compra os dados da visita (clique do anúncio, navegador), e a Meta liga a venda ao anúncio certo;
- cada venda fica gravada com a origem (`sck`, padrão em `.claude/rules/rastreio/rastreio-de-vendas.md`);
- a compra sai de **uma fonte só**: o pixel do navegador deixa de disparar Purchase.

## Passo 0. Pré-requisitos (antes de qualquer outra coisa)

Mostrar ao aluno, sem pular nenhum item:

```
Para montar o rastreamento no servidor, você precisa ter 4 coisas. Eu te ajudo a configurar
e a criar cada uma, mas elas precisam ser suas (pedem login, pagamento ou clique no painel).

1. Domínio próprio
   O endereço do seu site, comprado no seu nome. Exemplo: seunegocio.com.br, com a página
   de vendas em seunegocio.com.br/oferta.
   Não serve: endereço emprestado de plataforma (seuprojeto.vercel.app, seuprojeto.lovable.app,
   página da Hotmart) nem anúncio que leva direto ao checkout.
   Custo: .com.br cerca de R$ 40 por ano no Registro.br. .com cerca de US$ 10 a 15 por ano
   (Cloudflare, Hostinger, GoDaddy). Confira o preço na hora da compra.

2. Conta na Cloudflare
   Onde o robô roda. Exemplo: conta em dash.cloudflare.com, com o seunegocio.com.br
   apontado para ela.
   Custo: grátis até 100 mil acessos e 1 mil gravações por dia. Acima disso, plano pago a
   partir de US$ 5 por mês. Eu faço a conta com o seu número de visitas antes de montar.

3. Pixel da Meta e o token da API de Conversões
   Os dois saem do Gerenciador de Eventos. Custo: grátis.

4. Checkout na Hotmart
   É o caminho testado. Kiwify, Eduzz, Monetizze e Stripe dá para montar, mas ainda não
   foram testados.

Além disso, isto precisa rodar no Claude do computador (app do Claude, aba Code). No chat do
navegador ou do celular eu não consigo publicar o robô.

1. Tenho tudo, pode seguir
2. Me falta algo e quero ajuda para conseguir
3. Agora não
```

- **1:** seguir para o Passo 1.
- **2:** perguntar o que falta e guiar, uma etapa por vez, sem fazer nada no lugar do aluno:
  - *Domínio:* ajudar a escolher o nome, mostrar onde comprar e o preço; o aluno compra. Se as páginas já estão na Vercel, ensinar a ligar o domínio ao projeto depois.
  - *Cloudflare:* o aluno cria a conta grátis em dash.cloudflare.com; depois, em "Adicionar um site", coloca o domínio e troca os servidores DNS no lugar onde comprou (Registro.br: "DNS", "Alterar servidores DNS"). A troca leva algumas horas. **Se o domínio tem e-mail** (contato@seunegocio.com.br), conferir antes que os registros de e-mail vão junto, senão o e-mail para.
  - *Pixel e token:* passo a passo do Passo 1, item 4.
  - Quando tudo estiver pronto, voltar a este passo.
- **3:** encerrar. Lembrar que, sem o robô, a compra chega pela integração de pixel da própria plataforma de checkout, e que o `/pagina-pixel` não deve disparar a compra também na página de obrigado (seria contada em dobro).

**Antes de montar, conferir se precisa mesmo.** A Meta e algumas plataformas já oferecem a API de Conversões ligada com poucos cliques para contas elegíveis. Se a do aluno cobre o caso dele (um pixel, checkout na Hotmart, sem necessidade de auditar o que é enviado), dizer isso e deixar a escolha com ele. O robô faz sentido quando o checkout fica em domínio de terceiro, quando há públicos com pixels separados, ou quando o aluno quer ver a origem de cada venda e o registro do que foi enviado.

```
🔍 Próximo passo: montar o rastreamento no servidor (6 passos). Tempo estimado: 15 a 25 minutos.
```

## Como conduzir (vale para a tarefa inteira)

- **Eu executo tudo o que dá para executar:** criar a pasta, rodar o `wrangler`, criar o banco, publicar, testar, ler o registro. Só paro quando a ação depende de login, senha ou clique em painel de terceiro. Aí digo o que fazer em passos numerados, com o caminho de menu exato, e espero a resposta. Se não achar o botão, pedir um print e guiar por ele.
- **Nunca pedir ao aluno para rodar comando no terminal.** Comando é meu.
- **Segredo só no `.env` e no secret do Worker.** Token da Meta e chave da Hotmart nunca entram em arquivo do robô, em comando exibido ou no chat. Para gravar no Worker, ler do `.env` na própria chamada: `grep "^META_PIXEL_CAPI_TOKEN=" .env | cut -d= -f2- | npx wrangler secret put META_CAPI_TOKEN` (o valor não aparece). Valor colado pelo aluno vai para o `.env` pelo padrão de duas chamadas do CLAUDE.md ("LEITURA SEGURA DO .env", item 4), e eu confirmo só com "salvo".
- **Nunca dizer que funciona sem ter lido a resposta real** da Meta ou o registro do robô. Se não testei, digo que não testei.
- **O robô mora fora do repositório:** em `meus-produtos/_rastreamento/{dominio}/` (a pasta `meus-produtos/` não vai para o git).
- Uma pergunta por vez, com opções numeradas.

## Passo 1. Diagnóstico

```
⏳ Passo 1/6: entender o seu site e o seu checkout.
```

Perguntar, uma por vez: (1) qual o domínio; (2) se ele já está na Cloudflare com o proxy ligado (nuvem laranja no DNS); (3) qual a plataforma de checkout; (4) onde as páginas moram (Vercel, Cloudflare Pages, WordPress, Hotmart Pages, Lovable, outro); (5) se hoje existe GTM, GTM no servidor ou Stape, e quais ids; (6) quantas visitas por dia o site recebe, mais ou menos; (7) se vende para um público só ou para públicos com pixels separados (ex: profissional e consumidor final); (8) se vende assinatura ou cobrança recorrente.

Com as respostas, mostrar o plano em no máximo 15 linhas e pedir o ok. Se o domínio não passa pela Cloudflare, explicar em 3 linhas o caminho alternativo (uma linha de script colada no cabeçalho das páginas, em vez do robô colocar sozinho) e seguir por ele.

**Conta de custo, antes de montar:** com as visitas por dia, estimar gravações e acessos por dia (o robô grava só em momento de valor, ver Passo 3) e dizer em uma linha se cabe no plano grátis ou se vai precisar do plano de US$ 5 por mês. A decisão é do aluno.

## Passo 2. Infraestrutura

```
⏳ Passo 2/6: preparar a conta da Cloudflare e guardar as chaves.
```

1. Conferir o `wrangler` (usar `npx wrangler` se não estiver instalado).
2. Rodar o login da Cloudflare e pedir ao aluno para aprovar no navegador. Esperar a confirmação.
3. Criar o projeto em `meus-produtos/_rastreamento/{dominio}/`: Worker simples em JavaScript, sem framework.
4. Criar o espaço de chaves `TRACKING_LOG` (KV) e o banco `vendas` (D1). Se já existir um com o mesmo nome na conta, perguntar antes de reaproveitar.
5. Pixel ID e token da API de Conversões. Conferir no `.env` sem mostrar valor (`grep -q "^META_PIXEL_ID=." .env`, `grep -q "^META_PIXEL_CAPI_TOKEN=." .env`). Se faltar, passo a passo: Gerenciador de Eventos, abrir o pixel, copiar o ID (fica embaixo do nome dele); no mesmo pixel, Configurações, descer até "Gerar token de acesso", copiar na hora. Se o botão não aparecer, falta permissão no negócio. Mais de um pixel: pedir cada um e perguntar quais produtos vão em qual pixel.
6. Chave do webhook da Hotmart (hottok): no painel da Hotmart, na área de webhook, copiar o token de verificação. Gravar no `.env` como `HOTMART_HOTTOK`.
7. Gravar os segredos no Worker lendo do `.env` (padrão de "Como conduzir").

## Passo 3. O robô

```
⏳ Passo 3/6: escrever e publicar o robô.
```

**Modo teste desde o começo:** o robô só envia para a Meta com o código de teste do Gerenciador de Eventos ligado, até o aluno dizer "pode ligar em produção". Antes de criar a rota, listar as rotas que já existem no domínio e avisar se alguma já cobre ele (rota com `*` pega subdomínio novo e rouba o tráfego). Antes de escrever o envio, consultar a versão estável atual da Graph API (não copiar número de versão de exemplo antigo) e dizer ao aluno qual foi usada.

**Rotas:**
- `GET /t/tracker.js`: o script das páginas, servido pelo próprio domínio (bloqueador de anúncio não derruba). Cache de no máximo 5 minutos.
- `POST /t/event`: recebe a visita (PageView, ViewContent, InitiateCheckout) e guarda a sessão.
- `POST /t/checkout`: recebe o webhook de compra aprovada e manda a compra para a Meta.
- `GET /t/health`: diz se está tudo bem, se está em teste ou em produção, quantas vendas foram bloqueadas nos últimos 7 dias por produto fora do mapa de pixel e quantas saíram sem a visita encontrada.

**Regras da compra (cada uma já quebrou em implantação real; nenhuma é opcional):**
- **Autenticar o webhook:** comparar o token que a Hotmart manda (webhook versão 2.0.0, cabeçalho `X-HOTMART-HOTTOK`; conferir na documentação atual) com o segredo; não bateu, devolver 401.
- **Só compra aprovada vira Purchase** (na Hotmart, `PURCHASE_APPROVED`). Boleto ou Pix gerado, pagamento pendente, reembolso, chargeback, cancelamento e disputa não enviam nada.
- **Sem duplicidade:** gravar a chave da transação no KV por 24 horas antes de processar e ignorar se já existir (a Hotmart reenvia quando demora). Se a Meta não confirmar, ou se a venda for bloqueada, apagar a chave para o reenvio tentar de novo.
- **Dados pessoais com hash SHA-256,** normalizados antes: e-mail, telefone (55 + DDD + número; a Hotmart manda o DDD separado e sem o 55), nome, sobrenome, cidade e estado (minúsculas, sem acento, estado com 2 letras), CEP e CPF (só dígitos, **CEP mantém o zero da frente**). CPF vai em `external_id`.
- `event_id` sempre `purchase_{id da transação}`; `action_source` = `website`; `event_time` = hora da aprovação, não do envio.
- A compra leva `value`, `currency`, `content_ids` (id do produto), `content_name` e `order_id`.
- `event_source_url` é uma página real do domínio principal (a última visitada ou a de obrigado), nunca inventada.
- **Sem pixel padrão de socorro:** produto fora do mapa de pixel é bloqueado e registrado.
- Sucesso só com `events_received: 1` na resposta da Meta; qualquer outra resposta vai inteira para o registro.
- Compra aprovada há mais de 7 dias: a Meta recusa. Não enviar, gravar a venda com a origem, registrar "antiga demais" e responder 200 para a Hotmart parar de reenviar.
- Assinatura: perguntar se a compra sai só na primeira cobrança ou em toda renovação, explicando que toda renovação infla o retorno aparente da campanha de aquisição.

**O script das páginas (`tracker.js`):**
- Cookies no domínio raiz (`.seunegocio.com.br`), para valer com e sem www.
- Ler `_fbc` e `_fbp`. Se o endereço trouxer `fbclid` e não houver `_fbc` (ou ele for de outro clique), montar `fb.1.{tempo}.{fbclid}` e gravar. Sem pixel no navegador e sem `_fbp`, gerar um.
- Guardar as UTMs e o `sck` em cookie, para sobreviver à navegação.
- Criar um identificador de sessão e mandar para `/t/event` com fbc, fbp e o endereço. O robô completa com IP e navegador pela própria requisição.
- No clique para o checkout: mandar InitiateCheckout para `/t/event` e acrescentar ao link o identificador de sessão no `xcod` (volta no webhook em `data.purchase.origin.xcod`) e a origem no `sck` (volta em `data.purchase.origin.sck`), no formato da regra de rastreio, trocando `|` por `-` dentro de cada nome. Nunca `src`. Sem origem guardada, não acrescentar nada. Se um link já tem `sck` fixo, avisar antes de trocar. Botão que monta o link por código também precisa repassar.
- **Este script substitui o trecho da seção 3 da regra de rastreio:** não instalar os dois na mesma página.
- **Nunca disparar Purchase pelo navegador.** A compra sai só do servidor.

**Gravar no KV com economia** (o plano grátis tem só 1 mil gravações por dia e, quando estoura, falha calado): gravar só na primeira visita com `fbclid`, na identificação por e-mail em formulário e no clique para o checkout; cookie de controle para não regravar a mesma sessão em 24 horas; sessão válida por 30 dias. Rota sem robô para pastas só de arquivos (imagens, `/assets/`). Ligar o "fail open" da rota (se o limite estourar, a página abre sem o robô). **Cada publicação pelo wrangler desliga essa opção:** conferir e religar depois de toda publicação.

**Colocar o script nas páginas:** domínio na Cloudflare, o robô coloca sozinho em toda página (HTMLRewriter, antes do fim do `<head>`). Fora da Cloudflare: projeto de código (Vercel, Cloudflare Pages) eu coloco e publico; Hotmart Pages, na engrenagem da página, Scripts, área Head; WordPress e outros, entregar a linha pronta e dizer onde colar.

**Achar a visita na hora da compra:** procurar a sessão primeiro pelo `xcod`, depois pelo e-mail. Não achou: enviar a compra assim mesmo, com e-mail, telefone e nome, e registrar "visita não encontrada".

**Banco de vendas (D1):** uma linha por venda aprovada, com o id da transação como chave (reenvio não duplica): data da aprovação, produto, valor, a origem que a Hotmart devolveu, se a Meta aceitou, se casou com a visita e quais dados chegaram (e-mail, telefone, clique, navegador, IP: só sim ou não, nunca o valor). Sem dado pessoal. Venda sem origem entra como "sem origem", nunca com origem inventada.

Publicar e criar as rotas. Depois, baixar o `tracker.js` servido e conferir que não tem erro de sintaxe (um caractere errado para tudo).

## Passo 4. Ligar a Hotmart

```
⏳ Passo 4/6: ligar a Hotmart ao robô.
```

Entregar a URL exata (`https://{dominio}/t/checkout`) e o passo a passo para cadastrar o webhook na Hotmart, marcando o evento de **compra aprovada** (não o de compra completa). Um endereço só para todos os eventos: dois endereços recebendo a mesma compra é a causa mais comum de venda em dobro. Esperar o aluno confirmar.

## Passo 5. Testar sem gastar dinheiro

```
⏳ Passo 5/6: testar o robô com vendas fictícias.
```

1. Chamar `/t/health` e mostrar a resposta. Abrir uma página e confirmar que o `tracker.js` carrega e que o `/t/event` responde.
2. Pedir o código de teste: Gerenciador de Eventos, o pixel, aba "Eventos de teste", canal Site, parte do servidor (formato `TEST12345`). Ligar no modo teste.
3. Antes do primeiro envio, avisar no chat o que vai sair (venda fictícia, com código de teste, sem entrar no pixel de verdade) e esperar o "sim".
4. Simular a venda aprovada com dados fictícios e a chave certa. Mostrar no registro: autenticou, reconheceu como aprovada, não duplicou, fez o hash e a resposta da Meta.
5. Repetir com o mesmo id de transação: tem de ser ignorado.
6. Repetir com a chave errada: tem de dar 401.
7. Simular uma venda com origem e outra sem; mostrar as duas linhas no banco ("sem origem" na segunda) e apagar as duas.
8. Pedir ao aluno para conferir na aba de teste que a compra apareceu, com os dados casados listados.
9. **Ligar em produção** só quando o aluno disser "pode ligar em produção": antes, o bloco de confirmação 🛡️ do CLAUDE.md (a partir daqui, toda venda aprovada vai para o pixel real). Tirar o código de teste, publicar, religar o "fail open" e mostrar o `/t/health` dizendo "produção". Sem isso, as primeiras vendas reais caem na aba de teste.
10. **Uma fonte só:** conferir que nenhuma outra coisa manda Purchase (pixel configurado no produto da Hotmart, página de obrigado com Purchase, GTM, Stape, ferramenta de UTM). Dizer qual desligar e onde, e pedir que seja hoje: os dois juntos contam a venda em dobro.
11. Dizer o que olhar depois das primeiras vendas reais: a compra chegando por API de Conversões no Gerenciador de Eventos e a nota de qualidade de correspondência. Abaixo de 6, faltou clique, navegador, telefone ou CPF: pedir o print, comparar com o registro e corrigir.

**Pronto só com evidência na tela:** `/t/health` ok; venda simulada com `events_received: 1`; repetida ignorada; chave errada com 401; compra na aba de teste com os dados casados; `/t/health` em produção; nota de qualidade de 6 ou mais depois de algumas compras reais (este último fica combinado para conferir depois).

## Passo 6. Entrega

```
⏳ Passo 6/6: registrar como tudo funciona.
```

Escrever `meus-produtos/_rastreamento/{dominio}/COMO-FUNCIONA.md` para quem não acompanhou: rotas e o que cada uma faz, como publicar de novo (e religar o "fail open"), como ver o registro ao vivo, como colocar um produto novo no mapa de pixel, o consumo estimado e o limite do plano, os erros conhecidos (tabela abaixo) e como desfazer tudo em 3 linhas. Iniciar um git **na pasta do robô** e fazer um commit, para dar para voltar atrás. Registrar o domínio e a data em `meus-produtos/rastreamento-servidor.md`.

```
✅ Concluído: rastreamento no servidor ligado em {dominio}. Caminho: meus-produtos/_rastreamento/{dominio}/COMO-FUNCIONA.md.
```

Próximos passos: anúncios novos já saem com o `sck` (`/trafego-criar-campanha`); depois de uma semana, conferir as vendas da Meta contra as da Hotmart (`/trafego-otimizar` faz isso antes de pausar ou escalar).

## Limpeza (só quando o aluno pedir, depois de validado)

Tira GTM, GTM no servidor e Stape que sobraram no site. Antes, perguntar se eles mandam dados para outras plataformas (Google Ads, Analytics, TikTok): se mandam, desligar só o que manda compra para a Meta. Pausar antes de apagar; apagar só depois de uma semana com as vendas chegando certas.

1. Baixar o HTML da home e de mais 3 páginas e procurar `googletagmanager.com`, `GTM-`, o subdomínio da Stape, `gtag` e `fbevents.js` duas vezes. Mostrar o que achou e onde.
2. Descobrir por onde cada script entra (WordPress: plugin, cabeçalho do tema, construtor de páginas; site de código: HTML ou modelo).
3. O que eu consigo tirar (arquivo, repositório), mostrar a mudança antes de aplicar. O que exige painel, passo a passo e esperar.
4. Limpar o cache do site e da Cloudflare; testar em aba anônima.
5. Validar: no código da página **não** aparece GTM nem Stape e **aparece** `/t/tracker.js`; o clique no checkout gera InitiateCheckout para `/t/event`; cada venda aprovada continua chegando como Purchase por API de Conversões. Comparar com as vendas aprovadas da Hotmart, não com o volume de antes: se o antigo mandava em dobro, o volume cai, e isso é o certo. Faltou venda: parar e investigar.
6. Só depois dos 5 itens, avisar que dá para cancelar a ferramenta paga.

## Custo, em resumo

| Item | Custo |
|---|---|
| Domínio próprio | .com.br cerca de R$ 40 por ano; .com cerca de US$ 10 a 15 por ano |
| Cloudflare (Workers, KV e D1) | grátis até 100 mil acessos, 100 mil leituras e 1 mil gravações por dia; acima, a partir de US$ 5 por mês |
| Pixel e API de Conversões da Meta | grátis |
| Ferramenta de rastreamento (GTM no servidor, Stape) | deixa de ser necessária |

## Sintomas conhecidos

| Sintoma | Causa mais comum |
|---|---|
| Compras em dobro na Meta | Página de obrigado ou pixel da Hotmart também mandando a compra |
| Nota de qualidade parada perto de 6 | A compra chega sem os dados da visita: ler o registro do robô |
| Venda de um produto não aparece na Meta | Produto novo fora do mapa de pixel (`/t/health` mostra os bloqueios) |
| Nada mudou depois de uma mudança | O `tracker.js` quebrou ou a página mostra a versão antiga: refazer o teste, abrir com `?cb=123` |
| Venda aparece no robô e não na Meta | Código de teste ficou ligado ou a venda tem mais de 7 dias: ler o `/t/health` |

Erro fora da tabela: pedir o print, ler o registro do robô e corrigir.

## Regras

- Nunca seguir sem os 4 pré-requisitos do Passo 0. Sem domínio próprio, o caminho é a integração de pixel da própria plataforma de checkout.
- Hotmart é o único caminho testado. Kiwify, Eduzz, Monetizze, Stripe e páginas no Lovable: montar só avisando "não testado" e conferindo a documentação atual de cada uma (nome do evento de aprovação, cabeçalho da chave, onde voltam o identificador de sessão e a origem).
- Segredo nunca em arquivo, comando exibido ou chat.
- Compra só pelo servidor; o navegador nunca dispara Purchase.
- Ligar em produção e qualquer mudança no que vai para o pixel real passam pelo bloco 🛡️ e pelo "sim" do aluno.
