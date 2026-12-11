// Teste local do robô do Instagram, sem internet e sem token de verdade.
// Simula os avisos da Meta (comentário e direct) e confere o que o robô mandaria de volta.
//
// Uso: node testar-robo.mjs <pasta gerada pelo montar_robo.py --pasta>
// A pasta precisa ter sido gerada a partir do regras.exemplo.json.

import crypto from 'node:crypto';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const pasta = process.argv[2];
if (!pasta) {
  console.error('Informe a pasta gerada pelo montar_robo.py --pasta.');
  process.exit(2);
}

process.env.INSTAGRAM_ACCESS_TOKEN = 'token-de-teste';
process.env.INSTAGRAM_APP_SECRET = 'segredo-de-teste';
process.env.INSTAGRAM_VERIFY_TOKEN = 'frase-de-teste';

const chamadas = [];
globalThis.fetch = async (url, opcoes) => {
  chamadas.push({ url: String(url), corpo: opcoes.body ? JSON.parse(opcoes.body) : null, auth: opcoes.headers.Authorization });
  return new Response(JSON.stringify({ id: '1', message_id: 'm1' }), { status: 200 });
};

const robo = await import(pathToFileURL(path.resolve(pasta, 'api', 'instagram.mjs')).href);

let falhas = 0;
function confere(descricao, condicao) {
  console.log(`${condicao ? 'OK   ' : 'FALHA'} ${descricao}`);
  if (!condicao) falhas++;
}

function assinar(corpo) {
  return 'sha256=' + crypto.createHmac('sha256', 'segredo-de-teste').update(corpo).digest('hex');
}

async function enviar(evento, assinatura) {
  chamadas.length = 0;
  const corpo = JSON.stringify(evento);
  const req = new Request('https://robo.test/api/instagram', {
    method: 'POST',
    headers: { 'x-hub-signature-256': assinatura === undefined ? assinar(corpo) : assinatura },
    body: corpo,
  });
  return robo.POST(req);
}

const CONTA = '17841400000000000';
const comentario = (texto, extra = {}) => ({
  object: 'instagram',
  entry: [{ id: CONTA, time: 1, changes: [{ field: 'comments', value: { id: 'c1', text: texto, from: { id: '555', username: 'maria' }, media: { id: 'p1' }, ...extra } }] }],
});
const direct = (texto, extra = {}) => ({
  object: 'instagram',
  entry: [{ id: CONTA, time: 1, messaging: [{ sender: { id: '555' }, recipient: { id: CONTA }, timestamp: 1, message: { mid: 'x', text: texto, ...extra } }] }],
});

// 1. Verificação do webhook
let r = await robo.GET(new Request('https://robo.test/api/instagram?hub.mode=subscribe&hub.verify_token=frase-de-teste&hub.challenge=12345'));
confere('verificação com a frase certa devolve o desafio', r.status === 200 && (await r.text()) === '12345');
r = await robo.GET(new Request('https://robo.test/api/instagram?hub.mode=subscribe&hub.verify_token=errada&hub.challenge=1'));
confere('verificação com a frase errada é recusada', r.status === 403);

// 2. Assinatura
r = await enviar(comentario('EU QUERO'), 'sha256=00');
confere('evento com assinatura falsa é descartado', r.status === 401 && chamadas.length === 0);

// 3. Comentário com palavra-chave (com acento, maiúscula e emoji)
r = await enviar(comentario('Eu quêro!! 🙌'));
const privada = chamadas.find((c) => c.url.includes(`/${CONTA}/messages`));
const publica = chamadas.find((c) => c.url.includes('/c1/replies'));
confere('comentário com palavra-chave responde com 200', r.status === 200);
confere('manda o direct para quem comentou (resposta privada)', privada && privada.corpo.recipient.comment_id === 'c1');
confere('o direct leva o nome da pessoa e o link', privada && privada.corpo.message.text.includes('maria') && privada.corpo.message.text.includes('https://'));
confere('responde em público marcando a pessoa', publica && new URL(publica.url).searchParams.get('message').includes('@maria'));
confere('o token vai no cabeçalho e não no endereço', chamadas.every((c) => c.auth === 'Bearer token-de-teste' && !c.url.includes('token-de-teste')));
confere('usa a API do login unificado por padrão', chamadas.every((c) => c.url.startsWith('https://graph.facebook.com/v25.0/')));

