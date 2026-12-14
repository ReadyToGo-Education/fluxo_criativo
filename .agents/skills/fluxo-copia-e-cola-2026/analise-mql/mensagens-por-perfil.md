# Mensagens de aquecimento por perfil

A mesma mensagem para todo mundo ("a aula começa em 1 hora") fala com ninguém. Com os perfis definidos pelo dado, cada grupo recebe a promessa da aula ligada ao que pesa para ele.

## Antes de escrever

Pergunte, uma por vez, só o que o resumo do produto e a análise não respondem:

1. O evento: tema de cada aula e data (ex.: "aula 1 na terça, 20h, sobre {tema}").
2. O que a pessoa ganha por estar ao vivo, se houver (ferramenta, diagnóstico, material liberado só na aula). Se não houver, as mensagens seguem sem esse item e você sugere criar um entregável que valha a presença: algo que, mesmo sem assistir a aula, a pessoa ficaria satisfeita de ter.
3. Quais momentos: o padrão é 3 mensagens por perfil (véspera, 1 hora antes, começando agora).

## Passos

1. **Agrupar.** Use os perfis da análise. Perfis A e B recebem mensagens próprias. C e o último podem dividir uma versão, se o aluno preferir menos trabalho.
2. **Mapear a dor e o contexto de cada perfil.** Parta das respostas que mais se destacam no perfil (seção "O que caracteriza cada perfil" do `numeros-*.md`) e cruze com as Urgências Ocultas e as objeções do resumo do produto. Uma dor ou crença por perfil, concreta.
3. **Adaptar a promessa da aula.** Mesmo tema, porta de entrada diferente para cada perfil.

## Estrutura de cada mensagem

1. A dor ou a crença do perfil, numa frase com tese (por que aquilo acontece).
2. A ligação com o tema da aula.
3. O que só quem estiver ao vivo recebe (se houver), dito como fato.
4. Uma única chamada (o link de acesso ou o botão do modelo).

Regras: Light Copy (sem exclamação, sem travessão, sem pergunta no gancho, sem promessa vazia), até 450 caracteres, `{primeiro_nome}` quando fizer sentido, nenhuma urgência ou bônus que não seja real. Link com rastreio `sck=whatsapp|{campanha}|aquecimento|{perfil}-{n}` (`.claude/rules/rastreio/rastreio-de-vendas.md`), barra codificada como `%7C`. Se o envio for por modelo aprovado na API oficial do WhatsApp, o texto vira o corpo do modelo e o link vai no botão.

## Formato

```
PERFIL A: {quem é, em uma linha}
| Momento | Mensagem pronta |
PERFIL B: ...
PERFIL C e D: ...
```

Copy: passa pelo Manual da Copy e pela revisora antes de aparecer. Aprovação (`1. Aprovar e salvar` / `2. Quero ajustar algo`) e gravação em `meus-produtos/{ativo}/entregas/trafego/mql/mensagens-por-perfil-{data}.md`.

## A lista para o envio

O `listas/perfis-captacao-atual.csv` (gerado pela previsão) traz e-mail, telefone e perfil de cada lead da captação atual. O aluno importa essa coluna de perfil como etiqueta na ferramenta de lembretes do evento e programa cada mensagem para a etiqueta certa. Mensagem só para quem se cadastrou no evento e aceitou receber os avisos. Quem pediu para parar não recebe mais nada.
