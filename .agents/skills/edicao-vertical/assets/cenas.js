/* Cena: título e peças que se combinam (references/estilos/sem-rosto.md; as mesmas peças servem na Grade).
   Usa o que graficos.html já definiu: P (parâmetros), d (dados), ds (design), T (modelos), hl, esc, ate, RAB.
   P.prog (0 a 1) é quanto da etapa atual já aconteceu: a letra digitada, a curva desenhada, a peça chegando.
   P.entra e P.sai (0 a 1) são a chegada e a saída da cena inteira, desfocando: uma cena vira a outra sem tela vazia. */
const VERTICAL = P.formato === 'vertical', PROG = P.prog ?? 1;
/* andamento da parte i: 1 pronta, 0 ainda não entrou, no meio é a etapa atual */
const anda = i => i < ate - 1 ? 1 : (i === ate - 1 ? PROG : 0);
const macio = x => 1 - (1 - x) ** 3;
const mola = x => x >= 1 ? 1 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2;     // passa um pouco do tamanho e volta
const entre = (x, a, b) => Math.max(a, Math.min(b, x));
const fatia = (p, i, n, sobra = 2.2) => entre((p * (n + sobra) - i) / sobra, 0, 1);  // vários, um atrás do outro, dentro da mesma etapa

/* ---------- letra de cada estilo: vem do Google Fonts na hora de desenhar; sem internet, cai na do sistema ---------- */
const LETRAS = {
  'sem-rosto': 'family=Inter:opsz,wght@14..32,500..900&family=EB+Garamond:ital,wght@0,500..700;1,500..700&family=JetBrains+Mono:wght@700;800',
  colagem: 'family=DM+Serif+Display&family=Inter:opsz,wght@14..32,500..900&family=Permanent+Marker&family=Anton&family=JetBrains+Mono:wght@700;800',
  cenario: 'family=League+Gothic&family=Anton&family=Inter:opsz,wght@14..32,500..900'
};
function carregaLetras() {
  const q = LETRAS[P.estilo] || LETRAS['sem-rosto'];
  return new Promise(ok => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = P.letras || `https://fonts.googleapis.com/css2?${q}&display=block`;
    l.onload = () => ok(); l.onerror = () => ok(); document.head.appendChild(l); setTimeout(ok, 2500); });
}