// 4. Comentários que não devem ter resposta
await enviar(comentario('que lindo esse post'));
confere('comentário sem palavra-chave não recebe nada', chamadas.length === 0);
await enviar(comentario('quero', { from: { id: CONTA, username: 'eu' } }));
confere('comentário da própria conta não recebe nada (evita loop)', chamadas.length === 0);
await enviar(comentario('quero', { parent_id: 'c0' }));
confere('resposta dentro de outro comentário é ignorada', chamadas.length === 0);
await enviar(comentario('quermesse'));
confere('palavra parecida não dispara ("quermesse" não é "quero")', chamadas.length === 0);

// 5. Formato do Facebook Login (comment_id no lugar de id)
await enviar({ object: 'instagram', entry: [{ id: CONTA, changes: [{ field: 'comments', value: { comment_id: 'c9', text: 'quero', from: { id: '7', username: 'ana' }, media: { id: 'p1' } } }] }] });
confere('aceita o campo comment_id', chamadas.some((c) => c.url.includes('/c9/replies')));

// 6. Direct com palavra-chave e botão
await enviar(direct('Qual o preço?'));
const resp = chamadas[0];
confere('direct com palavra-chave recebe o texto inteiro e depois o cartão', chamadas.length === 2 && resp.corpo.recipient.id === '555' && resp.corpo.message.text.includes('investimento'));
confere('o cartão leva o botão do link', chamadas[1] && chamadas[1].corpo.message.attachment.payload.elements[0].buttons[0].url.startsWith('https://'));

// 7. Directs que não devem ter resposta
await enviar(direct('oi, tudo bem?'));
confere('direct sem palavra-chave não recebe nada', chamadas.length === 0);
await enviar(direct('preço', { is_echo: true }));
confere('mensagem enviada pela própria conta é ignorada', chamadas.length === 0);

// 8. Erro da API não derruba o robô
globalThis.fetch = async () => new Response(JSON.stringify({ error: { code: 10, message: 'teste' } }), { status: 400 });
r = await enviar(comentario('quero'));
confere('erro da Meta não derruba o robô (devolve 200)', r.status === 200);

// 9. Normalização do texto
confere('normaliza acento e pontuação', robo.normalizar('  Quêro!!! ') === 'quero');

// 10. Apps antigos com login do Instagram
process.env.INSTAGRAM_API_HOST = 'graph.instagram.com';
globalThis.fetch = async (url, opcoes) => {
  chamadas.push({ url: String(url) });
  return new Response('{"id":"1"}', { status: 200 });
};
await enviar(comentario('quero'));
confere('troca para graph.instagram.com quando configurado', chamadas.length > 0 && chamadas.every((c) => c.url.startsWith('https://graph.instagram.com/')));

// 11. Cartas por resposta de story, com período da semana e convite em sequência
process.env.INSTAGRAM_API_HOST = '';
globalThis.fetch = async (url, opcoes) => {
  if (!opcoes || !opcoes.method) return new Response('{"name":"","username":""}', { status: 200 }); // perfil sem nome
  chamadas.push({ url: String(url), corpo: opcoes.body ? JSON.parse(opcoes.body) : null });
  return new Response('{"message_id":"m"}', { status: 200 });
};
const NA_SEMANA = Date.parse('2026-12-16T15:00:00-03:00');
const ANTES = Date.parse('2026-12-13T23:00:00-03:00');
const DEPOIS = Date.parse('2026-12-21T00:30:00-03:00');
const story = (texto) => direct(texto, { reply_to: { story: { id: 's1', url: 'https://x' } } });

