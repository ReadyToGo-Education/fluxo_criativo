# Envio seguro no WhatsApp

Vale para toda mensagem desta skill que vai para várias pessoas: convite para o grupo da aula (modo 5) e mensagem pós-compra para compradores que já existem (modo 6). Mensagem postada dentro do grupo (aquecimento) é uma por vez e o expert ou o coprodutor posta à mão.

O número usado é o do projeto (do expert ou da coprodução), secundário e aquecido, nunca o número pessoal principal, e com o expert de acordo.

As regras, a escolha do caminho e os três jeitos de enviar são os de todas as skills e estão em `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio-seguro.md`. Leia esse arquivo antes da primeira leva. Em resumo: só para quem autorizou receber mensagem daquele número; lista única de quem não recebe, `meus-produtos/{ativo}/nao-enviar-whatsapp.csv`; levas de até 20; 2 minutos entre uma pessoa e outra, só entre 9h e 20h; ler as últimas 15 mensagens e pular luto, doença, pagamento, cancelamento, pedido para parar e quem já conversou hoje; lista e texto aprovados a cada leva; parar no primeiro aviso de bloqueio. Nome e telefone nunca aparecem no chat: só contagens.

Script: `.claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py` (abaixo, `envio_seguro.py`).

## Preparar a lista

O aluno salva a lista (CSV exportado da plataforma de venda ou do formulário de cadastro, com nome, telefone e a coluna de autorização) em `meus-produtos/{ativo}/entregas/coproducao/envios/{slug-do-envio}/` e avisa. Se a lista juntar públicos diferentes (compradores e contatos para o convite, por exemplo), uma coluna `grupo` separa cada um; sem ela, todos recebem a mesma mensagem.

```
⏳ Passo 1/2: organizar a lista e tirar quem não pode receber.
```

```
python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py preparar \
  --lista "<pasta>/lista.csv" --saida "<pasta>/lista-pronta.csv" [--grupo-padrao {convite | comprou}]
```

O script tira telefone inválido, repetido, quem não autorizou e quem está na lista única do produto (a lista antiga `entregas/coproducao/nao-enviar.csv`, se existir, é juntada na única na primeira vez). As outras colunas da lista viram campos que a mensagem pode usar (ex.: a coluna `Turma` vira `{turma}`).

Se a lista não tiver a coluna de autorização, o script para com `SEM_COLUNA_AUTORIZACAO`. Perguntar se o cadastro avisava que a pessoa receberia mensagens no WhatsApp daquele número (`1. Sim, avisava e a pessoa aceitou` / `2. Não avisava`). Só com 1, rodar de novo com `--cadastro-autorizou`; com 2, não enviar para essa lista.

Mostrar a contagem por grupo e por motivo e o caminho absoluto da `lista-pronta.csv` para o aluno conferir.

## Escolher o caminho

O menu de `envio-seguro.md` (Z-API, WhatsApp Web no Chrome ou o aluno envia), com as mesmas condições: sem as 3 variáveis da Z-API, tirar a opção 1; sem o Claude no Chrome conectado, tirar a opção 2.

## Os 3 caminhos

- **Z-API:** conferir a leva sem enviar e, depois do "sim", rodar o mesmo comando sem `--simular`, em segundo plano:
  ```
  python3 .claude/skills/fluxo-copia-e-cola-2026/_comum/whatsapp/envio_seguro.py enviar \
    --lista "<pasta>/lista-pronta.csv" --mensagem "meus-produtos/{ativo}/entregas/coproducao/mensagens/{arquivo}.txt" \
    --leva 20 --origem coproducao --simular
  ```
  Com grupos na lista, uma mensagem por grupo na mesma leva: `--mensagens convite="<...>/convite.txt" comprou="<...>/pos-compra.txt"`, ou uma leva por grupo com `--grupo {grupo}`. O registro fica em `<pasta>/envios.csv`.
- **WhatsApp Web:** o passo a passo de `envio-seguro.md`, com a `lista-pronta.csv`, a mensagem aprovada desta skill e o registro em `<pasta>/envios.csv` (`envio_seguro.py registrar ... --grupo {grupo} --mensagem {arquivo} --origem coproducao`).
- **Manual:** entregar a mensagem pronta, o caminho da lista e o roteiro em 5 linhas de `envio-seguro.md`.

Cada leva pede nova aprovação. Uma leva de 20 leva cerca de 40 minutos por causa da pausa entre as pessoas.