/* ---------- cor ---------- */
const hexa = h => { const c = String(h || '').replace('#', ''), f = c.length === 3 ? [...c].map(x => x + x).join('') : c; return [0, 2, 4].map(i => parseInt(f.slice(i, i + 2), 16) || 0); };
const mistura = (a, b, t) => { const x = hexa(a), y = hexa(b); return '#' + x.map((v, i) => Math.round(v + (y[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const luz = h => { const [r, g, b] = hexa(h).map(v => { v /= 255; return v <= .04 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
const contraste = (a, b) => { const x = luz(a), y = luz(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const legivel = (cor, fundo, alvo = 3.2) => { const p = luz(fundo) > .4 ? '#000000' : '#ffffff'; for (let t = 0; t < 1; t += .06) { const c = mistura(cor, p, t); if (contraste(c, fundo) >= alvo) return c; } return p; };
const SR = P.estilo === 'sem-rosto', VISUAL = SR ? (P.visual || 'luz') : '';
const MARCA = ds.destaque || (SR ? '#ff3344' : '#1fc8b6');
/* marca muito escura some no fundo escuro: clareia até aparecer */
const DEST = SR && !(P.visual === 'editorial') ? legivel(MARCA, '#0c0708', 3) : MARCA, TEMA = P.tema || 'escuro';
const ESCURO = ds.fundo && luz(ds.fundo) < .06 ? ds.fundo : '#16202c';
/* cores de apoio do editorial e dos blocos: as das referências; design.apoio troca */
const APOIO = ds.apoio || ['#e0574a', '#2f66e0', '#1f9d63', '#f2b43c'];
const GENTE = ds.apoio || ['#cda650', '#f4eee2', '#e06c78', '#8fb5ec', '#7fe0ae'];
const CLARO = VISUAL === 'editorial' || (VISUAL === 'blocos' && TEMA === 'papel');
/* ---------- fundos: a base parada e duas camadas de luz que passeiam devagar por cima (montar.py) ---------- */
const FUNDOS = {
  escuro: {base: mistura(DEST, '#050203', .955), meio: mistura(DEST, '#0a0304', .80)},
  noite: {base: mistura(ESCURO, '#040608', .72), meio: mistura(ESCURO, '#ffffff', .05)},
  marca: {base: mistura(DEST, '#0a0605', .955), meio: mistura(DEST, '#140a06', .66)},
  alerta: {base: '#0b0708', meio: '#431820'},
  papel: {base: '#f5eee1', meio: '#faf5ea'},
  azul: {base: '#dce7f8', luzes: ['#fbdcd3', '#c6daf7']}, creme: {base: '#fcf0dc', luzes: ['#f6dfb2', '#fadcd4']},
  verde: {base: '#d7f0e1', luzes: ['#b9e6cb', '#d7f0e1']}, lilas: {base: '#e4defa', luzes: ['#d3c9f5', '#fbdcd3']}
};
(() => {
  const h = document.documentElement.classList, v = (k, x) => R.setProperty(k, x);
  if (P.semFundo) h.add('semfundo');
  if (SR) {
    h.add('sr', 'v-' + VISUAL); if (TEMA === 'papel') h.add('papel-f');
    if (!ds.fonte) v('--fonte', '"Inter",system-ui,sans-serif');
  } else { v('--tinta-c', 'var(--texto)'); v('--fraca', 'var(--suave)'); v('--cartao', 'var(--fundo2)'); }
  const chao = CLARO ? (FUNDOS[TEMA] || FUNDOS.papel).base : SR ? '#0c0708' : (ds.fundo || '#0d0f10');
  v('--acento', CLARO ? legivel(DEST, '#fffdf6', 2.2) : DEST); v('--acento-letra', legivel(DEST, chao, CLARO ? 3.6 : 4.2));
  v('--acento-b', luz(DEST) > .5 ? mistura(DEST, '#000000', .1) : mistura(DEST, '#000000', .2));
  v('--escura-a', legivel(DEST, '#ffffff', 4.2));
  v('--sobre', ds.sobreDestaque && SR && contraste(DEST, ds.sobreDestaque) > 4 && luz(DEST) > .3 ? ds.sobreDestaque : luz(DEST) > .42 ? mistura(DEST, '#000000', .86) : '#ffffff');
  v('--sobre-t', luz(DEST) > .22 ? mistura(DEST, '#000000', .88) : '#ffffff');
  if (VISUAL === 'editorial') v('--topo', '#1b2b52');
  if (TEMA === 'papel') v('--topo', mistura(ESCURO, '#000000', .1));
  if (VISUAL === 'blocos' && TEMA !== 'papel') { v('--cartao', 'rgba(255,255,255,.075)'); v('--borda', `color-mix(in srgb,${DEST} 34%,transparent)`); }
  v('--chao', chao);
  v('--fundo-c', SR ? (CLARO ? '#fffdf6' : '#120b0b') : 'var(--fundo)');
})();
const cheio = x => `<div style="position:absolute;inset:0;${x}"></div>`;
T.fundo = () => {
  const f = FUNDOS[TEMA] || FUNDOS.escuro, W = VERTICAL ? 1080 : 1920, H = VERTICAL ? 1920 : 1080;
  if (P.luz) {                                                     // camada que passeia: 1 em cima, 2 embaixo; a montagem amplia em 1,2
    Object.assign(document.body.style, {transform: 'scale(.83333)', overflow: 'visible'});
    const a = P.luz === 1;
    if (f.luzes) { const r = VERTICAL ? 350 : 430, x = a ? (P.lado ? .82 : .1) : (P.lado ? .16 : .94), y = VERTICAL ? (a ? .3 : .68) : (a ? .3 : .8);
      return cheio(`left:${x * W - r}px;top:${y * H - r}px;width:${2 * r}px;height:${2 * r}px;right:auto;bottom:auto;border-radius:50%;background:${f.luzes[P.luz - 1]};box-shadow:0 26px 70px rgba(27,43,82,.13)`); }
    if (TEMA !== 'escuro') return '';
    const w = VERTICAL ? 1240 : 1900, y = VERTICAL ? (a ? 330 : 1475) : (a ? 120 : 960), al = VERTICAL ? 235 : 215;
    return cheio(`left:${a ? -.24 * W : .1 * W}px;top:${y - al / 2}px;width:${w}px;height:${al}px;right:auto;bottom:auto;transform:rotate(${a ? -5 : 6}deg);filter:blur(34px);
      background:radial-gradient(50% 50% at 50% 50%,color-mix(in srgb,${DEST} 58%,transparent),color-mix(in srgb,${DEST} 25%,transparent) 52%,transparent)`);
  }
  if (f.luzes) return cheio(`background:${f.base}`);
  const raio = VERTICAL ? '82% 46% at 50% 38%' : '56% 74% at 50% 44%', claro = TEMA === 'papel', passo = VERTICAL ? 62 : 60;
  const ponto = TEMA === 'escuro' ? '' : `radial-gradient(circle,${claro ? 'rgba(60,44,20,.15)' : 'rgba(255,255,255,.075)'} 0 2.6px,transparent 3.4px) 50% 50%/${passo}px ${passo}px,`;
  let x = cheio(`background:${ponto}${claro ? 'linear-gradient(180deg,transparent 74%,rgba(96,72,34,.2)),' : ''}radial-gradient(${raio},${f.meio},${f.base})`);
  if (TEMA === 'escuro') x += `<svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 ${W} ${H}">${[.2, .29, .39, .5].map(r => `<circle cx="${W / 2}" cy="${H * .42}" r="${r * Math.max(W, H)}" fill="none" stroke="${DEST}" stroke-opacity=".05" stroke-width="3"/>`).join('')}</svg>`;
  if (TEMA === 'noite') {                                           // constelação: pontos ligados por fios finos
    let s = 7; const al = () => (s = (s * 16807) % 2147483647) / 2147483647, n = VERTICAL ? 17 : 20; let g = '', tenta = 0;
    for (let i = 0; i < n; i++) { const p = [[al() * W, al() * H]]; for (let k = 0; k < (i % 3); k++) p.push([p[0][0] + (al() - .5) * 340, p[0][1] + (al() - .5) * 300]);
      if (p.some(([x, y]) => x > W * .1 && x < W * .9 && y > H * (VERTICAL ? .16 : .1) && y < H * (VERTICAL ? .7 : .9))) { if (tenta++ < 400) i--; continue; }      // atrás dos cartões, não
      const c = i % 4 === 1 ? GENTE[0] : legivel(DEST, '#0a1414', 4); g += `<path d="M${p.map(q => q.join(' ')).join('L')}" fill="none" stroke="${c}" stroke-opacity=".28" stroke-width="2"/>` + p.map(q => `<circle cx="${q[0]}" cy="${q[1]}" r="6.5" fill="${c}" fill-opacity=".62"/>`).join(''); }
    x += `<svg style="position:absolute;inset:0;width:100%;height:100%" viewBox="0 0 ${W} ${H}">${g}</svg>`;
  }
  return x;
};
/* barra de progresso em pedaços (um por bloco do roteiro): a máscara dos pedaços, e o ponto que anda (montar.py junta) */
T.barra = () => { const L = P.larg, n = P.pedacos.length, v = 7; let x = 0;
  return `<div style="position:absolute;left:0;top:${P.alto / 2 - 6}px;width:${L}px;height:12px">${P.pedacos.map(p => { const w = p * (L - v * (n - 1)), s = `<i style="position:absolute;left:${x}px;width:${w}px;height:12px;border-radius:6px;background:${P.cor}"></i>`; x += w + v; return s; }).join('')}</div>`; };
T.ponto = () => `<div style="position:absolute;left:32px;top:32px;width:36px;height:36px;border-radius:50%;background:${P.cor};box-shadow:0 0 26px 6px color-mix(in srgb,${P.cor} 60%,transparent)"></div>`;

/* ---------- desenho miúdo ---------- */
Object.assign(RAB, {
  texto: '<path d="M5 7V5h14v2M12 5v14M9.5 19h5"/>', imagem: '<rect x="3" y="4.5" width="18" height="15" rx="2.5"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="M4 17.5l5-4.5 4 3.5 3-2.5 4.5 3.8"/>',
  documento: '<path d="M6 2.8h8l4.5 4.5v13.9H6z"/><path d="M13.8 2.8v4.8h4.7M9 12.5h6.5M9 16.5h6.5"/>', balao: '<path d="M20.5 11.6a8.3 8.3 0 0 1-8.5 8 9 9 0 0 1-3.8-.8L3.5 20.5l1.6-4.2a7.7 7.7 0 0 1-1.6-4.7 8.3 8.3 0 0 1 8.5-8 8.3 8.3 0 0 1 8.5 8z"/>',
  busca: '<circle cx="10.8" cy="10.8" r="7"/><path d="M16 16l5 5"/>', ideia: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
  enviar: '<path d="M12 19.5V5M5.5 11.5L12 5l6.5 6.5"/>', aviaozinho: '<path d="M21 3L3 10.5l6.5 3L13 20.5z"/><path d="M21 3L9.5 13.5"/>', elo: '<path d="M10 13.5a4.5 4.5 0 0 0 6.7.4l2.6-2.6a4.5 4.5 0 0 0-6.4-6.4l-1.4 1.4"/><path d="M14 10.5a4.5 4.5 0 0 0-6.7-.4l-2.6 2.6a4.5 4.5 0 0 0 6.4 6.4l1.4-1.4"/>',
  gosta: '<path d="M7 10.5V20.5H4V10.5zM7 10.5l4-7.5a2.2 2.2 0 0 1 2.2 2.5l-.6 3.8h5.6a2 2 0 0 1 2 2.4l-1.3 6.7a2 2 0 0 1-2 1.6H7"/>', naogosta: '<path d="M17 13.5V3.5h3v10zM17 13.5l-4 7.5a2.2 2.2 0 0 1-2.2-2.5l.6-3.8H5.8a2 2 0 0 1-2-2.4l1.3-6.7a2 2 0 0 1 2-1.6H17"/>',
  troca: '<path d="M4 8h15l-4-4M20 16H5l4 4"/>', brilho: '<path d="M12 3c.8 5.5 3.5 8.2 9 9-5.5.8-8.2 3.5-9 9-.8-5.5-3.5-8.2-9-9 5.5-.8 8.2-3.5 9-9z"/>', envelope: '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 7l8.5 6.5L20.5 7"/>',
  caminhao: '<path d="M2.5 6h11.5v11H2.5zM14 10h4l3.5 3.5V17H14"/><circle cx="7" cy="18" r="2"/><circle cx="17.5" cy="18" r="2"/>', rosto: '<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5a4.5 4.5 0 0 0 7 0M9 9.5h.01M15 9.5h.01"/>',
  menos: '<path d="M6 12h12"/>', certo: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', errado: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>', megafone: '<path d="M3.5 10v4h3l9 4.5v-13L6.5 10zM18.5 9.5a4 4 0 0 1 0 5M7.5 14.5l1 5h2.5"/>', video: '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 9.5v5l4-2.5z"/>'
});
const svgi = n => (ds.icones && ds.icones[n]) || RAB[n] || RAB.check;
const icone = (n, cls = '', est = '') => `<div class="ic ${cls}" style="${est}"><svg viewBox="0 0 24 24">${svgi(n)}</svg></div>`;
const seta = (x, y, q = '') => `<svg class="seta-m" style="${x};${y};${q}" viewBox="0 0 26 32"><path d="M2 2v24l6.2-5.6 4.2 9.6 4.8-2.1-4.2-9.4H22z" fill="#fff" stroke="#1a1614" stroke-width="1.7" stroke-linejoin="round"/></svg>`;
/* a parte chegando: cresce de 90% a 100% e acende. Antes de entrar fica o lugar dela, apagado (fantasma) ou vazio */
const chega = (p, vazio) => p >= 1 ? '' : p <= 0 ? (vazio ? 'visibility:hidden' : '') : `opacity:${Math.min(1, .25 + p * 1.1)};transform:scale(${.9 + .1 * mola(p)})`;
const letras = (t, p) => { const puro = [...String(t ?? '')], n = Math.round(puro.filter(c => c !== '*').length * p); let k = 0, f = ''; let ab = false;
  for (const c of puro) { if (c === '*') { ab = !ab; f += '*'; continue; } if (k++ >= n) break; f += c; } return hl(f + (ab && (f.match(/\*/g) || []).length % 2 ? '*' : '')).replace(/\*/g, ''); };

/* ---------- peças: cada uma recebe os dados e a função de andamento das partes dela ---------- */
const PECA = {
  janela: (p, a) => {
    const ls = (p.linhas || []).slice(0, 5), vivo = ls.findIndex((_, i) => a(i) < 1), k = vivo < 0 ? ls.length - 1 : vivo;
    return `<div class="jan ct ${p.enviar ? 'com-envio' : ''}"><div class="topo"><i></i><i></i><i></i><span>${esc(p.nome || 'anotações')}</span></div>${p.abas ? `<div class="abas">${p.abas.map((t, i) => `<b class="${i === (p.aba ?? p.abas.length - 1) ? 'on' : ''}">${esc(t)}</b>`).join('')}</div>` : ''}
      <div class="corpo">${ls.map((t, i) => `<div class="li">${letras(t, a(i))}${i === k && a(0) > 0 ? '<i class="cur"></i>' : ''}</div>`).join('')}</div>${p.enviar ? icone('enviar', 'bola enviar') : ''}</div>`; },
  celular: (p, a) => {
    const its = (p.itens || []).slice(0, 5).map(x => typeof x === 'string' ? {texto: x} : x), menu = p.modo === 'menu';
    const topo = p.nome ? `<div class="topo">${menu ? '<svg viewBox="0 0 24 24"><path d="M20 12H4M10 5.5L3.5 12l6.5 6.5"/></svg>' : `<div class="ic bola" style="font-size:34px;font-weight:800">${esc([...p.nome][0].toUpperCase())}</div>`}<span>${esc(p.nome)}</span></div>` : '';
    if (menu) return `<div class="cel">${topo}${its.map((x, i) => { const q = a(i), t = i === p.toque && q > 0;
      return `<div class="op ${t ? 'toque' : ''} ${q > 0 ? '' : 'apagado'}">${icone(x.icone || 'documento')}<span>${hl(x.texto)}</span>${t ? `<i class="dedo" style="transform:scale(${1.5 - .5 * q});opacity:${q}"></i>` : ''}</div>`; }).join('')}</div>`;
    return `<div class="cel">${topo}<div class="msgs">${its.map((x, i) => `<div class="m ${x.de === 'eu' ? 'eu' : ''}" style="transform-origin:${x.de === 'eu' ? 100 : 0}% 100%;${chega(a(i), true)}">${hl(x.texto)}</div>`).join('')}</div></div>`; },
  pilulas: (p, a) => `<div class="duas">${(p.itens || []).slice(0, 5).map((x, i) => { x = typeof x === 'string' ? {texto: x} : x; const q = a(i);
    return `<div class="pil ct ${q > 0 ? '' : 'apagado'} ${x.risca && q >= 1 ? 'riscada' : ''}" style="${chega(q)}">${x.icone || x.numero !== undefined || p.numeros !== false ? (x.icone ? icone(x.icone, 'bola', x.risca ? '--acento:var(--ruim);--acento-b:var(--ruim);--sobre:#fff' : '') : `<div class="ic bola" style="font-size:46px;letter-spacing:-.04em">${i + 1}</div>`) : ''}<span>${hl(x.texto)}</span>${x.valor ? `<span class="v">${esc(x.valor)}</span>` : ''}</div>`; }).join('')}</div>`,
  pessoas: (p, a) => `<div class="duas">${(p.itens || []).slice(0, 4).map((x, i) => { const q = a(i), c = GENTE[(i + 2) % GENTE.length], bom = x.tom !== 'ruim';
    return `<div class="pes ct ${q > 0 ? '' : 'apagado'}" style="${chega(q)}">${icone('pessoa', '', `border-radius:50%;background:${c}`)}<div><b>${esc(x.nome)}</b><p>${esc(x.texto)}</p></div>${x.icone || x.tom ? icone(x.icone || (bom ? 'gosta' : 'naogosta'), 'rea', bom ? 'background:#cdf3dc;color:#1c7a4c' : 'background:#f9d9da;color:#b8343f') : ''}</div>`; }).join('')}</div>`,
  cartoes: (p, a) => `<div class="par">${(p.itens || []).slice(0, 2).map((x, i) => { const bom = x.tom ? x.tom === 'bom' : i === 1;
    return `<div class="car ct ${bom ? 'bom' : ''}" style="${chega(a(i), true)}"><div class="h">${icone(x.icone || (bom ? 'check' : 'errado'), '', `background:${bom ? 'var(--bom)' : 'var(--ruim)'}`)}<span>${hl(x.titulo)}</span></div>${x.texto ? `<p>${hl(x.texto)}</p>` : ''}</div>`; }).join('')}</div>`,
  confronto: (p, a) => { const ia = ((p.a || {}).itens || []).slice(0, 3), ib = ((p.b || {}).itens || []).slice(0, 3);
    const li = (t, q, bom) => `<li style="${chega(q, true)}">${icone(bom ? 'certo' : 'errado', '', `background:${bom ? 'var(--bom)' : 'var(--ruim)'}`)}<span>${hl(t)}</span></li>`;
    return `<div class="par"><div class="car ct"><div class="h">${hl((p.a || {}).nome)}</div><ul>${ia.map((t, i) => li(t, a(i))).join('')}</ul></div><div class="car ct bom ${a(ia.length) > 0 ? '' : 'apagado'}"><div class="h">${hl((p.b || {}).nome)}</div><ul>${ib.map((t, i) => li(t, a(ia.length + i), true)).join('')}</ul></div></div>`; },
  opcoes: (p, a) => { const its = (p.itens || []).slice(0, 3), cor = [['#ff3344', '#ffc43d'], ['#3d5cff', '#eceffc'], ['#13b888', '#e8dc6a']];
    return `<div class="opcs duas" style="--n:${its.length}">${its.map((x, i) => { const q = a(i), [f, b] = cor[i], alvo = i === p.marcada && q >= 1;
      const arte = x.imagem ? `<img src="${esc(x.imagem)}" style="width:100%;height:100%;object-fit:cover">` : `<svg viewBox="0 0 510 290" preserveAspectRatio="xMidYMid slice"><rect width="510" height="290" fill="${f}"/><circle cx="${360 - i * 12}" cy="${128 + i * 6}" r="142" fill="${b}"/><path d="M268 290c0-66 42-104 92-104s92 38 92 104z" fill="#1a1210"/><circle cx="360" cy="138" r="48" fill="#f0c9a4"/><rect x="32" y="60" width="200" height="40" rx="12" fill="#fff"/><rect x="32" y="120" width="146" height="40" rx="12" fill="#fff"/></svg>`;
      return `<div class="opc ct ${alvo ? 'alvo' : ''} ${q > 0 ? '' : 'apagado'}" style="${q > 0 && q < 1 ? `opacity:${Math.min(1, .4 + q)}` : ''}"><div class="arte">${arte}</div><div class="lado-d"><b>${esc(x.nome || 'ABC'[i])}</b><div class="trilho"><i style="width:${(+x.valor || [62, 96, 44][i]) * macio(q)}%"></i></div><span>${esc(x.texto || 'em teste')}</span></div></div>`; }).join('')}</div>`; },
  icones: (p, a) => { const its = (p.itens || []).slice(0, 12), n = its.length, c = p.colunas || (VERTICAL ? (n > 6 ? 4 : n === 4 ? 2 : 3) : Math.min(6, n)), q = a(0);
    return `<div class="gra" style="--c:${c}">${its.map((x, i) => { const f = fatia(q, i, n); return `<div class="${f > 0 ? '' : 'falta'}" style="${f > 0 && f < 1 ? `transform:scale(${1.12 - .12 * f})` : ''}">${icone(x.icone)}<span>${esc(x.texto || '')}</span></div>`; }).join('')}</div>`; },
  orbita: (p, a) => { const its = (p.itens || []).slice(0, 7), n = its.length, q = a(0), rx = VERTICAL ? 300 : 440, ry = VERTICAL ? 292 : 188;
    return `<div class="orb">${icone(p.centro || 'brilho', 'cen', `left:50%;top:50%;--e:${.7 + .3 * mola(Math.min(1, q * 3))}`)}${its.map((x, i) => { const f = fatia(q, i + 1, n + 1), an = -Math.PI / 2 - .32 + 2 * Math.PI * i / n, k = .35 + .65 * macio(f);
      return f <= 0 ? '' : icone(typeof x === 'string' ? x : x.icone, 'bola sat', `left:calc(50% + ${rx * k * Math.cos(an)}px);top:calc(50% + ${ry * k * Math.sin(an)}px);--e:${mola(f)}`); }).join('')}</div>`; },
  publico: (p, a) => { const n = entre(parseInt(p.total) || 30, 1, 42), c = p.colunas || (VERTICAL || !p.so ? 6 : Math.min(12, Math.ceil(n / Math.max(1, Math.round(n / 11))))), m = p.marcadas == null ? n : +p.marcadas, q = a(0);
    return `<div class="pub ${p.moldura ? 'tracejada' : ''}" style="--c:${c}">${Array.from({length: n}, (_, i) => { const f = fatia(q, i, n, 6), cor = p.marcadas == null ? GENTE[(i * 7 + (i >> 2)) % GENTE.length] : i < m ? 'var(--acento)' : 'color-mix(in srgb,var(--tinta-c) 26%,transparent)';
      return icone('pessoa', '', `background:${cor};${p.marcadas != null && i < m ? 'color:var(--sobre);' : ''}opacity:${.22 + .78 * f};transform:scale(${.72 + .28 * mola(f)})`); }).join('')}</div>`; },
  curva: (p, a) => {
    const L = VERTICAL ? 710 : 1180, A = p.so ? (VERTICAL ? 560 : 520) : (VERTICAL ? 400 : 430), x0 = 6, x1 = L - 6, y0 = A - (p.de || p.ate ? 60 : 12), y1 = 34, q = macio(a(0));
    const v = p.pontos && p.pontos.length > 1 ? p.pontos : (p.sentido === 'sobe' ? [6, 8, 13, 22, 44, 70, 88, 96] : [94, 90, 82, 64, 22, 12, 9, 6]);
    const mx = Math.max(...v), mn = Math.min(...v), pt = v.map((y, i) => [x0 + (x1 - x0) * i / (v.length - 1), y0 - (y0 - y1) * (p.pontos ? (mx === mn ? .5 : .06 + .9 * (y - mn) / (mx - mn)) : y / 100)]);
    let c = `M${pt[0]}`; for (let i = 1; i < pt.length; i++) { const g = k => { const [m, o] = [pt[Math.max(0, k - 1)], pt[Math.min(pt.length - 1, k + 1)]]; return [(o[0] - m[0]) / 6, (o[1] - m[1]) / 6]; }, [s, t] = [g(i - 1), g(i)]; c += `C${pt[i - 1][0] + s[0]} ${pt[i - 1][1] + s[1]} ${pt[i][0] - t[0]} ${pt[i][1] - t[1]} ${pt[i]}`; }
    // a etiqueta fica onde a curva muda mais: o ponto que a fala comenta
    let km = 1; for (let i = 1; i < pt.length; i++) if (Math.abs(pt[i][1] - pt[i - 1][1]) > Math.abs(pt[km][1] - pt[km - 1][1])) km = i;
    const mxv = (pt[km][0] + pt[km - 1][0]) / 2, w = String(p.texto || '').length * 25 + 52, dir = p.sentido === 'sobe' ? mxv - w - 22 : mxv + 22, tx = entre(dir, 0, L - w), b = p.texto ? a(1) : 0;
    return `<div class="graf ct"><svg viewBox="0 0 ${L} ${A}"><defs><clipPath id="ate"><rect x="-10" y="-60" width="${10 + (x1 + 12) * q}" height="${A + 80}"/></clipPath></defs>${[0, 1, 2, 3].map(i => `<path class="fioh" d="M0 ${y1 - 12 + (y0 - y1 + 12) * i / 3}H${L}"/>`).join('')}
      <g clip-path="url(#ate)"><path class="area" d="${c}L${x1} ${y0}L${x0} ${y0}Z"/><path class="fio" d="${c}"/></g>${p.de ? `<text x="0" y="${A - 8}">${esc(p.de)}</text>` : ''}${p.ate ? `<text x="${L}" y="${A - 8}" text-anchor="end">${esc(p.ate)}</text>` : ''}
      ${b > 0 ? `<g opacity="${b}"><path class="marca" d="M${mxv} ${y1 - 34}V${y0 + 14}"/><rect class="etq" x="${tx}" y="${y1 + 6}" width="${w}" height="74" rx="37"/><text class="etq-t" x="${tx + w / 2}" y="${y1 + 59}" text-anchor="middle">${esc(p.texto)}</text></g>` : ''}</svg></div>`; },
  barras: (p, a) => { const its = (p.itens || []).slice(0, 5), mx = Math.max(...its.map(x => +x.valor || 0), 1), alvo = p.marcada ?? its.length - 1;
    return `<div class="graf ct"><div class="barr">${its.map((x, i) => { const q = macio(a(i)); return `<div class="${i === alvo ? 'alvo' : ''}"><b style="opacity:${q > .8 ? 1 : 0}">${esc(x.texto ?? x.valor)}</b><i style="height:${Math.max(2, 72 * (+x.valor || 0) / mx * q)}%"></i><span style="opacity:${q > 0 ? 1 : .4}">${esc(x.nome)}</span></div>`; }).join('')}</div></div>`; },
  medidor: (p, a) => { const q = macio(a(0)), v = entre(+p.valor || 0, 0, 100) * q, an = Math.PI * (1 - v / 100), cx = 360, cy = 372, r = 300, em = (t, k) => [cx + k * Math.cos(t), cy - k * Math.sin(t)], s = em(an + Math.PI / 2, 13), t = em(an - Math.PI / 2, 13), f = em(an, 218);
    return `<svg class="med" viewBox="0 0 720 ${p.min || p.max ? 480 : 420}"><path class="tri" d="M${em(Math.PI, r)}A${r} ${r} 0 0 1 ${em(0, r)}"/>${v > 1 ? `<path class="arc" d="M${em(Math.PI, r)}A${r} ${r} 0 0 1 ${em(an, r)}"/>` : ''}<path class="agu" d="M${s}L${f}L${t}Z"/><circle cx="${cx}" cy="${cy}" r="27"/>${p.min ? `<text x="${cx - r}" y="470" text-anchor="middle">${esc(p.min)}</text>` : ''}${p.max ? `<text x="${cx + r}" y="470" text-anchor="middle">${esc(p.max)}</text>` : ''}</svg>${p.texto ? `<div class="tarja" style="${chega(a(1), true)}">${esc(String(p.texto).replace(/\*/g, ''))}</div>` : ''}`; },
  chaves: (p, a) => { const li = (p.itens || []).slice(0, 4).map((x, i) => { x = typeof x === 'string' ? {texto: x} : x; const liga = x.liga !== false, q = a(i), v = liga ? q : 1 - q;
      return `<div class="li ct"><span style="${!liga && q >= 1 ? 'opacity:.5;text-decoration:line-through;text-decoration-thickness:6px' : ''}">${hl(x.texto)}</span><i class="cha ${v > .5 ? 'on' : ''}" style="--v:${v}"></i></div>`; }).join('');
    return p.nome ? `<div class="jan ct"><div class="topo"><i></i><i></i><i></i><span>${esc(p.nome)}</span></div><div class="chv" style="padding:28px">${li.replace(/ ct"/g, '" style="background:var(--cartao2)"')}</div></div>` : `<div class="chv">${li}</div>`; },
  interruptor: (p, a) => { const liga = p.liga !== false, q = a(0), v = liga ? q : 1 - q; return `<div class="gig ${v > .5 ? 'on' : ''}" style="--v:${v}"></div>${p.texto ? `<div class="tarja cheia-t" style="${chega(a(1), true)}">${esc(p.texto)}</div>` : ''}`; },
  envelope: (p, a) => { const its = (p.itens || []).slice(0, 3).map(x => typeof x === 'string' ? {texto: x} : x), c = CLARO ? '#e0574a' : legivel(DEST, '#000000', 3), n = its.length, alt = 150;
    return `<div class="obj env" style="width:690px;padding-top:${VERTICAL ? 40 + n * alt : 20 + n * 96}px;zoom:${VERTICAL ? 1 : .78}"><svg viewBox="0 0 690 440"><path d="M0 30L345 -190L690 30z" fill="${mistura(c, '#ffffff', .1)}"/><rect y="0" width="690" height="440" rx="34" fill="${mistura(c, '#000000', .2)}"/></svg>
      ${its.map((x, i) => { const q = a(1 + i); return `<div class="subiu" style="bottom:${330 + (n - 1 - i) * (VERTICAL ? alt : 96) + 60 * (macio(q) - 1) - (q <= 0 ? 0 : 0)}px;opacity:${q > 0 ? Math.min(1, .3 + q) : 0};z-index:${i}"><span>${hl(x.texto)}</span>${x.chave != null ? `<i class="cha ${x.chave ? 'on' : ''}" style="--v:${x.chave ? 1 : 0};margin-left:auto;--tinta-c:#1b2b52;--liga:var(--bom)"></i>` : icone(x.icone || 'check')}</div>`; }).join('')}
      <svg viewBox="0 0 690 440" style="position:absolute;left:0;bottom:0;z-index:4"><path d="M0 34V406a34 34 0 0 0 34 34H656a34 34 0 0 0 34-34V34L402 232q-57 40-114 0z" fill="${c}"/><path d="M10 430L292 214q53-40 106 0L680 430a34 34 0 0 1-24 10H34a34 34 0 0 1-24-10z" fill="${mistura(c, '#ffffff', .1)}"/></svg></div>`; },
  documentos: (p, a) => { const q = macio(a(0)), b = mola(a(1)), bar = CLARO ? '#1b2b52' : '#2a2320', f = (x, y, g, o) => `<g transform="translate(${x} ${y}) rotate(${g})" opacity="${o}"><rect width="360" height="470" rx="30" fill="#fffdf6" filter="url(#som)"/>${[238, 280, 200, 262, 160, 250, 210].map((w, i) => `<rect x="40" y="${42 + i * 50}" width="${w}" height="23" rx="11" fill="${bar}"/>`).join('')}</g>`;
    return `<div class="obj" style="width:${VERTICAL ? 800 : 660}px"><svg viewBox="0 0 800 560"><filter id="som" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="16" stdDeviation="16" flood-color="#1b2b52" flood-opacity=".22"/></filter>${f(20 + 40 * q, 70, -2 + q, .35 + .65 * q)}${f(400 - 50 * q, 20, 6 - q, .35 + .4 * q)}${a(1) > 0 ? `<g transform="translate(405 300) scale(${b})"><circle r="120" fill="${CLARO ? '#2f66e0' : DEST}"/><path d="M0-68C6-22 22-6 68 0 22 6 6 22 0 68-6 22-22 6-68 0-22-6-6-22 0-68z" fill="${CLARO ? '#fff' : 'var(--sobre)'}"/></g>` : ''}</svg></div>`; },
  notebook: (p, a) => { const q = a(0), tela = p.tela || 'trava', tl = {
      trava: `<rect x="70" y="42" width="150" height="62" rx="12" fill="#e9eef8"/><rect x="230" y="42" width="150" height="62" rx="12" fill="#cfd6e4"/><rect x="390" y="42" width="150" height="62" rx="12" fill="#b9c2d4"/><circle cx="305" cy="170" r="31" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="13"/><path d="M305 139a31 31 0 0 0-31 31" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round"/><rect x="120" y="236" width="370" height="27" rx="13" fill="#fff" fill-opacity=".24"/><rect x="120" y="236" width="${30 + 70 * q}" height="27" rx="13" fill="${DEST}"/><path d="M462 46l38 86-22 44 52 98" fill="none" stroke="#dfe7f6" stroke-width="5"/>`,
      video: `<circle cx="305" cy="170" r="74" fill="${DEST}"/><path d="M282 132v76l64-38z" fill="var(--sobre)"/><rect x="92" y="282" width="426" height="14" rx="7" fill="#fff" fill-opacity=".3"/><rect x="92" y="282" width="${60 + 220 * q}" height="14" rx="7" fill="${DEST}"/>`,
      sobe: `<path d="M96 286C210 276 250 210 330 196S450 120 520 70" fill="none" stroke="${DEST}" stroke-width="16" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${1 - q}"/><path d="M96 70V292H524" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="7" stroke-linecap="round"/>`}[tela] || '';
    return `<div class="obj" style="width:${VERTICAL ? 660 : 540}px"><svg viewBox="0 0 660 490"><rect x="55" y="0" width="550" height="372" rx="30" fill="#2c303a" stroke="#6a6f7c" stroke-width="8"/><rect x="86" y="30" width="488" height="312" rx="12" fill="#0f2f66"/><g transform="translate(25 6)">${tl}</g><path d="M66 392H594L656 474q4 12-12 12H16q-16 0-12-12z" fill="#3a3e49" stroke="#6a6f7c" stroke-width="8" stroke-linejoin="round"/><rect x="270" y="420" width="120" height="19" rx="9" fill="#232730"/><circle cx="150" cy="454" r="8" fill="#ff5b5f"/></svg></div>${p.texto ? `<div class="tarja" style="--acento:#ff5b61;--sobre-t:#fff;${chega(a(1), true)}">${esc(p.texto)}</div>` : ''}`; },
  calendario: (p, a) => { const dias = entre(+p.dias || 30, 7, 31), m = entre(+p.marcados || dias, 0, dias), ini = 2, q = a(0) * m, cel = Math.ceil((dias + ini) / 7) * 7;
    return `<div class="cal">${p.nome ? `<div class="topo">${hl(p.nome)}</div>` : ''}<div class="dias">${Array.from({length: cel}, (_, i) => { const n = i - ini + 1; if (n < 1 || n > dias) return '<i></i>';
      return `<i>${n}${n <= q ? '<svg viewBox="0 0 60 60" preserveAspectRatio="none"><path d="M14 12L48 50M48 13L13 49"/></svg>' : n === m + 1 && a(0) >= 1 ? '<svg viewBox="0 0 60 60"><ellipse cx="30" cy="30" rx="27" ry="25"/></svg>' : ''}</i>`; }).join('')}</div></div>`; },
  relogio: (p, a) => { const q = macio(a(0)), v = entre(+p.valor || 25, 0, 100) / 100 * q, t = 2 * Math.PI * v - Math.PI / 2, r = 220;
    return `<svg class="rel" viewBox="0 0 560 560"><circle cx="280" cy="280" r="250" fill="${CLARO ? '#fffdf6' : 'rgba(255,255,255,.06)'}" stroke="color-mix(in srgb,var(--tinta-c) 18%,transparent)" stroke-width="6"/>${v > .001 ? `<path d="M280 ${280 - r}A${r} ${r} 0 ${v > .5 ? 1 : 0} 1 ${280 + r * Math.cos(t)} ${280 + r * Math.sin(t)}" fill="none" stroke="var(--acento)" stroke-width="38" stroke-linecap="round"/>` : ''}
      ${Array.from({length: 12}, (_, i) => `<path d="M280 112v20" stroke="color-mix(in srgb,var(--tinta-c) 45%,transparent)" stroke-width="8" stroke-linecap="round" transform="rotate(${i * 30} 280 280)"/>`).join('')}<g stroke="var(--tinta-c)" stroke-linecap="round" fill="none"><path d="M280 280V${170}" stroke-width="16" transform="rotate(${v * 30} 280 280)"/><path d="M280 280V128" stroke-width="11" transform="rotate(${v * 360} 280 280)"/></g><circle cx="280" cy="280" r="18" fill="var(--acento)"/></svg>${p.texto ? `<div class="num-s" style="margin-top:0;font-size:76px">${hl(p.texto)}</div>` : ''}`; },
  busca: (p, a) => `<div class="bus ct">${icone('busca')}<span>${letras(p.texto, a(0))}<i class="cur"></i></span></div>`,
  riscado: (p, a) => `<div class="ris"><span style="${chega(a(0), true)}">${esc(p.texto)}</span><i style="width:${92 * a(1)}%"></i></div>`,
  destaque: (p, a) => `<div class="des ct" style="${chega(a(0), true)}"><div class="h umalinha">${p.icone ? icone(p.icone) : ''}<span>${hl(p.texto)}</span></div>${p.sub ? `<p>${hl(p.sub)}</p>` : ''}</div>`,
  aviso: (p, a) => `<div class="avi"><div style="${chega(a(0), true)}"><svg class="tri" viewBox="0 0 88 80"><path d="M44 5L83 74H5z" fill="#f8515a" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><path d="M44 29v22M44 62v.5" stroke="#fff" stroke-width="8" stroke-linecap="round"/></svg><b>${esc(p.texto || 'Atenção')}</b></div><div class="duas">${(p.itens || []).slice(0, 3).map((x, i) => { x = typeof x === 'string' ? {texto: x} : x; const q = a(1 + i); return `<div class="pil bran ${q > 0 ? '' : 'apagado'}" style="${chega(q)}">${icone(x.icone || 'escudo', '', 'width:78px;height:78px;color:#1c5a43')}<span>${hl(x.texto)}</span></div>`; }).join('')}</div></div>`,
  bilhete: (p, a) => `<div class="bil bran" style="${chega(a(0), true)}">${p.nome ? `<small>${icone(p.icone || 'elo')}${esc(p.nome)}</small>` : ''}<p style="${p.letra === 'normal' ? 'font-family:var(--letra-c);font-weight:800;letter-spacing:-.04em' : ''}">${hl(p.texto)}</p></div>`,
  comentario: (p, a) => `<div class="com ct"><small>${esc(p.nome || 'Deixe um comentário')}</small><div class="campo"><em>${letras(p.texto || 'EU QUERO', a(0))}</em><i class="cur"></i>${icone('enviar', 'bola')}</div></div>`,
  perfil: (p, a) => `<div class="per ct" style="${chega(a(0), true)}"><div class="foto">${p.foto ? `<img src="${esc(p.foto)}">` : icone('pessoa', '', 'width:100%;height:100%')}</div><div><b>${esc(p.nome)}</b><p>${esc(p.texto || '')}</p></div></div>`,
  numero: (p, a) => { const q = a(0), m = String(p.valor ?? '').match(/\d[\d.]*(?:,\d+)?/); let t = String(p.valor ?? '');
    if (m && q < 1 && p.contar !== false) { const dec = m[0].includes(',') ? m[0].split(',')[1].length : 0, val = parseFloat(m[0].replace(/\./g, '').replace(',', '.')), x = val * macio(q); if (val >= 5) t = t.slice(0, m.index) + (dec ? x.toFixed(dec).replace('.', ',') : m[0].includes('.') ? Math.round(x).toLocaleString('pt-BR') : Math.round(x)) + t.slice(m.index + m[0].length); }
    return `<div><div style="${chega(q, true)}"><div class="num-g cabe" data-max="${VERTICAL ? 330 : 380}">${esc(t)}</div></div>${p.sub ? `<div class="num-s" style="${chega(a(1), true)}">${hl(p.sub)}</div>` : ''}</div>`; },
  texto: (p, a) => `<div class="tex" style="${chega(a(0), true)}">${p.icone ? icone(p.icone, 'bola') : ''}${p.sub ? `<p>${hl(p.sub)}</p>` : ''}</div>`,
  recibo: (p, a) => { const its = (p.itens || []).slice(0, 6), dentes = []; for (let x = 720, k = 0; x >= 0; x -= 24, k++) dentes.push(`${x}px calc(100% - ${k % 2 ? 0 : 20}px)`);
    return `<div class="rec" style="clip-path:polygon(0 0,100% 0,${dentes.join(',')})">${its.map((x, i) => `<div class="l" style="${a(i) > 0 ? '' : 'visibility:hidden'}"><span>${esc(x.nome ?? x)}</span><i></i><span>${esc(x.valor ?? '')}</span></div>`).join('')}${p.total ? `<div class="tt" style="${a(its.length) > 0 ? '' : 'visibility:hidden'}"><span>${esc(p.rotuloTotal || 'TOTAL')}</span><b>${esc(p.total)}</b></div>` : ''}</div>`; },
  pilha: (p, a) => { const its = (p.itens || []).slice(0, 6), n = its.length; return `<div class="duas">${its.map((x, i) => { const q = a(i); return `<div class="pil ct ${q > 0 ? '' : 'apagado'}" style="${chega(q)}">${icone(x.icone || 'certo', 'bola')}<span>${hl(x.nome ?? x)}</span>${x.valor ? `<span class="v">${esc(x.valor)}</span>` : ''}</div>`; }).join('')}</div>${p.total ? `<div style="${chega(a(n), true)};display:flex;justify-content:space-between;align-items:baseline;padding:10px 14px 0;font-size:52px;font-weight:800;letter-spacing:-.035em"><span>Tudo isso valeria</span><s style="font-size:78px;color:var(--fraca);text-decoration-color:var(--ruim);text-decoration-thickness:9px">${esc(p.total)}</s></div>` : ''}`; },
  preco: (p, a) => { const k = p.ancora ? 1 : 0; return `<div class="pre">${p.ancora ? `<s style="${chega(a(0), true)}">${esc(p.ancora)}</s>` : ''}<div class="v cabe" data-max="${VERTICAL ? 360 : 400}" style="${chega(a(k), true)}"><small>R$</small>${esc(String(p.preco ?? '').replace(/^R\$\s*/, ''))}</div>${p.sub ? `<div class="num-s" style="${chega(a(k + 1), true)}">${hl(p.sub)}</div>` : ''}</div>`; },
  garantia: (p, a) => { const fora = String(p.texto || '').length > 16; let e = '';   /* frase comprida não cabe no selo: vai embaixo dele */ for (let i = 0; i < 48; i++) { const r = i % 2 ? 250 : 274, t = i * Math.PI / 24; e += `${i ? 'L' : 'M'}${280 + r * Math.cos(t)} ${280 + r * Math.sin(t)}`; }
    return `<div class="sel" style="${chega(a(0), true)}"><svg viewBox="0 0 560 560"><path d="${e}Z" fill="var(--acento)" stroke="var(--acento)" stroke-width="12" stroke-linejoin="round"/><circle cx="280" cy="280" r="216" fill="none" stroke="var(--sobre)" stroke-width="6" stroke-dasharray="4 15" stroke-linecap="round"/></svg><div><b>${esc(p.dias)}</b><span>dias<br>${hl(fora ? 'de garantia' : p.texto)}</span></div></div>${fora ? `<div class="num-s" style="${chega(a(0), true)};text-align:center">${hl(p.texto)}</div>` : ''}`; },
  botao: (p, a) => { const q = a(0), ap = q > .55 && q < .95 ? .95 : 1, m = macio(Math.min(1, q / .55)); return `<div style="position:relative"><div class="bot" style="--ap:${ap}">${esc(p.texto || 'Quero começar')}</div>${seta(`right:${56 - 40 * (1 - m)}px`, `bottom:${-88 - 150 * (1 - m)}px`, 'width:112px;height:138px')}</div>`; },
  vagas: (p, a) => { const n = entre(+p.total || 12, 2, 24), ch = p.cheias ?? n, q = a(0); return `<div class="vag" style="--c:${VERTICAL ? 4 : 6}">${Array.from({length: n}, (_, i) => `<div class="${i < ch && fatia(q, i, ch) > 0 ? 'cheio' : ''}">${icone('pessoa')}</div>`).join('')}</div>`; },
  etiquetas: (p, a) => `<div class="eti" style="${chega(a(0), true)}">${(p.itens || []).slice(0, 6).map((x, i) => `<span style="background:${['#1f4234', '#e06c78', '#cda650', '#2a7d54', '#8fb5ec', '#f4eee2'][i]};color:${['#fff', '#1c1a17', '#1c1a17', '#fff', '#1c1a17', '#1c1a17'][i]}">${esc(x)}</span>`).join('')}</div>`
};
/* em quantas partes a peça entra: a mesma conta de comum.py (partes) */
const LIM = {celular: 5, barras: 5, chaves: 4, pilulas: 5, pessoas: 4, cartoes: 2, opcoes: 3};
const partesDe = p => { const n = (p.itens || []).length, t = p.peca;
  if (t === 'janela') return Math.max(1, (p.linhas || []).slice(0, 5).length);
  if (LIM[t]) return Math.max(1, Math.min(n, LIM[t]));
  if (['curva', 'medidor', 'notebook', 'interruptor'].includes(t)) return 1 + !!p.texto;
  if (t === 'numero') return 1 + !!p.sub;
  if (t === 'confronto') return Math.max(1, ['a', 'b'].reduce((s, k) => s + ((p[k] || {}).itens || []).slice(0, 3).length, 0));
  if (t === 'riscado' || t === 'documentos') return 2;
  if (t === 'envelope' || t === 'aviso') return 1 + Math.min(n, 3);
  if (t === 'recibo' || t === 'pilha') return Math.max(1, Math.min(n, 6) + !!p.total);
  if (t === 'preco') return 1 + !!p.ancora + !!p.sub;
  return 1; };

/* ---------- a cena ---------- */
const carimbo = () => { if (!d.carimbo || P.carimbo == null) return ''; const p = P.carimbo;
  return `<div class="carimbo" style="--ce:${1 + .5 * (1 - p)};opacity:${.35 + .65 * p}">${esc(d.carimbo)}</div>`; };
T.cena = () => {
  let k = 0; const ps = d.pecas || [];
  const miolo = ps.map(p => { const i0 = k, f = PECA[p.peca]; k += partesDe(p); return f ? `<div>${f({...p, so: ps.length === 1}, i => anda(i0 + i))}</div>` : ''; }).join('');
  const e = P.entra != null ? P.entra : P.sai != null ? P.sai : 1, m = macio(e);
  const mov = e >= 1 ? '' : P.entra != null ? `--op:${.25 + .75 * m};--es:${.93 + .07 * m};--bl:blur(${Math.round(20 * (1 - m))}px)` : `--op:${.2 + .8 * m};--es:${1.05 - .05 * m};--bl:blur(${Math.round(18 * (1 - m))}px)`;
  const tit = d.titulo ? `<div class="t ${TEMA === 'papel' && VISUAL === 'blocos' && !d.caixaAlta ? 'serifa' : ''}" id="tit-c">${hl(d.titulo)}</div>` : '';
  const cab = d.numero ? `<div class="cab com-n ${miolo ? '' : 'so'}"><b>${esc(d.numero)}</b><div>${tit}${d.sub ? `<div class="s">${hl(d.sub)}</div>` : ''}</div></div>` : tit || d.sub ? `<div class="cab">${tit}${d.sub ? `<div class="s">${hl(d.sub)}</div>` : ''}</div>` : '';
  return `<div class="${fundo()}" style="padding:0"></div><div class="cena ${P.carimbo != null ? 'com-carimbo' : ''}" style="${mov}">${cab}${miolo ? `<div class="cx"><div class="pecas ${ps.length > 1 ? 'lado' : ''}">${miolo}</div></div>` : ''}${d.rodape ? `<div class="rodape">${hl(d.rodape)}</div>` : ''}</div>`;
};
/* depois que a fonte carrega: o título em até 2 linhas, o número na largura da coluna e as peças na altura que sobra */
function terminaCena() {
  const c = document.querySelector('.cena'); if (!c) return;
  const t = document.getElementById('tit-c'), ps = c.querySelector('.pecas');
  if (t) { t.style.fontSize = ''; const b = parseFloat(getComputedStyle(t).fontSize); let s = ps || d.numero ? b : b * 1.32; const max = ps ? 2 : 4;
    // título que cabe numa linha com a letra só um pouco menor não quebra
    if (ps) { t.style.whiteSpace = 'nowrap'; for (let u = b; u >= b * .8; u -= 3) { t.style.fontSize = u + 'px'; if (t.scrollWidth <= t.clientWidth + 1) { s = 0; break; } } if (s) t.style.whiteSpace = ''; }
    for (; s > 56; s -= 4) { t.style.fontSize = s + 'px'; const r = document.createRange(); r.selectNodeContents(t); const lin = new Set([...r.getClientRects()].map(x => Math.round(x.bottom / (s * .5)))).size; if (t.scrollWidth <= t.clientWidth + 2 && t.offsetHeight <= s * 1.15 * max + 4 && lin <= max + 1) break; } }
  // nome curto fica numa linha só: a letra diminui antes de quebrar
  c.querySelectorAll('.umalinha').forEach(x => { x.style.whiteSpace = 'nowrap'; let s = parseFloat(getComputedStyle(x).fontSize); while (s > 58 && x.scrollWidth > x.clientWidth + 1) x.style.fontSize = (s -= 3) + 'px'; if (x.scrollWidth > x.clientWidth + 1) x.style.whiteSpace = ''; });
  c.querySelectorAll('.cabe').forEach(x => { const L = x.parentElement.clientWidth; let s = +x.dataset.max; let sp = x.querySelector('.mede');
    if (!sp) { sp = document.createElement('span'); sp.className = 'mede'; while (x.firstChild) sp.appendChild(x.firstChild); x.appendChild(sp); sp.style.display = 'inline-block'; }
    for (x.style.fontSize = s + 'px'; s > 90 && sp.offsetWidth > L; s -= 8) x.style.fontSize = s + 'px'; });
  // o carimbo comprido diminui até caber na tela
  document.querySelectorAll('.carimbo').forEach(x => { let s = 128; const L = c.clientWidth * (VERTICAL ? .98 : .8); while (s > 60 && x.offsetWidth > L) x.style.fontSize = (s -= 6) + 'px'; });
  c.style.setProperty('--desce', '0px');
  if (!ps) { c.style.setProperty('--desce', Math.max(0, (c.clientHeight - [...c.children].reduce((s, x) => s + x.offsetHeight, 0)) * (d.numero && VERTICAL ? 0 : .42)) + 'px'); return; }
  const cx = ps.parentElement, vao = parseFloat(getComputedStyle(c).rowGap) || 0, outros = [...c.children].filter(x => x !== cx && !x.classList.contains('carimbo'));
  const livre = c.clientHeight - outros.reduce((s, x) => s + x.offsetHeight + vao, 0);
  // as peças enchem a coluna (até 18% maiores) sem passar dela; a sobra desce o bloco um pouco, com o título sempre perto do topo
  const passa = () => cx.offsetHeight > livre || [...ps.querySelectorAll('.gig,.cel,.pub,.obj,.rec,.sel')].some(x => x.getBoundingClientRect().right > cx.getBoundingClientRect().right + 60 || x.scrollWidth > x.clientWidth + 8);
  for (let z = SR ? 1.18 : 1; z >= .5; z -= .03) { ps.style.zoom = z; if (!passa()) break; }
  c.style.setProperty('--desce', Math.max(0, Math.min(VERTICAL ? 130 : 400, (livre - cx.offsetHeight) * (VERTICAL ? .34 : .5))) + 'px');
}
