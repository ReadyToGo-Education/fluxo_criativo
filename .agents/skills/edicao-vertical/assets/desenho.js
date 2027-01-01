/* Desenho à mão do estilo Rabisco (references/estilos/rabisco.md).
   Uma cena tem uma ou duas áreas (a coluna de um lado da pessoa, os dois lados, a faixa de cima ou a tela toda). Em cada área os itens
   se empilham em linhas, ligados por setas e sinais, no maior tamanho que couber. Cada item entra na palavra dele, traço a traço. */

/* ---------- desenhos do banco, num quadro de 100 x 100: um traço por item da lista, na ordem em que a mão faz ---------- */
const bola = (x, y, r) => {   // a volta passa um pouco do começo, como quem fecha o círculo à mão
  const p = (g, k = 1) => `${(x + r * k * Math.cos(g * Math.PI / 180)).toFixed(1)} ${(y + r * k * Math.sin(g * Math.PI / 180)).toFixed(1)}`;
  return `M${p(-125, 1.05)}A${r} ${r} 0 0 0 ${p(90)}A${r} ${r} 0 0 0 ${p(-80)}A${r} ${r} 0 0 0 ${p(-140, 1.0)}`;
};
const boneco = (x, y, k, braco = 'M26 50C34 42 42 40 50 40C58 40 67 43 75 50') => {
  const m = s => s.replace(/(-?[\d.]+) (-?[\d.]+)/g, (_, a, b) => `${(x + a * k).toFixed(1)} ${(y + b * k).toFixed(1)}`);
  return [bola(x + 50 * k, y + 18 * k, 13 * k), m('M50 31C51 42 49 52 50 62'), m(braco), m('M50 62C46 74 40 84 32 94M50 62C56 74 61 84 69 94')];
};
const FELIZ = 'M50 42C40 38 30 30 24 20M50 42C60 38 70 30 76 20';
const DESENHOS = {
  pessoa: boneco(0, 0, 1),
  feliz: [...boneco(0, 0, 1, FELIZ), 'M45 15V16.5M55 15V16.5', 'M43 21C47 26 54 26 57 21'],
  triste: [...boneco(0, 0, 1, 'M50 40C42 44 36 54 34 64M50 40C58 44 64 54 66 64'), 'M45 15V16.5M55 15V16.5', 'M44 25C47 21 53 21 56 25'],
  pessoas: [...boneco(20, 6, .6), ...boneco(-9, 34, .6), ...boneco(49, 34, .6)],
  acordo: [...boneco(-16, 4, .92, 'M50 44C60 46 66 50 72 50M50 44C44 50 42 58 42 64'), ...boneco(24, 4, .92, 'M50 44C40 46 34 50 28 50M50 44C56 50 58 58 58 64')],
  cachorro: ['M22 92V66C16 54 24 46 38 47H58C63 40 62 30 66 23L61 9L75 17H81C85 23 92 26 96 30C97 38 88 42 80 41C80 52 77 58 75 63V92H65V71H34V92Z', 'M21 58C9 53 5 40 12 29', 'M79 27V28.5'],
  aviao: ['M14 38C34 36 62 37 82 43C94 47 96 54 88 57C66 62 36 62 20 56C15 52 14 44 14 38Z', 'M15 40L8 20L18 19L34 37', 'M46 60L30 82L40 82L64 60', 'M52 66C60 64 70 65 71 70C71 75 58 77 52 75C49 73 49 68 52 66Z', 'M83 44L79 51L91 52'],
  fabrica: ['M10 88V56L28 44V56L46 44V56L64 44V88', 'M70 88V30H82V88', 'M6 88H92', 'M18 88V73H29V88', 'M38 68H45M53 68H59', 'M76 23C70 18 82 14 75 6'],
  loja: ['M12 14H88V33H12Z', 'M12 33C14 42 24 42 27 33C29 42 40 42 43 33C45 42 56 42 58 33C60 42 71 42 73 33C75 42 86 42 88 33', 'M17 41V88H83V41', 'M26 54H48V74H26Z', 'M58 88V56H74V88'],
  casa: ['M8 52L50 14L92 52', 'M19 44V89H81V44', 'M42 89V62H58V89', 'M69 30V15H78V38'],
  turbina: [bola(50, 50, 43), bola(50, 50, 34), bola(50, 50, 8), 'M50 42C54 32 52 24 46 17M57 46C66 42 72 34 73 26M58 53C68 56 77 54 83 48M53 58C58 67 66 72 74 73M47 58C46 68 50 77 56 83M42 54C33 59 28 67 27 75M42 47C32 45 23 48 17 54M47 42C41 34 33 29 25 28'],
  roda: [bola(50, 50, 42), bola(50, 50, 9), 'M50 41V9M50 59V91M9 50H41M59 50H91'],
  relogio: [bola(50, 50, 42), 'M50 13V22M50 78V87M13 50H22M78 50H87', 'M50 26V51L67 55'],
  moeda: [bola(50, 50, 40), 'M62 38C58 29 42 29 41 40C41 51 62 48 62 60C61 71 42 72 38 61', 'M50 22V79'],
  dinheiro: ['M6 26H94V72H6Z', bola(50, 49, 13), 'M55 45C53 41 46 42 46 46C46 50 55 48 54 53C53 57 46 57 45 53M50 39V59', 'M17 37V38M83 60V61', 'M14 82H86'],
  moedas: ['M26 16C26 5 74 5 74 16C74 27 26 27 26 16Z', ...[0, 1, 2, 3, 4].map(i => `M26 ${16 + i * 15}V${31 + i * 15}C26 ${42 + i * 15} 74 ${42 + i * 15} 74 ${31 + i * 15}V${16 + i * 15}`)],
  grafico: ['M12 8V88H95', 'M24 87V62H37V87', 'M47 87V45H60V87', 'M70 87V24H83V87'],
  sobe: ['M12 8V88H95', 'M21 74L42 54L55 63L86 25', 'M69 25L87 24L86 42'],
  desce: ['M12 8V88H95', 'M21 24L42 44L55 35L86 72', 'M69 73L87 73L86 55'],
  site: ['M6 14H94V86H6Z', 'M6 31H94', 'M16 22.5H17M25 22.5H26M34 22.5H35', 'M20 46H52', 'M20 59H80', 'M20 72H66'],
  celular: ['M31 5H69C74 5 77 8 77 13V87C77 92 74 95 69 95H31C26 95 23 92 23 87V13C23 8 26 5 31 5Z', 'M44 13H56', 'M33 27H58V40H33Z', 'M67 49H43V62H67Z', 'M33 71H54V82H33Z'],
  livro: ['M50 25C40 15 24 15 7 19V80C24 76 40 76 50 86C60 76 76 76 93 80V19C76 15 60 15 50 25Z', 'M50 25V86', 'M18 35C26 33 34 34 40 38M18 49C26 47 34 48 40 52M18 63C26 61 34 62 40 66', 'M60 38C66 34 74 33 82 35M60 52C66 48 74 47 82 49M60 66C66 62 74 61 82 63'],
  prancheta: ['M17 16H83V94H17Z', 'M36 8H64V24H36Z', 'M27 40L33 46L42 34', 'M51 41H73', 'M27 60L33 66L42 54', 'M51 61H73', 'M27 80L33 86L42 74', 'M51 81H73'],
  lampada: ['M38 68C38 57 25 51 25 36C25 20 37 11 50 11C63 11 75 20 75 36C75 51 62 57 62 68Z', 'M39 77H61M42 86H58', 'M43 67V48L50 41L57 48V67', 'M14 36H5M86 36H95M21 13L14 6M79 13L86 6'],
  alvo: [bola(46, 54, 40), bola(46, 54, 25), bola(46, 54, 9), 'M46 54L88 12', 'M79 21L81 8L92 -2L93 8L103 9L92 19Z'],
  escudo: ['M50 7C62 15 74 18 87 18C89 52 77 78 50 95C23 78 11 52 13 18C26 18 38 15 50 7Z', 'M33 51L46 64L69 36'],
  cadeado: ['M20 45H80V92H20Z', 'M33 45V30C33 9 67 9 67 30V45', bola(50, 64, 6), 'M50 71V80'],
  coracao: ['M50 90C20 68 7 49 9 32C12 13 38 9 50 31C62 9 88 13 91 32C93 49 80 68 50 90Z'],
  trofeu: ['M30 9H70V34C70 52 61 61 50 61S30 52 30 34Z', 'M30 17H14C14 36 22 45 33 45M70 17H86C86 36 78 45 67 45', 'M50 61V77', 'M32 90C32 81 40 77 50 77S68 81 68 90Z'],
  bandeira: ['M26 95V7', 'M26 10C42 2 56 21 82 11V47C58 57 42 38 26 46'],
  presente: ['M14 45H86V93H14Z', 'M7 28H93V45H7Z', 'M50 28V93', 'M50 28C40 6 21 9 25 21C28 28 42 28 50 28M50 28C60 6 79 9 75 21C72 28 58 28 50 28'],
  calendario: ['M8 17H92V92H8Z', 'M8 36H92', 'M29 7V26M71 7V26', 'M22 49L32 60M32 49L22 60', 'M45 49L55 60M55 49L45 60', 'M68 49L78 60M78 49L68 60', 'M22 71L32 82M32 71L22 82'],
  funil: ['M7 13H93L60 52V79L40 92V52Z', 'M21 29H79'],
  gargalo: ['M3 24H32C40 24 40 42 48 42H60C68 42 66 24 74 24H97', 'M3 78H32C40 78 40 60 48 60H60C68 60 66 78 74 78H97', 'M10 42H26M10 60H26', 'M82 51H96'],
  lupa: [bola(41, 41, 30), 'M63 63L92 92', 'M25 38C27 29 34 24 42 24'],
  megafone: ['M9 41V61H30L72 84V17L30 41Z', 'M30 61L36 88H49L43 68', 'M82 37C91 44 91 57 82 64', 'M90 24C105 38 105 63 90 77'],
  gangorra: ['M3 32L97 62', 'M50 48L33 80H67Z', 'M20 80H80'],
  degraus: ['M4 93H26V74H48V55H70V36H96', 'M83 36V8L98 15L83 22'],
  olho: ['M4 52C24 22 76 22 96 52C76 80 24 80 4 52Z', bola(50, 51, 15), 'M46 46C48 44 51 44 53 45', 'M24 27L18 17M50 22V10M76 27L82 17'],
  raio: ['M58 4L16 56H46L37 96L84 40H53Z'],
  alerta: ['M50 9L95 89H5Z', 'M50 36V63', 'M50 75V77'],
  pergunta: ['M28 32C28 6 74 6 72 34C71 49 50 49 50 67', 'M50 86V88'],
  check: ['M12 54L40 82L90 18'],
  x: ['M16 16L84 84', 'M84 16L16 84'],
  carta: ['M6 20H94V82H6Z', 'M6 20L50 58L94 20'],
  carrinho: ['M4 13H19L33 65H80L93 28H23', bola(39, 81, 7), bola(73, 81, 7)],
  play: ['M6 16H94V84H6Z', 'M41 35V65L66 50Z'],
  mapa: ['M50 95C28 66 20 52 20 36C20 18 33 6 50 6S80 18 80 36C80 52 72 66 50 95Z', bola(50, 36, 11)],
  bomba: [bola(44, 60, 32), 'M64 34L72 26', 'M72 26C78 18 86 22 88 14', 'M93 8L97 3M95 15L101 16M88 5L86 -2'],
};

