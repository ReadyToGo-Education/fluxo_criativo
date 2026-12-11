"""Configuração e publicação do robô do Instagram, sem mostrar nenhum token.

Todos os segredos são lidos do .env da raiz do projeto dentro do próprio script.
Nada aqui imprime token, chave ou segredo: só nomes de variáveis e resultados.

Subcomandos:
    status                         quais variáveis estão preenchidas no .env (só presença)
    conferir-conta                 testa o token, mostra o @ da conta e grava INSTAGRAM_USER_ID
    listar-posts [--limite 30]     lista os últimos posts com o id (para regras de um post só)
    assinar-conta                  liga os avisos de comentário e de direct da conta para o app
    publicar --projeto NOME        publica o robô na Vercel e mostra o endereço do webhook
    enviar-variaveis --projeto NOME  cadastra as chaves do .env no projeto da Vercel
    assinar-app                    assina messages e comments no webhook do app (o painel às vezes não salva)
    conferir-avisos                mostra se o webhook do app e a conta estão assinados
    gerar-frase                    cria a frase de verificação do webhook e mostra (não é segredo)
    renovar-token                  só para login do Instagram: renova o token (60 dias) e grava no .env

Opções gerais: --regras (padrão meus-produtos/instagram-robo/regras.json)
"""

import argparse
import importlib.util
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VERSAO = "v25.0"
VERCEL = "https://api.vercel.com"
VARIAVEIS_DA_FUNCAO = ["INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_APP_SECRET", "INSTAGRAM_VERIFY_TOKEN"]
SEGREDOS = {"INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_APP_SECRET", "INSTAGRAM_VERIFY_TOKEN", "VERCEL_API_TOKEN"}


def raiz_do_projeto():
    cur = AQUI
    while cur.parent != cur:
        if (cur / ".env").exists() or ((cur / "CLAUDE.md").exists() and (cur / "meus-produtos").exists()):
            return cur
        cur = cur.parent
    sys.exit("Não encontrei a raiz do projeto (pasta com o .env).")


RAIZ = raiz_do_projeto()
ENV = RAIZ / ".env"


def ler_env():
    valores = {}
    if ENV.exists():
        for linha in ENV.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                valores[k.strip()] = v.strip().strip('"').strip("'")
    return valores


def exigir(*nomes):
    env = ler_env()
    faltam = [n for n in nomes if not env.get(n)]
    if faltam:
        sys.exit("Falta preencher no .env: " + ", ".join(faltam))
    return env


def gravar_no_env(nome, valor):
    linhas = ENV.read_text(encoding="utf-8").splitlines() if ENV.exists() else []
    linhas = [l for l in linhas if not l.startswith(f"{nome}=")]
    linhas.append(f"{nome}={valor}")
    ENV.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def http(metodo, url, corpo=None, cabecalhos=None):
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    req = urllib.request.Request(url, data=dados, method=metodo, headers=cabecalhos or {})
    if dados is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {}


def erro_meta(resp):
    e = resp.get("error") or {}
    return f"código {e.get('code', '?')}: {e.get('message', 'sem detalhe')}"


def com_token(url, token, **params):
    params["access_token"] = token
    return url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)


# ---------- Instagram ----------
# Apps novos da Meta só têm o login unificado (token do usuário do sistema, graph.facebook.com).
# Apps antigos com login do Instagram usam graph.instagram.com: gravar INSTAGRAM_API_HOST no .env.

def host(env):
    return env.get("INSTAGRAM_API_HOST") or "graph.facebook.com"


def api(env):
    return f"https://{host(env)}/{VERSAO}"


def login_do_instagram(env):
    return host(env) == "graph.instagram.com"


