// Robô do Instagram do Severino: responde a comentários com palavra-chave e a mensagens no direct.
//
// Roda como função da Vercel (formato Web: GET e POST recebem um Request e devolvem um Response).
// A Meta chama este endereço a cada comentário e a cada mensagem recebida na conta.
//
// Variáveis de ambiente (cadastradas no projeto da Vercel, nunca escritas aqui):
//   INSTAGRAM_ACCESS_TOKEN   token do usuário do sistema (API do Instagram com login unificado)
//   INSTAGRAM_APP_SECRET     chave secreta do app da Meta, usada para conferir a assinatura dos avisos
//   INSTAGRAM_VERIFY_TOKEN   frase combinada com a Meta na hora de cadastrar o webhook
//   INSTAGRAM_API_HOST       opcional: graph.facebook.com (padrão, login unificado) ou
//                            graph.instagram.com (apps antigos com login do Instagram)
//   INSTAGRAM_API_VERSION    opcional, versão da API (padrão abaixo)
//
// As regras (palavras-chave e respostas) vêm de ./_regras.mjs, gerado pelo montar_robo.py
// a partir de meus-produtos/instagram-robo/regras.json. Arquivos com "_" na frente não viram rota.

import crypto from 'node:crypto';
import regras from './_regras.mjs';

const VERSAO_PADRAO = 'v25.0';
const LIMITE_TEXTO_BYTES = 1000;

function env(nome) {
  return (process.env[nome] || '').trim();
}

const HOST_PADRAO = 'graph.facebook.com';

function base() {
  const host = env('INSTAGRAM_API_HOST') || HOST_PADRAO;
  return `https://${host}/${env('INSTAGRAM_API_VERSION') || VERSAO_PADRAO}`;
}

// ---------- Texto e palavras-chave ----------