/* ---------- letra: Rabisco escreve minúsculo e redondo; o Quadro, em maiúsculas de pincel, com a primeira letra maior ---------- */
const MAO = QUADRO ? {fam: 'Edu SA Hand', url: 'Edu+SA+Hand:wght@700', peso: 700, vao: .035} : {fam: 'Gochi Hand', url: 'Gochi+Hand', peso: 400, vao: 0};
const TRACO = QUADRO ? 9 : 8.5;
/* tamanhos num quadro de 1080: palavra curta, palavra, grande, rótulo do desenho, item de lista, palavra da seta; e a distância entre as linhas */
const TAM = QUADRO ? {curta: 72, palavra: 64, grande: 108, rotulo: 56, lista: 54, seta: 46} : {curta: 124, palavra: 98, grande: 168, rotulo: 88, lista: 80, seta: 70};
const ENTRE = QUADRO ? 1.3 : 1.04, SOBE = QUADRO ? 1.02 : .84;
const regua = document.createElement('canvas').getContext('2d');
let LETRA = '';
/* os pedaços de uma linha: [texto, tamanho] */
function pedacos(t, f) {
  t = String(t ?? '');
  if (!QUADRO) return [[t, f]];
  return t.toUpperCase().split(/(\s+)/).filter(Boolean).flatMap(w => /\d|\$/.test(w) || w.length < 3 ? [[w, f * 1.1]] : [[w[0], f * 1.22], [w.slice(1), f]]);
}
function comprido(t, f) {
  return pedacos(t, f).reduce((s, [p, k]) => { regua.font = `${MAO.peso} ${k}px ${LETRA}`; return s + regua.measureText(p).width + p.length * k * MAO.vao; }, 0);
}
/* quebra em até "max" linhas parecidas; "\n" no texto quebra onde a pessoa pediu */
function quebra(t, f, larg, max = 2) {
  t = String(t ?? '').trim().replace(/(R\$|\d) (?=\d|%)/g, '$1\u00a0');
  if (t.includes('\n')) return t.split('\n').map(s => s.trim());
  const ps = t.split(/ +/);
  if (comprido(t, f) <= larg || ps.length === 1 || max === 1) return [t];
  let melhor = null;
  const tenta = (i, ls) => {
    if (i === ps.length) { const m = Math.max(...ls.map(l => comprido(l, f))) + ls.length * f * .4; if (!melhor || m < melhor.m) melhor = {m, ls}; return; }
    if (ls.length < max) for (let j = i + 1; j <= ps.length; j++) if (ls.length + 1 < max || j === ps.length) tenta(j, [...ls, ps.slice(i, j).join(' ')]);
  };
  tenta(0, []);
  return melhor.ls;
}