chamadas.length = 0;
await robo.processar(story('1️⃣'), NA_SEMANA, 'https://robo.test');
const [abertura, img, t1, t2, card] = chamadas.map((c) => c.corpo.message);
confere('resposta "1" no story manda abertura, imagem, 2 textos e o cartão (5 mensagens)', chamadas.length === 5);
confere('sem nome no perfil, a abertura sai sem a vírgula solta', abertura && abertura.text === 'Aqui está a sua carta da semana.');
confere('a imagem vem primeiro, do endereço do próprio robô', img && img.attachment.type === 'image' && img.attachment.payload.url === 'https://robo.test/imagens/carta-1.png');
confere('depois vêm os textos da carta, inteiros', t1 && t1.text.includes('carta 1') && t2 && t2.text.includes('carta 1'));
confere('por último, o cartão com o botão da imersão', card && card.attachment.payload.elements[0].buttons[0].url.includes('imersao'));

chamadas.length = 0;
await robo.processar(story('2'), NA_SEMANA);
confere('resposta "2" no story manda a carta 2', chamadas.length === 1 && chamadas[0].corpo.message.text.includes('carta 2'));

chamadas.length = 0;
await robo.processar(direct('1'), NA_SEMANA);
confere('"1" mandado direto no direct (fora do story) não dispara carta', chamadas.length === 0);

chamadas.length = 0;
await robo.processar(story('tenho 1 filho'), NA_SEMANA);
confere('modo exata: "tenho 1 filho" não dispara a carta', chamadas.length === 0);

chamadas.length = 0;
await robo.processar(story('1'), ANTES);
confere('antes do início da semana a carta não sai', chamadas.length === 0);
await robo.processar(story('1'), DEPOIS);
confere('depois do fim da semana a carta não sai', chamadas.length === 0);

chamadas.length = 0;
await robo.processar(direct('Quero o convite', { quick_reply: { payload: 'CONVITE' } }), NA_SEMANA);
confere('tocar em "Quero o convite" manda o texto e o cartão com o botão do evento', chamadas.length === 2 && chamadas[1].corpo.message.attachment.payload.elements[0].buttons[0].url.includes('evento'));

const ordem = robo.montarMensagens({ abertura: 'Oi', imagem: 'a.jpg', resposta: ['x'], botao: { titulo: 'b', url: 'https://u' } }, 'https://s');
confere('abertura vem antes da imagem', ordem.length === 4 && ordem[0].text === 'Oi' && ordem[1].attachment.type === 'image');

confere('nome: "Oi, {nome}." com nome vira "Oi, Maria."', robo.preencher('Aqui está a sua carta da semana, {nome}.', { nome: 'Maria' }) === 'Aqui está a sua carta da semana, Maria.');
confere('nome: sem nome, a vírgula some junto', robo.preencher('Aqui está a sua carta da semana, {nome}.', {}) === 'Aqui está a sua carta da semana.');
confere('nome: usa só o primeiro nome e corrige a maiúscula', robo.primeiroNome('maria clara silva') === 'Maria' && robo.primeiroNome('🌸✨') === '');

chamadas.length = 0;
globalThis.fetch = async (url, opcoes) => {
  const u = String(url);
  if (!opcoes || !opcoes.method) return new Response(JSON.stringify({ name: 'Joana Prado', username: 'joana.p' }), { status: 200 });
  chamadas.push({ url: u, corpo: JSON.parse(opcoes.body) });
  return new Response('{"message_id":"m"}', { status: 200 });
};
await robo.processar(story('1'), NA_SEMANA, 'https://robo.test');
confere('a carta chega com o nome de quem respondeu', chamadas.length > 0 && chamadas[0].corpo.message.text.includes('Joana'));

confere('período: começa à meia-noite de Brasília', robo.noPeriodo({ ativa_de: '2026-12-14' }, Date.parse('2026-12-14T00:00:01-03:00')) && !robo.noPeriodo({ ativa_de: '2026-12-14' }, Date.parse('2026-12-13T23:59:59-03:00')));

console.log(falhas ? `\n${falhas} teste(s) falharam.` : '\nTodos os testes passaram.');
process.exit(falhas ? 1 : 0);
