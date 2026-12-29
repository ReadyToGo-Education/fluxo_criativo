/* Estilo Cenário desenhado (references/estilos/cenario.md): a sala pintada à mão, os rabiscos e o título gigante com as palavras da fala.
   Tudo é desenhado aqui, em SVG com contorno trêmulo e tinta marcada. A composição (P.sala) vem de scripts/recortar.py ou do cenario.json do projeto. */
const CN = {parede: '#f4c5b8', movel: '#1f7fd8', traco: '#cb1f2c', detalhe: '#f7c515', folha: '#12998a', vaso: '#f2662b', claro: '#fbe9d0',
  titulo: '#1d57b8', titulo2: '#c8202c', sombra: '#cba6d6', sombra2: '#eba4a2', marca: '#f4c20f', ...((ds.cenario) || {})};
const TELA = P.formato === 'vertical' ? [1080, 1920] : [1920, 1080];
const r1 = v => Math.round(v * 10) / 10;
/* sorteio que sempre dá igual: a mesma sala sai igual em todos os quadros */
const sorte = s => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const passaDoPonto = x => { x = Math.max(0, Math.min(1, x)); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

/* contorno trêmulo e tinta com marca de pincel (o mesmo filtro em todas as peças) */
const TINTAS = semente => `<svg width="0" height="0" style="position:absolute"><defs>
  <filter id="mao" x="-12%" y="-12%" width="124%" height="124%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency=".011" numOctaves="2" seed="${semente}" result="n1"/><feDisplacementMap in="SourceGraphic" in2="n1" scale="17" xChannelSelector="R" yChannelSelector="G" result="a"/>
    <feTurbulence type="fractalNoise" baseFrequency=".07" numOctaves="2" seed="${semente + 3}" result="n2"/><feDisplacementMap in="a" in2="n2" scale="3" xChannelSelector="G" yChannelSelector="R" result="b"/>
    <feTurbulence type="fractalNoise" baseFrequency=".014 .06" numOctaves="4" seed="${semente + 7}" result="t1"/>
    <feColorMatrix in="t1" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 .42 0 0 -.17" result="luz"/><feComposite in="luz" in2="b" operator="in" result="luz2"/>
    <feTurbulence type="fractalNoise" baseFrequency=".011 .05" numOctaves="3" seed="${semente + 11}" result="t2"/>
    <feColorMatrix in="t2" values="0 0 0 0 .05  0 0 0 0 .02  0 0 0 0 .12  0 0 .34 0 -.15" result="esc"/><feComposite in="esc" in2="b" operator="in" result="esc2"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="esc2"/><feMergeNode in="luz2"/></feMerge></filter>
  <filter id="risco" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="2" seed="${semente}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/></filter>
  <filter id="reboco" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".006 .009" numOctaves="5" seed="5" result="n"/>
    <feColorMatrix in="n" values="0 0 0 0 1  0 0 0 0 .93  0 0 0 0 .88  0 .75 0 0 -.3" result="claro"/><feColorMatrix in="n" values="0 0 0 0 .80  0 0 0 0 .42  0 0 0 0 .36  0 0 .3 0 -.125" result="escuro"/>
    <feTurbulence type="fractalNoise" baseFrequency=".03 .05" numOctaves="4" seed="9" result="f"/><feDiffuseLighting in="f" surfaceScale="1.5" lighting-color="#fff" result="r"><feDistantLight azimuth="50" elevation="62"/></feDiffuseLighting>
    <feColorMatrix in="r" values="0 0 0 0 .55  0 0 0 0 .28  0 0 0 0 .24  -1 0 0 0 .86" result="relevo"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="escuro"/><feMergeNode in="claro"/><feMergeNode in="relevo"/></feMerge></filter></defs></svg>`;

/* ---------- peças da sala: cada uma desenhada numa caixa w x h, com o canto de cima à esquerda em (0,0) ---------- */
const tr = (c, g = 14) => `stroke="${c}" stroke-width="${g}" stroke-linejoin="round" stroke-linecap="round"`;
const almofada = (x, y, l, g, cor, traco) => { const a = l * .06; return `<g transform="translate(${r1(x)} ${r1(y)}) rotate(${g} ${l / 2} ${l / 2})"><path d="M${a} ${a * .4}Q${l / 2} ${a * 2} ${l - a} 0Q${l - a * 1.6} ${l / 2} ${l} ${l - a}Q${l / 2} ${l - a * 2} 0 ${l}Q${a * 1.7} ${l / 2} ${a} ${a * .4}z" fill="${cor}" ${tr(traco, 13)}/>${[.33, .47, .61].map((k, i) => `<path d="M${l * (k + .02)} ${l * .14}Q${l * (k - .05)} ${l * .5} ${l * (k + .01 * i)} ${l * .84}" fill="none" ${tr(traco, 11)}/>`).join('')}</g>`; };
const coracao = (x, y, t, c) => `<path transform="translate(${x} ${y}) scale(${t / 100})" d="M50 92C10 62 0 40 6 24 14 4 40 6 50 28 60 6 86 4 94 24 100 40 90 62 50 92z" fill="${c}"/>`;
const babado = (x0, x1, y, n, f) => { const p = (x1 - x0) / n; return Array.from({length: n}, () => `q${p / 2} ${f} ${p} 0`).join(''); };   // borda em ondinhas
const MV = {
  // sofá: encosto, braços que saem da tela, assento e as almofadas
  sofa: (w, h, o) => { const c = o.cor || CN.movel, t = o.traco || CN.traco, b = Math.min(150, h * .28), s = Math.min(h - 40, h * .84), l = o.almofada || Math.min(270, w * .25, h * .46), al = o.corAlmofada || CN.detalhe;
    return `<path d="M46 ${h + 80}V58Q48 6 104 6Q${w * .3} -8 ${w * .5} 2T${w - 100} 4Q${w - 44} 6 ${w - 44} 60V${h + 80}z" fill="${c}" ${tr(t, 15)}/>
      <path d="M${-120} ${h + 90}V${b + 30}Q${-60} ${b - 6} 40 ${b}Q96 ${b + 8} 92 ${b + 70}L70 ${s}V${h + 90}z" fill="${c}" ${tr(t, 15)}/><path d="M${w + 120} ${h + 90}V${b + 30}Q${w + 60} ${b - 6} ${w - 40} ${b}Q${w - 96} ${b + 8} ${w - 92} ${b + 70}L${w - 70} ${s}V${h + 90}z" fill="${c}" ${tr(t, 15)}/>
      <path d="M66 ${h * .62}L${-130} ${h * .84}M${w - 66} ${h * .62}L${w + 130} ${h * .84}M${-130} ${s + 6}Q${w * .3} ${s - 12} ${w * .55} ${s}T${w + 130} ${s - 6}" fill="none" ${tr(t, 13)}/>
      ${o.almofadas === false ? '' : almofada(o.a1 ?? 60, b - 10, l, -5, al, t) + almofada(o.a2 ?? (w - 60 - l), b - 10, l, 6, al, t)}`; },
  poltrona: (w, h, o) => { const c = o.cor || CN.movel, t = o.traco || CN.traco; return `<path d="M${w * .14} ${h}V${h * .22}Q${w * .16} 6 ${w * .5} 6T${w * .86} ${h * .22}V${h}z" fill="${c}" ${tr(t, 15)}/><path d="M6 ${h + 60}V${h * .52}Q10 ${h * .4} ${w * .12} ${h * .42}T${w * .22} ${h * .56}V${h + 60}zM${w - 6} ${h + 60}V${h * .52}Q${w - 10} ${h * .4} ${w * .88} ${h * .42}T${w * .78} ${h * .56}V${h + 60}z" fill="${c}" ${tr(t, 15)}/>`; },
  // mesa: o tampo cruza a tela; a beirada de cima passa por trás dos braços da pessoa
  mesa: (w, h, o) => { const c = o.cor || CN.detalhe, t = o.traco || CN.traco; return `<path d="M-60 8Q${w * .3} -6 ${w * .6} 4T${w + 60} 2V${h + 90}H-60z" fill="${c}" ${tr(t, 15)}/><path d="M-60 ${Math.min(h * .55, 96)}Q${w * .35} ${Math.min(h * .55, 96) - 12} ${w * .6} ${Math.min(h * .55, 96)}T${w + 60} ${Math.min(h * .55, 96) - 4}" fill="none" ${tr(t, 11)}/>`; },
  estante: (w, h, o) => { const c = o.cor || CN.movel, t = o.traco || CN.traco, s = sorte(o.semente || 11), cores = [CN.traco, CN.detalhe, CN.folha, CN.vaso, CN.claro], n = o.prateleiras || Math.max(2, Math.round(h / 250)), ph = (h - 16) / n; let g = '';
    for (let i = 0; i < n; i++) { const y1 = 14 + ph * (i + 1) - 12; let x = 30; const vaso = i % 2 === 1; while (x < w - (vaso ? w * .42 : 70)) { const l = 26 + s() * 22, a = ph * (.5 + s() * .26), k = cores[Math.floor(s() * cores.length)]; g += `<rect x="${r1(x)}" y="${r1(y1 - a)}" width="${r1(l)}" height="${r1(a)}" rx="4" fill="${k}" ${tr(k === CN.traco ? CN.claro : t, 5)}/>`; x += l + 5; }
      if (vaso) g += `<g transform="translate(${r1(w * .62)} ${r1(y1 - ph * .74)})">${MV.planta(w * .3, ph * .74, {})}</g>`; g += `<path d="M10 ${r1(y1 + 6)}H${w - 10}" ${tr(t, 12)}/>`; }
    return `<rect x="6" y="6" width="${w - 12}" height="${h + 60}" rx="16" fill="${c}" ${tr(t, 15)}/>${g}`; },
  prateleira: (w, h, o) => { const t = o.traco || CN.traco; return `<g transform="translate(${w * .06} ${h * .1})">${MV.planta(w * .28, h * .74, {})}</g><g transform="translate(${w * .42} ${h * .3})"><rect width="${w * .1}" height="${h * .54}" rx="4" fill="${CN.movel}" ${tr(t, 6)}/><rect x="${w * .12}" y="${h * .08}" width="${w * .08}" height="${h * .46}" rx="4" fill="${CN.detalhe}" ${tr(t, 6)}/><rect x="${w * .22}" y="${h * .03}" width="${w * .11}" height="${h * .51}" rx="4" fill="${CN.folha}" ${tr(t, 6)}/></g><path d="M6 ${h * .87}Q${w / 2} ${h * .84} ${w - 6} ${h * .87}" fill="none" ${tr(o.cor || CN.vaso, 22)}/><path d="M${w * .16} ${h * .9}V${h}M${w * .84} ${h * .9}V${h}" ${tr(t, 10)}/>`; },
  janela: (w, h, o) => { const t = o.traco || CN.traco, c = o.cor || CN.detalhe; return `<rect x="${w * .1}" y="${h * .06}" width="${w * .8}" height="${h * .86}" rx="10" fill="#a9d8f2" ${tr(t, 14)}/><circle cx="${w * .66}" cy="${h * .28}" r="${w * .09}" fill="${CN.detalhe}" ${tr(CN.vaso, 7)}/><path d="M${w * .13} ${h * .74}Q${w * .32} ${h * .52} ${w * .5} ${h * .7}T${w * .87} ${h * .62}V${h * .9}H${w * .13}z" fill="${CN.folha}"/><path d="M${w * .5} ${h * .06}V${h * .92}M${w * .1} ${h * .48}H${w * .9}" ${tr(t, 11)}/>
      <path d="M4 ${h * .02}H${w * .34}Q${w * .3} ${h * .5} ${w * .06} ${h * .98}Q${w * .02} ${h * .5} 4 ${h * .02}zM${w - 4} ${h * .02}H${w * .66}Q${w * .7} ${h * .5} ${w * .94} ${h * .98}Q${w * .98} ${h * .5} ${w - 4} ${h * .02}z" fill="${c}" ${tr(t, 13)}/><path d="M${w * .1} ${h * .06}Q${w * .12} ${h * .45} ${w * .07} ${h * .8}M${w * .2} ${h * .06}Q${w * .2} ${h * .4} ${w * .12} ${h * .72}M${w * .9} ${h * .06}Q${w * .88} ${h * .45} ${w * .93} ${h * .8}M${w * .8} ${h * .06}Q${w * .8} ${h * .4} ${w * .88} ${h * .72}" fill="none" ${tr(t, 7)}/>`; },
  porta: (w, h, o) => { const t = o.traco || CN.traco; return `<rect x="8" y="8" width="${w - 16}" height="${h + 60}" rx="12" fill="${o.cor || CN.folha}" ${tr(t, 15)}/><rect x="${w * .2}" y="${h * .1}" width="${w * .6}" height="${h * .3}" rx="8" fill="none" ${tr(CN.detalhe, 9)}/><rect x="${w * .2}" y="${h * .5}" width="${w * .6}" height="${h * .36}" rx="8" fill="none" ${tr(CN.detalhe, 9)}/><circle cx="${w * .84}" cy="${h * .47}" r="13" fill="${CN.detalhe}" ${tr(t, 6)}/>`; },
  cama: (w, h, o) => { const t = o.traco || CN.traco; return `<path d="M10 ${h + 60}V90Q14 8 ${w * .2} 26Q${w * .5} -30 ${w * .8} 26Q${w - 14} 8 ${w - 10} 90V${h + 60}z" fill="${o.cor || CN.movel}" ${tr(t, 15)}/>${[.2, .35, .5, .65, .8].map(k => `<path d="M${w * k} 46V${h * .6}" ${tr(t, 9)}/>`).join('')}${almofada(w * .1, h * .32, Math.min(260, w * .26), -5, CN.claro, t)}${almofada(w * .9 - Math.min(260, w * .26), h * .32, Math.min(260, w * .26), 5, CN.claro, t)}`; },
  // bancada de cozinha: armário de cima não entra, para sobrar parede para o título
  bancada: (w, h, o) => { const t = o.traco || CN.traco, c = o.cor || CN.movel, n = Math.max(2, Math.round(w / 300)); return `<rect x="-60" y="30" width="${w + 120}" height="${h + 60}" fill="${c}" ${tr(t, 14)}/>${Array.from({length: n}, (_, i) => `<rect x="${w / n * i + 22}" y="74" width="${w / n - 44}" height="${Math.max(80, h - 40)}" rx="12" fill="none" ${tr(t, 10)}/><circle cx="${w / n * i + (i % 2 ? 56 : w / n - 56)}" cy="150" r="11" fill="${CN.detalhe}" ${tr(t, 5)}/>`).join('')}<path d="M-60 14Q${w / 2} 2 ${w + 60} 14V46H-60z" fill="${CN.claro}" ${tr(t, 12)}/>`; },
  planta: (w, h, o) => { const t = o.traco || CN.traco, v = o.cor || CN.vaso, y = h * .66, m = w / 2;
    // folha oval, larga perto da ponta, com o contorno claro e uma nervura
    const fl = (a, c, l) => `<g transform="translate(${m} ${y}) rotate(${a})"><path d="M0 4C${-l * .35} ${-c * .25} ${-l * 1.35} ${-c * .5} ${-l * .85} ${-c * .84}Q${-l * .5} ${-c * 1.02} 0 ${-c}Q${l * .5} ${-c * 1.02} ${l * .85} ${-c * .84}C${l * 1.35} ${-c * .5} ${l * .35} ${-c * .25} 0 4z" fill="${CN.folha}" stroke="${CN.claro}" stroke-width="5"/><path d="M0 0Q${l * .14} ${-c * .5} 0 ${-c * .84}" fill="none" stroke="${CN.claro}" stroke-width="3.5"/></g>`;
    return `${fl(-74, w * .46, w * .130)}${fl(74, w * .46, w * .130)}${fl(-48, h * .5, w * .150)}${fl(48, h * .5, w * .150)}${fl(-23, h * .58, w * .156)}${fl(25, h * .56, w * .156)}${fl(2, h * .63, w * .163)}
      <path d="M${w * .27} ${h * .74}L${w * .33} ${h - 6}H${w * .67}L${w * .73} ${h * .74}z" fill="${v}" ${tr(t, 10)}/><path d="M${w * .22} ${h * .65}H${w * .78}L${w * .76} ${h * .75}H${w * .24}z" fill="${v}" ${tr(t, 10)}/>`; },
  plantaalta: (w, h, o) => { const m = w / 2, y = h * .78; const fl = (x, yy, a, c) => `<g transform="translate(${x} ${yy}) rotate(${a})"><path d="M0 0C${-c * .42} ${-c * .3} ${-c * .4} ${-c * .85} 0 ${-c}C${c * .4} ${-c * .85} ${c * .42} ${-c * .3} 0 0z" fill="${CN.folha}" stroke="${CN.claro}" stroke-width="4"/><path d="M0 0V${-c * .85}" stroke="${CN.claro}" stroke-width="3.5"/></g>`;
    return `<path d="M${m} ${y}Q${m - 12} ${h * .45} ${m} ${h * .2}" fill="none" ${tr(CN.folha, 12)}/>` + [[.2, 0, .24], [.3, -52, .24], [.34, 50, .24], [.46, -64, .25], [.5, 62, .25], [.62, -72, .22], [.66, 70, .22]].map(([k, a, c]) => fl(m, h * k + (a ? 0 : 6), a, Math.min(w * .5, h * c))).join('') + `<path d="M${m - w * .24} ${y}L${m - w * .17} ${h - 5}H${m + w * .17}L${m + w * .24} ${y}z" fill="${o.cor || CN.vaso}" ${tr(o.traco || CN.traco, 10)}/>`; },
  // moldura de ondinhas com um desenho dentro: coracao, sol, estrela ou texto curto
  quadro: (w, h, o) => { const n = 4, m = Math.max(4, Math.round(h / w * 4)), a = w * .05, x0 = a, y0 = a, x1 = w - a, y1 = h - a, px = (x1 - x0) / n, py = (y1 - y0) / m, f = a * 1.9; let p = `M${x0} ${y0}`; for (let i = 0; i < n; i++) p += `q${px / 2} ${-f} ${px} 0`; for (let i = 0; i < m; i++) p += `q${f} ${py / 2} 0 ${py}`; for (let i = 0; i < n; i++) p += `q${-px / 2} ${f} ${-px} 0`; for (let i = 0; i < m; i++) p += `q${-f} ${-py / 2} 0 ${-py}`;
    const t = o.traco || CN.traco, s = Math.min(w, h) * .36, cx = w / 2, cy = h / 2, k = o.dentro || 'coracao';
    const dentro = k === 'sol' ? `<circle cx="${cx}" cy="${cy}" r="${s * .3}" fill="${CN.vaso}"/>${Array.from({length: 8}, (_, i) => `<path d="M0 ${-s * .42}V${-s * .58}" transform="translate(${cx} ${cy}) rotate(${i * 45})" ${tr(CN.vaso, 6)}/>`).join('')}` : k === 'estrela' ? `<path transform="translate(${cx} ${cy}) scale(${s / 100})" d="M0-52L14-16 52-14 22 10 32 48 0 26-32 48-22 10-52-14-14-16z" fill="${CN.movel}"/>` : k === 'coracao' ? coracao(cx - s / 2, cy - s * .48, s, t) : `<text x="${cx}" y="${cy + s * .22}" text-anchor="middle" font-family="League Gothic" font-size="${s * .7}" fill="${t}">${esc(k)}</text>`;
    return `<path d="${p}z" fill="${o.cor || CN.detalhe}" ${tr(t, 9)}/><rect x="${w * .2}" y="${h * .19}" width="${w * .6}" height="${h * .62}" rx="4" fill="${CN.claro}" ${tr(t, 8)}/>${dentro}`; },
  espelho: (w, h, o) => `<ellipse cx="${w / 2}" cy="${h / 2}" rx="${w / 2 - 10}" ry="${h / 2 - 10}" fill="#bfe3f0" ${tr(o.cor || CN.detalhe, 22)}/><ellipse cx="${w / 2}" cy="${h / 2}" rx="${w / 2 - 2}" ry="${h / 2 - 2}" fill="none" ${tr(o.traco || CN.traco, 7)}/><path d="M${w * .34} ${h * .36}L${w * .5} ${h * .2}M${w * .38} ${h * .52}L${w * .64} ${h * .26}" ${tr('#fff', 9)}/>`,
  relogio: (w, h, o) => `<circle cx="${w / 2}" cy="${h / 2}" r="${w / 2 - 10}" fill="${CN.claro}" ${tr(o.cor || CN.movel, 18)}/><circle cx="${w / 2}" cy="${h / 2}" r="${w / 2 - 2}" fill="none" ${tr(o.traco || CN.traco, 6)}/><path d="M${w / 2} ${h / 2}V${h * .24}M${w / 2} ${h / 2}L${w * .68} ${h * .6}" ${tr(o.traco || CN.traco, 10)}/>`,
  tv: (w, h, o) => `<rect x="8" y="8" width="${w - 16}" height="${h - 16}" rx="22" fill="#1b2b52" ${tr(o.traco || CN.traco, 14)}/><rect x="${w * .08}" y="${h * .12}" width="${w * .84}" height="${h * .76}" rx="14" fill="#a9d8f2"/><path d="M${w * .43} ${h * .34}L${w * .62} ${h * .5}L${w * .43} ${h * .66}z" fill="${CN.detalhe}" ${tr(o.traco || CN.traco, 8)}/>`,
  lousa: (w, h, o) => `<rect x="8" y="8" width="${w - 16}" height="${h - 16}" rx="12" fill="${CN.folha}" ${tr(o.cor || CN.vaso, 20)}/><path d="M${w * .14} ${h * .3}Q${w * .3} ${h * .22} ${w * .46} ${h * .3}T${w * .8} ${h * .28}M${w * .14} ${h * .5}H${w * .62}M${w * .14} ${h * .68}Q${w * .4} ${h * .62} ${w * .72} ${h * .68}" fill="none" ${tr(CN.claro, 8)}/>`,
  // luminária de pé: a cúpula de ondinhas, a haste torta e as argolas
  abajur: (w, h, o) => { const c = o.cor || CN.movel, t = o.traco || CN.detalhe, a = Math.min(h * .27, w * .62), m = w / 2, n = Math.max(2, Math.round((h - a) / 130)); return `<path d="M${m} ${a * .8}Q${m + 9} ${h * .5} ${m - 3} ${h + 20}" fill="none" ${tr(c, 17)}/>${Array.from({length: n}, (_, i) => `<circle cx="${m + 2}" cy="${a + (h - a) * (i + .55) / n}" r="14" fill="none" ${tr(t, 8)}/>`).join('')}<path d="M10 ${a}Q${w * .1} ${a * .12} ${w * .34} 10Q${m} 2 ${w * .66} 10Q${w * .9} ${a * .12} ${w - 10} ${a}${babado(w - 10, 10, a, 6, -a * .3).replace(/^/, '')}z" fill="${c}" ${tr(t, 9)}/>`; },
  luminaria: (w, h, o) => { const c = o.cor || CN.detalhe, t = o.traco || CN.traco, m = w / 2; return `<path d="M${m} ${h * .5}V${h - 16}M${m - w * .2} ${h - 10}H${m + w * .2}" ${tr(t, 13)}/><path d="M${w * .26} 10H${w * .74}L${w - 8} ${h * .5}${babado(w - 8, 8, h * .5, 5, h * .07)}z" fill="${c}" ${tr(t, 10)}/>`; },
  microfone: (w, h, o) => `<path d="M${w * .5} ${h * .46}V${h - 12}M${w * .22} ${h - 10}H${w * .78}" ${tr(CN.traco, 12)}/><rect x="${w * .24}" y="8" width="${w * .52}" height="${h * .46}" rx="${w * .26}" fill="${o.cor || CN.movel}" ${tr(CN.traco, 11)}/><path d="M${w * .28} ${h * .18}H${w * .72}M${w * .28} ${h * .28}H${w * .72}" ${tr(CN.detalhe, 7)}/>`,
  xicara: (w, h, o) => `<path d="M${w * .74} ${h * .5}Q${w} ${h * .5} ${w * .9} ${h * .72}T${w * .68} ${h * .82}" fill="none" ${tr(CN.traco, 10)}/><path d="M${w * .1} ${h * .4}H${w * .78}L${w * .7} ${h - 8}H${w * .18}z" fill="${o.cor || CN.movel}" ${tr(CN.traco, 10)}/><path d="M${w * .32} ${h * .26}q-10-16 0-30M${w * .52} ${h * .26}q-10-16 0-30" fill="none" ${tr(CN.claro, 8)}/>`,
  livros: (w, h, o) => [[0, CN.traco, .08], [1, CN.detalhe, 0], [2, CN.folha, .12]].map(([i, c, a]) => `<rect x="${w * a}" y="${h * (i / 3) + 4}" width="${w * (.98 - a * 1.5)}" height="${h / 3 - 6}" rx="7" fill="${c}" ${tr(c === CN.traco ? CN.claro : CN.traco, 7)}/>`).join(''),
  notebook: (w, h, o) => `<rect x="${w * .1}" y="6" width="${w * .8}" height="${h * .78}" rx="14" fill="${o.cor || '#1b2b52'}" ${tr(CN.traco, 11)}/>${coracao(w * .42, h * .27, w * .16, CN.detalhe)}<path d="M4 ${h * .84}H${w - 4}L${w * .94} ${h - 6}H${w * .06}z" fill="${CN.claro}" ${tr(CN.traco, 10)}/>`,
  // lustre: só linha, como um rabisco vermelho. É ele que balança
  lustre: (w, h, o) => { const c = o.cor || CN.traco, m = w / 2, sino = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0-34V-20M-30 22Q-30-20 0-20T30 22M-36 22q9 14 18 0q9 14 18 0q9 14 18 0q9 14 18 0" fill="none" ${tr(c, 8)}/><path d="M-9 34Q0 50 9 34" fill="none" ${tr(c, 7)}/></g>`; return `<path d="M${m - 26} 4Q${m} 26 ${m + 26} 4M${m} 14V${h * .36}Q${m + 14} ${h * .45} ${m} ${h * .56}V${h * .62}M${m} ${h * .32}Q${w * .16} ${h * .26} ${w * .15} ${h * .48}M${m} ${h * .32}Q${w * .84} ${h * .24} ${w * .85} ${h * .42}" fill="none" ${tr(c, 8)}/>${sino(w * .15, h * .6, w / 270)}${sino(m, h * .78, w / 270)}${sino(w * .85, h * .54, w / 270)}`; }
};
const PECA_SALA = (o, extra = '') => `<svg width="${o.w}" height="${o.h}" viewBox="0 0 ${o.w} ${o.h}" style="position:absolute;left:${o.x}px;top:${o.y}px;overflow:visible;${extra}"><g filter="url(#mao)">${(MV[o.tipo] || MV.quadro)(o.w, o.h, o)}</g></svg>`;

/* a sala por camadas: cada uma é pintada uma vez só (a textura é a parte lenta) e os quadros da animação usam as imagens prontas */
T.parede = () => `${TINTAS(4)}<svg width="${TELA[0]}" height="${TELA[1]}" style="position:absolute;inset:0"><rect width="100%" height="100%" fill="${CN.parede}" filter="url(#reboco)"/></svg>`;
T.moveis = () => `${TINTAS(4)}${(P.sala.moveis || []).map(o => PECA_SALA(o)).join('')}`;
T.enfeite = () => TINTAS(4) + PECA_SALA({...P.o, x: 40, y: 40});
/* P.q (0 a 1): os enfeites pulam um depois do outro enquanto a tinta se espalha. P.pintadas: endereço das camadas prontas */
T.sala = () => {
  const s = P.sala, q = P.q ?? 1, todos = [...(s.enfeites || []), ...(s.frente || [])], n = todos.length, im = (nome, est) => `<img src="${P.pintadas}${nome}.png" style="position:absolute;left:0;top:0;${est || ''}">`;
  const salta = (o, i) => { const u = (q - .1 - .4 * i / Math.max(1, n)) / .42, e = passaDoPonto(u); return u <= 0 ? '' : im('_enfeite-' + (i + 1), `left:${o.x - 40}px;top:${o.y - 40}px;transform-origin:50% calc(100% - 40px);transform:scale(${r1(e * 100) / 100}) rotate(${r1((1 - e) * (i % 2 ? 9 : -9))}deg)`); };
  const k = (s.enfeites || []).length;
  return im('_parede') + todos.slice(0, k).map(salta).join('') + im('_moveis') + todos.slice(k).map((o, i) => salta(o, i + k)).join('');
};
/* o lustre balança: um quadro por ângulo, com o gancho sempre no mesmo ponto */
T.lustre = () => { const o = P.lustre; return `<div style="position:absolute;left:${o.w * .5}px;top:0;transform-origin:50% 0;transform:rotate(${P.angulo || 0}deg)"><img src="${P.pintadas}_enfeite-0.png" style="position:absolute;left:-40px;top:-40px"></div>`; };

/* ---------- rabiscos que aparecem por cima da sala, traço a traço (P.p de 0 a 1; P.vez treme a linha) ---------- */
const brilho = t => `M0 ${-t}Q${t * .14} ${-t * .14} ${t * .62} 0Q${t * .14} ${t * .14} 0 ${t}Q${-t * .14} ${t * .14} ${-t * .62} 0Q${-t * .14} ${-t * .14} 0 ${-t}z`;
const estrela = t => { const p = Array.from({length: 6}, (_, i) => { const a = (-90 + i * 144) * Math.PI / 180; return `${r1(Math.cos(a) * t)} ${r1(Math.sin(a) * t)}`; }); return 'M' + p.join('L'); };
T.riscos = () => {
  const r = P.risco, p = P.p ?? 1, v = P.vez || 0;
  const l = (dd, cor, g, x = 0, y = 0, a = 0, at = 0) => { const u = Math.max(0, Math.min(1, (p - at) / (1 - at || 1))); return u <= 0 ? '' : `<path d="${dd}" pathLength="1" transform="translate(${r1(x)} ${r1(y)}) rotate(${a + (v ? (v % 2 ? 2.5 : -2.5) : 0)})" fill="none" stroke="${cor}" stroke-width="${g}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="${u >= 1 ? 'none' : `${u} 2`}"/>`; };
  let g = '';
  if (r.tipo === 'raios') for (let i = 0; i < 11; i++) { const a = -100 + i * 20; g += l(`M0 ${-r.r * 1.02}V${-r.r * (i % 2 ? 1.3 : 1.42)}`, CN.traco, 15, r.x, r.y, a, .04 * i); }
  if (r.tipo === 'brilhos') (r.pontos || []).forEach((q, i) => { g += l(q.forma === 'estrela' ? estrela(q.t) : brilho(q.t), q.cor || CN.detalhe, q.t > 50 ? 9 : 8, q.x, q.y, q.forma === 'estrela' ? 4 : 6, .12 * i); });
  if (r.tipo === 'seta') g += l(`M0 0Q${r.dx * 1.1} ${r.dy * .42} ${r.dx} ${r.dy}`, CN.traco, 12, r.x, r.y) + l(`M${r.dx - 34} ${r.dy + 44}L${r.dx + 2} ${r.dy}L${r.dx + 34} ${r.dy + 40}`, CN.traco, 12, r.x, r.y, 0, .55);
  if (r.tipo === 'riscas') for (let i = 0; i < 3; i++) g += l(`M0 ${i * 26}Q30 ${i * 26 - 16} 62 ${i * 26 - 22}`, CN.traco, 9, r.x, r.y, 0, .2 * i);
  return `${TINTAS(20 + v)}<svg width="${TELA[0]}" height="${TELA[1]}" style="position:absolute;inset:0"><g filter="url(#risco)">${g}</g></svg>`;
};

/* ---------- título: as palavras da fala, cada linha na largura toda, letra crescendo da base numa onda ---------- */
/* P.quadros: [{linhas:[{palavras:[[texto, quanto de cada letra]], pequena, marca}]}]; cada um numa caixa de P.caixa.w x P.caixa.h, em grade de P.col colunas */
T.tituloCenario = () => {
  const cx = P.caixa, col = P.col;
  const lin = (l, i, n, k) => { const cor = l.pequena || l.marca || k % 2 === 0 ? [CN.titulo, CN.sombra] : [CN.titulo2, CN.sombra2], baixo = i === n - 1 && n > 1 && !l.marca;
    return `<div class="ln ${l.pequena ? 'pq' : ''} ${l.marca ? 'mc' : ''}" style="color:${cor[0]};--s:${cor[1]};--og:${baixo ? '0' : '100%'}">${l.marca && l.papel ? `<u style="background:${CN.marca}"></u>` : ''}<p>${l.palavras.map(([t, q]) => `<b>${[...t].map((c, j) => `<i style="transform:scaleY(${r1(q[j] * 100) / 100});${q[j] < .03 ? 'visibility:hidden' : ''}">${esc(c)}</i>`).join('')}</b>`).join(' ')}</p></div>`; };
  return `<style>.tt{position:absolute;overflow:hidden;width:${cx.w}px;height:${cx.h}px;padding:${cx.m}px;box-sizing:border-box;font:400 100px/1 "League Gothic","Anton",Impact,sans-serif;text-transform:uppercase}
    .tt .ln{position:relative;white-space:nowrap;width:max-content;margin-bottom:var(--vao,18px);transform-origin:0 0}.tt p{margin:0;position:relative;line-height:.76;padding-top:.02em}.tt b{font-weight:400;display:inline-block}.tt i{font-style:normal;display:inline-block;transform-origin:50% var(--og);text-shadow:.012em .012em 0 var(--s),.024em .024em 0 var(--s),.036em .036em 0 var(--s),.048em .046em 0 var(--s)}
    .tt u{position:absolute;inset:-.07em -.09em -.08em;transform:rotate(-.7deg);clip-path:polygon(0 3%,34% 0,70% 2%,100% 0,99.3% 46%,100% 98%,62% 100%,28% 98.5%,.6% 100%,0 52%);filter:brightness(1)}</style>` +
    P.quadros.map((q, i) => { let k = 0; return `<div class="tt" style="left:${i % col * cx.w}px;top:${Math.floor(i / col) * cx.h}px">${q.linhas.map((l, j) => { const x = lin(l, j, q.linhas.length, k); if (!l.pequena) k = l.marca ? 1 : k + 1; return x; }).join('')}</div>`; }).join('');
};
/* cada linha cresce até a largura da caixa (a primeira, pequena, fica menor); se passar da altura, todas encolhem juntas */
function terminaTitulo() {
  const cx = P.caixa, w = cx.w - 2 * cx.m, h = cx.h - 2 * cx.m;
  document.querySelectorAll('.tt').forEach(t => {
    const ls = [...t.querySelectorAll('.ln')]; let soma = 0;
    // letra com acento em cima pede um respiro da linha de cima
    const ac = l => /[ÃÁÂÀÉÊÍÓÔÕÚ]/.test(l.textContent.toUpperCase()) ? .13 : 0;
    ls.forEach(l => { const p = l.querySelector('p'); p.style.fontSize = '100px'; const n = p.offsetWidth; const pq = l.classList.contains('pq');
      l._f = Math.min(100 * (w - (l.classList.contains('mc') ? 40 : 0)) / n, pq ? cx.teto * .29 : cx.teto); l._n = n; l._a = l === ls[0] ? 0 : ac(l); soma += l._f * (.76 * 1.14 + l._a) + cx.vao + (l.classList.contains('mc') ? 30 : 0); });
    const e = Math.min(1, h / soma), maior = Math.max(...ls.map(l => l._n * l._f * e / 100)); let y = cx.meio ? Math.max(0, (h - soma * e) * .4) : 0;
    ls.forEach(l => { const f = l._f * e, p = l.querySelector('p'), mc = l.classList.contains('mc'); l.style.fontSize = p.style.fontSize = f + 'px'; const alt = f * .76 * 1.14;
      const larg = l._n * f / 100, x = cx.alinha === 'meio' ? (w - larg) / 2 : (w - maior) / 2; y += l._a * f;
      l.style.cssText += `;position:absolute;left:${cx.m + Math.max(0, x)}px;top:${cx.m + y + (mc ? 12 : 0)}px;transform:scaleY(1.14)`; y += alt + cx.vao * e + (mc ? 30 : 0); });
  });
}