def descobrir_conta(env):
    """Devolve (id, username) da conta do Instagram que o token enxerga."""
    token = env["INSTAGRAM_ACCESS_TOKEN"]
    if env.get("INSTAGRAM_USER_ID"):
        st, r = http("GET", com_token(f"{api(env)}/{env['INSTAGRAM_USER_ID']}", token, fields="id,username"))
        if st == 200:
            return r.get("id"), r.get("username")
        sys.exit(f"O token não abriu a conta {env['INSTAGRAM_USER_ID']} ({erro_meta(r)}).")
    if login_do_instagram(env):
        st, r = http("GET", com_token(f"{api(env)}/me", token, fields="user_id,username"))
        if st == 200:
            return r.get("user_id"), r.get("username")
        sys.exit(f"O token não funcionou ({erro_meta(r)}).")

    contas, ultimo_erro = [], {}
    tentativas = [
        ("me/accounts", {"fields": "instagram_business_account{id,username}", "limit": 100}),
    ]
    for caminho, params in tentativas:
        st, r = http("GET", com_token(f"{api(env)}/{caminho}", token, **params))
        if st != 200:
            ultimo_erro = r
            continue
        for item in r.get("data", []):
            conta = item.get("instagram_business_account") or (item if item.get("username") else None)
            if conta and conta.get("id") not in [c[0] for c in contas]:
                contas.append((conta.get("id"), conta.get("username")))
        if contas:
            break
    if not contas:
        detalhe = f" ({erro_meta(ultimo_erro)})" if ultimo_erro else ""
        sys.exit("O token funcionou, mas a Meta não informa a conta do Instagram por ele" + detalhe + ". "
                 "Pegue o ID da conta em business.facebook.com, Configurações, Contas, Contas do Instagram "
                 "(clique na conta, o ID aparece no topo) e grave INSTAGRAM_USER_ID no .env.")
    if len(contas) > 1:
        print("O token enxerga mais de uma conta:")
        for i, (cid, nome) in enumerate(contas, 1):
            print(f"  {i}. @{nome} (id {cid})")
        sys.exit("Grave no .env o INSTAGRAM_USER_ID da conta do robô e rode de novo.")
    return contas[0]

def cmd_status(_a):
    env = ler_env()
    for nome in VARIAVEIS_DA_FUNCAO + ["INSTAGRAM_USER_ID", "INSTAGRAM_API_HOST", "VERCEL_API_TOKEN", "VERCEL_TEAM_ID", "INSTAGRAM_ROBO_PROJETO"]:
        print(f"{nome}: {'presente' if env.get(nome) else 'ausente'}")
    regras = Path(_a.regras)
    print(f"regras.json: {'presente' if regras.exists() else 'ausente'} ({regras})")


def cmd_conferir_conta(_a):
    env = exigir("INSTAGRAM_ACCESS_TOKEN")
    cid, nome = descobrir_conta(env)
    if not env.get("INSTAGRAM_USER_ID"):
        gravar_no_env("INSTAGRAM_USER_ID", cid)
    tipo = "login do Instagram" if login_do_instagram(env) else "login unificado"
    print(f"Conta conectada: @{nome} (id {cid}), {tipo}.")


def cmd_listar_posts(a):
    env = exigir("INSTAGRAM_ACCESS_TOKEN")
    cid, _ = descobrir_conta(env)
    st, r = http("GET", com_token(f"{api(env)}/{cid}/media", env["INSTAGRAM_ACCESS_TOKEN"],
                                  fields="id,permalink,caption,timestamp", limit=a.limite))
    if st != 200:
        sys.exit(f"Não consegui listar os posts ({erro_meta(r)}).")
    for p in r.get("data", []):
        legenda = " ".join((p.get("caption") or "").split())[:70]
        print(f"{p['id']} | {p.get('timestamp', '')[:10]} | {p.get('permalink', '')} | {legenda}")


def cmd_assinar_conta(_a):
    env = exigir("INSTAGRAM_ACCESS_TOKEN")
    cid, nome = descobrir_conta(env)
    alvo = "me" if login_do_instagram(env) else cid
    url = com_token(f"{api(env)}/{alvo}/subscribed_apps", env["INSTAGRAM_ACCESS_TOKEN"], subscribed_fields="comments,messages")
    st, r = http("POST", url)
    if st != 200 or not r.get("success"):
        sys.exit(f"A Meta não aceitou ligar os avisos ({erro_meta(r)}).")
    print(f"Avisos de comentários e de direct ligados para @{nome}.")


