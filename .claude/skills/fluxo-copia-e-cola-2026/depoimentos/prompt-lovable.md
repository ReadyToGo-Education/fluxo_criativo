# Mensagem para o Lovable (modelo)

Preencha os colchetes com o que foi aprovado nos passos 2 e 3 e envie pelo conector, numa mensagem só. Mande **só o bloco da plataforma do aluno** no item 8 (8H para Hotmart, 8K para Kiwify) e apague o outro. O app tem um formulário, um presente e um prazo de garantia por produto; as perguntas são as mesmas para todos, com o nome do produto no lugar de [produto].

**Visual:** se o produto tiver design system (`meus-produtos/{ativo}/design-system.md`, regra `.claude/rules/design/design-system-do-produto.md`), troque [visual] por "cores {cores} e fonte {fonte}". Sem design system, troque por "fundo claro, texto escuro, um destaque em verde".

---

Crie um aplicativo com banco de dados, em português do Brasil com acentos, visual simples, uma coluna, [visual], que funcione bem no celular. Em nenhuma tela pública use as palavras reembolso, garantia ou devolução, nem ponto de exclamação. Ele tem um formulário de feedback e um presente por produto vendido na [Hotmart | Kiwify].

**1. Tabela `formularios`:** produto_id (id do produto na plataforma), nome, slug (único, a partir do nome, sem acento), presente (link), dias_garantia (número inteiro de 7 a 30, padrão 7), ativo (verdadeiro ou falso), primeira_sincronizacao_em.

**2. Tabela `compradores`:** e-mail, nome (vem da plataforma), produto_id, data da compra, produto (nome), situação (`ativa` ou `cancelada`), `teste` (verdadeiro ou falso) e `lembrete_enviado_em` (vazia até o lembrete sair). Chave única: e-mail sem diferenciar maiúsculas + produto_id.

**3. Tabela `respostas`:** todos os campos do formulário, nome (copiado pelo servidor do comprador encontrado; vazio se não achar), produto_id, data e hora do envio, data e hora em que a caixa de autorização foi marcada e `teste` (verdadeiro quando o e-mail estiver marcado como teste em `compradores` para aquele produto).

**4. Tabela `configuracao`** com chave e valor, criada já com: `skill` = `depoimentos`, `plataforma` = `[hotmart | kiwify]`, `endereco_formulario` = vazio, `produtos_plataforma` = vazio, `sincronizacao_ultima` = vazio, `sincronizacao_status` = vazio.

Todas as tabelas: leitura e gravação só para a administradora logada. O formulário público grava e lê pelo servidor.

**5. Formulário público em /feedback/{slug}.** Campos, nesta ordem: [colar as perguntas aprovadas, com o tipo de cada uma e com [produto] onde entra o nome do produto]. Não pergunte o nome: ele vem da plataforma. Todas as perguntas são obrigatórias (em escolha com "Outro", o campo de texto também): ao enviar com algo vazio, não envia, mostra "Responda esta pergunta." abaixo da pergunta vazia e rola até a primeira; o servidor também recusa resposta com campo vazio. E-mail validado. Logo acima do botão de enviar, uma caixa de seleção única, opcional e desmarcada ao abrir, com este texto: [colar o texto da caixa]. Nada abaixo da caixa. O botão de enviar funciona com a caixa marcada ou desmarcada, e o presente não depende dela. Não escreva em lugar nenhum que a autorização tem relação com o presente. /feedback sem slug: com um formulário ativo só, redireciona para ele; com mais, lista os ativos. Formulário desligado mostra só "Este formulário não está disponível."

**6. Tela de agradecimento.** Título "Obrigado pelas suas respostas." Procure o comprador pelo e-mail (sem diferenciar maiúsculas) E pelo produto_id daquele formulário. Seja N o `dias_garantia` daquele formulário. Situação `ativa` com N dias completos ou mais desde a compra: mostre o botão "Acessar meu presente" com o `presente` daquele formulário. O link nunca fica escrito no código da página: a função de servidor que grava a resposta é quem o devolve, e só nesse caso. Menos de N dias: "Seu presente abre em [data da compra + N dias, dia/mês/ano]. Volte aqui nesse dia com o mesmo e-mail." Situação `cancelada`: só agradeça. E-mail não encontrado: "Não achamos uma compra com este e-mail. Se você comprou nos últimos dias, o presente abre em [N] dias depois da compra: volte a partir desse dia. Se já passou disso, confira se usou o mesmo e-mail da compra."

