# Se a sincronização der erro

Leia `sincronizacao_status` pelo conector do Lovable e siga a linha que corresponde. Depois de qualquer mudança em segredo ou no código, publique o projeto de novo e peça um clique novo em "Sincronizar agora". Uma mensagem de erro que já estava ali antes do clique é da tentativa anterior: peça um clique novo antes de concluir qualquer coisa.

| O que aparece | Causa | O que fazer |
|---|---|---|
| "faltam os segredos" | algum nome foi digitado diferente, ou o projeto não foi publicado depois de colar | conferir na tela "Secrets" os nomes exatos (HOTMART_CLIENT_ID, HOTMART_CLIENT_SECRET e HOTMART_BASIC, ou KIWIFY_CLIENT_ID, KIWIFY_CLIENT_SECRET e KIWIFY_ACCOUNT_ID); publicar de novo |
| erro ao gerar token (Hotmart) | valor trocado entre os campos, espaço sobrando, Basic colado com a palavra "Basic" na frente, ou credencial do tipo sandbox | apagar e colar de novo os três, cada um no seu nome, o Basic só com o código; se continuar, excluir a credencial na Hotmart e criar outra, com sandbox desmarcado |
| erro ao gerar token (Kiwify) | client_id e client_secret trocados, ou chave excluída na Kiwify | colar de novo os dois; se continuar, criar outra API Key |
| "respondeu 400 ao listar vendas" com "invalid_parameter" (Hotmart) | o código acrescentou à chamada um valor que a Hotmart não aceita | procurar `transaction_status` no código; se houver qualquer valor além de REFUNDED, CHARGEBACK, CANCELLED e PROTESTED, pedir ao projeto para deixar exatamente esses quatro |
| "respondeu 400" nas vendas (Kiwify) | período maior que 90 dias numa consulta, ou data em outro formato | pedir ao projeto blocos de 89 dias e datas AAAA-MM-DD |
| erro 401 ou 403 nas vendas (Kiwify) | falta o header `x-kiwify-account-id` ou o Account ID está errado | conferir o header no código e o segredo KIWIFY_ACCOUNT_ID |
| nenhum produto escolhido | nenhum cartão ligado | o aluno liga o produto no cartão (ligar já sincroniza) |
| "0 comprador(es) entraram" e o aluno sabe que vendeu | produto errado ligado | conferir o produto do cartão e sincronizar de novo |

Se o agente do Lovable disser que "faltam os segredos" mesmo depois de o aluno colar, ignore: ele não enxerga os valores. Quem prova é a tela "Secrets", que mostra os nomes. Nunca peça ao aluno para mostrar os valores.