function rabisco() {
  const VERT = P.formato === 'vertical', prog = P.prog ?? 1;
  LETRA = getComputedStyle(document.documentElement).getPropertyValue('--fonte-mao') || 'cursive';
  let lugar = d.lugar || (VERT ? 'topo' : 'ponta-esquerda');
  if (VERT && lugar !== 'cheio') lugar = 'topo';
  const itens = (d.itens || []).slice(0, {lados: 8, cheio: 6}[lugar] || 4);
  // itens "pronto" (a lista que volta com um item a mais) já aparecem desenhados; os outros entram um por etapa
  const ordem = []; itens.forEach((it, i) => { if (!it.pronto) ordem.push(i); });
  const fase = i => { if (itens[i].pronto) return 1; const j = ordem.indexOf(i); return j < ate - 1 ? 1 : (j === ate - 1 ? prog : 0); };
  const parte = (p, a, b) => Math.max(0, Math.min(1, (p - a) / (b - a)));

  // lista numerada: "1 distância" ou numero: 1. O número vai dentro de uma bola feita à mão
  itens.forEach(it => { const m = /^(\d{1,2})[ .)\-]+(?=\D)(.+)$/.exec(it.texto || ''); if (it.numero != null) { it.n_ = String(it.numero); it.t_ = it.texto; }
    else if (m && !it.icone && (d.titulo || itens.filter(x => /^\d{1,2}[ .)\-]+\D/.test(x.texto || '')).length > 1)) { it.n_ = m[1]; it.t_ = m[2]; } else it.t_ = it.texto; });

  // áreas: x0, x1, y0, y1. A legenda fica embaixo; com o nome da pessoa na tela, a coluna da esquerda acaba antes dele
  const pe = P.ocupado ? 670 : 850;
  const A = VERT
    ? (lugar === 'cheio' ? [{x0: 90, x1: 990, y0: 300, y1: 1480, col: true}] : [{x0: 60, x1: 1020, y0: 270, y1: 790, col: false}])
    : {lados: [{x0: 70, x1: 610, y0: 70, y1: pe, col: true, lado: 'esquerda'}, {x0: 1310, x1: 1850, y0: 70, y1: P.ocupado === 'tudo' ? pe : 850, col: true, lado: 'direita'}],
       'ponta-esquerda': [{x0: 70, x1: 610, y0: 70, y1: pe, col: true}], 'ponta-direita': [{x0: 1310, x1: 1850, y0: 70, y1: P.ocupado === 'tudo' ? pe : 850, col: true}],
       esquerda: [{x0: 80, x1: 880, y0: 70, y1: pe, col: true}], direita: [{x0: 1040, x1: 1840, y0: 70, y1: P.ocupado === 'tudo' ? pe : 850, col: true}],
       topo: [{x0: 120, x1: 1800, y0: 60, y1: 440, col: false}], cheio: [{x0: 120, x1: 1800, y0: 110, y1: 850, col: false}]}[lugar] || [{x0: 70, x1: 610, y0: 70, y1: pe, col: true}];
  let lado = 'esquerda';
  const semLado = !itens.some(it => it.lado);
  itens.forEach((it, i) => { lado = it.lado || (semLado && lugar === 'lados' && i >= Math.max(4, Math.ceil(itens.length / 2)) ? 'direita' : lado); it.i = i; it.area = A.length > 1 && lado === 'direita' ? 1 : 0; });

  const out = {svg: '', fotos: '', txt: ''};
  const corre = p => p >= 1 ? '' : `data-anda="1" data-p="${p.toFixed(3)}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${(1 - p).toFixed(3)}"`;
  const risco = (dd, p, {cls = '', larg = TRACO, extra = ''} = {}) => p <= 0 ? '' : `<path class="traco ${cls}" style="stroke-width:${larg.toFixed(2)}" d="${dd}" ${extra} ${corre(p)}/>`;
  /* uma linha de texto que se escreve da esquerda para a direita */
  const escreve = (t, x, base, f, p, meio = true) => {
    if (p <= 0) return;
    const w = comprido(t, f), x0 = meio ? x - w / 2 : x, id = `c${out.txt.length}`;
    const spans = pedacos(t, f).map(([s, k]) => `<tspan font-size="${k.toFixed(1)}" letter-spacing="${(k * MAO.vao).toFixed(2)}">${esc(s)}</tspan>`).join('');
    out.txt += p < 1 ? `<clipPath id="${id}"><rect x="${x0 - 8}" y="${base - f * 1.5}" width="${(w + 12) * p + 4}" height="${f * 2.2}"/></clipPath>` : '';
    out.txt += `<text x="${x0.toFixed(1)}" y="${base.toFixed(1)}" xml:space="preserve" ${p < 1 ? `clip-path="url(#${id})" data-anda="${(x0 + w * p).toFixed(1)},${(base - f * .3).toFixed(1)}"` : ''}>${spans}</text>`;
  };
  const linhas = (ls, x, topo, f, p, meio = true) => ls.forEach((l, k) => escreve(l, x, topo + f * (SOBE + k * ENTRE), f, parte(p, k / ls.length, (k + 1) / ls.length), meio));

  /* ---------- um item vira um bloco: a medida dele e como se desenha a partir do canto (x, y). s é a escala da área ---------- */
  const bloco = (it, s, larg, area) => {
    const pc = p => it.circula && !P.semCirculo ? parte(p, .84, 1) : P.circulo != null && it.i === P.central ? P.circulo : 0;
    const roda = (cx, cy, rx, ry, p) => {     // o círculo passa do começo, como a mão faz
      const pt = (g, k = 1) => `${(cx + rx * k * Math.cos(g)).toFixed(1)} ${(cy + ry * k * Math.sin(g)).toFixed(1)}`;
      out.svg += risco(`M${pt(-2.0, 1.06)}A${rx} ${ry} -4 0 0 ${pt(1.4)}A${rx} ${ry} -4 0 0 ${pt(-1.2)}A${rx} ${ry} -4 0 0 ${pt(-2.5, 1.03)}`, p, {cls: QUADRO ? 'realce' : '', larg: TRACO * 1.05});
    };
    const raios = (cx, meio, r, p) => { for (const g of [-2.35, -1.96, -1.57, -1.18, -.79]) out.svg += risco(`M${cx + r * Math.cos(g)} ${meio + r * Math.sin(g)}L${cx + r * 1.22 * Math.cos(g)} ${meio + r * 1.22 * Math.sin(g)}`, p, {cls: 'realce'}); };
    // risca: no Rabisco, um ziguezague por cima; no Quadro, um X. Preço e número levam um traço só, para continuar dando para ler
    const riscado = (x, y, w, h, p) => {
      if (/\d/.test(it.t_ || '')) out.svg += risco(`M${x - 14} ${y + h * .72}C${x + w * .3} ${y + h * .62} ${x + w * .7} ${y + h * .46} ${x + w + 14} ${y + h * .34}`, p, {larg: TRACO * 1.25});
      else if (QUADRO) { const m = Math.min(w * .5, h * 1.15), c = x + w / 2; out.svg += risco(`M${c - m} ${y + h * .02}L${c + m} ${y + h * 1.02}`, parte(p, 0, .5), {larg: TRACO * 1.15}) + risco(`M${c + m} ${y}L${c - m} ${y + h * 1.04}`, parte(p, .5, 1), {larg: TRACO * 1.15}); }
      else { const n = Math.max(8, Math.round(w / (h * .23))); let q = `M${x - 6} ${y + h * .86}`; for (let k = 1; k <= n; k++) q += `L${(x - 6 + (w + 12) * k / n).toFixed(1)} ${(y + h * (k % 2 ? .26 : .94)).toFixed(1)}`; out.svg += risco(q, p); }
    };
    // 1. print de verdade: no Rabisco dentro de uma moldura à mão; no Quadro, um cartão de canto redondo
    if (it.imagem) {
      const nat = FOTOS[it.i], ar = nat ? nat.w / nat.h : 4 / 3, f = 58 * s, ls = it.t_ ? quebra(it.t_, f, larg, 1) : [], m = QUADRO ? 0 : 16;
      let w = Math.min(larg - 2 * m - 10, 900 * s), h = w / ar; const hm = (area.y1 - area.y0) * (VERT ? .8 : .62) * Math.min(1, s * 1.1); if (h > hm) { h = hm; w = h * ar; }
      return {w: w + 2 * m, h: h + 2 * m + (ls.length ? f * 1.5 : 0), des: (x, y, p) => {
        const op = parte(p, QUADRO ? 0 : .2, QUADRO ? .35 : .7), g = `rotate(${QUADRO ? 0 : -1.5} ${x + m + w / 2} ${y + m + h / 2})`;
        if (nat && op > 0) out.fotos += `<g opacity="${op}" transform="${g}" ${QUADRO ? 'style="filter:drop-shadow(0 14px 26px rgba(0,0,0,.28))"' : ''}><image href="${esc(it.imagem)}" x="${x + m}" y="${y + m}" width="${w}" height="${h}" preserveAspectRatio="xMidYMid slice" ${QUADRO ? 'style="clip-path:inset(0 round 26px)"' : ''}/></g>`;
        if (!QUADRO || !nat) out.svg += risco(`M${x + 4} ${y}L${x + w + 2 * m} ${y + 3}L${x + w + 2 * m - 3} ${y + h + 2 * m}L${x} ${y + h + 2 * m - 2}Z`, parte(p, 0, .6), {extra: `transform="${g}"`});
        if (!nat) escreve('print', x + w / 2 + m, y + h / 2 + m + 20, 60 * s, parte(p, .3, .8));
        if (ls.length) linhas(ls, x + w / 2 + m, y + h + 2 * m + f * .3, f, parte(p, .7, 1));
      }};
    }
    // 2. balão do chamado, com a seta para onde a pessoa clica
    if (it.balao) {
      const f = Math.min(130 * s, (larg - 120) / (comprido(it.t_, 100) / 100)), w = comprido(it.t_, f);
      return {w: w + 110, h: f * 1.05 + 80, des: (x, y, p) => { escreve(it.t_, x + 55 + w / 2, y + 40 + f * .85, f, parte(p, .3, .78)); balao({x: x + 55, y: y + 40, width: w, height: f * 1.05}, parte(p, 0, .35), parte(p, .78, 1)); }};
    }
    // 3. escolha: a pergunta num losango e dois caminhos
    if (it.escolha) {
      const e = it.escolha, f = TAM.seta * .92 * s, W = Math.min(larg, 540 * s), cx = W / 2, wl = W * .47, cw = W * .45, cabeEm = (ls, l) => Math.min(f, f * l / Math.max(...ls.map(t => comprido(t, f)))), pl = quebra(it.t_, f, wl * 1.2, 2), fp = cabeEm(pl, wl * 1.2), hl_ = Math.max(190 * s, pl.length * f * ENTRE + 130 * s), hy = hl_ + 100 * s;
      const cx2 = [W * .23, W * .77], op = ['nao', 'sim'].map(k => quebra(e[k], f, cw - 36 * s, 2)), fo = Math.min(...op.map(o => cabeEm(o, cw - 36 * s))), ch = Math.max(...op.map(o => o.length)) * fo * ENTRE + 50 * s;
      return {w: W, h: hy + ch + (e.certo ? 30 * s : 0), des: (x, y, p) => {
        out.svg += risco(`M${x + cx} ${y}L${x + cx + wl} ${y + hl_ / 2}L${x + cx} ${y + hl_}L${x + cx - wl} ${y + hl_ / 2}Z`, parte(p, 0, .22));
        linhas(pl, x + cx, y + hl_ / 2 - pl.length * fp * ENTRE / 2, fp, parte(p, .16, .4));
        ['nao', 'sim'].forEach((k, j) => {
          const q = parte(p, .4 + j * .22, .66 + j * .22), sx = x + cx + (j ? 1 : -1) * wl * .42, sy = y + hl_ * .83, tx = x + cx2[j], ty = y + hy - 10 * s;
          flecha(sx, sy, tx, ty, parte(q, 0, .35), 0);
          escreve(k === 'nao' ? 'não' : 'sim', (sx + tx) / 2 + (j ? 1 : -1) * (24 * s + comprido('não', f * .9) / 2), (sy + ty) / 2 + 6 * s, f * .9, parte(q, .2, .4));
          out.svg += risco(`M${tx - cw / 2} ${y + hy + 2}L${tx + cw / 2} ${y + hy}L${tx + cw / 2 - 2} ${y + hy + ch}L${tx - cw / 2 + 2} ${y + hy + ch - 2}Z`, parte(q, .35, .7));
          linhas(op[j], tx, y + hy + ch / 2 - op[j].length * fo * ENTRE / 2, fo, parte(q, .6, 1));
          if (e.certo === k) roda(tx, y + hy + ch / 2, cw * .6, ch * .72, parte(p, .88, 1));
        });
      }};
    }
    const ds100 = (ds.desenhos && ds.desenhos[it.icone]) || DESENHOS[it.icone], ic24 = it.icone && !(ds.desenhos || {})[it.icone] && ((ds.icones && ds.icones[it.icone]) || (!ds100 && RAB[it.icone]));
    const formas = !it.icone ? [] : ic24 ? ic24.match(/<(path|circle|rect|ellipse|line|polyline)[^>]*\/>/g) || [] : [].concat(ds100 || []);
    // 4. desenho, com o rótulo embaixo (ou ao lado, quando a coluna está cheia)
    if (formas.length) {
      const S = (it.grande ? 300 : it.pequeno ? 150 : 225) * s, un = ic24 ? 24 : 100, f = TAM.rotulo * s, aoLado = area.aoLado && it.t_, folga = it.circula ? 34 * s : 0, luz = it.brilho ? S * .2 : 0;
      const ls = it.t_ ? quebra(it.t_, f, aoLado ? larg - S - 34 * s : Math.max(larg * (area.col ? 1 : .9), S), aoLado ? 3 : 2) : [], tw = Math.max(0, ...ls.map(l => comprido(l, f))), th = ls.length * f * ENTRE;
      const vao = 34 * s + folga, w = aoLado ? S + vao + tw : Math.max(S, tw - 2 * folga), h = aoLado ? Math.max(S, th) : S;
      return {w: w + 2 * folga, h: h + 2 * folga + luz + (!aoLado && ls.length ? th + 12 * s : 0), eixo: aoLado ? folga + S / 2 : null, meioY: aoLado || !ls.length ? null : luz + folga + S / 2, larguraEixo: aoLado ? null : S, des: (x, y, p) => {
        x += folga; y += folga + luz;
        const dx = aoLado ? 0 : (w - S) / 2, dy = aoLado ? (h - S) / 2 : 0, fim = ls.length ? .74 : 1;
        // cada forma se faz numa fatia do tempo, uma depois da outra
        let g = '';
        formas.forEach((q, j) => {
          const pf = parte(p, fim * j / formas.length, fim * (j + 1) / formas.length); if (pf <= 0) return;
          g += ic24 ? q.replace(/\/>$/, ` class="traco" style="stroke-width:${(TRACO * un / S).toFixed(2)}" ${corre(pf)}/>`) : risco(q, pf, {larg: TRACO * un / S});
        });
        out.svg += `<g transform="translate(${(x + dx).toFixed(1)} ${(y + dy).toFixed(1)}) scale(${(S / un).toFixed(3)})">${g}</g>`;
        if (it.brilho) raios(x + dx + S / 2, y + dy + S * .5, S * .6, parte(p, .6, .8));
        if (ls.length) linhas(ls, aoLado ? x + S + vao : x + w / 2, aoLado ? y + (h - th) / 2 : y + S + folga + 12 * s, f, parte(p, fim, 1), !aoLado);
        if (it.risca) out.svg += risco(`M${x + dx - 8} ${y + dy + 6}L${x + dx + S + 8} ${y + dy + S - 6}`, parte(p, .85, .92), {larg: TRACO * 1.2}) + risco(`M${x + dx + S + 8} ${y + dy + 4}L${x + dx - 8} ${y + dy + S - 4}`, parte(p, .92, 1), {larg: TRACO * 1.2});
        const c = pc(p); if (c > 0) roda(x + dx + S / 2, y + dy + S / 2, S * .65, S * .62, c);
      }};
    }
    // 5. só palavra: item da lista numerada, ou a palavra solta (com círculo, caixa, sublinhado, risco)
    if (it.n_) {
      const f = TAM.lista * s, r = f * (QUADRO ? .7 : .56), ls = quebra(it.t_, f, larg - 2 * r - 26 * s, 3), th = ls.length * f * ENTRE, h = Math.max(2 * r, th);
      return {w: 2 * r + 26 * s + Math.max(...ls.map(l => comprido(l, f))), h, lista: true, des: (x, y, p) => {
        const q = `M${x + r * .55} ${y + h / 2 - r * .86}A${r} ${r} 0 1 0 ${x + r * 1.3} ${y + h / 2 - r * .96}A${r} ${r} 0 0 0 ${x + r * .4} ${y + h / 2 - r * .8}`;
        out.svg += risco(q, parte(p, 0, .25), {larg: TRACO * .8});
        escreve(it.n_, x + r, y + h / 2 + f * (QUADRO ? .36 : .26), f * (QUADRO ? .9 : .82), parte(p, .2, .36));
        linhas(ls, x + 2 * r + 26 * s, y + (h - th) / 2, f, parte(p, .34, 1), false);
        if (it.risca) riscado(x + 2 * r + 26 * s, y + (h - th) / 2, Math.max(...ls.map(l => comprido(l, f))), th, parte(p, .8, 1));
      }};
    }
    const t = String(it.t_ ?? ''), curto = t.length <= 9;
    const f0 = (it.grande ? TAM.grande : it.pequeno ? TAM.seta : curto ? TAM.curta : TAM.palavra) * s, mg = (it.circula ? 46 : it.caixa ? 34 : 0) * s, baixo = (it.marca ? 26 : 0) * s;
    const cabe = larg - 2 * mg, uma = comprido(t, f0), umaSo = uma <= cabe / (t.length < 16 ? .68 : .85) || !/ /.test(t);
    const ls0 = umaSo && !t.includes('\n') ? [t.replace(/ /g, '\u00a0')] : quebra(t, f0, cabe, 3), f = Math.min(f0, f0 * cabe / Math.max(1, ...ls0.map(l => comprido(l, f0)))), ls = ls0;
    const w = Math.max(...ls.map(l => comprido(l, f))), th = ls.length * f * ENTRE, div = it.divide ? comprido(it.divide, f) : 0, hd = it.divide ? f * (QUADRO ? 1.7 : 1.4) : 0;
    return {w: Math.max(w, div) + 2 * mg, h: th + 2 * mg * .7 + baixo + hd, des: (x, y, p) => {
      const W = Math.max(w, div), x0 = x + mg, y0 = y + mg * .7, fim = it.risca || it.circula || it.caixa || it.marca || it.divide ? .68 : 1, cx = x0 + W / 2;
      linhas(ls, cx, y0, f, parte(p, 0, fim));
      if (it.divide) { out.svg += risco(`M${cx - W / 2 - 14} ${y0 + th + f * .2}L${cx + W / 2 + 14} ${y0 + th + f * .16}`, parte(p, .6, .72)); escreve(it.divide, cx, y0 + th + f * (QUADRO ? 1.5 : 1.22), f, parte(p, .7, 1)); }
      if (it.risca) ls.forEach((l, k) => { const lw = comprido(l, f); riscado(cx - lw / 2, y0 + k * f * ENTRE, lw, f * ENTRE, parte(parte(p, .72, 1), k / ls.length, (k + 1) / ls.length)); });
      if (it.marca) out.svg += risco(`M${cx - w / 2 - 10} ${y0 + th + hd + 12 * s}C${cx - w * .15} ${y0 + th + hd + 4 * s} ${cx + w * .2} ${y0 + th + hd + 12 * s} ${cx + w / 2 + 12} ${y0 + th + hd + 5 * s}`, parte(p, .72, 1), {cls: QUADRO ? 'realce' : '', larg: TRACO * (QUADRO ? 1.3 : 1)});
      if (it.caixa) out.svg += risco(`M${x + 3} ${y}L${x + W + 2 * mg} ${y + 3}L${x + W + 2 * mg - 3} ${y + th + 1.4 * mg + hd}L${x} ${y + th + 1.4 * mg + hd - 3}Z`, parte(p, .7, 1));
      const c = pc(p); if (c > 0) roda(cx, y0 + (th + hd) / 2 + f * .04, W / 2 + 42 * s, (th + hd) / 2 + 26 * s, c);
    }};
  };

  /* seta à mão: a haste levemente curva e a ponta aberta */
  function flecha(x1, y1, x2, y2, p, curva = .1, voltas) {
    const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L, cx = (x1 + x2) / 2 - nx * L * curva, cy = (y1 + y2) / 2 - ny * L * curva;
    let dd = `M${x1} ${y1}Q${cx} ${cy} ${x2} ${y2}`, ang = Math.atan2(y2 - cy, x2 - cx);
    if (voltas) {                              // o caminho torto: sobe e desce até chegar
      const n = 4, a = Math.min(34, L * .12); dd = `M${x1} ${y1}`;
      for (let k = 0; k < n; k++) { const e = i => [x1 + dx * .86 * i / n, y1 + dy * .86 * i / n], [ax, ay] = e(k + .5), [bx, by] = e(k + 1), g = k % 2 ? 1 : -1; dd += `Q${ax + nx * a * 2 * g} ${ay + ny * a * 2 * g} ${bx} ${by}`; }
      dd += `L${x2} ${y2}`; ang = Math.atan2(dy, dx);
    }
    const k = Math.min(36, L * .34), pt = g => `L${(x2 - k * Math.cos(ang + g)).toFixed(1)} ${(y2 - k * Math.sin(ang + g)).toFixed(1)}`;
    out.svg += risco(dd, parte(p, 0, .75)) + (p > .7 ? risco(`M${x2 - k * Math.cos(ang - .55)} ${y2 - k * Math.sin(ang - .55)}L${x2} ${y2}${pt(.55)}`, parte(p, .7, 1)) : '');
  }
  const SINAIS = {
    igual: (x, y, r) => [`M${x - r} ${y - r * .4}L${x + r} ${y - r * .46}`, `M${x - r} ${y + r * .46}L${x + r} ${y + r * .4}`],
    mais: (x, y, r) => [`M${x - r} ${y}L${x + r} ${y - 2}`, `M${x} ${y - r}L${x + 2} ${y + r}`],
    nao: (x, y, r) => [`M${x - r} ${y - r * .4}L${x + r} ${y - r * .46}`, `M${x - r} ${y + r * .46}L${x + r} ${y + r * .4}`, `M${x + r * .55} ${y - r * 1.1}L${x - r * .55} ${y + r * 1.1}`],
    maior: (x, y, r) => [`M${x - r * .85} ${y - r * .8}L${x + r * .95} ${y}L${x - r * .85} ${y + r * .8}`],
    menor: (x, y, r) => [`M${x + r * .85} ${y - r * .8}L${x - r * .95} ${y}L${x + r * .85} ${y + r * .8}`]
  };
  const tipoLiga = it => it.n_ && !it.liga ? 'nada' : it.liga || 'seta';
  const ehSeta = t => ['seta', 'vira', 'voltas'].includes(t);

  /* ---------- a área inteira numa escala: linhas, conectores e o que sobra ---------- */
  const monta = (its, area, s) => {
    const larg = area.x1 - area.x0, rows = [];
    its.forEach((it, k) => { if (!k || (area.col ? !it.junto : it.quebra)) rows.push([]); rows[rows.length - 1].push(it); });
    const lin = rows.map((r, ri) => {
      // quantos dividem a linha: cada um fica com a sua parte da largura
      const conn = r.slice(1).map(it => { const t = tipoLiga(it), w = it.ligaTexto ? comprido(it.ligaTexto, TAM.seta * s) + 90 * s : 0; return Math.max(w, (t === 'voltas' ? 230 : ehSeta(t) ? (area.col ? 130 : 200) : t === 'nada' ? 56 : 130) * s); });
      const vao = conn.reduce((a, b) => a + b, 0), sobra = larg - vao, pede = r.length > 1 ? r.map(it => bloco(it, s, 1e5, {...area, aoLado: false}).w) : [larg], soma = pede.reduce((a, b) => a + b, 0);
      const bs = r.map((it, k) => bloco(it, s, r.length > 1 ? (soma <= sobra ? pede[k] + 1 : sobra * pede[k] / soma) : larg, {...area, aoLado: area.aoLado && r.length === 1}));
      return {r, conn, bs, w: bs.reduce((a, b) => a + b.w, 0) + vao, h: Math.max(...bs.map(b => b.h)), liga: ri ? tipoLiga(r[0]) : null};
    });
    const vaos = lin.map((l, i) => !i ? 0 : l.r[0].ligaTexto ? 120 * s : ehSeta(l.liga) ? 104 * s : l.liga === 'nada' ? (l.bs[0].lista ? 30 : 46) * s : 96 * s);
    return {lin, vaos, w: Math.max(...lin.map(l => l.w)), h: lin.reduce((a, l) => a + l.h, 0) + vaos.reduce((a, b) => a + b, 0)};
  };

  // título: no meio, em cima, quando há parede acima da cabeça (ou quando ele passa por trás dela); senão, no alto da coluna
  let titulo = null;
  if (d.titulo) {
    const alto = !VERT && lugar === 'lados' && (d.atras || (P.foco && P.foco[1] > .42)), centro = alto || lugar === 'cheio' || lugar === 'topo';
    const a = A[0], larg = alto ? 980 : centro ? a.x1 - a.x0 : a.x1 - a.x0, f0 = (centro ? (VERT ? 100 : lugar === 'topo' ? 84 : 116) : 96) * (QUADRO ? .8 : 1);
    let f = f0, ls = [d.titulo];
    if (comprido(d.titulo, f) > larg) { ls = quebra(d.titulo, f * .86, larg, alto ? 1 : 2); f = Math.min(f0 * .86, f0 * .86 * larg / Math.max(...ls.map(l => comprido(l, f0 * .86)))); }
    const h = ls.length * f * ENTRE, esq = !QUADRO && !centro, x = centro ? (alto ? 960 : (a.x0 + a.x1) / 2) : esq ? a.x0 : (a.x0 + a.x1) / 2, y = alto ? 34 : a.y0 - (centro && !VERT ? 40 : 10);
    titulo = {ls, f, x, y, esq, w: Math.max(...ls.map(l => comprido(l, f))), h};
    A.forEach((q, k) => { if (alto) q.y0 = Math.max(q.y0, y + h + 50); else if (!k || centro) q.y0 = y + h + 62; });
  }

  const vistos = A.map((_, k) => itens.filter(it => it.area === k)); let baixo = 0;      // até onde o desenho desce
  vistos.forEach((its, k) => {
    if (!its.length) return;
    const a = A[k], W = a.x1 - a.x0, H = a.y1 - a.y0, soLista = its.every(it => it.n_), teto = soLista ? 1.12 : its.length === 1 ? 1.55 : 1.25;
    // o maior tamanho que cabe; na coluna, testa também o rótulo ao lado do desenho
    let melhor = null;
    for (const aoLado of a.col && !VERT ? [false, true] : [false]) for (let s = teto; s > .3; s -= .03) {
      const m = monta(its, {...a, aoLado}, s);
      if (m.w <= W + 1 && m.h <= H + 1) { if (!melhor || s > melhor.s + (aoLado ? .07 : 0)) melhor = {...m, s, aoLado}; break; }
    }
    if (!melhor) melhor = {...monta(its, a, .3), s: .3};
    const {lin, vaos, s} = melhor, sobra = H - melhor.h, ab = lin.length > 1 ? Math.min(sobra / lin.length, soLista ? 34 : 44) : 0;
    const total = melhor.h + ab * (lin.length - 1);
    let y = a.y0 + (a.col && lugar !== 'cheio' ? Math.min((H - total) / 2, VERT ? 1e9 : 130) : (H - total) / 2);
    // blocos com o desenho de um lado e o texto do outro se alinham pelo desenho; lista, pela esquerda
    const eixo = melhor.aoLado && lin.every(l => l.bs.length > 1 || l.bs[0].eixo != null), larguraMax = Math.max(...lin.map(l => l.w));
    let antes = null;
    lin.forEach((l, li) => {
      if (li) y += vaos[li] + ab;
      // a sobra da linha estica as setas: elas ficam compridas, como na referência
      const setas = l.conn.map((_, q) => ehSeta(tipoLiga(l.r[q + 1]))), livre = Math.max(0, W - l.w), cresce = setas.filter(Boolean).length ? Math.min(livre / setas.filter(Boolean).length, (a.col ? 130 : 240)) : 0;
      const conn = l.conn.map((c, q) => c + (setas[q] ? cresce : Math.min(40, livre / (l.conn.length + 1)))), w = l.bs.reduce((p, b) => p + b.w, 0) + conn.reduce((p, c) => p + c, 0);
      let x = soLista || eixo ? a.x0 + Math.max(0, (W - larguraMax) / 2) : a.x0 + (W - w) / 2;
      const x0 = x, meio = [];
      l.bs.forEach((b, q) => {
        const it = l.r[q], p = fase(it.i), temLiga = (q || li) && tipoLiga(it) !== 'nada', pl = temLiga ? parte(p, 0, .3) : 1, pn = temLiga ? parte(p, .3, 1) : p;
        const cy = y + l.h / 2, by = y + (l.h - b.h) / 2;
        meio.push({x: x + (b.eixo ?? b.w / 2)});
        if (q && p > 0 && temLiga) {                        // conector na mesma linha
          const t = tipoLiga(it), xa = x - conn[q - 1], ant = l.bs[q - 1], my = Math.min(by + (b.meioY ?? b.h / 2), y + (l.h - ant.h) / 2 + (ant.meioY ?? ant.h / 2)), m = 32 * s;
          const xi = xa + m - (ant.larguraEixo ? Math.max(0, (ant.w - ant.larguraEixo) / 2 - 8) : 0), xf = x - m + (b.larguraEixo ? Math.max(0, (b.w - b.larguraEixo) / 2 - 8) : 0);
          if (ehSeta(t)) { flecha(xi, my + 4, xf, my, pl, .07, t === 'voltas'); if (it.ligaTexto) escreve(it.ligaTexto, (xi + xf) / 2, my - 36 * s, TAM.seta * s, parte(pl, .5, 1)); }
          else (SINAIS[t] || (() => []))((xi + xf) / 2, my, 38 * s).forEach((f, j, z) => { out.svg += risco(f, parte(pl, j / z.length, (j + 1) / z.length), {larg: TRACO * (QUADRO ? 1.35 : 1.1)}); });
        } else if (li && !q && p > 0 && temLiga) {           // conector entre linhas
          const t = tipoLiga(it), y1 = antes.fim + 16 * s, y2 = y - 14 * s, xb = l.bs.length > 1 ? x0 + w / 2 : x + (b.eixo ?? b.w / 2), xa = antes.x;
          if (ehSeta(t)) { flecha(xa, y1, xb, y2, pl, .05, t === 'voltas'); if (it.ligaTexto) escreve(it.ligaTexto, (xa + xb) / 2 + 30 * s, (y1 + y2) / 2 + 14 * s, TAM.seta * s, parte(pl, .5, 1), false); }
          else (SINAIS[t] || (() => []))((xa + xb) / 2, (y1 + y2) / 2, 38 * s).forEach((f, j, z) => { out.svg += risco(f, parte(pl, j / z.length, (j + 1) / z.length), {larg: TRACO * (QUADRO ? 1.35 : 1.1)}); });
        }
        if (pn > 0) b.des(x, by, pn);
        x += b.w + (conn[q] || 0);
      });
      antes = {x: l.bs.length > 1 ? x0 + w / 2 : meio[0].x, fim: y + l.h}; y += l.h;
    });
    baixo = Math.max(baixo, y);
  });
  if (titulo) {
    const {ls, f, x, y, esq, w, h} = titulo, x0 = esq ? x : x - w / 2;
    linhas(ls, x, y, f, 1, !esq);
    out.svg += risco(`M${x0 - 10} ${y + h + 16}C${x0 + w * .35} ${y + h + 6} ${x0 + w * .7} ${y + h + 17} ${x0 + w + 14} ${y + h + 7}`, 1, {cls: QUADRO ? 'realce' : '', larg: TRACO * (QUADRO ? 1.45 : 1)});
  }

  // fundo: no Rabisco, um escuro só atrás dos desenhos; no Quadro, a própria parede (no "cheio", uma folha quase branca)
  const G = (g, a, b, c) => ({bg: `linear-gradient(${g},rgba(6,7,9,.95) 0%,rgba(6,7,9,.89) ${a}%,rgba(6,7,9,${c ? .5 : .45}) ${(a + b) / 2}%,rgba(6,7,9,0) ${b}%)`, m: `linear-gradient(${g},#000 ${a}%,transparent ${b - 4}%)`});
  const comecou = k => { const v = vistos[k] || []; if (!v.length) return 0; const p = Math.max(...v.map(it => fase(it.i))); return v.some(it => it.pronto) || !k && d.titulo ? 1 : Math.min(1, p * 4); };
  const fundos = QUADRO ? (lugar === 'cheio' ? [{bg: ds.papel || '#f6f6f2', m: 'none', o: 1}] : [])
    : VERT ? [{...(lugar === 'cheio' ? {bg: 'radial-gradient(ellipse at 50% 50%,rgba(6,7,9,.74),rgba(6,7,9,.93))', m: 'linear-gradient(#000,#000)'} : G('180deg', Math.max(31, baixo / 19.2 - 2), Math.max(47, baixo / 19.2 + 11))), o: 1}]
    : {lados: [{...G('90deg', 27, 42), o: comecou(0)}, {...G('270deg', 27, 42), o: comecou(1)}], 'ponta-esquerda': [{...G('90deg', 27, 42), o: 1}], 'ponta-direita': [{...G('270deg', 27, 42), o: 1}],
       esquerda: [{...G('90deg', 40, 58), o: 1}], direita: [{...G('270deg', 40, 58), o: 1}], topo: [{...G('180deg', 40, 66), o: 1}],
       cheio: [{bg: 'radial-gradient(ellipse at 50% 50%,rgba(6,7,9,.80),rgba(6,7,9,.93))', m: 'linear-gradient(#000,#000)', o: 1}]}[lugar];
  // o print fica fora do filtro de mão (senão a foto treme); a moldura, por cima, treme como o resto
  return `<div class="rab">${fundos.map(q => `<div class="fundo ${QUADRO ? 'limpo' : ''}" style="background:${q.bg};--mascara:${q.m};opacity:${q.o}"></div>`).join('')}
    <svg viewBox="${VERT ? '0 0 1080 1920' : '0 0 1920 1080'}"><defs><filter id="mao" filterUnits="userSpaceOnUse" x="0" y="0" width="${VERT ? 1080 : 1920}" height="${VERT ? 1920 : 1080}"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="${(d.semente || 7)}"/><feDisplacementMap in="SourceGraphic" scale="${QUADRO ? 4 : 6}"/></filter></defs>
    <g id="fotos">${out.fotos}</g><g filter="url(#mao)">${out.svg}<g id="rot" font-weight="${MAO.peso}">${out.txt}</g></g><g id="ponta"></g></svg></div>`;

  /* balão do chamado: contorno à mão em volta da palavra e uma seta para onde a pessoa vai clicar.
     Em pé, a seta desce para os comentários (embaixo à direita); deitado, aponta para baixo, para o botão embaixo do vídeo. */
  function balao(b, pb, ps) {
    const cx = b.x + b.width / 2, cy = b.y + b.height / 2, rx = b.width / 2 + 48, ry = b.height / 2 + 34, th = (VERT ? 50 : 100) * Math.PI / 180, da = .22;
    const pt = (g, k = 0) => [cx + (rx + k) * Math.cos(g), cy + (ry + k) * Math.sin(g)], [ax, ay] = pt(th - da), [bx, by] = pt(th + da), [px, py] = pt(th, 58);
    out.svg += risco(`M${ax} ${ay}A${rx} ${ry} 0 1 0 ${bx} ${by}L${px} ${py}Z`, pb);
    const [sx, sy] = pt(th, 84);
    if (VERT) flecha(sx, sy, 1000, Math.max(sy + 220, 1230), ps, .18); else flecha(sx, sy, sx + 24, Math.min(1000, Math.max(sy + 170, 850)), ps, .12);
  }
}