def cmd_assinar_app(_a):
    """Assina os campos messages e comments no webhook do app.

    O painel da Meta às vezes mostra os campos ligados sem salvar. Sem eles, nenhum aviso chega.
    """
    env = exigir("INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_APP_SECRET", "INSTAGRAM_VERIFY_TOKEN", "INSTAGRAM_ROBO_PROJETO")
    st, app = http("GET", com_token(f"{api(env)}/app", env["INSTAGRAM_ACCESS_TOKEN"]))
    if st != 200:
        sys.exit(f"Não consegui identificar o app pelo token ({erro_meta(app)}).")
    token_app = f"{app['id']}|{env['INSTAGRAM_APP_SECRET']}"
    pub = RAIZ / "meus-produtos" / "instagram-robo" / "publicacao.json"
    webhook = json.loads(pub.read_text(encoding="utf-8"))["webhook"] if pub.exists() else \
        f"https://{env['INSTAGRAM_ROBO_PROJETO']}.vercel.app/api/instagram"
    st, r = http("POST", com_token(f"https://graph.facebook.com/{VERSAO}/{app['id']}/subscriptions", token_app,
                                   object="instagram", callback_url=webhook, fields="messages,comments",
                                   verify_token=env["INSTAGRAM_VERIFY_TOKEN"]))
    if st != 200 or not r.get("success"):
        sys.exit(f"A Meta não aceitou assinar os campos ({erro_meta(r)}). Confira se o robô está publicado.")
    print(f"Webhook do app {app.get('name', app['id'])} assinado em messages e comments.")


def cmd_conferir_avisos(_a):
    """Mostra, sem segredo, se o webhook do app e a conta estão assinados."""
    env = exigir("INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_APP_SECRET")
    st, app = http("GET", com_token(f"{api(env)}/app", env["INSTAGRAM_ACCESS_TOKEN"]))
    if st != 200:
        sys.exit(f"Não consegui identificar o app pelo token ({erro_meta(app)}).")
    token_app = f"{app['id']}|{env['INSTAGRAM_APP_SECRET']}"
    st, s = http("GET", com_token(f"https://graph.facebook.com/{VERSAO}/{app['id']}/subscriptions", token_app))
    insta = [x for x in s.get("data", []) if x.get("object") == "instagram"] if st == 200 else []
    if not insta:
        print("Webhook do app: não cadastrado para o Instagram.")
    for x in insta:
        campos = [f.get("name") for f in x.get("fields", [])]
        print(f"Webhook do app: {x.get('callback_url')} | campos: {', '.join(campos) or 'NENHUM (rode assinar-app)'}")
    cid, nome = descobrir_conta(env)
    alvo = "me" if login_do_instagram(env) else cid
    st, c = http("GET", com_token(f"{api(env)}/{alvo}/subscribed_apps", env["INSTAGRAM_ACCESS_TOKEN"]))
    apps = c.get("data", []) if st == 200 else []
    meu = next((x for x in apps if str(x.get("app_id", x.get("id"))) == str(app["id"])), None)
    print(f"Conta @{nome}: " + (f"assinada ({', '.join(meu.get('subscribed_fields', []))})" if meu else "NÃO assinada (rode assinar-conta)"))


def cmd_renovar_token(_a):
    env = exigir("INSTAGRAM_ACCESS_TOKEN")
    if not login_do_instagram(env):
        print("O token do usuário do sistema (login unificado) não vence. Não precisa renovar.")
        print("Se ele parar de funcionar (erro 190), gere um novo na configuração do app.")
        return
    url = com_token("https://graph.instagram.com/refresh_access_token", env["INSTAGRAM_ACCESS_TOKEN"],
                    grant_type="ig_refresh_token")
    st, r = http("GET", url)
    if st != 200 or not r.get("access_token"):
        sys.exit(f"Não consegui renovar o token ({erro_meta(r)}). Gere um novo no painel do app.")
    gravar_no_env("INSTAGRAM_ACCESS_TOKEN", r["access_token"])
    dias = int(r.get("expires_in", 0)) // 86400
    print(f"Token renovado e salvo no .env. Vale por mais {dias} dias.")
    print("Falta levar o token novo para a Vercel: rode enviar-variaveis e publicar de novo.")


def cmd_gerar_frase(_a):
    """Cria a frase de verificação do webhook. Ela não é senha: é só a combinação com a Meta."""
    import secrets
    env = ler_env()
    if not env.get("INSTAGRAM_VERIFY_TOKEN"):
        gravar_no_env("INSTAGRAM_VERIFY_TOKEN", "severino-" + secrets.token_hex(8))
        env = ler_env()
    print(f"Frase de verificação (cole no campo Verificar token da Meta): {env['INSTAGRAM_VERIFY_TOKEN']}")


# ---------- Vercel ----------

def vercel(env, metodo, caminho, corpo=None):
    url = f"{VERCEL}{caminho}"
    if env.get("VERCEL_TEAM_ID"):
        url += ("&" if "?" in url else "?") + "teamId=" + urllib.parse.quote(env["VERCEL_TEAM_ID"])
    return http(metodo, url, corpo, {"Authorization": f"Bearer {env['VERCEL_API_TOKEN']}"})


