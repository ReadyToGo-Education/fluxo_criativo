# Modo 3. Pacote de publicação (SEO)

Monta o que vai no YouTube na hora de publicar: títulos, descrição, termos de busca, tags e capítulos. O objetivo é atrair a pessoa certa e levar ela para o próximo passo do negócio, não só ser encontrado.

## O que já vem do produto (não perguntar)

Público, produto, tom do comunicador (`## Identidade do Comunicador`) e Urgências Ocultas, do `resumo-produto.md`. O roteiro salvo pelo modo 2 em `entregas/youtube/` é lido do arquivo, nunca pedido de novo.

## Perguntas (uma por vez, só as que faltam)

1. O conteúdo do vídeo:
   ```
   Você já gravou esse vídeo?

   1. Já gravei e está no YouTube: me passe o link (eu busco a legenda)
   2. Já gravei: vou colar a transcrição
   3. Ainda não gravei

   Digite o número:
   ```
   A regra é uma só: **vídeo gravado parte da transcrição; vídeo não gravado parte do roteiro, se houver, e senão da pauta.**
   - **1:** anunciar `🔍 Próximo passo: buscar a transcrição do vídeo no YouTube. Tempo estimado: cerca de 30 segundos.` e rodar o script da raiz do projeto (não fica na pasta `scripts/` desta skill): `python3 scripts/transcrever-youtube.py "<link>" --out "meus-produtos/{ativo}/entregas/youtube/_transcricao-{slug}.txt"` (ou `py -3`, conforme a checagem de Python da sessão), tratando os códigos de saída como o `gestor-pedagogico` faz (sem legenda, vídeo privado ou fora do ar: pedir a transcrição colada).
   - **2:** vídeo gravado e ainda não publicado: o aluno pega a legenda no YouTube Studio, em Legendas, e cola. Sem como pegar a transcrição, seguir como na opção 3.
   - **3:** se houver roteiro salvo em `entregas/youtube/` para esse vídeo, usar o roteiro, sem perguntar nada. Sem roteiro salvo, perguntar:
     ```
     Não achei roteiro salvo para esse vídeo. Como prefere seguir?

     1. Vou colar o roteiro que tenho
     2. Fazer o roteiro primeiro (modo 2) e voltar aqui com ele
     3. Montar agora a partir da pauta

     Digite o número:
     ```
     Na 2, abrir o modo 2 com a pauta e, depois do roteiro aprovado, voltar a este modo pela opção 3. Na 3, usar o arquivo `pautas-*.md` ou o tema que o aluno contar; sem pauta e sem roteiro, indicar o modo 1 ou o modo 2 antes deste.

   **Pacote feito sem o vídeo** (opção 3, com roteiro ou com pauta): abrir a entrega com a linha `CONFIRA DEPOIS DE GRAVAR: pacote feito a partir {do roteiro | da pauta}, antes da gravação. Título, descrição e capítulos podem mudar com o que você falar no vídeo.` Com roteiro, os capítulos saem como estrutura sem minutos; com pauta, sem capítulos. No fim, lembrar de rodar o modo 3 de novo com o vídeo gravado (opção 1 ou 2) e trocar o que mudou antes de publicar.
2. O próximo passo do vídeo (pular se veio da pauta ou do roteiro):
   ```
   Para onde esse vídeo precisa levar a pessoa?

   1. Live ou aula ao vivo
   2. Conversa no WhatsApp
   3. Grupo de WhatsApp ou comunidade
   4. Reunião com o comercial
   5. Lista de e-mail
   6. Página de vendas

   Digite o número:
   ```
   É a mesma lista de destinos do modo 1 e do modo 2.
3. O link do próximo passo (e outros links que o aluno queira na descrição). Nunca inventar endereço. O rastreio segue a seção abaixo, conforme o tipo de link.

## Rastreio do link do próximo passo

O padrão é o `sck` (`.claude/rules/rastreio/rastreio-de-vendas.md`). Ele só funciona em página que lê o endereço. O WhatsApp descarta qualquer parâmetro, então conversa e grupo têm um jeito próprio. Este trecho vale também para os modos 6 e 7.

