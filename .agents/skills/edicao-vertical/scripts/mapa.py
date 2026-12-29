"""Gera o mapa de edição (mapa-edicao.html), a página que o aluno vê.

Uso: python mapa.py pasta
Lê plano.json, segmentos.json, palavras.json, teto.json e design.json da pasta. Se existir graficos/, mostra a miniatura de cada gráfico.
"""
import base64, glob, html, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import ler, Linha, tempo_elemento, poe_duracao, falas, mmss, etapas, formato, estilo, tema, ler_plano, ffmpeg, ESTILOS, TELA_CHEIA, SOBRE_ROSTO, RECORTE, CENAS, MANUAIS

P = sys.argv[1]
plano = ler(os.path.join(P, 'plano.json'))
segs = ler(os.path.join(P, 'segmentos.json'))
pal = ler(os.path.join(P, 'palavras.json'))
teto = ler(os.path.join(P, 'teto.json')) if os.path.exists(os.path.join(P, 'teto.json')) else {'ok': None, 'erros': [], 'avisos': []}
ds = ler(os.path.join(P, 'design.json')) if os.path.exists(os.path.join(P, 'design.json')) else {}
L = Linha(segs, pal)
poe_duracao(plano, L)
PRONTO = {e['id']: e for e in ler_plano(P)['elementos']}       # como sai no desenho: na Colagem e no Cenário o gráfico da Grade é convertido
total = L.total
gravado = (pal[-1]['e'] - pal[0]['s']) if pal else total

NOMES = {'numero': 'Número', 'frase': 'Frase', 'passo': 'Passo', 'comparacao': 'Comparação', 'lista': 'Lista', 'icone': 'Ícone',
         'metodo': 'Método', 'pilha': 'Oferta', 'preco': 'Preço', 'garantia': 'Garantia', 'botao': 'Botão', 'letreiro': 'Letreiro',
         'palavra': 'Palavra', 'rabisco': 'Rabisco', 'bolinhas': 'Bolinhas', 'linha': 'Linha do tempo', 'cartao': 'Cartão', 'mapa': 'Mapa das cenas',
         'janela': 'Janela', 'celular': 'Celular', 'curva': 'Curva', 'barras': 'Barras', 'chaves': 'Chaves', 'medidor': 'Medidor',
         'confronto': 'Lado a lado', 'cena': 'Cena', 'colagem': 'Colagem', 'cenario': 'Cenário desenhado', 'rosto': 'Rosto', 'broll': 'B-roll', 'som': 'Som', 'dividida': 'Tela dividida', 'objeto': 'Gravar'}


def resumo(el):
    d = el.get('dados') or {}
    if el['tipo'] == 'mapa':
        return 'todas as cenas' + (f", volta para {d['principal']}" if d.get('principal') else '')
    if el['tipo'] == 'rosto':
        return 'a gravação aparece'
    if el['tipo'] in CENAS and d.get('titulo'):
        return str(d['titulo']).replace('*', '')
    for k in ('texto', 'numero', 'nome', 'preco', 'dias', 'titulo'):
        if d.get(k):
            v = str(d[k]).replace('*', '').replace('R$', '').strip() if k == 'preco' else str(d[k]).replace('*', '')
            return ('R$ ' + v) if k == 'preco' else (v + ' dias' if k == 'dias' else v)
    if el['tipo'] == 'cenario':
        t0, t1 = tempo_elemento(el, L)
        ditas = [w for w, a_, _ in falas(segs, pal, L) if t0 - .05 <= a_ < t1]
        return ' '.join(ditas[:7]) + ('...' if len(ditas) > 7 else '')
    if d.get('itens') or d.get('pecas'):
        def diz(i):
            if not isinstance(i, dict): return i
            return i.get('nome') or i.get('texto') or i.get('titulo') or i.get('valor') or i.get('peca') or i.get('icone') or ''
        return ', '.join(str(diz(i)).replace('*', '') for i in (d.get('itens') or d['pecas'])[:3] if diz(i))
    return el.get('texto') or os.path.basename(el.get('arquivo', '')) or ''


