# Funil da Aula que Vende

> Lido pelo `/fluxo-copia-e-cola-2026:roteiro-aula-que-vende` na Parte C. Este arquivo monta o plano do funil. Nenhuma peça é publicada daqui: cada etapa é executada pela skill do Severino indicada, que mantém as próprias confirmações (inclusive o bloco 🛡️ antes de qualquer escrita na conta da Meta).

## O caminho da pessoa

```
Anúncio com trecho da aula
   -> página de cadastro (nome, e-mail e WhatsApp)
   -> página da aula (oferta fechada até o convite)
        -> comprou: checkout (ou conversa / call, pela faixa de preço)
        -> não comprou: remarketing com conteúdo gratuito, sem oferta
   -> toda pessoa cadastrada vira base para os picos de venda
```

## 1. Campanha de cadastro

- **Página de cadastro:** `/copy-pagina`, opção página de captura. Headline com a promessa da aula (a mesma da página da aula), sem o produto no lead. A página de obrigado leva direto para a página da aula.
- **Campanha:** `/trafego-criar-campanha` com objetivo de cadastro (OUTCOME_LEADS), otimizando para o evento de cadastro da página de captura.
- **Por que cadastro e não anúncio direto na aula:** o cadastro forma a base que recebe o lembrete para assistir, o remarketing e os picos de venda. Sem cadastro, quem sai da aula antes do convite se perde.

## 2. Criativos com trecho da aula

- Separe de 3 a 5 trechos do roteiro aprovado, de 30 a 60 segundos cada, que funcionam sozinhos: o gancho de abertura, o erro comum do bloco 2, um jeito errado x jeito certo do conteúdo e o primeiro passo do bloco 4.
- Nenhum trecho tem citação ao produto, preço ou convite.
- Corte e legende com o `/video-editar` (cortar um trecho e legenda automática), em vertical para Reels e Stories.
- Texto do anúncio pelo `/copy-anuncio` (pico de vendas ou perpétuo, conforme o momento), com o CTA para o cadastro na aula.
- Para cada trecho, registre no plano: bloco de origem, início e fim no vídeo, gancho escrito na tela e a Urgência Oculta que ele toca.

## 3. Remarketing sem oferta para quem não comprou

- **Públicos** pelo `/trafego-publicos`: quem se cadastrou, quem viu 50% ou mais dos trechos em vídeo e quem disparou o evento `OfertaLiberada` na página da aula. Sempre excluindo quem comprou.
- **O que essas pessoas veem:** outros conteúdos gratuitos, sem oferta: outros trechos da aula que ela talvez não viu, carrosséis (`/carrossel`) e posts de valor ligados às Urgências Ocultas do resumo. O objetivo é manter a confiança construída na aula até o próximo pico.
- **Campanha:** `/trafego-testes`, opção de campanha de remarketing, com os criativos de conteúdo no lugar de criativos de oferta.

## 4. Base pronta para os picos de venda

- Cada cadastro e cada pessoa que chegou ao convite sem comprar formam a base dos picos de venda: momentos curtos com motivo real para decidir (turma, bônus com prazo, condição de lançamento).
- O pico é planejado no `/estrategia-lancamento` (estrutura de Pico de Vendas). Os anúncios do pico saem do `/copy-anuncio`, opção pico de vendas.
- Links enviados para essa base (WhatsApp, e-mail, bio) saem do gerador de link do `/trafego-dashboard`, com o `sck` da seção 4 de `.claude/rules/rastreio/rastreio-de-vendas.md`.
- Entre um pico e outro, a página da aula segue no ar como perpétuo.

## Formato do plano entregue

Salvo em `meus-produtos/{ativo}/entregas/trafego/funil-aula-{tema-slug}.md`:

```markdown
# Funil da aula: {título da aula}

## Caminho da pessoa
(o desenho acima, com os nomes reais das páginas)

## 1. Campanha de cadastro
- Página de cadastro: {promessa} | comando: /copy-pagina
- Campanha: {orçamento diário sugerido pelo aluno ou "a definir"} | comando: /trafego-criar-campanha

## 2. Criativos com trecho da aula
| # | Bloco | Início | Fim | Gancho na tela | Urgência Oculta |
|---|---|---|---|---|---|

## 3. Remarketing sem oferta
- Públicos: ...
- Conteúdos: ...

## 4. Picos de venda
- Base: ...
- Próximo pico: {data ou "a definir"} | comando: /estrategia-lancamento

## Ordem de execução
1. ...
```