**7. Painel /admin, protegido por login.** A primeira conta criada vira a administradora; as seguintes não veem nada.
(a) "Formulários por produto": um cartão por produto da plataforma (lista de `produtos_plataforma`, carregada sozinha ao abrir se estiver vazia), com nome e chave liga/desliga. Ligar cria ou ativa a linha em `formularios` e já sincroniza aquele produto na hora, mostrando "Sincronizando..." no cartão. Desligar só marca ativo = falso, sem apagar nada. No cartão ligado: número de compradores daquele produto (sem teste), última sincronização, "Link do formulário (coloque dentro do produto)" com o endereço /feedback/{slug} e botão "Copiar"; "Prazo de garantia (dias)" com campo numérico de 7 a 30 e botão "Salvar", com a nota "O presente abre no dia seguinte ao fim deste prazo."; e "Link do presente" com campo e botão "Salvar" (só endereço que comece com https://), com a nota: "Só aparece para quem respondeu com a compra ativa depois do prazo acima. Para um arquivo, suba no Google Drive com acesso \"qualquer pessoa com o link\"."
(b) Abaixo dos cartões, o botão "Sincronizar agora" e a frase "Força uma leitura fora de hora de todos os produtos ligados."
(c) "Cadastrar comprador de teste": produto (só os ligados), nome, e-mail e data da compra, todos obrigatórios; quem entra por ali já fica com `teste` verdadeiro.
(d) "Respostas": filtro de produto ("Todos os produtos" ou um), filtros de nota (Todas, Nota 1 a 5), "Esconder testes"; cada resposta mostra nome, e-mail, produto e nota.
Não crie envio de planilha nem webhook.

**8H. Sincronização com a Hotmart.** Guarde três segredos que eu vou colar: HOTMART_CLIENT_ID, HOTMART_CLIENT_SECRET e HOTMART_BASIC (só o código, sem a palavra "Basic"; se vier com ela, retire antes de usar). Nunca exponha os valores. Uma função de servidor que:
(a) pega o token em POST https://api-sec-vlc.hotmart.com/security/oauth/token?grant_type=client_credentials&client_id={HOTMART_CLIENT_ID}&client_secret={HOTMART_CLIENT_SECRET}, com o header Authorization: Basic {HOTMART_BASIC};
(b) lista os produtos em GET https://developers.hotmart.com/products/api/v1/products e grava id e nome em `produtos_plataforma`;
(c) para cada formulário ativo, um por vez, consulta GET https://developers.hotmart.com/payments/api/v1/sales/history com o header Authorization: Bearer {token}, product_id e max_results=100, seguindo o page_token até o fim, em blocos de 180 dias, do mais recente para trás: até 5 anos atrás na primeira sincronização daquele produto, até (dias_garantia + 30) dias atrás nas seguintes. Uma rodada sem transaction_status e outra com transaction_status=REFUNDED,CHARGEBACK,CANCELLED,PROTESTED, exatamente esses quatro: não acrescente nenhum outro valor (DISPUTE, por exemplo, não existe e a Hotmart responde 400);
(d) decide pela situação de cada venda (purchase.status APPROVED e COMPLETE contam como compra; as outras, como cancelamento), não pela rodada em que ela veio. Para cada e-mail e produto, vale a venda mais recente: aprovada ou completa, grava ou atualiza buyer.email, buyer.name, produto_id, purchase.approved_date (milissegundos), product.name e situação `ativa`; cancelada, devolvida, contestada ou com pedido de devolução, situação `cancelada`. Não mexe em compradores de teste;
(e) grava em `configuracao` `sincronizacao_ultima` e `sincronizacao_status` (quantos entraram e mudaram por produto, ou o erro da Hotmart, sem segredo nenhum).

**8K. Sincronização com a Kiwify.** Guarde três segredos que eu vou colar: KIWIFY_CLIENT_ID, KIWIFY_CLIENT_SECRET e KIWIFY_ACCOUNT_ID. Nunca exponha os valores. Uma função de servidor que:
(a) pega o token em POST https://public-api.kiwify.com/v1/oauth/token, com corpo application/x-www-form-urlencoded client_id={KIWIFY_CLIENT_ID} e client_secret={KIWIFY_CLIENT_SECRET}; usa o access_token devolvido;
(b) lista os produtos em GET https://public-api.kiwify.com/v1/products (page_size=100, page_number a partir de 1), com os headers Authorization: Bearer {token} e x-kiwify-account-id: {KIWIFY_ACCOUNT_ID}, e grava id e nome em `produtos_plataforma`;
(c) para cada formulário ativo, um por vez, consulta GET https://public-api.kiwify.com/v1/sales com os mesmos headers, start_date e end_date no formato AAAA-MM-DD, page_size=100 e page_number a partir de 1, até vir uma página com menos de 100, em blocos de 89 dias (a Kiwify aceita até 90 dias por consulta), do mais recente para trás: até 5 anos atrás na primeira sincronização daquele produto, até (dias_garantia + 30) dias atrás nas seguintes. Fique só com as vendas cujo product.id é o produto_id do formulário;
(d) decide pelo status de cada venda: paid e approved contam como compra; refunded e chargedback, como cancelamento; as outras (waiting_payment, refused e demais) não são compra e são ignoradas. Para cada e-mail e produto, vale a venda mais recente: compra grava ou atualiza customer.email, customer.name, produto_id, approved_date (ou created_at, se vier vazio), product.name e situação `ativa`; cancelamento, situação `cancelada`. Não mexe em compradores de teste;
(e) grava em `configuracao` `sincronizacao_ultima` e `sincronizacao_status` (quantos entraram e mudaram por produto, ou o erro da Kiwify, sem segredo nenhum).

Agende a sincronização para rodar todo dia às 6h de Brasília (9h UTC) pelo agendador do banco. Ela também roda pelo botão "Sincronizar agora" e ao ligar um produto, só para a administradora logada.

**9. Testes.** Não crie registros de teste em `respostas` nem em `compradores`. Se precisar testar, me avise e eu testo com um e-mail marcado como teste.

Nunca apague registros. Nas chamadas à plataforma, use só os endereços, parâmetros e valores escritos aqui: um valor a mais faz a plataforma recusar a chamada inteira.

---

## O que conferir depois que o Lovable terminar

Consulte o projeto, o código e o banco e marque cada item antes de pedir qualquer coisa ao aluno. O que faltar vira nova mensagem ao projeto, um item por vez. O Lovable costuma inventar: nome do projeto, nomes de chave, testes no banco, ponto de exclamação e valores a mais na chamada à plataforma.

- [ ] Existem as tabelas `formularios`, `compradores`, `respostas` e `configuracao`, com os campos acima (inclusive `dias_garantia`), e a chave única de `compradores` é e-mail + produto_id.
- [ ] `configuracao` tem as chaves com os nomes exatos. Se o Lovable criou com outros nomes, grave as certas pelo conector.
- [ ] As políticas do banco deixam ler e gravar só a administradora (`select tablename, policyname, cmd, qual, with_check from pg_policies where schemaname = 'public'`).
- [ ] /feedback/{slug} abre sem login, com as perguntas na ordem aprovada e o nome do produto no lugar certo.
- [ ] Há uma caixa única de autorização, opcional e desmarcada ao abrir, sem nota abaixo, e dá para enviar sem marcá-la.
- [ ] Não há pergunta de nome, todas as perguntas são obrigatórias e o servidor recusa campo vazio.
- [ ] A liberação do presente usa o `dias_garantia` do formulário, não um número fixo no código.
- [ ] `compradores.nome` vem preenchido depois da sincronização, e `respostas.nome` é copiado do comprador.
- [ ] O link do presente não aparece no código público: baixe a página publicada e os arquivos .js que ela carrega e procure o link.
- [ ] A tela de agradecimento tem os quatro casos e não tem ponto de exclamação.
- [ ] /admin pede login e mostra os cartões por produto, carregados sozinhos; ligar um produto já sincroniza.
- [ ] O agendamento diário existe e está ativo: `select jobname, schedule, active from cron.job` mostra `0 9 * * *` e `active` verdadeiro.
- [ ] Hotmart: no código, `transaction_status` aparece só com `REFUNDED,CHARGEBACK,CANCELLED,PROTESTED`. Kiwify: as consultas de vendas usam blocos de até 90 dias e o header `x-kiwify-account-id`.
- [ ] Não sobrou resposta ou comprador de teste sem a marca de teste. Se sobrou, marque `teste = verdadeiro` (nunca apague).

## Lembrete pelo Mailchimp (só se o aluno escolher esse canal)

Mande ao projeto, depois de pronto:

> Guarde dois segredos que eu vou colar: MAILCHIMP_API_KEY e MAILCHIMP_LIST_ID. Na sincronização diária, depois de atualizar os compradores, para cada comprador `ativa`, sem `teste`, com `lembrete_enviado_em` vazio, de um produto com formulário ativo, com compra entre N e N + 7 dias atrás (N é o `dias_garantia` daquele formulário), com compra no máximo N dias antes de `formularios.primeira_sincronizacao_em`, e que ainda não respondeu o formulário daquele produto: inclua ou atualize o contato na audiência MAILCHIMP_LIST_ID (PUT /3.0/lists/{lista}/members/{md5 do e-mail em minúsculas}, status_if_new "subscribed", com o campo de mesclagem FORMLINK preenchido com o endereço /feedback/{slug} daquele produto) e adicione a etiqueta `depoimentos-presente` (POST /3.0/lists/{lista}/members/{md5}/tags). O servidor da API é o sufixo da chave, depois do hífen (por exemplo us14). Grave `lembrete_enviado_em`. A janela de uma semana cobre um dia em que a sincronização falhe; cada comprador recebe a etiqueta uma vez só. Nunca mande para compradores mais antigos que isso, para a primeira sincronização não disparar para a base inteira. Grave o resultado em `configuracao`, chave `lembrete_status`, sem segredo nenhum.
