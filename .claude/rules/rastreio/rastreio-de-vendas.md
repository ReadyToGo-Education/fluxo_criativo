---
paths:
  - "meus-produtos/**/entregas/paginas/**"
  - "meus-produtos/**/entregas/trafego/**"
  - "meus-produtos/**/entregas/comercial/**"
---

# Rastreio das vendas: o padrão sck

> Vale para toda skill que gera link, anúncio ou página com botão de compra: `/trafego-criar-campanha`, `/trafego-dashboard` (gerador de link), `/pagina-checkout`, `/lt-pagina`, `/pagina-vercel`, `/pagina-lovable`, `/copy-pagina`, `/comercial-playbook` e qualquer página publicada na Vercel, na Cloudflare ou no Lovable.

Sem rastreio, a venda chega à Hotmart ou à Kiwify sem origem. O dashboard mostra "Sem rastreio", a conferência com o checkout (`.claude/skills/trafego-pago/references/conferir-vendas-checkout.md`) compara com o total e ninguém sabe qual anúncio, post ou mensagem vendeu.

## 1. O formato

Todo link gerado pelo Severino leva **um único parâmetro `sck`**, com quatro campos separados por barra vertical:

```
sck=fonte|campanha|meio|anuncio
```

| Campo | O que é | Exemplos |
|---|---|---|
| fonte | De onde veio a pessoa | `meta`, `instagram`, `whatsapp`, `email`, `youtube`, `comercial`, `google` |
| campanha | A ação ou campanha | id da campanha na Meta, `perpetuo`, `black-friday`, `lancamento-marco` |
| meio | Onde, dentro da fonte | id do conjunto (anúncio da Meta), `bio`, `stories`, `direct`, `grupo`, `lista`, `1a1` |
| anuncio | A peça | id do anúncio na Meta, `email-2`, `msg-1`, nome do vendedor |

Regras:
- **Sem `src`.** O Severino não gera mais link com `src`: ele disputa espaço com o `sck` no checkout. Link antigo com `src` continua sendo lido.
- **Sem acento, sem espaço:** letras minúsculas, números e hífen dentro de cada campo. Campo vazio fica vazio (`instagram|perpetuo|bio|`).
- **Em link que a pessoa copia e cola** (bio, WhatsApp, e-mail), a barra vai codificada como `%7C`. Alguns aplicativos cortam o link na barra. No campo "Parâmetros de URL" da Meta, a barra vai como está.

## 2. Anúncio da Meta

Todo anúncio criado pelo Severino leva, junto das UTMs:

```
sck=meta|{{campaign.id}}|{{adset.id}}|{{ad.id}}
```

A Meta troca o que está entre chaves pelos ids reais. O dashboard liga a venda ao anúncio e à campanha pelo id. Vale no conector (MCP) e no App, porque o rastreio vai no próprio link do anúncio. Anúncio que já está rodando sem rastreio: incluir quando o criativo for trocado, porque mexer no criativo de um anúncio ativo reinicia o aprendizado dele.

## 3. Página com botão de compra (obrigatório)

O anúncio leva o `sck` até a página. **A página tem de levar o `sck` da página até o checkout**, senão a origem morre no meio do caminho. Vale para toda página com botão de compra, gerada aqui e publicada na Vercel, na Cloudflare, no Lovable ou em qualquer outro lugar.

Na página HTML do Severino, instalar antes do `</body>` o trecho abaixo (uma vez por página). Ele:
- lê `sck`, `src` e as UTMs do endereço da página;
- monta o `sck` a partir das UTMs ou do `src` quando a visita chegou sem `sck` (anúncios antigos e links antigos continuam rastreados);
- guarda a origem no navegador, para a pessoa que volta à página depois sem os parâmetros;
- completa, na hora do clique, todo link de checkout (Hotmart, Kiwify, Eduzz, Cakto, Pepper) e todo link marcado com `data-checkout`, sem apagar o que o link já tem.

```html
<script>
/* Leva a origem da visita até o checkout. */
(function () {
  var CHAVES = ['sck', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
  var CHECKOUT = /(hotmart\.com|kiwify\.(com\.br|app)|eduzz\.com|cakto\.com\.br|pepper\.com\.br)$/i;
  var q = new URLSearchParams(location.search), origem = {};
  CHAVES.forEach(function (k) { if (q.get(k)) origem[k] = q.get(k); });
  if (!origem.sck && q.get('src')) origem.sck = q.get('src');
  if (!origem.sck && origem.utm_source) {
    origem.sck = [origem.utm_source, origem.utm_campaign, origem.utm_medium, origem.utm_content]
      .map(function (v) { return v || ''; }).join('|');
  }
  try {
    if (Object.keys(origem).length) localStorage.setItem('origem_visita', JSON.stringify(origem));
    else origem = JSON.parse(localStorage.getItem('origem_visita') || '{}');
  } catch (e) {}
  window.linkComOrigem = function (url) {
    try {
      var u = new URL(url, location.href);
      Object.keys(origem).forEach(function (k) { if (!u.searchParams.has(k)) u.searchParams.set(k, origem[k]); });
      return u.toString();
    } catch (e) { return url; }
  };
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a || !Object.keys(origem).length) return;
    var host = '';
    try { host = new URL(a.href, location.href).hostname; } catch (e) {}
    if (CHECKOUT.test(host) || a.hasAttribute('data-checkout')) a.href = window.linkComOrigem(a.href);
  }, true);
})();
</script>
```

Botão que abre o checkout por script (`window.location`, `window.open`, constante `CHECKOUT_URL`): passar o link por `linkComOrigem(...)` antes de abrir.

**Página no Lovable:** o prompt pede o mesmo comportamento em palavras: "ao clicar num botão que leva ao checkout, acrescente ao CHECKOUT_URL os parâmetros sck, utm_source, utm_medium, utm_campaign, utm_content e utm_term que vieram no endereço da página (guarde-os no navegador na primeira visita); se a visita trouxe só src ou só as UTMs, monte o sck com eles; nunca apague um parâmetro que o link já tem".

**Teste antes de publicar ou de ligar anúncio:** abrir a página com `?sck=teste|teste|teste|teste`, clicar no botão de compra e conferir se o endereço do checkout traz `sck=teste`. Sem isso, a venda aparece como "Sem rastreio".

## 4. Bio, WhatsApp, e-mail e comercial

Link para canal fora do anúncio sai do gerador de link do `/trafego-dashboard` (Passo 8), com o formato acima e a barra codificada. Vale também para quem só faz pico de vendas para a própria base pelo WhatsApp ou pelo e-mail, sem anúncio. O link do checkout que o comercial manda no WhatsApp leva `sck=comercial|{campanha}|whatsapp|{vendedor}`.