export function normalizar(texto) {
  return String(texto || '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export function bate(texto, palavras, modo) {
  const t = normalizar(texto);
  if (!t) return false;
  return (palavras || []).some((p) => {
    const alvo = normalizar(p);
    if (!alvo) return false;
    if (modo === 'exata') return t === alvo;
    return ` ${t} `.includes(` ${alvo} `);
  });
}

function sortear(lista) {
  const itens = (Array.isArray(lista) ? lista : [lista]).filter(Boolean);
  if (!itens.length) return '';
  return itens[Math.floor(Math.random() * itens.length)];
}

// {nome} vira o primeiro nome (ou o @ sem o símbolo, quando não há nome). {usuario} vira @fulano.
// Sem dado, a variável some junto com a vírgula: "Oi, {nome}." vira "Oi."
export function preencher(modelo, dados = {}) {
  const nome = dados.nome || dados.usuario || '';
  return String(modelo || '')
    .replace(/\{usuario\}/g, dados.usuario ? `@${dados.usuario}` : '')
    .replace(/\{nome\}/g, nome)
    .replace(/[ \t]*,[ \t]*(?=[.!?…]|$)/gm, '')
    .replace(/[ \t]+([.!?…,])/g, '$1')
    .replace(/[ \t]{2,}/g, ' ')
    .trim();
}

export function primeiroNome(nomeCompleto) {
  const primeiro = String(nomeCompleto || '').trim().split(/\s+/)[0] || '';
  if (!/^\p{L}[\p{L}'-]*$/u.test(primeiro) || primeiro.length < 2) return '';
  return primeiro.charAt(0).toLocaleUpperCase('pt-BR') + primeiro.slice(1);
}

function usaVariavel(regra) {
  const textos = [regra.abertura, ...(Array.isArray(regra.resposta) ? regra.resposta : [regra.resposta])];
  return textos.some((t) => /\{(nome|usuario)\}/.test(String(t || '')));
}

// Nome e @ de quem mandou a mensagem (a Meta libera para quem já conversou com a conta).
async function buscarPerfil(usuarioId) {
  try {
    const url = new URL(`${base()}/${usuarioId}`);
    url.searchParams.set('fields', 'name,username');
    const resp = await fetch(url, { headers: { Authorization: `Bearer ${env('INSTAGRAM_ACCESS_TOKEN')}` } });
    const json = await resp.json();
    if (!resp.ok || json.error) {
      console.log(`[robo] não consegui ler o nome do perfil: ${(json.error && json.error.message) || resp.status}`);
      return {};
    }
    return { nome: primeiroNome(json.name), usuario: json.username || '' };
  } catch {
    return {};
  }
}

function cortar(texto) {
  const buf = Buffer.from(texto, 'utf8');
  if (buf.length <= LIMITE_TEXTO_BYTES) return texto;
  return buf.subarray(0, LIMITE_TEXTO_BYTES - 3).toString('utf8').replace(/�+$/, '') + '...';
}

// ---------- Chamadas à API do Instagram ----------

async function chamar(caminho, corpo, consulta) {
  const url = new URL(`${base()}/${caminho}`);
  for (const [k, v] of Object.entries(consulta || {})) url.searchParams.set(k, v);
  const resp = await fetch(url, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${env('INSTAGRAM_ACCESS_TOKEN')}`,
      'Content-Type': 'application/json',
    },
    body: corpo ? JSON.stringify(corpo) : undefined,
  });
  const texto = await resp.text();
  let json;
  try { json = JSON.parse(texto); } catch { json = { bruto: texto.slice(0, 300) }; }
  if (!resp.ok || json.error) {
    const e = json.error || {};
    console.log(`[robo] erro ${resp.status} em ${caminho.split('/').pop()}: ${e.code || ''} ${e.message || json.bruto || ''}`);
    return { ok: false, erro: e };
  }
  return { ok: true, dados: json };
}

function respostasRapidas(rapidas) {
  return rapidas.slice(0, 13).map((op) => {
    const titulo = typeof op === 'string' ? op : op.titulo;
    const envia = typeof op === 'string' ? op : (op.envia || op.titulo);
    return { content_type: 'text', title: String(titulo).slice(0, 20), payload: String(envia) };
  });
}

function cartaoComBotao(botao) {
  return {
    attachment: {
      type: 'template',
      payload: {
        template_type: 'generic',
        elements: [{
          title: String(botao.cartao || 'Saiba mais').slice(0, 80),
          ...(botao.subtitulo ? { subtitle: String(botao.subtitulo).slice(0, 80) } : {}),
          ...(botao.imagem ? { image_url: botao.imagem } : {}),
          buttons: [{ type: 'web_url', url: botao.url, title: String(botao.titulo).slice(0, 20) }],
        }],
      },
    },
  };
}

function enderecoDaImagem(imagem, site) {
  const nome = String(imagem || '').trim();
  if (!nome) return '';
  if (/^https:\/\//.test(nome)) return nome;
  return site ? `${site}/imagens/${encodeURIComponent(nome)}` : '';
}

// Monta as mensagens de uma resposta de direct, na ordem: abertura, imagem, textos, cartão com botão.
// Respostas rápidas vão no último texto.
export function montarMensagens(regra, site, dados = {}) {
  const mensagens = [];
  if (regra.abertura) mensagens.push({ text: cortar(preencher(regra.abertura, dados)) });
  const imagem = enderecoDaImagem(regra.imagem, site);
  if (imagem) mensagens.push({ attachment: { type: 'image', payload: { url: imagem } } });
  const textos = (Array.isArray(regra.resposta) ? regra.resposta : [regra.resposta])
    .filter(Boolean).map((t) => ({ text: cortar(preencher(t, dados)) }));
  const rapidas = Array.isArray(regra.respostas_rapidas) && regra.respostas_rapidas.length ? regra.respostas_rapidas : null;
  if (rapidas && textos.length) textos[textos.length - 1].quick_replies = respostasRapidas(rapidas);
  mensagens.push(...textos);
  const botao = regra.botao;
  if (botao && botao.url && botao.titulo) mensagens.push(cartaoComBotao(botao));
  return mensagens;
}

export async function responderComentarioEmPublico(comentarioId, texto) {
  return chamar(`${comentarioId}/replies`, null, { message: cortar(texto) });
}

export async function enviarRespostaPrivada(contaId, comentarioId, texto) {
  return chamar(`${contaId}/messages`, { recipient: { comment_id: comentarioId }, message: { text: cortar(texto) } });
}

export async function enviarDirect(contaId, usuarioId, mensagem) {
  return chamar(`${contaId}/messages`, { recipient: { id: usuarioId }, message: mensagem });
}

// Manda as mensagens em sequência e para na primeira que falhar.
async function enviarSequencia(contaId, usuarioId, mensagens) {
  let enviadas = 0;
  for (const m of mensagens) {
    const r = await enviarDirect(contaId, usuarioId, m);
    if (!r.ok) break;
    enviadas++;
  }
  return { enviadas, total: mensagens.length };
}

// ---------- Regras ----------

// Datas no horário de Brasília (UTC-3). Aceita "2026-12-14" ou "2026-12-14 18:00".
function instante(valor, fimDoDia) {
  const m = String(valor || '').trim().match(/^(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}):(\d{2}))?$/);
  if (!m) return null;
  const hora = m[2] ? `${m[2]}:${m[3]}:00` : (fimDoDia ? '23:59:59' : '00:00:00');
  return Date.parse(`${m[1]}T${hora}-03:00`);
}

export function noPeriodo(regra, agora = Date.now()) {
  if (regra.ativa === false) return false;
  const de = instante(regra.ativa_de, false);
  const ate = instante(regra.ativa_ate, true);
  if (de !== null && agora < de) return false;
  if (ate !== null && agora > ate) return false;
  return true;
}

function regraDoComentario(texto, mediaId, agora) {
  return (regras.comentarios || []).find((r) => {
    if (!noPeriodo(r, agora)) return false;
    const posts = (r.posts || []).map(String);
    if (posts.length && !posts.includes(String(mediaId || ''))) return false;
    if (r.qualquer_comentario === true) return true;
    return bate(texto, r.palavras_chave, r.modo);
  });
}

function regraDoDirect(texto, deStory, agora) {
  return (regras.direct || []).find((r) => {
    if (!noPeriodo(r, agora)) return false;
    const origem = r.origem || 'qualquer';
    if (origem === 'story' && !deStory) return false;
    if (origem === 'direct' && deStory) return false;
    return bate(texto, r.palavras_chave, r.modo);
  });
}

// ---------- Tratamento dos eventos ----------

async function tratarComentario(contaId, valor, agora) {
  const comentarioId = valor.id || valor.comment_id;
  const autor = valor.from || {};
  if (!comentarioId) return 'sem id';
  if (autor.id && String(autor.id) === String(contaId)) return 'comentário da própria conta';
  if (valor.parent_id && regras.ignorar_respostas_de_comentario !== false) return 'resposta dentro de outro comentário';

  const regra = regraDoComentario(valor.text, valor.media && valor.media.id, agora);
  if (!regra) return 'sem regra';

  const dados = { usuario: autor.username };
  const feito = [];

  if (regra.mensagem_direct) {
    const r = await enviarRespostaPrivada(contaId, comentarioId, preencher(regra.mensagem_direct, dados));
    feito.push(r.ok ? 'direct enviado' : 'direct falhou');
  }
  const publica = sortear(regra.respostas_publicas);
  if (publica) {
    const r = await responderComentarioEmPublico(comentarioId, preencher(publica, dados));
    feito.push(r.ok ? 'resposta pública enviada' : 'resposta pública falhou');
  }
  return `regra "${regra.nome || 'sem nome'}": ${feito.join(', ') || 'nada configurado'}`;
}

async function tratarMensagem(contaId, evento, agora, site) {
  const msg = evento.message;
  if (!msg) return 'sem mensagem';
  if (msg.is_echo || msg.is_self || msg.is_deleted || msg.is_unsupported) return 'ignorada';
  const remetente = evento.sender && evento.sender.id;
  if (!remetente || String(remetente) === String(contaId)) return 'enviada pela própria conta';

  const texto = (msg.quick_reply && msg.quick_reply.payload) || msg.text || '';
  const deStory = Boolean(msg.reply_to && msg.reply_to.story);
  const regra = regraDoDirect(texto, deStory, agora);
  if (!regra) return deStory ? 'resposta de story sem regra' : 'sem regra';

  const dados = usaVariavel(regra) ? await buscarPerfil(remetente) : {};
  const r = await enviarSequencia(contaId, remetente, montarMensagens(regra, site, dados));
  const situacao = r.enviadas === r.total ? `${r.total} mensagem(ns) enviada(s)` : `parou em ${r.enviadas} de ${r.total}`;
  return `regra "${regra.nome || 'sem nome'}"${deStory ? ' (story)' : ''}: ${situacao}`;
}

export async function processar(corpo, agora = Date.now(), site = '') {
  const resultados = [];
  if (!corpo || corpo.object !== 'instagram') return resultados;
  for (const entrada of corpo.entry || []) {
    const contaId = entrada.id;
    for (const mudanca of entrada.changes || []) {
      if (mudanca.field === 'comments' && mudanca.value) {
        resultados.push(`comentário: ${await tratarComentario(contaId, mudanca.value, agora)}`);
      }
    }
    for (const evento of entrada.messaging || []) {
      resultados.push(`mensagem: ${await tratarMensagem(contaId, evento, agora, site)}`);
    }
  }
  return resultados;
}

// ---------- Assinatura da Meta ----------

export function assinaturaValida(corpoBruto, cabecalho) {
  const segredo = env('INSTAGRAM_APP_SECRET');
  if (!segredo || !cabecalho || !cabecalho.startsWith('sha256=')) return false;
  const esperado = crypto.createHmac('sha256', segredo).update(corpoBruto, 'utf8').digest('hex');
  const recebido = cabecalho.slice('sha256='.length);
  if (recebido.length !== esperado.length) return false;
  return crypto.timingSafeEqual(Buffer.from(recebido, 'hex'), Buffer.from(esperado, 'hex'));
}

// ---------- Rotas ----------

// GET: a Meta confere o endereço na hora de cadastrar o webhook.
export async function GET(request) {
  const url = new URL(request.url);
  const modo = url.searchParams.get('hub.mode');
  const frase = url.searchParams.get('hub.verify_token');
  const desafio = url.searchParams.get('hub.challenge');
  if (modo === 'subscribe' && frase && env('INSTAGRAM_VERIFY_TOKEN') && frase === env('INSTAGRAM_VERIFY_TOKEN')) {
    return new Response(desafio || '', { status: 200, headers: { 'Content-Type': 'text/plain' } });
  }
  if (!modo) {
    return new Response('Robô do Instagram no ar.', { status: 200, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
  }
  return new Response('Frase de verificação não confere.', { status: 403 });
}

// POST: cada comentário ou mensagem nova chega aqui.
export async function POST(request) {
  const corpoBruto = await request.text();
  if (!assinaturaValida(corpoBruto, request.headers.get('x-hub-signature-256'))) {
    console.log('[robo] assinatura inválida, evento descartado');
    return new Response('assinatura inválida', { status: 401 });
  }
  let corpo;
  try { corpo = JSON.parse(corpoBruto); } catch { return new Response('ok', { status: 200 }); }
  try {
    const resultados = await processar(corpo, Date.now(), new URL(request.url).origin);
    for (const r of resultados) console.log(`[robo] ${r}`);
  } catch (e) {
    console.log(`[robo] erro inesperado: ${e && e.message}`);
  }
  // A Meta reenvia por até 36 horas quando não recebe 200, então sempre devolve 200.
  return new Response('ok', { status: 200 });
}