def do_video(el):
    """Na Colagem e no Cenário a pessoa faz parte do desenho: depois da montagem, a miniatura é o quadro do próprio vídeo."""
    v = next((x for x in (os.path.join(P, n) for n in ('video-previa.mp4', 'video-editado.mp4')) if os.path.exists(x)
              and os.path.getmtime(x) > os.path.getmtime(os.path.join(P, 'plano.json'))), None)
    if not v: return b''
    t0, t1 = tempo_elemento(el, L)
    prox = min([tempo_elemento(e, L)[0] for e in PRONTO.values() if tempo_elemento(e, L)[0] > t0 + .05] + [t1, total])
    ate = 180 if formato(P) == 'vertical' else 320
    r = subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-ss', f'{t0 + (min(t1, prox) - t0) * .8:.2f}', '-i', v, '-frames:v', '1',
                        '-vf', f'scale={ate}:-2', '-f', 'image2', '-c:v', 'mjpeg', '-q:v', '5', '-'], capture_output=True)
    return r.stdout


def miniatura(el):
    el = PRONTO.get(el['id'], el)
    if el['tipo'] in RECORTE:
        b = do_video(el)
        if b: return 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    G = os.path.join(P, 'graficos')
    png = os.path.join(G, f"{el['id']}-{etapas(el)}.png")
    # o fundo do Sem rosto, o papel da Colagem e a sala do Cenário são imagens à parte
    atras = {'colagem': os.path.join(G, f"_papel-{(el.get('dados') or {}).get('papel')}.png"), 'cenario': os.path.join(G, '_sala-11.png')}.get(
        el['tipo'], os.path.join(G, f'_fundo-{tema(el, plano, L)}.png') if estilo(P) == 'sem-rosto' else '')
    if el['tipo'] == 'cenario':                                  # o título é uma sequência de quadros: mostra o mais cheio
        t = sorted(glob.glob(os.path.join(G, f"{el['id']}-t*.png")), key=os.path.getsize)
        png = t[-1] if t else atras
    if el['tipo'] in TELA_CHEIA | SOBRE_ROSTO | RECORTE and os.path.exists(png):
        try:
            from PIL import Image
            import io
            im = Image.open(png).convert('RGBA')
            if el['tipo'] == 'cenario' and png != atras:          # o título vai no lugar dele, na sala inteira
                q = Image.new('RGBA', Image.open(atras).size); tt = ler(os.path.join(G, f"{el['id']}-titulo.json"))
                q.paste(im.resize((tt['w'], tt['h'])), (tt['x'], tt['y'])); im = q
            im.thumbnail((180, 320) if formato(P) == 'vertical' else (320, 180))
            fundo = Image.new('RGBA', im.size, (40, 40, 40, 255))
            if atras and os.path.exists(atras): fundo = Image.open(atras).convert('RGBA').resize(im.size)
            fundo.alpha_composite(im)
            b = io.BytesIO(); fundo.convert('RGB').save(b, 'JPEG', quality=70)
            return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        except Exception:
            return ''
    return ''


blocos = sorted(plano.get('blocos', []), key=lambda b: b['palavra'])
for k, b in enumerate(blocos):
    b['t0'] = L.da_palavra(b['palavra'])
for k, b in enumerate(blocos):
    b['t1'] = blocos[k + 1]['t0'] if k + 1 < len(blocos) else total

els = []
for el in plano['elementos']:
    t0, t1 = tempo_elemento(el, L)
    manual = el['tipo'] in MANUAIS or (el['tipo'] == 'broll' and not (el.get('arquivo') and os.path.exists(os.path.join(P, el['arquivo']))))
    els.append({'id': el['id'], 'tipo': el['tipo'], 'nome': NOMES.get(el['tipo'], el['tipo']), 't0': round(t0, 2), 't1': round(t1, 2),
                'quando': mmss(t0), 'resumo': resumo(el), 'motivo': el.get('motivo', ''), 'manual': manual,
                'cheia': el['tipo'] in TELA_CHEIA | RECORTE or el['tipo'] == 'rabisco', 'mini': miniatura(el)})
