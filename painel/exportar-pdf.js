// Exportar PDF do painel de entregas.
//
// O botão "Exportar PDF" (e o Ctrl+P / Cmd+P) monta o PDF aqui mesmo, sem passar
// pela impressão, e abre a janela de salvar do sistema (ou baixa o arquivo, nos
// navegadores que não abrem a janela). Funciona igual no Windows e no Mac.
//
// Este arquivo fica fora do HTML de cada produto de propósito: o painel é gravado
// uma vez em meus-produtos/{slug}/painel-entregas.html e não é regerado quando o
// projeto atualiza. Carregando daqui, uma correção no PDF vale para todos os
// painéis. Quem carrega:
//   - o próprio painel (scripts/painel_template.py coloca o <script>);
//   - painel/index.html, para os painéis criados antes deste arquivo existir.
//
// O PDF é desenhado com a pdf-lib (painel/vendor/pdf-lib.min.js, licença MIT).
(function () {
  'use strict';
  if (window.exportarPDF) return;

  const PDF_LIB = new URL('vendor/pdf-lib.min.js', document.currentScript.src).href;

  // Seções que vão para o PDF. Ficam fora as que são só atalho para outros arquivos
  // (playbook e análises têm o próprio PDF) ou painéis embutidos (redes sociais).
  const TITULOS = {
    'visao-geral': 'Visão Geral',
    'quadro': 'Quadro',
    'furadeira': 'Furadeira',
    'decorados': 'Decorados',
    'urgencias': 'Urgências Ocultas',
    'identidade-produto': 'Identidade do Produto',
    'identidade-consumidor': 'Identidade do Consumidor',
    'identidade-comunicador': 'Identidade do Comunicador',
    'pesquisa': 'Pesquisa de Mercado',
    'copy-pagina': 'Copy da Página',
    'low-ticket': 'Low Ticket'
  };

  // O que existe no painel só para orientar a tela.
  const FORA = [
    'style', 'script', 'button', '.placeholder-box', '.kpi-spark', '.comp-avatar', '.yt-thumb', '.yt-toggle',
    '.acc-caret', '.objecao-head > span', '.gauge-wrap', '.section-h:has(+ .gauge-wrap)',
    '#section-visao-geral .chip-group', '#section-quadro .quadro-card ~ .grid',
    '.section-h > .mini', '.doc-block:has(.doc-block-status.pending)', '.doc-block-status', '.doc-meta .file'
  ].join(',');

  // Os rótulos fixos do painel foram gravados sem acento. No PDF eles saem corretos.
  const ACENTOS = {
    analise: 'análise', angulo: 'ângulo', angulos: 'ângulos', beneficios: 'benefícios', comentarios: 'comentários',
    composicao: 'composição', consciencia: 'consciência', demografico: 'demográfico', duvidas: 'dúvidas',
    eficiencia: 'eficiência', expressao: 'expressão', genero: 'gênero', incontestaveis: 'incontestáveis',
    intencao: 'intenção', jargoes: 'jargões', localizacao: 'localização', medio: 'médio', metodo: 'método',
    nivel: 'nível', objecao: 'objeção', objecoes: 'objeções', padroes: 'padrões', pagina: 'página', preco: 'preço',
    profissao: 'profissão', publico: 'público', reclamacao: 'reclamação', reputacao: 'reputação', titulo: 'título',
    urgencias: 'urgências', videos: 'vídeos'
  };

  const LARGURA = 595.28, ALTURA = 841.89, MARGEM = 50, TOPO = 56, BASE = 58;
  const UTIL = LARGURA - 2 * MARGEM;

  // ----- leitura do painel: transforma o HTML em uma lista de itens -----
  //
  // Item de texto: { runs: [{ t, b, i, link }], tam, cor, antes, depois, recuo, marca, barra, direita, junto }
  //   junto: não pode ficar sozinho no fim da página (títulos e rótulos)
  // Outros itens: { linha }, { colunas: [[itens]...], larguras }, { barra%: pct }, { grafico }, { imagem }

  const EM_LINHA = new Set(['A', 'B', 'BR', 'CODE', 'EM', 'I', 'SMALL', 'SPAN', 'STRONG', 'U']);
  const ROTULOS = '.card-label,.chart-title,.arg-type,.kpi-label,.yt-section-title,.al-title,.doc-kicker,.doc-block-number,.objecao-n,.offer-kind';
  const DESTAQUES = '.card-headline,.card-title,.step-title,.metric,.kpi-num,.comp-name,.offer-title,.offer-price';

  function acentuar(texto) {
    return texto.replace(/[A-Za-zÀ-ÿ]+/g, function (palavra, onde) {
      const certa = ACENTOS[palavra.toLowerCase()];
      if (!certa || /[/-]/.test(texto[onde - 1] || '')) return palavra; // nome de comando, como /lt-pagina
      if (palavra === palavra.toUpperCase()) return certa.toUpperCase();
      return palavra[0] === palavra[0].toUpperCase() ? certa[0].toUpperCase() + certa.slice(1) : certa;
    });
  }

  // Junta os trechos de texto de um elemento, guardando negrito, itálico e links.
  function trechos(no, estilo, saida) {
    estilo = estilo || {};
    saida = saida || [];
    if (no.nodeType === 3) {
      if (no.textContent) saida.push(Object.assign({ t: no.textContent.replace(/\s+/g, ' ') }, estilo));
      return saida;
    }
    if (no.nodeType !== 1 || no.matches(FORA) || no.tagName.toLowerCase() === 'svg') return saida;
    if (no.tagName === 'BR') { saida.push({ t: '\n' }); return saida; }
    const novo = Object.assign({}, estilo);
    if (no.tagName === 'STRONG' || no.tagName === 'B') novo.b = true;
    if (no.tagName === 'EM' || no.tagName === 'I' || /italic/.test(no.getAttribute('style') || '')) novo.i = true;
    if (no.tagName === 'A') {
      const href = no.getAttribute('href') || '';
      if (!/^https?:/i.test(href)) return saida; // atalho para arquivo do computador: não abre fora dele
      novo.link = href;
    }
    no.childNodes.forEach(function (filho) { trechos(filho, novo, saida); });
    return saida;
  }

  function temTexto(runs) {
    return runs.some(function (r) { return r.t.trim(); });
  }

  function texto(saida, runs, opcoes) {
    if (temTexto(runs)) saida.push(Object.assign({ runs: runs, tam: 9.5, depois: 5 }, opcoes));
  }

  function rotulo(saida, el, opcoes) {
    const runs = trechos(el).map(function (r) {
      return Object.assign({}, r, { t: acentuar(r.t).toUpperCase(), b: true });
    });
    texto(saida, runs, Object.assign({ tam: 7.5, cor: 'cinza', antes: 5, depois: 4, junto: true }, opcoes));
  }

  function filhos(el, contexto) {
    const saida = [];
    lerFilhos(el, saida, contexto);
    return saida;
  }

  function lerFilhos(el, saida, contexto) {
    let soltos = [];
    const soltar = function () { texto(saida, soltos); soltos = []; };
    el.childNodes.forEach(function (no) {
      const bloco = no.nodeType === 1 &&
        (!EM_LINHA.has(no.tagName) || no.matches(ROTULOS) || no.matches(DESTAQUES) || no.matches('.pill,.term'));
      if (bloco) { soltar(); ler(no, saida, contexto); } else trechos(no, {}, soltos);
    });
    soltar();
  }

  function recuar(itens, quanto) {
    itens.forEach(function (item) {
      if (item.colunas) item.colunas.forEach(function (coluna) { recuar(coluna, 0); });
      item.recuo = (item.recuo || 0) + quanto;
    });
    return itens;
  }

  function lista(el, saida, contexto) {
    const itens = Array.from(el.children).filter(function (li) { return !li.matches(FORA); }).map(function (li) {
      return { runs: trechos(li, /italic/.test(li.getAttribute('style') || '') ? { i: true } : {}), tam: 9.5, depois: 5, recuo: 11, marca: '•' };
    }).filter(function (item) { return temTexto(item.runs); });
    const tamanho = itens.reduce(function (soma, item) { return soma + item.runs.reduce(function (s, r) { return s + r.t.length; }, 0); }, 0);
    // Itens curtos cabem bem em duas colunas; textos longos e endereços usam a folha toda.
    const folhaToda = tamanho / itens.length > 150 || /https?:\S{45}/.test(el.textContent);
    if (contexto.estreito || itens.length < 4 || folhaToda) { itens.forEach(function (item) { saida.push(item); }); return; }
    for (let i = 0; i < itens.length; i += 2) {
      saida.push({ colunas: [[itens[i]], itens[i + 1] ? [itens[i + 1]] : []], depois: 2 });
    }
  }

  function grade(el, saida, contexto) {
    const celulas = Array.from(el.children).filter(function (c) { return !c.matches(FORA); });
    const quantas = el.matches('.grid-3') ? 3 : 2;
    const larga = el.querySelector('.acc-list,.dt-list,.grid') ||
      (quantas === 3 && celulas.some(function (c) { return c.textContent.trim().length > 260; }));
    if (contexto.estreito || larga) {
      celulas.forEach(function (c) { ler(c, saida, contexto); });
      return;
    }
    for (let i = 0; i < celulas.length; i += quantas) {
      const linha = celulas.slice(i, i + quantas).map(function (c) { return filhos(c, { estreito: true }); });
      while (linha.length < quantas) linha.push([]);
      saida.push({ colunas: linha, regua: true, antes: 4, depois: 10 });
    }
  }

  function ler(el, saida, contexto) {
    if (el.matches(FORA)) return;
    contexto = contexto || {};
    const e = function (seletor) { return el.matches(seletor); };
    const um = function (seletor) { return el.querySelector(seletor); };
    const sub = { estreito: contexto.estreito };

    if (el.tagName.toLowerCase() === 'svg') return grafico(el, saida);
    if (el.tagName === 'IMG') { saida.push({ imagem: el, antes: 6, depois: 10 }); return; }
    if (e('.section-h')) {
      const lado = um('.mini:not(:has(a))');
      const nota = lado ? acentuar(lado.textContent.trim()) : '';
      rotulo(saida, el, { tam: 9, cor: 'verde', antes: 16, depois: 3, direita: nota[0] === '/' ? '' : nota });
      saida.push({ linha: true, depois: 7, junto: true });
      return;
    }
    if (e(ROTULOS)) return rotulo(saida, el);
    if (e(DESTAQUES)) { // valor curto em destaque; frase longa como texto comum
      const curto = el.textContent.trim().length <= 70;
      return texto(saida, trechos(el, curto ? { b: true } : {}), { tam: curto ? 11 : 9.5, depois: 5 });
    }
    if (e('.grid,.kpi-grid')) return grade(el, saida, contexto);
    if (e('.quadro-card')) return texto(saida, trechos(um('.big-quote') || el), { tam: 14, barra: 'verde', antes: 6, depois: 14 });
    if (e('.callout,blockquote')) return texto(saida, trechos(el, { i: true }), { tam: 11, barra: 'verde', antes: 4, depois: 8 });
    if (e('.pill-list,.terms')) {
      const pilulas = [];
      Array.from(el.children).forEach(function (p, i) { if (i) pilulas.push({ t: '  |  ' }); trechos(p, {}, pilulas); });
      return texto(saida, pilulas);
    }
    if (e('ul,ol')) return lista(el, saida, contexto);
    if (e('dl')) {
      const nomes = Array.from(el.querySelectorAll('dt'));
      nomes.forEach(function (dt) {
        const nome = [];
        rotulo(nome, dt, { antes: 2, junto: false });
        saida.push({ colunas: [nome, [{ runs: trechos(dt.nextElementSibling), tam: 9.5 }]], larguras: [0.24, 0.76], depois: 5 });
      });
      return;
    }
    if (e('.step')) {
      const passo = [];
      texto(passo, trechos(um('.step-title'), { b: true }), { tam: 11, depois: 3, marca: um('.step-num').textContent.trim(), junto: true });
      if (um('.step-desc')) texto(passo, trechos(um('.step-desc')), { depois: 9 });
      recuar(passo, 26).forEach(function (item) { saida.push(item); });
      return;
    }
    if (e('.opp-item')) {
      return texto(saida, trechos(um('.opp-text')), { recuo: 26, marca: um('.opp-num').textContent.replace(/[[\]]/g, ''), depois: 7 });
    }
    if (e('.acc')) {
      const titulo = trechos(um('.acc-title'), { b: true }).map(function (r) { return Object.assign(r, { t: acentuar(r.t) }); });
      const meta = um('.acc-meta');
      texto(saida, titulo, { tam: 12, antes: 12, depois: 3, junto: true, direita: meta ? acentuar(meta.textContent.trim()) : '' });
      saida.push({ linha: true, depois: 7, junto: true });
      if (um('.acc-body')) lerFilhos(um('.acc-body'), saida, sub);
      return;
    }
    if (e('.objecao')) {
      rotulo(saida, um('.objecao-n'), { antes: 14, depois: 2 });
      texto(saida, trechos(um('.objecao-quote'), { b: true }), { tam: 12.5, depois: 8, junto: true });
      if (um('.objecao-body')) lerFilhos(um('.objecao-body'), saida, sub);
      return;
    }
    if (e('.alert-neon')) {
      filhos(el, sub).forEach(function (item) { saida.push(Object.assign(item, { barra: 'ocre' })); });
      return;
    }
    if (e('.comp-row')) {
      const preco = um('.comp-price');
      const dados = [];
      Array.from(el.children).forEach(function (c) { if (c !== preco) ler(c, dados, { estreito: true }); });
      saida.push({ colunas: [dados, preco ? [{ runs: trechos(preco), tam: 9 }] : []], larguras: [0.66, 0.34], regua: true, antes: 2, depois: 4 });
      return;
    }
    if (e('.yt-video-card')) {
      const video = [];
      texto(video, trechos(um('.yt-title'), { b: true }), { tam: 11, antes: 8, depois: 2, marca: (um('.yt-rank') || el).textContent.trim().slice(0, 3), junto: true });
      if (um('.yt-canal')) texto(video, trechos(um('.yt-canal')), { tam: 8.5, cor: 'cinza', depois: 1, junto: true });
      if (um('.yt-meta')) texto(video, trechos(um('.yt-meta')), { tam: 8.5, cor: 'cinza' });
      if (um('.yt-detail')) lerFilhos(um('.yt-detail'), video, { estreito: true });
      recuar(video, 22).forEach(function (item) { saida.push(item); });
      return;
    }
    if (e('.yt-thumb-detail')) {
      return texto(saida, trechos(el).map(function (r, i) { return i ? r : Object.assign(r, { t: acentuar(r.t) }); }), { depois: 2 });
    }
    if (e('.bar-row')) {
      saida.push({ proporcao: parseFloat(um('.bar-fill').style.width) || 0, nome: trechos(um('.bar-label')), valor: um('.bar-val').textContent.trim(), depois: 4 });
      return;
    }
    if (e('table')) {
      const linhas = Array.from(el.querySelectorAll('tr')).map(function (tr) {
        const cabecalho = !!tr.querySelector('th');
        const celulas = Array.from(tr.children).map(function (c) {
          const celula = [];
          if (cabecalho) rotulo(celula, c, { antes: 0, junto: false }); else texto(celula, trechos(c), { tam: 9 });
          return celula;
        });
        return { colunas: celulas, regua: !cabecalho, junto: cabecalho, depois: 3 };
      });
      // Coluna que só tinha atalho para arquivo ficaria vazia.
      const cheia = function (_, i) { return linhas.some(function (l) { return !l.junto && l.colunas[i] && l.colunas[i].length; }); };
      linhas.forEach(function (l) {
        l.colunas = l.colunas.filter(cheia);
        if (l.colunas.length) saida.push(l);
      });
      return;
    }
    if (e('h1,.doc-title')) return texto(saida, trechos(el, { b: true }), { tam: 16, antes: 4, depois: 6, junto: true });
    if (e('h2')) return texto(saida, trechos(el, { b: true }), { tam: 14, depois: 7, junto: true });
    if (e('h3,h4,h5,h6')) return texto(saida, trechos(el, { b: true }), { tam: 11, antes: 5, depois: 4, junto: true });
    if (e('.doc-block')) { saida.push({ linha: true, antes: 8, depois: 6, junto: true }); lerFilhos(el, saida, sub); return; }
    if (e('.arg-body')) return texto(saida, trechos(el), { depois: 5 });
    if (e('.kpi-foot,.comp-links,.chart-foot,.doc-meta')) {
      return texto(saida, trechos(el).map(function (r) { return Object.assign(r, { t: acentuar(r.t) }); }), { tam: 8.5, cor: 'cinza' });
    }

    lerFilhos(el, saida, sub);
  }

  // Gráfico de linha da pesquisa. Os outros desenhos repetem números que já estão no texto.
  function grafico(svg, saida) {
    const linha = svg.querySelector('polyline');
    const anos = Array.from(svg.querySelectorAll('text'));
    if (!linha || !anos.length) return;
    const pontos = linha.getAttribute('points').trim().split(/\s+/).map(function (p) { return p.split(',').map(Number); });
    saida.push({ grafico: pontos, anos: anos.map(function (t) { return [Number(t.getAttribute('x')), t.textContent]; }), depois: 8 });
  }

  // As objeções aparecem na Identidade do Produto e, iguais, na do Consumidor. No PDF
  // seriam páginas repetidas: fica só a primeira vez.
  function objecoesRepetidas() {
    const vistas = new Set();
    const repetidas = new Set();
    document.querySelectorAll('.section .objecao').forEach(function (objecao) {
      const chave = Array.from(objecao.querySelectorAll('.objecao-quote,.objecao-body'))
        .map(function (parte) { return parte.textContent.replace(/\s+/g, ' ').trim(); }).join('|');
      if (vistas.has(chave)) repetidas.add(objecao);
      vistas.add(chave);
    });
    document.querySelectorAll('.section-h + .objecao').forEach(function (primeira) {
      let item = primeira;
      while (item && repetidas.has(item)) item = item.nextElementSibling;
      if (!item || !item.classList.contains('objecao')) repetidas.add(primeira.previousElementSibling);
    });
    return repetidas;
  }

  function lerPainel() {
    const repetidas = objecoesRepetidas();
    const secoes = [];
    Object.keys(TITULOS).forEach(function (id) {
      const pagina = document.querySelector('#section-' + id + ' .page');
      if (!pagina || pagina.querySelector('.placeholder-box')) return;
      const itens = [];
      Array.from(pagina.children).forEach(function (el) {
        if (!el.matches('.page-head') && !repetidas.has(el)) ler(el, itens, {});
      });
      if (itens.length) secoes.push({ id: id, titulo: TITULOS[id], itens: itens });
    });
    return secoes;
  }

  // ----- desenho do PDF -----

  async function desenhar(secoes, produto, quadro) {
    const L = window.PDFLib;
    const doc = await L.PDFDocument.create();
    const F = L.StandardFonts;
    const fontes = {
      n: await doc.embedFont(F.Helvetica), b: await doc.embedFont(F.HelveticaBold),
      i: await doc.embedFont(F.HelveticaOblique), bi: await doc.embedFont(F.HelveticaBoldOblique)
    };
    const cores = {
      texto: L.rgb(0.13, 0.13, 0.13), cinza: L.rgb(0.42, 0.42, 0.4), verde: L.rgb(0.29, 0.4, 0.09),
      ocre: L.rgb(0.54, 0.39, 0.08), linha: L.rgb(0.85, 0.86, 0.82), fundo: L.rgb(0.92, 0.93, 0.9)
    };
    const aceitos = new Set(fontes.n.getCharacterSet());
    const TROCAS = { '→': '->', '←': '<-', '↗': '', '✓': '•', '✔': '•', '✅': '•', '▸': '•', '●': '•', '≥': '>=', '≤': '<=', '≠': '!=', '≈': '~', '−': '-', '★': '*' };

    // As fontes padrão do PDF cobrem o português; o que não existe nelas (emoji) sai.
    function limpar(t) {
      return Array.from(t).map(function (c) {
        if (c === '\n' || aceitos.has(c.codePointAt(0))) return c;
        if (TROCAS[c] !== undefined) return TROCAS[c];
        if (/\s/.test(c)) return ' ';
        return Array.from(c.normalize('NFKD')).filter(function (x) { return aceitos.has(x.codePointAt(0)); }).join('');
      }).join('');
    }

    // Letra por letra: medindo a palavra inteira, a pdf-lib desconta o ajuste entre letras
    // (como em "Te"), mas não o aplica ao desenhar, e as palavras saem coladas.
    const medidas = new Map();
    function largura(t, fonte, tam) {
      let soma = 0;
      for (const c of t) {
        if (!medidas.has(fonte + c)) medidas.set(fonte + c, fontes[fonte].widthOfTextAtSize(c, 100));
        soma += medidas.get(fonte + c);
      }
      return soma * tam / 100;
    }

    // Quebra os trechos em linhas que cabem em w.
    function quebrar(runs, tam, w) {
      const linhas = [];
      let linha = [], x = 0;
      const fechar = function () {
        while (linha.length && !linha[linha.length - 1].t.trim()) linha.pop();
        linhas.push(linha); linha = []; x = 0;
      };
      runs.forEach(function (r) {
        const fonte = (r.b ? 'b' : '') + (r.i ? 'i' : '') || 'n';
        limpar(r.t).split(/(\n|\s+)/).forEach(function (p) {
          if (!p) return;
          if (p === '\n') return fechar();
          if (!p.trim()) { if (!linha.length) return; p = ' '; }
          let lp = largura(p, fonte, tam);
          if (x + lp > w && linha.length && p !== ' ') fechar();
          while (lp > w && p.length > 1) { // link ou palavra maior que a linha
            let n = p.length - 1;
            while (n > 1 && largura(p.slice(0, n), fonte, tam) > w) n--;
            linha.push({ t: p.slice(0, n), x: 0, w: largura(p.slice(0, n), fonte, tam), fonte: fonte, link: r.link });
            fechar();
            p = p.slice(n); lp = largura(p, fonte, tam);
          }
          linha.push({ t: p, x: x, w: lp, fonte: fonte, link: r.link });
          x += lp;
        });
      });
      if (linha.length) fechar();
      return linhas;
    }

    const entrelinha = function (item) { return item.tam * (item.tam > 11 ? 1.3 : 1.48); };
    const espaco = function (item) { return (item.recuo || 0) + (item.barra ? 13 : 0); };

    function linhasDe(item, w) {
      if (!item.linhas || item.larguraUsada !== w) {
        item.linhas = quebrar(item.runs, item.tam, w - espaco(item) - (item.direita ? 150 : 0));
        item.larguraUsada = w;
      }
      return item.linhas;
    }

    function larguras(item, w) {
      const n = item.colunas.length, vao = 18, livre = w - (item.recuo || 0) - vao * (n - 1);
      return item.colunas.map(function (_, i) { return livre * (item.larguras ? item.larguras[i] : 1 / n); });
    }

    // Altura do conteúdo, sem o espaço antes e depois.
    function corpo(item, w) {
      if (item.runs) return linhasDe(item, w).length * entrelinha(item);
      if (item.colunas) {
        const ls = larguras(item, w);
        return (item.regua ? 8 : 0) + Math.max.apply(null, item.colunas.map(function (c, i) { return pilha(c, ls[i]); }));
      }
      if (item.proporcao !== undefined) return Math.max(1, quebrar(item.nome, 9, 130).length) * 13;
      if (item.grafico) return 92;
      if (item.imagem) return item.dados ? tamanhoImagem(item, w).height : 0;
      return 1;
    }

    function pilha(itens, w) {
      return itens.reduce(function (soma, item, i) {
        return soma + (i ? item.antes || 0 : 0) + corpo(item, w) + (item.depois || 0);
      }, 0);
    }

    function tamanhoImagem(item, w) {
      return item.dados.scaleToFit(w, 560);
    }

    let folha, y;
    const novaFolha = function () { folha = doc.addPage([LARGURA, ALTURA]); y = ALTURA - TOPO; };

    function escrever(linha, x, yTopo, item) {
      const base = yTopo - item.tam * 1.05;
      linha.forEach(function (p) {
        folha.drawText(p.t, { x: x + p.x, y: base, size: item.tam, font: fontes[p.fonte], color: p.link ? cores.verde : cores[item.cor || 'texto'] });
        if (p.link) {
          folha.node.addAnnot(doc.context.register(doc.context.obj({
            Type: 'Annot', Subtype: 'Link', Border: [0, 0, 0],
            Rect: [x + p.x, base - 2, x + p.x + p.w, base + item.tam],
            A: { Type: 'Action', S: 'URI', URI: L.PDFString.of(encodeURI(decodeURI_(p.link))) }
          })));
        }
      });
    }
    function decodeURI_(u) { try { return decodeURI(u); } catch (_) { return u; } }

    // Desenha um item inteiro com o topo em yTopo. Para texto, dá para pedir só um pedaço.
    function pintar(item, x, yTopo, w, de, ate) {
      x += item.recuo || 0;
      if (item.runs) {
        const linhas = linhasDe(item, w), passo = entrelinha(item);
        de = de || 0; ate = ate === undefined ? linhas.length : ate;
        if (item.barra) folha.drawRectangle({ x: x, y: yTopo - (ate - de) * passo, width: 2.5, height: (ate - de) * passo, color: cores[item.barra] });
        if (item.marca && !de) {
          const marca = { tam: item.marca === '•' ? item.tam : 9, cor: 'verde' };
          escrever([{ t: limpar(item.marca), x: 0, w: 0, fonte: 'b' }], x - item.recuo, yTopo - (item.tam - marca.tam), marca);
        }
        if (item.direita && !de) {
          const t = limpar(item.direita);
          escrever([{ t: t, x: 0, w: 0, fonte: 'n' }], x + w - largura(t, 'n', 8), yTopo - (item.tam - 8) * 1.05, { tam: 8, cor: 'cinza' });
        }
        for (let i = de; i < ate; i++) escrever(linhas[i], x + (item.barra ? 13 : 0), yTopo - (i - de) * passo, item);
      } else if (item.colunas) {
        const ls = larguras(item, w);
        item.colunas.forEach(function (coluna, c) {
          if (item.regua) folha.drawRectangle({ x: x, y: yTopo - 0.6, width: ls[c], height: 0.6, color: cores.linha });
          let yc = yTopo - (item.regua ? 8 : 0);
          coluna.forEach(function (sub, i) {
            yc -= i ? sub.antes || 0 : 0;
            pintar(sub, x, yc, ls[c]);
            yc -= corpo(sub, ls[c]) + (sub.depois || 0);
          });
          x += ls[c] + 18;
        });
      } else if (item.proporcao !== undefined) {
        quebrar(item.nome, 9, 130).forEach(function (linha, i) { escrever(linha, x, yTopo - i * 13, { tam: 9 }); });
        const trilho = w - 210;
        folha.drawRectangle({ x: x + 142, y: yTopo - 9, width: trilho, height: 5, color: cores.fundo });
        folha.drawRectangle({ x: x + 142, y: yTopo - 9, width: Math.max(1.5, trilho * item.proporcao / 100), height: 5, color: cores.verde });
        const v = limpar(item.valor);
        escrever([{ t: v, x: 0, w: 0, fonte: 'b' }], x + w - largura(v, 'b', 9), yTopo, { tam: 9 });
      } else if (item.grafico) {
        const maiorX = Math.max.apply(null, item.grafico.map(function (p) { return p[0]; })) || 1;
        const px = function (v) { return x + v / maiorX * w; }, py = function (v) { return yTopo - v / 120 * 72; };
        folha.drawRectangle({ x: x, y: py(120), width: w, height: 0.6, color: cores.linha });
        item.grafico.slice(1).forEach(function (p, i) {
          const antes = item.grafico[i];
          folha.drawLine({ start: { x: px(antes[0]), y: py(antes[1]) }, end: { x: px(p[0]), y: py(p[1]) }, thickness: 1.6, color: cores.verde });
        });
        item.anos.forEach(function (a) {
          const t = limpar(a[1]), lt = largura(t, 'n', 8);
          escrever([{ t: t, x: 0, w: 0, fonte: 'n' }], Math.min(Math.max(px(a[0]) - lt / 2, x), x + w - lt), yTopo - 76, { tam: 8, cor: 'cinza' });
        });
      } else if (item.imagem) {
        if (!item.dados) return;
        const t = tamanhoImagem(item, w);
        folha.drawImage(item.dados, { x: x + (w - t.width) / 2, y: yTopo - t.height, width: t.width, height: t.height });
      } else {
        folha.drawRectangle({ x: x, y: yTopo - 0.6, width: w - (item.recuo || 0), height: 0.6, color: cores.linha });
      }
    }

    const CHEIA = ALTURA - TOPO - BASE;

    // Espaço mínimo para o item i não ficar cortado nem deixar um título sozinho.
    function minimo(itens, i) {
      const item = itens[i];
      let h = corpo(item, UTIL);
      if (item.runs && !item.junto) h = Math.min(h, entrelinha(item) * (linhasDe(item, UTIL).length < 4 ? 3 : 2));
      if (item.junto && itens[i + 1]) h += (item.depois || 0) + (itens[i + 1].antes || 0) + minimo(itens, i + 1);
      return Math.min(h, CHEIA);
    }

    function correr(itens) {
      itens.forEach(function (item, i) {
        const noTopo = y > ALTURA - TOPO - 1;
        if (!noTopo) y -= item.antes || 0;
        if (item.colunas && corpo(item, UTIL) > CHEIA) { // coluna maior que a folha: vira texto corrido
          item.colunas.forEach(correr);
          return;
        }
        if (y - minimo(itens, i) < BASE) novaFolha();
        if (item.runs) {
          const linhas = linhasDe(item, UTIL), passo = entrelinha(item);
          let de = 0;
          while (de < linhas.length) {
            let cabem = Math.max(1, Math.floor((y - BASE) / passo + 0.01));
            if (linhas.length - de - cabem === 1 && cabem > 2) cabem--; // não deixa uma linha sozinha na folha seguinte
            const ate = Math.min(linhas.length, de + cabem);
            pintar(item, MARGEM, y, UTIL, de, ate);
            y -= (ate - de) * passo;
            de = ate;
            if (de < linhas.length) novaFolha();
          }
        } else {
          pintar(item, MARGEM, y, UTIL);
          y -= corpo(item, UTIL);
        }
        y -= item.depois || 0;
      });
    }

    // Imagens: o navegador não deixa ler arquivo local; no app deixa.
    let imagensFora = 0;
    for (const secao of secoes) {
      for (const item of secao.itens) {
        if (!item.imagem) continue;
        try {
          item.dados = await doc.embedJpg(paraJpg(item.imagem));
        } catch (_) {
          imagensFora++;
          item.runs = [{ t: 'Imagem no arquivo: ' + (item.imagem.getAttribute('src') || ''), i: true }];
          item.tam = 9; item.cor = 'cinza';
        }
      }
    }

    // Capa
    novaFolha();
    y = 520;
    correr([
      { runs: [{ t: 'FLUXO CRIATIVO', b: true }], tam: 9, cor: 'verde', depois: 12 },
      { runs: [{ t: produto, b: true }], tam: 34, depois: 20 }
    ].concat(quadro ? [{ runs: [{ t: quadro }], tam: 15, barra: 'verde', depois: 34 }] : [])
      .concat([{ runs: [{ t: 'Exportado em ' + new Date().toLocaleDateString('pt-BR') }], tam: 9, cor: 'cinza' }]));

    novaFolha();
    secoes.forEach(function (secao, i) {
      if (i && y < ALTURA * 0.3) novaFolha(); else if (i) y -= 22;
      correr([
        { runs: [{ t: secao.titulo, b: true }], tam: 21, depois: 6, junto: true },
        { linha: true, depois: 12, junto: true }
      ].concat(secao.itens));
    });

    const paginas = doc.getPages();
    paginas.forEach(function (p, i) {
      if (!i) return;
      folha = p;
      const n = (i + 1) + ' / ' + paginas.length;
      escrever([{ t: limpar(produto), x: 0, w: 0, fonte: 'n' }], MARGEM, 38, { tam: 8, cor: 'cinza' });
      escrever([{ t: n, x: 0, w: 0, fonte: 'n' }], LARGURA - MARGEM - largura(n, 'n', 8), 38, { tam: 8, cor: 'cinza' });
    });

    doc.setTitle(produto + ' - Fluxo Criativo');
    doc.setLanguage('pt-BR');
    return { bytes: await doc.save(), imagensFora: imagensFora };
  }

  function paraJpg(img) {
    const escala = Math.min(1, 1800 / (img.naturalWidth || 1));
    const tela = document.createElement('canvas');
    tela.width = Math.round(img.naturalWidth * escala);
    tela.height = Math.round(img.naturalHeight * escala);
    const c = tela.getContext('2d');
    c.fillStyle = '#fff';
    c.fillRect(0, 0, tela.width, tela.height);
    c.drawImage(img, 0, 0, tela.width, tela.height);
    return tela.toDataURL('image/jpeg', 0.88);
  }

  // ----- botão -----

  function avisar(mensagem) {
    let aviso = document.getElementById('pdf-aviso');
    if (!aviso) {
      aviso = document.createElement('div');
      aviso.id = 'pdf-aviso';
      aviso.setAttribute('role', 'status');
      aviso.style.cssText = 'position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:9999;max-width:440px;' +
        'padding:14px 20px;background:var(--ink-3);border:1px solid var(--neon-deep);border-radius:var(--r-md);' +
        'color:var(--text-hi);font-size:13px;line-height:1.5;text-align:center;';
      document.body.appendChild(aviso);
    }
    aviso.textContent = mensagem;
    aviso.hidden = false;
    clearTimeout(avisar.relogio);
    avisar.relogio = setTimeout(function () { aviso.hidden = true; }, 9000);
  }

  function carregarPdfLib() {
    if (window.PDFLib) return Promise.resolve();
    return new Promise(function (ok, falha) {
      const s = document.createElement('script');
      s.src = PDF_LIB;
      s.onload = ok;
      s.onerror = function () { falha(new Error('pdf-lib não carregou')); };
      document.head.appendChild(s);
    });
  }

  // Abre a janela "Salvar como" do sistema. Onde ela não pode ser aberta pela página
  // (Safari, Firefox, painel dentro de outra página), o arquivo é baixado.
  // Devolve false quando a pessoa cancela.
  async function salvar(bytes, nome) {
    if (window.showSaveFilePicker) {
      try {
        const arquivo = await window.showSaveFilePicker({
          suggestedName: nome,
          startIn: 'downloads',
          types: [{ description: 'PDF', accept: { 'application/pdf': ['.pdf'] } }]
        });
        const escrita = await arquivo.createWritable();
        await escrita.write(bytes);
        await escrita.close();
        return true;
      } catch (erro) {
        if (erro.name === 'AbortError') return false;
      }
    }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
    link.download = nome;
    link.click();
    // O endereço precisa valer enquanto houver uma janela de salvar aberta.
    setTimeout(function () { URL.revokeObjectURL(link.href); }, 600000);
    return true;
  }

  let gerando = false;

  async function exportarPDF() {
    if (gerando) return;
    gerando = true;
    try {
      const secoes = lerPainel();
      if (!secoes.some(function (s) { return s.id !== 'visao-geral'; })) {
        avisar('Ainda não há informações para exportar. Crie o produto no Claude com /produto-novo e volte aqui.');
        return;
      }
      avisar('Gerando o PDF...');
      const nomeEl = document.getElementById('sidebar-product');
      const quadroEl = document.querySelector('#section-quadro .big-quote');
      const produto = (nomeEl && nomeEl.textContent.trim()) || 'Produto';
      const quadro = quadroEl ? quadroEl.textContent.trim().replace(/^"|"$/g, '') : '';
      await carregarPdfLib();
      const pdf = await desenhar(secoes, produto, quadro);
      const nome = (produto + ' - Fluxo Criativo').replace(/[\\/:*?"<>|]+/g, ' ').replace(/\s+/g, ' ').trim() + '.pdf';
      const salvo = await salvar(pdf.bytes, nome);
      if (!salvo) avisar('O PDF não foi salvo.');
      else avisar(pdf.imagensFora
        ? 'PDF pronto, mas a imagem da Furadeira ficou de fora: o navegador não deixa ler. Para ela sair, exporte pelo app do Fluxo Criativo.'
        : 'PDF pronto: ' + nome);
    } catch (erro) {
      console.error('Exportar PDF:', erro);
      avisar('Não consegui gerar o PDF. Atualize o projeto no Claude com /atualizar-projeto e tente de novo.');
    } finally {
      gerando = false;
    }
  }

  // Painéis antigos trazem o botão ligado direto na impressão do navegador.
  document.querySelectorAll('.btn-export').forEach(function (botao) {
    botao.onclick = exportarPDF;
  });
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 'p') {
      e.preventDefault();
      exportarPDF();
    }
  });

  window.exportarPDF = exportarPDF;
})();