def carregar_montador():
    spec = importlib.util.spec_from_file_location("montar_robo", AQUI / "montar_robo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cmd_publicar(a):
    env = exigir("VERCEL_API_TOKEN")
    montador = carregar_montador()
    caminho = Path(a.regras)
    if not caminho.exists():
        sys.exit(f"Arquivo de regras não encontrado: {caminho}")
    regras = json.loads(caminho.read_text(encoding="utf-8"))
    imagens = montador.pasta_das_imagens(caminho)
    erros, avisos = montador.problemas_das_regras(regras, imagens)
    for av in avisos:
        print(f"AVISO: {av}")
    if erros:
        for er in erros:
            print(f"ERRO: {er}")
        sys.exit(1)

    pacote = {
        "name": a.projeto,
        "files": montador.arquivos(regras, imagens),
        "target": "production",
        "projectSettings": {"framework": None},
    }
    st, r = vercel(env, "POST", "/v13/deployments?skipAutoDetectionConfirmation=1", pacote)
    if st not in (200, 201):
        sys.exit(f"A Vercel recusou a publicação ({st}): {(r.get('error') or {}).get('message', r)}")

    dep_id = r.get("id")
    estado = r.get("readyState")
    for _ in range(30):
        if estado in ("READY", "ERROR", "CANCELED"):
            break
        time.sleep(2)
        _, r = vercel(env, "GET", f"/v13/deployments/{dep_id}")
        estado = r.get("readyState")
    if estado != "READY":
        sys.exit(f"A publicação terminou com estado {estado}. Veja os logs no painel da Vercel.")

    gravar_no_env("INSTAGRAM_ROBO_PROJETO", a.projeto)
    _, dom = vercel(env, "GET", f"/v9/projects/{urllib.parse.quote(a.projeto)}/domains")
    dominios = [d.get("name") for d in dom.get("domains", []) if d.get("name")]
    principal = next((d for d in dominios if d == f"{a.projeto}.vercel.app"), dominios[0] if dominios else f"{a.projeto}.vercel.app")
    webhook = f"https://{principal}/api/instagram"

    pasta = RAIZ / "meus-produtos" / "instagram-robo"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "publicacao.json").write_text(json.dumps({
        "projeto": a.projeto, "webhook": webhook, "ultima_publicacao": time.strftime("%Y-%m-%d %H:%M"),
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Robô publicado. Endereço do webhook: {webhook}")


def cmd_enviar_variaveis(a):
    env = exigir("VERCEL_API_TOKEN", *VARIAVEIS_DA_FUNCAO)
    nomes = VARIAVEIS_DA_FUNCAO + (["INSTAGRAM_API_HOST"] if env.get("INSTAGRAM_API_HOST") else [])
    for nome in nomes:
        corpo = {"key": nome, "value": env[nome], "type": "encrypted", "target": ["production"]}
        st, r = vercel(env, "POST", f"/v10/projects/{urllib.parse.quote(a.projeto)}/env?upsert=true", corpo)
        if st not in (200, 201):
            sys.exit(f"{nome}: a Vercel recusou ({st}): {(r.get('error') or {}).get('message', 'sem detalhe')}")
        print(f"{nome}: cadastrada")
    print("Publique de novo para a função passar a enxergar as variáveis.")


def main():
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Robô do Instagram: configuração e publicação.")
    p.add_argument("--regras", default=str(RAIZ / "meus-produtos" / "instagram-robo" / "regras.json"))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(f=cmd_status)
    sub.add_parser("conferir-conta").set_defaults(f=cmd_conferir_conta)
    lp = sub.add_parser("listar-posts")
    lp.add_argument("--limite", type=int, default=30)
    lp.set_defaults(f=cmd_listar_posts)
    sub.add_parser("assinar-conta").set_defaults(f=cmd_assinar_conta)
    sub.add_parser("gerar-frase").set_defaults(f=cmd_gerar_frase)
    sub.add_parser("assinar-app").set_defaults(f=cmd_assinar_app)
    sub.add_parser("conferir-avisos").set_defaults(f=cmd_conferir_avisos)
    sub.add_parser("renovar-token").set_defaults(f=cmd_renovar_token)
    for nome, f in (("publicar", cmd_publicar), ("enviar-variaveis", cmd_enviar_variaveis)):
        sp = sub.add_parser(nome)
        sp.add_argument("--projeto", required=True)
        sp.set_defaults(f=f)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