els.sort(key=lambda e: e['t0'])
for e in els:
    e['bloco'] = next((b['nome'] for b in reversed(blocos) if b['t0'] <= e['t0'] + 0.01), '')

D = {'titulo': plano.get('titulo', 'Vídeo'), 'total': round(total, 1), 'gravado': round(gravado, 1),
     'cortes': len(segs['segmentos']) - 1, 'removidas': len(segs.get('removidas', [])),
     'blocos': [{'n': b['n'], 'nome': b['nome'], 't0': round(b['t0'], 2), 't1': round(b['t1'], 2)} for b in blocos],
     'els': els, 'teto': teto, 'formato': formato(P), 'estilo': ESTILOS[estilo(P)]['nome'], 'destaque': ds.get('destaque', '#1fc8b6'), 'fundo': ds.get('fundo', '#0d0f10')}

PAGINA = r'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa de edição</title>
<meta name="claude:search" content="Mapa de edição de um vídeo em pé, em tela única: linha do tempo com as partes do vídeo e cada cena, desenho e B-roll no segundo certo; lista do que a edição faz sozinha, com miniaturas, e lista do que falta gravar ou editar à mão; selo de dentro ou fora do teto de edição.">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;
/* paleta: verde escuro #102422, limão #CCF18B, bege #F7F6F1 */
--bg:light-dark(#F7F6F1,#0C1715);--surf:light-dark(#fff,#102422);--sunk:light-dark(#EFEEE7,#18302D);--ink:light-dark(#102422,#E6F2D9);--soft:light-dark(#4F6B68,#A9C0A3);--line:light-dark(#E8E5DA,#1F3A36);--rec:light-dark(#C9654A,#E08A6E);--ok:light-dark(#2F7A55,#CCF18B);--mk:light-dark(#8A5A12,#E9C27A);--hl:light-dark(#102422,#CCF18B);--sh:0 1px 2px light-dark(#1024220d,#0000),0 4px 16px light-dark(#1024220a,#0000)}
*{box-sizing:border-box;min-width:0}html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:14.5px/1.45 "Outfit",system-ui,sans-serif;overflow:hidden}
button{font:inherit;color:inherit;cursor:pointer}button:focus-visible{outline:3px solid var(--rec);outline-offset:2px}
.app{height:100%;max-width:1280px;margin:0 auto;padding:16px 20px;display:grid;grid-template-rows:auto auto minmax(0,1fr);gap:12px}
.top{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.top h1{font-size:21px;font-weight:800;margin:0;flex:1 1 auto;letter-spacing:-.02em}
.stat{background:var(--surf);border-radius:99px;padding:5px 12px;font-size:13px;color:var(--soft);box-shadow:var(--sh)}.stat b{color:var(--ink);margin-left:4px}
.selo{border-radius:99px;padding:5px 12px;font-size:13px;font-weight:800}.selo.ok{background:color-mix(in srgb,var(--ok) 15%,transparent);color:var(--ok)}.selo.no{background:color-mix(in srgb,var(--rec) 14%,transparent);color:var(--rec)}
.tl{background:var(--surf);border-radius:18px;box-shadow:var(--sh);padding:14px 16px 10px}
.trilho{position:relative;height:58px}
.bl{position:absolute;top:0;height:22px;border-radius:6px;font-size:11.5px;font-weight:600;color:#fff;padding:3px 7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mk{position:absolute;top:30px;height:22px;border-radius:5px;border:0;padding:0;min-width:6px}
.mk.cheia{background:var(--d)}.mk.rosto{background:var(--soft);top:36px;height:10px}.mk.manual{background:transparent;border:2px dashed var(--mk);top:30px}
.mk[aria-pressed=true]{outline:3px solid var(--ink);outline-offset:1px}
.esc{display:flex;justify-content:space-between;font-size:12px;color:var(--soft)}
.leg{display:flex;gap:14px;font-size:12px;color:var(--soft);margin-top:6px;flex-wrap:wrap}.leg i{display:inline-block;width:12px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
main{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:12px;min-height:0}
.col{background:var(--surf);border-radius:18px;box-shadow:var(--sh);display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0}
.col h2{font-size:14px;margin:0;padding:12px 16px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between}.col h2 span{color:var(--soft);font-weight:600}
.lst{overflow:auto;padding:6px}
.it{display:grid;grid-template-columns:48px 96px minmax(0,1fr);gap:10px;align-items:center;width:100%;text-align:left;border:0;background:none;border-radius:12px;padding:6px 8px}
.it:hover,.it[aria-pressed=true]{background:var(--sunk)}
.it .t{font-variant-numeric:tabular-nums;font-weight:800;font-size:13px}
.it img,.it .ph{width:96px;height:54px;}.vert .it img{width:40px;height:72px}
.it img,.it .ph{border-radius:7px;object-fit:cover;background:var(--sunk);display:grid;place-items:center;font-size:11px;color:var(--soft);font-weight:600}
.it b{display:block;font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.it small{display:block;color:var(--soft);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.man .it{grid-template-columns:48px minmax(0,1fr)}
.man .tag{display:inline-block;font-size:11px;font-weight:800;color:var(--mk);margin-right:6px}
.av{padding:8px 16px 12px;border-top:1px solid var(--line);font-size:12.5px;color:var(--soft);max-height:110px;overflow:auto}.av div{padding:2px 0}.av .e{color:var(--rec)}
.det{padding:10px 16px;border-top:1px solid var(--line);font-size:13px;min-height:44px}
/* ===== visual do sistema Fluxer ===== */
button:focus-visible{outline-color:#9BCB4F}
.top h1{font-weight:700;letter-spacing:-.01em}
.stat{border:1px solid var(--line);box-shadow:none}
.selo{font-weight:700}.selo.ok{background:#CCF18B;color:#102422}
.tl{background:#102422;color:#E6F2D9;border-radius:20px;box-shadow:0 8px 28px #10242226}
.esc,.leg{color:#A9C0A3}
.mk.cheia{box-shadow:0 0 0 1px #ffffff40}.mk.rosto{background:#A9C0A3}.mk.manual{border-color:#E9C27A}
.mk[aria-pressed=true]{outline-color:#CCF18B}
.leg i[style*="--soft"]{background:#A9C0A3!important}.leg i[style*="--mk"]{border-color:#E9C27A!important}
.col{border:1px solid var(--line);border-radius:16px;box-shadow:var(--sh)}
.col h2{font-weight:600}
.it:hover,.it[aria-pressed=true]{background:var(--sunk)}
.it[aria-pressed=true]{box-shadow:inset 3px 0 0 #9BCB4F}
.it .t{font-weight:700}
.man .tag{font-weight:700}
@media(max-width:760px){body{overflow:auto}.app{height:auto}main{grid-template-columns:minmax(0,1fr)}.lst{max-height:none}}
</style></head><body>
<div class="app">
 <div class="top"><h1 id="tit"></h1><span class="stat" id="s1"></span><span class="stat" id="s2"></span><span class="stat" id="s3"></span><span class="selo" id="selo"></span></div>
 <section class="tl" aria-label="Linha do tempo"><div class="trilho" id="trilho"></div><div class="esc"><span>0:00</span><span id="fim"></span></div>
  <div class="leg"><span><i style="background:var(--d)"></i>Gráfico em tela cheia</span><span><i style="background:var(--soft)"></i>Sobre o rosto</span><span><i style="border:2px dashed var(--mk)"></i>Gravar ou editar à mão</span></div></section>
 <main>
  <section class="col"><h2>A edição faz sozinha <span id="na"></span></h2><div class="lst" id="auto"></div><div class="det" id="det">Clique num item para ver por que ele entra ali.</div></section>
  <section class="col man"><h2>Você grava ou edita à mão <span id="nm"></span></h2><div class="lst" id="man"></div><div class="av" id="av"></div></section>
 </main>
</div>
<script type="application/json" id="dados">__DADOS__</script>
<script>
{const D=JSON.parse(document.getElementById('dados').textContent);const $=i=>document.getElementById(i);if(D.formato==='vertical')document.body.classList.add('vert');
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const mm=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
document.documentElement.style.setProperty('--d',D.destaque);
$('tit').textContent=D.titulo;$('fim').textContent=mm(D.total);
$('s1').innerHTML='Gravado <b>'+mm(D.gravado)+'</b> → editado <b>'+mm(D.total)+'</b>';
$('s2').innerHTML='Estilo <b>'+esc(D.estilo)+'</b> · Cortes <b>'+D.cortes+'</b>';
const ch=D.els.filter(e=>e.cheia).length;$('s3').innerHTML='Gráficos e rabiscos por minuto <b>'+(ch/(D.total/60)).toLocaleString('pt-BR',{maximumFractionDigits:1})+'</b>';
const ok=D.teto.ok;$('selo').className='selo '+(ok?'ok':'no');$('selo').textContent=ok?'Dentro do teto':(ok===false?'Passou do teto':'Teto não conferido');
const COR=['#C9654A','#E0954F','#E3C567','#B5D86A','#6FB38A','#2F8C80','#2F5F6B','#3F5A8C','#5A4E7A','#7A4E6E'];
const pct=t=>(t/D.total*100)+'%';
$('trilho').innerHTML=D.blocos.map((b,i)=>`<div class="bl" style="left:${pct(b.t0)};width:calc(${pct(b.t1-b.t0)} - 2px);background:${COR[i%10]};color:${[1,2,3,4].includes(i%10)?'#102422':'#fff'}" title="${esc(b.nome)}">${esc(b.nome)}</div>`).join('')+
 D.els.map((e,i)=>`<button class="mk ${e.manual?'manual':e.cheia?'cheia':'rosto'}" data-i="${i}" aria-pressed="false" style="left:${pct(e.t0)};width:${pct(Math.max(.6,e.t1-e.t0))}" title="${esc(e.quando+' '+e.nome+': '+e.resumo)}"></button>`).join('');
const linha=(e,i)=>`<button class="it" data-i="${i}" aria-pressed="false"><span class="t">${e.quando}</span>${e.manual?'':(e.mini?`<img src="${e.mini}" alt="">`:`<span class="ph">${esc(e.nome)}</span>`)}<span><b>${e.manual?`<span class="tag">${esc(e.nome)}</span>`:''}${esc(e.resumo)}</b><small>${esc(e.bloco)}${e.manual?'':' · '+esc(e.nome)}</small></span></button>`;
const A=D.els.map((e,i)=>[e,i]).filter(([e])=>!e.manual), M=D.els.map((e,i)=>[e,i]).filter(([e])=>e.manual);
$('auto').innerHTML=A.map(([e,i])=>linha(e,i)).join('');$('man').innerHTML=M.length?M.map(([e,i])=>linha(e,i)).join(''):'<p style="padding:10px;color:var(--soft)">Nada para gravar à mão.</p>';
$('na').textContent=A.length;$('nm').textContent=M.length;
$('av').innerHTML=[...D.teto.erros.map(x=>`<div class="e">${esc(x)}</div>`),...D.teto.avisos.map(x=>`<div>${esc(x)}</div>`)].join('')||'Nenhum alerta do teto.';
document.addEventListener('click',ev=>{const b=ev.target.closest('[data-i]');if(!b)return;const e=D.els[+b.dataset.i];
 document.querySelectorAll('[data-i]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.i===b.dataset.i)));
 $('det').innerHTML=`<b>${e.quando} · ${esc(e.nome)}</b> ${esc(e.motivo||'')}`;
 document.querySelector(`.lst [data-i="${b.dataset.i}"]`)?.scrollIntoView({block:'nearest'});});}
</script></body></html>'''

out = os.path.join(P, 'mapa-edicao.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(PAGINA.replace('__DADOS__', json.dumps(D, ensure_ascii=False).replace('</', '<\\/')))
print('Mapa:', out)
