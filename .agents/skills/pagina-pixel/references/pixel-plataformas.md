# Instalação do Meta Pixel por plataforma

Guia curto para quando a página ou o checkout não é um HTML do projeto. A lógica é sempre a mesma: colar o ID do pixel e marcar os eventos certos. Se a tela da plataforma mudar, seguir a documentação oficial dela; o ID e a lista de eventos continuam iguais.

Eventos que importam:
- `PageView`: visita na página.
- `ViewContent`: visualização da página de vendas.
- `InitiateCheckout`: começo da compra (checkout aberto).
- `Purchase`: compra concluída. É o evento que a campanha de vendas otimiza, então precisa estar ativo.

## Regra de ouro: um pixel, uma instalação por página

Nunca instalar o mesmo pixel duas vezes no mesmo funil. Exemplos do que não fazer:
- Código do pixel no `<head>` e plugin (PixelYourSite) ao mesmo tempo.
- Pixel colado no Elementor e também no PixelYourSite.
- Duas plataformas cobrindo a mesma URL (ex.: página e checkout embutido, cada um com o pixel).

Pixel duplicado aparece como ícone amarelo no Meta Pixel Helper e conta evento em dobro, o que estraga a otimização. Antes de instalar, perguntar ao aluno onde o pixel já está.

## Checkouts

### Hotmart (checkout)
1. No produto, abrir Configurações e depois "Pixel de rastreio".
2. Adicionar um pixel do Facebook e colar o ID do pixel.
3. Marcar `PageView`, `InitiateCheckout` e `Purchase`.
4. Salvar.

### Kiwify (checkout)
1. No produto, abrir Configurações e depois "Pixels & Tracking".
2. Adicionar um Meta Pixel e colar o ID do pixel.
3. Ativar a opção de disparar `Purchase` no PIX confirmado. Sem ela, a compra só é contada no cartão e as vendas no PIX somem dos relatórios.
4. Salvar e conferir o indicador de status do pixel.

### Cartpanda (checkout)
1. Abrir Configurações e depois "Pixels e Conversões".
2. Adicionar o Facebook (Meta) Pixel e colar o ID do pixel.
3. Marcar `ViewContent`, `InitiateCheckout` e `Purchase`.
4. Salvar.

## Páginas

### WordPress (com ou sem WooCommerce), plugin PixelYourSite
1. Instalar e ativar o plugin gratuito PixelYourSite.
2. Na área do Facebook Pixel, colar o ID do pixel e marcar os eventos padrão.
3. Em Configurações Gerais, deixar o pixel habilitado.
4. Com o plugin ativo, não colar o código do pixel em nenhum outro lugar do site.

Alternativa avançada: Google Tag Manager, com uma tag de HTML personalizado e um acionador por evento. Usar um ou outro, nunca os dois.

### Hotmart Pages (página de vendas)
1. No editor da página, abrir as configurações e a aba de pixels e códigos.
2. Colar o ID do pixel e marcar `PageView` e `ViewContent`.
3. Publicar.

### Elementor (página de vendas)
- Se o site já usa o PixelYourSite, não fazer nada: o plugin já cobre as páginas do Elementor.
- Sem o plugin: colar o código do pixel em Custom Code, na posição de início do `<body>`, salvar e publicar.

### Lovable (página feita por IA)
Pedir ao Lovable por prompt e depois conferir na pré-visualização antes de publicar. Prompt curto:

```
Insira o código do Meta Pixel abaixo dentro do <head> de todas as páginas do site, sem duplicar se já existir.
Mantenha o fbq('track', 'PageView') e adicione fbq('track', 'ViewContent') logo depois dele.
Não altere mais nada no layout nem na copy.

[cole aqui o código do pixel com o seu ID]
```

Se a página foi levada ao Lovable pelo `/pagina-lovable` a partir de um HTML que já tinha o pixel, não pedir de novo: conferir se o código veio junto.

### HTML do projeto (páginas geradas no Severino, Vercel, Webflow, Wix etc.)
Seguir o fluxo principal da skill `pagina-pixel` (passos 3 a 5 do `SKILL.md`): bloco do pixel logo após o `<head>`, eventos extras antes do `</body>` conforme o tipo de página, backup antes de salvar.

## Depois de instalar

Validar no Gerenciador de Eventos (Testar Eventos) e com o Meta Pixel Helper. O roteiro completo de validação manual fica na seção "Validação manual" da skill `trafego-pixel`.