- **Página (vendas, inscrição da live, captura da lista de e-mail, checkout):** `sck=youtube|{slug-do-video}|descricao|`, com a barra codificada como `%7C`. A página precisa levar o `sck` até o checkout.
- **Conversa no WhatsApp (`wa.me/...` ou `api.whatsapp.com/send`):** a origem vai na mensagem que já abre escrita, no parâmetro `?text=`, com um código curto do vídeo (o slug do vídeo em até 3 palavras, sem acento). Exemplo: `https://wa.me/55{DDD}{número}?text=Oi%2C%20vim%20do%20v%C3%ADdeo%20ler-sem-esquecer` abre a conversa com "Oi, vim do vídeo ler-sem-esquecer". Quem atende conta as conversas que chegam com esse código. Se o aluno passar só o número, montar o `wa.me` com ele (55, DDD e número, só dígitos).
- **Grupo de WhatsApp (`chat.whatsapp.com/...`):** o convite ignora o `sck`, e cada grupo tem um só link de convite ativo (redefinir o link no WhatsApp cancela o anterior e quebra o convite dos vídeos já publicados). Por isso a origem fica num link do meio do caminho, um por vídeo, que leva ao mesmo convite. Do mais simples ao mais completo:
  1. **Link curto por vídeo:** o aluno cria, num encurtador que conte cliques, um link para cada vídeo, todos apontando para o convite do grupo. Os cliques de cada link mostram qual vídeo leva mais gente.
  2. **Página-ponte:** uma página de uma tela, com uma frase sobre o grupo e o botão de entrar, aberta com `sck=youtube|{slug-do-video}|descricao|` no endereço e que leva ao convite. Conta visitas e cliques por vídeo junto com o resto do rastreio `sck`. Vale para quem já acompanha as vendas pelo `sck`.
  3. **Grupo só para quem vem do YouTube:** um grupo (ou um grupo da comunidade) com convite próprio. A origem é o próprio grupo, e as entradas são os membros dele.

  Para saber quantos entraram, e não só quantos clicaram: comparar os cliques da semana com as entradas do grupo no mesmo período (o WhatsApp registra na conversa do grupo cada pessoa que entrou pelo link de convite). Na descrição, nunca pôr o convite direto nem inventar o link curto: usar o link que o aluno criar ou deixar `{cole aqui o link curto deste vídeo}` e incluir a criação dele em "O QUE REVISAR ANTES DE PUBLICAR".

## Como gerar

```
🔍 Próximo passo: montar o pacote de publicação do vídeo. Tempo estimado: {faixa da linha "YouTube" correspondente em `.claude/skills/fluxo-copia-e-cola-2026/_comum/tempos.md`}.
```

1. Resumir em 2 linhas a promessa que o vídeo realmente cumpre.
2. Identificar a dúvida central que alguém digitaria na busca para chegar nesse vídeo.
3. Listar até 5 termos de busca coerentes com o conteúdo, sem inventar volume de busca nem tendência.
4. Escrever 5 títulos com ângulos diferentes: dúvida direta (escrita como afirmação ou "como...", sem ponto de interrogação), resultado, erro comum, comparação e notícia ou atualidade (só quando fizer sentido; sem notícia que caiba, entregar os 5 mesmo assim, trocando esse ângulo por outro, como uma cena que só o público reconhece). Até 60 caracteres, termo principal no começo quando possível. Filtro de copy: palavras que só o público usa. Se o termo que o público busca for um termo que o resumo manda evitar, ele entra no título e na descrição, que é onde a busca acontece; o vocabulário do produto fica no roteiro.
5. Marcar os 2 melhores e explicar por que cada um traz o clique do público certo.
6. Descrição pronta para colar:
   - 2 primeiras linhas com o benefício e o termo principal (é o que aparece antes do "mais");
   - resumo do que a pessoa aprende;
   - convite para o próximo passo com o link rastreado (pela seção de rastreio acima);
   - links aprovados pelo aluno.
7. De 8 a 15 tags relevantes, sem repetição artificial.
8. Capítulos só quando a transcrição tiver tempos reais. Sem tempos, entregar a estrutura sem minutos.
9. Conferir se título, capa, abertura do vídeo e convite contam a mesma história.

Só fatos que estão no material. Resultado financeiro só com número e contexto dados pelo aluno. Depoimento nunca é alterado.

## Formato da entrega

```
CONFIRA DEPOIS DE GRAVAR (só no pacote feito sem o vídeo)
PROMESSA E PÚBLICO
5 TÍTULOS (os 2 recomendados marcados, com o motivo)
DESCRIÇÃO PRONTA PARA COLAR
TERMOS DE BUSCA E TAGS
CAPÍTULOS (ou estrutura sem minutos)
O QUE REVISAR ANTES DE PUBLICAR
```

## Salvar

`meus-produtos/{ativo}/entregas/youtube/seo-{slug-do-video}.md`

## Próximo passo sugerido

Modo 4 (capas) com os 2 títulos recomendados. No YouTube: escolher 1 dos 5 títulos, colar a descrição e as tags.