/* Rabisco: a caneta é uma bolinha que anda na ponta do traço que está sendo feito */
function terminaRabisco() {
  if (QUADRO) return;
  const anda = [...document.querySelectorAll('.rab [data-anda]')], el = anda[anda.length - 1]; if (!el) return;
  let pt;
  if (el.tagName === 'text') { const [x, y] = el.dataset.anda.split(','); pt = {x: +x, y: +y}; }
  else { const q = el.getPointAtLength(el.getTotalLength() * +el.dataset.p), svg = el.ownerSVGElement; pt = new DOMPoint(q.x, q.y).matrixTransform(svg.getScreenCTM().inverse().multiply(el.getScreenCTM())); }
  document.getElementById('ponta').innerHTML = `<circle cx="${pt.x}" cy="${pt.y}" r="13" fill="rgba(255,255,255,.12)" stroke="#fff" stroke-width="2.5" opacity=".85"/>`;
}

/* a letra de mão (a do estilo, ou design.fonteMao) carrega antes de desenhar, para o texto ser medido nela; sem internet cai na letra de mão do sistema */
function carregaMao() {
  if (QUADRO) R.setProperty('--tinta', ds.tinta || '#141414');
  else if (ds.tinta) R.setProperty('--tinta', ds.tinta);
  const fam = ds.fonteMao || MAO.fam;
  R.setProperty('--fonte-mao', `"${fam}", "Segoe Print", "Comic Sans MS", cursive`);
  if (ds.fonteMaoUrl === false) return Promise.resolve();
  return new Promise(ok => {
    const l = document.createElement('link'); l.rel = 'stylesheet';
    l.href = ds.fonteMaoUrl || `https://fonts.googleapis.com/css2?family=${ds.fonteMao ? encodeURIComponent(ds.fonteMao) : MAO.url}&display=block`;
    l.onload = () => document.fonts.load(`${MAO.peso} 80px "${fam}"`, 'Aãç1$').then(ok, ok); l.onerror = ok;
    document.head.appendChild(l); setTimeout(ok, 2500);
  });
}
T.rabisco = rabisco;
