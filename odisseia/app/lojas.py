"""As bibliotecas de jogos das lojas (0.54.0; o dono: «E no odisseia fazer integrações já conhecidos, ea play, Ubisoft,
steam, Xbox, etc» e «puxar os jogos das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»).

Só lê: nunca compra, muda ou instala nada. Cada loja devolve os jogos no mesmo formato
({"id", "nome", "min", "ult", "conq", "appid"}: os minutos jogados, o dia em que jogou por último, as conquistas
[feitas, total] e o número da Steam, quando a loja sabe). A senha nunca fica: onde dá, a pessoa entra na página da própria
loja e cola de volta o código ou o endereço final; daqui só sai a sessão (a chave de renovar), que o server.py guarda em
/data (600). O acesso que não é oficial pode quebrar: a loja que muda responde «mudou» e o resto continua.

Todo pedido passa por PEDIR (os testes trocam por uma loja de mentira). Só biblioteca padrão."""
import base64
import hashlib
import http.client
import json
import re
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

UA = "OdisseIA (Home Assistant)"
TEMPO = 25
NOMES = {"steam": "Steam", "epic": "Epic", "gog": "GOG", "xbox": "Xbox", "amazon": "Amazon Games", "ea": "EA", "ubisoft": "Ubisoft", "itad": "IsThereAnyDeal", "cheapshark": "CheapShark", "epic_gratis": "Epic Games"}
# o artigo de cada uma («A Steam mudou o acesso»)
ARTIGO = {"steam": "A Steam", "epic": "A Epic", "gog": "A GOG", "xbox": "O Xbox", "amazon": "A Amazon", "ea": "A EA", "ubisoft": "A Ubisoft", "itad": "O IsThereAnyDeal", "cheapshark": "A CheapShark", "epic_gratis": "A Epic"}


class ErroLoja(Exception):
    """tipo: sessao (entrar de novo), mudou (a loja mudou o acesso), dados (o que foi posto não vale), privado (o perfil
    fechado), rede (a loja não respondeu; tenta de novo depois)."""

    def __init__(self, msg, tipo="rede"):
        super().__init__(msg)
        self.tipo = tipo


def mudou(loja):
    return ErroLoja(f"{ARTIGO.get(loja, 'A loja')} mudou o acesso. O resto continua funcionando.", "mudou")


def sessao(loja):
    if loja == "steam":
        return ErroLoja("A chave da Steam não vale mais. Ponha de novo.", "sessao")
    return ErroLoja(f"A sessão {'do' if ARTIGO.get(loja, 'A').startswith('O') else 'da'} {NOMES.get(loja, loja)} acabou. Entre de novo.", "sessao")


def _urllib(metodo, url, cab, corpo, tempo):
    req = urllib.request.Request(url, data=corpo, method=metodo, headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=tempo) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


PEDIR = _urllib


def pedir(loja, metodo, url, cab=None, corpo=None, sessao_em=(401, 403), bruto=False):
    """O JSON da resposta. sessao_em: os status que dizem que a sessão (ou a chave) não vale mais. Fora do esperado, a loja
    mudou o acesso; sem resposta, 429 ou 5xx, tente depois."""
    cab = dict({"User-Agent": UA, "Accept": "application/json"}, **(cab or {}))
    if isinstance(corpo, (dict, list)):
        corpo = json.dumps(corpo).encode("utf-8")
        cab.setdefault("Content-Type", "application/json")
    elif isinstance(corpo, str):
        corpo = corpo.encode("utf-8")
    try:
        st, b = PEDIR(metodo, url, cab, corpo, TEMPO)
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError, ValueError):
        raise ErroLoja(f"{ARTIGO.get(loja, 'A loja')} não respondeu. Tente mais tarde.", "rede") from None
    if st in sessao_em:
        raise sessao(loja)
    if st == 429:
        raise ErroLoja(f"{ARTIGO.get(loja, 'A loja')} pediu para esperar. Tente mais tarde.", "rede")
    if st >= 500:
        raise ErroLoja(f"{ARTIGO.get(loja, 'A loja')} não respondeu. Tente mais tarde.", "rede")
    if not 200 <= st < 300:
        raise mudou(loja)
    if bruto:
        return b
    try:
        return json.loads(b.decode("utf-8")) if b else {}
    except ValueError:
        raise mudou(loja) from None


def dic(v, loja):
    if not isinstance(v, dict):
        raise mudou(loja)
    return v


def _int(v):
    try:
        return int(v) if v is not None and not isinstance(v, bool) else None
    except (TypeError, ValueError):
        return None


def dia_unix(v):
    """O dia (AAAA-MM-DD, UTC) de um tempo unix; "" sem ele."""
    n = _int(v)
    return datetime.fromtimestamp(n, timezone.utc).strftime("%Y-%m-%d") if n and n > 0 else ""


def dia_iso(v):
    """O dia de uma data ISO (2026-12-03T21:10:00Z); "" se não for uma."""
    s = str(v or "")
    return s[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", s) else ""


def jogo(id_, nome, minutos=None, ult="", conq=None, appid=None):
    nome = " ".join(re.sub("[\u2122\u00ae\u00a9]", " ", str(nome or "")).split())[:160]  # sem o ™, o ® e o ©
    return {"id": str(id_)[:80], "nome": nome, "min": minutos if isinstance(minutos, int) and minutos >= 0 else None, "ult": ult or "",
            "conq": conq if isinstance(conq, list) and len(conq) == 2 else None, "appid": appid}


def fim(segredo):
    """O fim que a tela pode ver (••••1234); nunca o resto."""
    s = str(segredo or "")
    return "••••" + s[-4:] if len(s) >= 8 else ("••••" if s else "")


def com_sessao(s, ler, cache):
    """0.55.0: o resto da volta depois de renovar a sessão. Se falhar, a sessão renovada vai junto no erro: a loja que troca
    o refresh a cada volta (a Epic, a GOG) não perde a sessão por causa de um pedaço que não respondeu."""
    try:
        return ler(s, cache)
    except ErroLoja as e:
        e.sessao_nova = s
        raise


def codigo_da_url(texto, chave="code"):
    """O código colado sozinho ou o do endereço final (…?code=…)."""
    t = str(texto or "").strip()
    if "=" in t or t.startswith("http"):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(t).query)
        return (q.get(chave) or [""])[0].strip()
    return t


# ---------------------------------------------------------------- Steam (a chave grátis da Steam Web API)

STEAM_API = "https://api.steampowered.com"
STEAM_CHAVE_RE = re.compile(r"^[0-9A-Fa-f]{32}$")
STEAM_ID_RE = re.compile(r"^7656119\d{10}$")
STEAM_URL_RE = re.compile(r"steamcommunity\.com/(profiles|id)/([^/?#\s]+)", re.I)
VANITY_RE = re.compile(r"^[A-Za-z0-9_-]{2,32}$")
CONQ_POR_VEZ = 20  # as conquistas: um pedido por jogo, só os jogados por último


def steam_perfil(texto):
    """("id", steamid) ou ("vanity", nome) pelo que foi colado: o número, o endereço do perfil ou o nome do endereço."""
    t = str(texto or "").strip()
    m = STEAM_URL_RE.search(t)
    if m:
        t = urllib.parse.unquote(m.group(2))
        if m.group(1).lower() == "profiles":
            if STEAM_ID_RE.match(t):
                return "id", t
            raise ErroLoja("Esse endereço não é de um perfil da Steam.", "dados")
    if STEAM_ID_RE.match(t):
        return "id", t
    if VANITY_RE.match(t):
        return "vanity", t
    raise ErroLoja("Cole o endereço do seu perfil da Steam ou o número do perfil, que começa com 7656119.", "dados")


def steam_resolver(chave, texto):
    """O SteamID de 17 números (o nome do endereço vira o número pela ResolveVanityURL)."""
    tipo, v = steam_perfil(texto)
    if tipo == "id":
        return v
    r = dic(pedir("steam", "GET", f"{STEAM_API}/ISteamUser/ResolveVanityURL/v1/?" + urllib.parse.urlencode({"key": chave, "vanityurl": v})), "steam")
    r = dic(r.get("response"), "steam")
    if r.get("success") == 1 and STEAM_ID_RE.match(str(r.get("steamid") or "")):
        return str(r["steamid"])
    raise ErroLoja("Não achei esse perfil na Steam. Confira o endereço.", "dados")


def steam_jogos(chave, steamid):
    """A biblioteca: o nome, os minutos e o dia em que jogou por último (o perfil fechado não mostra)."""
    q = urllib.parse.urlencode({"key": chave, "steamid": steamid, "include_appinfo": 1, "include_played_free_games": 1, "format": "json"})
    r = dic(dic(pedir("steam", "GET", f"{STEAM_API}/IPlayerService/GetOwnedGames/v1/?{q}"), "steam").get("response"), "steam")
    if "games" not in r:
        if r.get("game_count") == 0:
            return []
        raise ErroLoja("O perfil da Steam está fechado: em Privacidade, deixe os Detalhes do jogo como Público.", "privado")
    if not isinstance(r["games"], list):
        raise mudou("steam")
    out = []
    for g in r["games"]:
        appid = _int((g or {}).get("appid")) if isinstance(g, dict) else None
        if appid and g.get("name"):
            out.append(jogo(f"steam:{appid}", g["name"], _int(g.get("playtime_forever")), dia_unix(g.get("rtime_last_played")), None, appid))
    return out


def steam_conquistas(chave, steamid, appid):
    """[feitas, total] de um jogo; None sem conquistas (ou sem as estatísticas)."""
    q = urllib.parse.urlencode({"key": chave, "steamid": steamid, "appid": appid})
    try:
        r = pedir("steam", "GET", f"{STEAM_API}/ISteamUserStats/GetPlayerAchievements/v1/?{q}", sessao_em=(401,))
    except ErroLoja as e:
        if e.tipo == "mudou":  # o jogo sem estatísticas responde 400
            return None
        raise
    ps = dic(r, "steam").get("playerstats") or {}
    lista = ps.get("achievements") if isinstance(ps, dict) else None
    if not isinstance(lista, list) or not lista:
        return None
    return [sum(1 for a in lista if isinstance(a, dict) and a.get("achieved") == 1), len(lista)]


def steam_itens(appids):
    """Os nomes e o preço de agora na Steam (em reais), pela IStoreBrowseService (sem a chave)."""
    out = {}
    for i in range(0, len(appids), 50):
        pedaco = appids[i:i + 50]
        entrada = {"ids": [{"appid": a} for a in pedaco], "context": {"language": "brazilian", "country_code": "BR"},
                   "data_request": {"include_basic_info": False}}
        r = dic(pedir("steam", "GET", f"{STEAM_API}/IStoreBrowseService/GetItems/v1/?" + urllib.parse.urlencode({"input_json": json.dumps(entrada)})), "steam")
        for it in (dic(r.get("response") or {}, "steam").get("store_items") or []):
            if not isinstance(it, dict) or not _int(it.get("appid")):
                continue
            bp = it.get("best_purchase_option") if isinstance(it.get("best_purchase_option"), dict) else {}
            cent = _int(bp.get("final_price_in_cents"))
            orig = _int(bp.get("original_price_in_cents"))
            preco = None
            if cent is not None:
                corte = _int(bp.get("discount_pct")) or (round(100 - 100 * cent / orig) if orig and orig > cent else 0)
                preco = {"valor": cent / 100, "moeda": "BRL", "corte": max(0, min(100, corte))}
            out[int(it["appid"])] = {"nome": str(it.get("name") or ""), "preco": preco, "gratis": it.get("is_free") is True}
    return out


def steam_desejos(steamid):
    """A lista de desejos (sem a chave; a fechada volta vazia), com o nome e o preço da Steam."""
    r = dic(pedir("steam", "GET", f"{STEAM_API}/IWishlistService/GetWishlist/v1/?" + urllib.parse.urlencode({"steamid": steamid})), "steam")
    itens = dic(r.get("response") or {}, "steam").get("items") or []
    appids = [int(x["appid"]) for x in itens if isinstance(x, dict) and _int(x.get("appid"))][:300]
    info = steam_itens(appids) if appids else {}
    out = []
    for a in appids:
        i = info.get(a) or {}
        if i.get("nome"):
            out.append({"id": f"steam:{a}", "appid": a, "nome": " ".join(i["nome"].split())[:160], "preco": i.get("preco"), "gratis": i.get("gratis", False)})
    return out


def steam_sinc(sessao_, cache):
    """A biblioteca, as conquistas (dos jogados por último que mudaram, até 20 por vez; as outras ficam do cache) e a lista
    de desejos. Devolve (jogos, desejos, sessao, cache)."""
    chave, sid = sessao_["chave"], sessao_["steamid"]
    jogos = steam_jogos(chave, sid)
    conq = cache.get("conq") if isinstance(cache.get("conq"), dict) else {}
    falta = sorted((j for j in jogos if j["min"] and conq.get(j["id"], {}).get("ult") != j["ult"]), key=lambda j: j["ult"], reverse=True)
    for j in falta[:CONQ_POR_VEZ]:
        conq[j["id"]] = {"ult": j["ult"], "v": steam_conquistas(chave, sid, j["appid"])}
    for j in jogos:
        j["conq"] = (conq.get(j["id"]) or {}).get("v")
    desejos = steam_desejos(sid)
    ids = {j["id"] for j in jogos}
    return jogos, desejos, sessao_, {"conq": {k: v for k, v in conq.items() if k in ids}}


def steam_conectar(campos):
    """A chave e o perfil: confere os dois (uma volta na biblioteca) e devolve a sessão."""
    chave = "".join(str(campos.get("chave") or "").split())
    if not STEAM_CHAVE_RE.match(chave):
        raise ErroLoja("A chave da Steam Web API tem 32 letras e números. Copie de novo.", "dados")
    sid = steam_resolver(chave, campos.get("perfil"))
    steam_jogos(chave, sid)
    r = pedir("steam", "GET", f"{STEAM_API}/ISteamUser/GetPlayerSummaries/v2/?" + urllib.parse.urlencode({"key": chave, "steamids": sid}))
    ps = dic(dic(r, "steam").get("response") or {}, "steam").get("players") or [{}]
    nome = str((ps[0] if isinstance(ps[0], dict) else {}).get("personaname") or "")[:60]
    return {"chave": chave, "steamid": sid, "conta": nome or sid, "fim": fim(chave)}


# ---------------------------------------------------------------- o registro das lojas



# ---------------------------------------------------------------- a Epic (0.55.0): entrar no site da Epic e colar o código

# o cliente do launcher da Epic (público: é o que os launchers abertos usam); só a sessão da pessoa fica guardada
EPIC_CLIENTE = ("34a02cf8f4414e29b15921876da36f9a", "daafbccc737745039dffe53d94fc76cf")
EPIC_TOKEN = "https://account-public-service-prod03.ol.epicgames.com/account/api/oauth/token"
EPIC_BIB = "https://library-service.live.use1a.on.epicgames.com/library/api/public"
EPIC_CAT = "https://catalog-public-service-prod06.ol.epicgames.com/catalog/api/shared/namespace"
EPIC_CODIGO_RE = re.compile(r'"authorizationCode"\s*:\s*"([0-9a-fA-F]{32})"')
TITULOS_POR_VEZ = 60   # os nomes novos por volta (os outros na próxima)
PAGINAS_MAX = 40       # as páginas da biblioteca da Epic (100 por página)


def epic_entrar():
    volta = "https://www.epicgames.com/id/api/redirect?" + urllib.parse.urlencode({"clientId": EPIC_CLIENTE[0], "responseType": "code"})
    return "https://www.epicgames.com/id/login?" + urllib.parse.urlencode({"redirectUrl": volta}), None


def epic_codigo(texto):
    """O código do que foi colado: o texto todo da página (com o authorizationCode) ou só o código."""
    t = str(texto or "").strip()
    m = EPIC_CODIGO_RE.search(t)
    if m:
        return m.group(1)
    t = t.strip('"')
    if re.fullmatch(r"[0-9a-fA-F]{32}", t):
        return t
    raise ErroLoja("Cole o texto que a página da Epic mostrou, com o authorizationCode.", "dados")


def epic_token(form):
    basic = base64.b64encode(f"{EPIC_CLIENTE[0]}:{EPIC_CLIENTE[1]}".encode()).decode()
    r = dic(pedir("epic", "POST", EPIC_TOKEN, {"Authorization": "basic " + basic, "Content-Type": "application/x-www-form-urlencoded"},
                  urllib.parse.urlencode(dict(form, token_type="eg1")), sessao_em=(400, 401)), "epic")
    if not r.get("access_token") or not r.get("refresh_token") or not r.get("account_id"):
        raise mudou("epic")
    return {"acesso": str(r["access_token"]), "renovar": str(r["refresh_token"]), "conta_id": str(r["account_id"]),
            "conta": str(r.get("displayName") or "")[:60], "fim": fim(str(r["refresh_token"]))}


def epic_conectar(campos):
    codigo = epic_codigo(campos.get("codigo"))
    try:
        s = epic_token({"grant_type": "authorization_code", "code": codigo})
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("Esse código da Epic não vale mais: ele dura poucos minutos. Entre de novo e cole o texto novo.", "dados") from None
        raise
    s["conta"] = s["conta"] or "Epic"
    return s


def _bearer(s, chave="acesso"):
    return {"Authorization": "bearer " + s[chave]}


def epic_sinc(sessao_, cache):
    """A biblioteca da Epic (sem os pacotes da Unreal e sem os DLCs) e as horas. A sessão é renovada a cada volta."""
    s = dict(sessao_, **{k: v for k, v in epic_token({"grant_type": "refresh_token", "refresh_token": sessao_["renovar"]}).items() if v})
    return com_sessao(s, _epic_ler, cache)


def _epic_ler(s, cache):
    itens, cursor = [], None
    for _ in range(PAGINAS_MAX):
        q = {"includeMetadata": "true", **({"cursor": cursor} if cursor else {})}
        r = dic(pedir("epic", "GET", f"{EPIC_BIB}/items?" + urllib.parse.urlencode(q), _bearer(s)), "epic")
        recs = r.get("records")
        if not isinstance(recs, list):
            raise mudou("epic")
        itens += [x for x in recs if isinstance(x, dict) and x.get("catalogItemId") and x.get("namespace") and x.get("namespace") != "ue"]
        cursor = (r.get("responseMetadata") or {}).get("nextCursor") if isinstance(r.get("responseMetadata"), dict) else None
        if not cursor:
            break
    nomes = dict(cache.get("titulos") or {})
    novos = 0
    for x in itens:
        cid = str(x["catalogItemId"])
        if cid in nomes or novos >= TITULOS_POR_VEZ:
            continue
        novos += 1
        q = urllib.parse.urlencode({"id": cid, "includeDLCDetails": "true", "includeMainGameDetails": "true", "country": "BR", "locale": "pt-BR"})
        r = dic(pedir("epic", "GET", f"{EPIC_CAT}/{urllib.parse.quote(str(x['namespace']))}/bulk/items?{q}", _bearer(s)), "epic")
        it = r.get(cid) if isinstance(r.get(cid), dict) else {}
        cats = {str((c or {}).get("path") or "") for c in it.get("categories") or [] if isinstance(c, dict)}
        dlc = bool(it.get("mainGameItem")) or "addons" in cats or any(c.startswith("addons/") for c in cats)
        nomes[cid] = "" if dlc else str(it.get("title") or "")
    horas = {}
    r = pedir("epic", "GET", f"{EPIC_BIB}/playtime/account/{urllib.parse.quote(s['conta_id'])}/all", _bearer(s))
    for p in r if isinstance(r, list) else []:
        if isinstance(p, dict) and p.get("artifactId") and _int(p.get("totalTime")) is not None:
            horas[str(p["artifactId"])] = horas.get(str(p["artifactId"]), 0) + _int(p["totalTime"]) // 60
    jogos, vistos = [], set()
    for x in itens:
        cid = str(x["catalogItemId"])
        if nomes.get(cid) and cid not in vistos:
            vistos.add(cid)
            jogos.append(jogo(f"epic:{cid}", nomes[cid], horas.get(str(x.get("appName") or "")), ""))
    return jogos, [], s, {"titulos": nomes}


# ---------------------------------------------------------------- a GOG (0.55.0): entrar no site da GOG e colar o endereço final

GOG_CLIENTE = ("46899977096215655", "9d85c43b1482497dbbce61f6e4aa173a433796eeae2ca8c5f6129f2dc4de46d9")  # o do GOG Galaxy (público)
GOG_VOLTA = "https://embed.gog.com/on_login_success?origin=client"
GOG_EMBED = "https://embed.gog.com"
HORAS_POR_VEZ = 20     # as horas de até 20 jogos da GOG por volta (os mais antigos primeiro)


def gog_entrar():
    return "https://auth.gog.com/auth?" + urllib.parse.urlencode({"client_id": GOG_CLIENTE[0], "redirect_uri": GOG_VOLTA,
                                                                  "response_type": "code", "layout": "galaxy"}), None


def gog_token(q):
    r = dic(pedir("gog", "GET", "https://auth.gog.com/token?" + urllib.parse.urlencode(dict(q, client_id=GOG_CLIENTE[0], client_secret=GOG_CLIENTE[1])),
                  sessao_em=(400, 401)), "gog")
    if not r.get("access_token") or not r.get("refresh_token"):
        raise mudou("gog")
    return {"acesso": str(r["access_token"]), "renovar": str(r["refresh_token"]), "conta_id": str(r.get("user_id") or ""),
            "fim": fim(str(r["refresh_token"]))}


def gog_conectar(campos):
    t = str(campos.get("codigo") or "").strip()
    if "on_login_success" not in t and not re.fullmatch(r"[\w\-]{20,}", t):
        raise ErroLoja("Cole o endereço da página em branco do fim, que começa com embed.gog.com/on_login_success.", "dados")
    codigo = codigo_da_url(t)
    if not codigo:
        raise ErroLoja("Esse endereço não tem o código. Entre de novo e copie o endereço do fim.", "dados")
    try:
        s = gog_token({"grant_type": "authorization_code", "code": codigo, "redirect_uri": GOG_VOLTA})
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("Esse código da GOG não vale mais. Entre de novo e cole o endereço novo.", "dados") from None
        raise
    u = dic(pedir("gog", "GET", f"{GOG_EMBED}/userData.json", _bearer(s)), "gog")
    s["conta"] = str(u.get("username") or "")[:60] or "GOG"
    s["conta_id"] = s["conta_id"] or str(u.get("galaxyUserId") or u.get("userId") or "")
    return s


def gog_sinc(sessao_, cache):
    """A biblioteca da GOG (só os jogos, sem DLC nem pacote) e as horas de até 20 por volta. A sessão renova a cada volta."""
    s = dict(sessao_, **gog_token({"grant_type": "refresh_token", "refresh_token": sessao_["renovar"]}))
    return com_sessao(s, _gog_ler, cache)


def _gog_ler(s, cache):
    r = dic(pedir("gog", "GET", f"{GOG_EMBED}/user/data/games", _bearer(s)), "gog")
    if not isinstance(r.get("owned"), list):
        raise mudou("gog")
    ids = [str(i) for i in r["owned"] if _int(i)]
    nomes, horas = dict(cache.get("titulos") or {}), dict(cache.get("horas") or {})
    novos = 0
    for i in ids:
        if i in nomes or novos >= TITULOS_POR_VEZ:
            continue
        novos += 1
        try:
            p = dic(pedir("gog", "GET", f"https://api.gog.com/products/{i}", sessao_em=()), "gog")
        except ErroLoja as e:
            if e.tipo != "mudou":
                raise
            p = {}  # o produto que a GOG tirou do catálogo responde 404
        nomes[i] = str(p.get("title") or "") if p.get("game_type") in (None, "game") else ""
    quais = sorted((i for i in ids if nomes.get(i)), key=lambda i: (horas.get(i) or {}).get("em", ""))[:HORAS_POR_VEZ]
    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for i in quais:
        try:
            h = dic(pedir("gog", "GET", f"https://gameplay.gog.com/games/{i}/users/{urllib.parse.quote(s['conta_id'])}/sessions", _bearer(s), sessao_em=(401,)), "gog")
        except ErroLoja as e:
            if e.tipo != "mudou":
                raise
            h = {}  # o jogo que nunca foi aberto pelo Galaxy não tem as sessões
        horas[i] = {"min": _int(h.get("time_sum")), "ult": dia_iso(h.get("last_session_date")), "em": hoje}
    jogos = [jogo(f"gog:{i}", nomes[i], (horas.get(i) or {}).get("min"), (horas.get(i) or {}).get("ult") or "") for i in ids if nomes.get(i)]
    return jogos, [], s, {"titulos": nomes, "horas": {i: v for i, v in horas.items() if i in nomes}}


# ---------------------------------------------------------------- o Xbox (0.56.0): entrar na conta da Microsoft e colar o endereço final

# o cliente público que o Playnite usa para o Xbox (só leitura do perfil); só a sessão da pessoa fica guardada
XBOX_CLIENTE = "38cd2fa8-66fd-4760-afb2-405eb65d5b0c"
XBOX_ESCOPO = "Xboxlive.signin Xboxlive.offline_access"
XBOX_VOLTA = "https://login.live.com/oauth20_desktop.srf"
XBOX_TITULOS_MAX = 1000  # os jogos do histórico (o titlehub dá até esse tanto de uma vez)
XBOX_HORAS_POR_VEZ = 100  # os minutos de até 100 jogos por volta (os jogados por último)


def xbox_entrar():
    return "https://login.live.com/oauth20_authorize.srf?" + urllib.parse.urlencode(
        {"client_id": XBOX_CLIENTE, "response_type": "code", "approval_prompt": "auto", "scope": XBOX_ESCOPO, "redirect_uri": XBOX_VOLTA}), None


def xbox_ms(form):
    """O token da conta da Microsoft (o código colado ou o refresh guardado). 400 e 401: o código ou a sessão não vale mais."""
    r = dic(pedir("xbox", "POST", "https://login.live.com/oauth20_token.srf", {"Content-Type": "application/x-www-form-urlencoded"},
                  urllib.parse.urlencode(dict(form, client_id=XBOX_CLIENTE, scope=XBOX_ESCOPO, redirect_uri=XBOX_VOLTA)),
                  sessao_em=(400, 401)), "xbox")
    if not r.get("access_token") or not r.get("refresh_token"):
        raise mudou("xbox")
    return str(r["access_token"]), str(r["refresh_token"])


def xbox_xsts(acesso):
    """O token do Xbox Live (o do usuário e depois o XSTS): (uhs, xsts, xuid, gamertag)."""
    cab = {"x-xbl-contract-version": "1"}
    u = dic(pedir("xbox", "POST", "https://user.auth.xboxlive.com/user/authenticate", cab,
                  {"RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT",
                   "Properties": {"AuthMethod": "RPS", "SiteName": "user.auth.xboxlive.com", "RpsTicket": "d=" + acesso}}), "xbox")
    if not u.get("Token"):
        raise mudou("xbox")
    try:
        x = dic(pedir("xbox", "POST", "https://xsts.auth.xboxlive.com/xsts/authorize", cab,
                      {"RelyingParty": "http://xboxlive.com", "TokenType": "JWT", "Properties": {"UserTokens": [u["Token"]], "SandboxId": "RETAIL"}},
                      sessao_em=(401, 403)), "xbox")
    except ErroLoja as e:
        if e.tipo == "sessao":  # o 401 do XSTS (o XErr): a conta sem perfil do Xbox (ou de criança, sem permissão)
            raise ErroLoja("Essa conta da Microsoft não tem um perfil do Xbox que dê para ler.", "dados") from None
        raise
    xui = ((x.get("DisplayClaims") or {}).get("xui") or [{}]) if isinstance(x.get("DisplayClaims"), dict) else [{}]
    c = xui[0] if xui and isinstance(xui[0], dict) else {}
    if not x.get("Token") or not c.get("uhs") or not c.get("xid"):
        raise mudou("xbox")
    return str(c["uhs"]), str(x["Token"]), str(c["xid"]), str(c.get("gtg") or "")[:60]


def xbox_conectar(campos):
    t = str(campos.get("codigo") or "").strip()
    if "oauth20_desktop.srf" not in t and not re.fullmatch(r"M\.[\w.\-!*$]{10,}", t):
        raise ErroLoja("Cole o endereço da página do fim, que começa com login.live.com/oauth20_desktop.srf.", "dados")
    codigo = codigo_da_url(t)
    if not codigo:
        raise ErroLoja("Esse endereço não tem o código. Entre de novo e copie o endereço do fim.", "dados")
    try:
        acesso, renovar = xbox_ms({"grant_type": "authorization_code", "code": codigo})
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("Esse código da Microsoft não vale mais: ele dura poucos minutos. Entre de novo e cole o endereço novo.", "dados") from None
        raise
    _uhs, _x, xid, gtg = xbox_xsts(acesso)
    return {"renovar": renovar, "conta_id": xid, "conta": gtg or "Xbox", "fim": fim(renovar)}


def xbox_sinc(sessao_, cache):
    """Os jogos que a pessoa jogou no Xbox (o histórico do titlehub; sem os apps), quando jogou, as conquistas e os minutos."""
    acesso, renovar = xbox_ms({"grant_type": "refresh_token", "refresh_token": sessao_["renovar"]})
    return com_sessao(dict(sessao_, renovar=renovar, fim=fim(renovar)), lambda s, c: _xbox_ler(s, c, acesso), cache)


def _xbox_ler(s, cache, acesso):
    uhs, xsts, xid, gtg = xbox_xsts(acesso)
    s = dict(s, conta_id=xid, conta=gtg or s.get("conta") or "Xbox")
    auth = {"Authorization": f"XBL3.0 x={uhs};{xsts}", "x-xbl-contract-version": "2", "Accept-Language": "pt-BR"}
    r = dic(pedir("xbox", "GET", f"https://titlehub.xboxlive.com/users/xuid({xid})/titles/titlehistory/decoration/achievement?maxItems={XBOX_TITULOS_MAX}", auth), "xbox")
    if not isinstance(r.get("titles"), list):
        raise mudou("xbox")
    ts = [x for x in r["titles"] if isinstance(x, dict) and x.get("titleId") and x.get("name") and x.get("type", "Game") == "Game"]
    ts.sort(key=lambda x: str((x.get("titleHistory") or {}).get("lastTimePlayed") or ""), reverse=True)
    minutos = dict(cache.get("min") or {})
    ids = [str(x["titleId"]) for x in ts[:XBOX_HORAS_POR_VEZ]]
    if ids:
        try:
            st = dic(pedir("xbox", "POST", "https://userstats.xboxlive.com/batch", auth,
                           {"arrangebyfield": "xuid", "stats": [{"name": "MinutesPlayed", "titleid": i} for i in ids], "xuids": [xid]}, sessao_em=()), "xbox")
            for c in st.get("statlistscollection") or []:
                vs = c.get("stats") if isinstance(c, dict) else None
                for v in vs if isinstance(vs, list) else []:
                    if isinstance(v, dict) and str(v.get("titleid")) in ids and _int(v.get("value")) is not None:
                        minutos[str(v["titleid"])] = _int(v["value"])
        except ErroLoja as e:
            if e.tipo != "mudou":  # os minutos que o Xbox não deu ficam sem (o resto vale)
                raise
    jogos, ids_j = [], {str(x["titleId"]) for x in ts}
    for x in ts:
        a = x.get("achievement") if isinstance(x.get("achievement"), dict) else {}
        feitas, total = _int(a.get("currentAchievements")), _int(a.get("totalAchievements"))
        jogos.append(jogo(f"xbox:{x['titleId']}", x["name"], minutos.get(str(x["titleId"])),
                          dia_iso((x.get("titleHistory") or {}).get("lastTimePlayed")), [feitas, total] if total else None))
    return jogos, [], s, {"min": {k: v for k, v in minutos.items() if k in ids_j}}


# ---------------------------------------------------------------- a Amazon Games (0.56.0): entrar na Amazon e colar o endereço final

AMAZON_TIPO = "A2UMVHOX7UP4V7"  # o tipo de aparelho do Amazon Games para Windows (o que o nile usa)
AMAZON_APP = {"app_name": "AGSLauncher for Windows", "app_version": "1.0.0"}
AMAZON_CHAVE = "d5dc8b8b-86c8-4fc4-ae93-18c0def5314d"
AMAZON_PAGINAS = 40


def _b64url(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def amazon_entrar():
    """A página da Amazon com um aparelho novo deste app (um número ao acaso) e o PKCE; os dois ficam guardados até colar."""
    serial = secrets.token_hex(16).upper()
    cid = (serial + "#" + AMAZON_TIPO).encode().hex()
    verificador = _b64url(secrets.token_bytes(32))
    desafio = _b64url(hashlib.sha256(verificador.encode()).digest())
    oid = "http://specs.openid.net/auth/2.0"
    q = {"openid.ns": oid, "openid.claimed_id": oid + "/identifier_select", "openid.identity": oid + "/identifier_select",
         "openid.mode": "checkid_setup", "openid.oa2.scope": "device_auth_access", "openid.ns.oa2": "http://www.amazon.com/ap/ext/oauth/2",
         "openid.oa2.response_type": "code", "openid.oa2.code_challenge_method": "S256", "openid.oa2.client_id": "device:" + cid,
         "language": "en_US", "marketPlaceId": "ATVPDKIKX0DER", "openid.return_to": "https://www.amazon.com", "openid.pape.max_auth_age": "0",
         "openid.assoc_handle": "amzn_sonic_games_launcher", "pageId": "amzn_sonic_games_launcher", "openid.oa2.code_challenge": desafio}
    return "https://www.amazon.com/ap/signin?" + urllib.parse.urlencode(q), {"serial": serial, "cid": cid, "verificador": verificador}


def amazon_conectar(campos):
    t = str(campos.get("codigo") or "").strip()
    pend = campos.get("_pendente") or {}
    if not pend.get("serial") or not pend.get("verificador"):
        raise ErroLoja("Toque em Entrar na Amazon, entre e depois cole o endereço do fim.", "dados")
    if "openid.oa2.authorization_code" not in t:
        raise ErroLoja("Cole o endereço da página do fim, que tem openid.oa2.authorization_code.", "dados")
    codigo = codigo_da_url(t, "openid.oa2.authorization_code")
    corpo = {"auth_data": {"authorization_code": codigo, "client_domain": "DeviceLegacy", "client_id": pend["cid"], "code_algorithm": "SHA-256",
                           "code_verifier": pend["verificador"], "use_global_authentication": False},
             "registration_data": dict(AMAZON_APP, device_model="Windows", device_name=None, device_serial=pend["serial"], device_type=AMAZON_TIPO,
                                       domain="Device", os_version="10.0.19044.0"),
             "requested_extensions": ["customer_info", "device_info"], "requested_token_type": ["bearer", "mac_dms"], "user_context_map": {}}
    try:
        r = dic(pedir("amazon", "POST", "https://api.amazon.com/auth/register", None, corpo, sessao_em=(400, 401)), "amazon")
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("Esse código da Amazon não vale mais. Toque em Entrar na Amazon de novo e cole o endereço novo.", "dados") from None
        raise
    ok = ((r.get("response") or {}).get("success") or {}) if isinstance(r.get("response"), dict) else {}
    b = ((ok.get("tokens") or {}).get("bearer") or {}) if isinstance(ok, dict) else {}
    if not isinstance(b, dict) or not b.get("refresh_token"):
        raise mudou("amazon")
    nome = ((ok.get("extensions") or {}).get("customer_info") or {}).get("given_name") if isinstance(ok.get("extensions"), dict) else ""
    return {"renovar": str(b["refresh_token"]), "serial": pend["serial"], "conta": str(nome or "")[:60] or "Amazon", "fim": fim(str(b["refresh_token"]))}


def amazon_sinc(sessao_, cache):
    """A biblioteca do Amazon Games (também os do Prime Gaming). A Amazon não dá as horas."""
    r = dic(pedir("amazon", "POST", "https://api.amazon.com/auth/token", None,
                  dict(AMAZON_APP, source_token=sessao_["renovar"], source_token_type="refresh_token", requested_token_type="access_token"),
                  sessao_em=(400, 401)), "amazon")
    if not r.get("access_token"):
        raise mudou("amazon")
    cab = {"X-Amz-Target": "com.amazon.animusdistributionservice.entitlement.AnimusEntitlementsService.GetEntitlements",
           "x-amzn-token": str(r["access_token"]), "User-Agent": "com.amazon.agslauncher.win/3.0.9202.1", "Content-Encoding": "amz-1.0"}
    hw = hashlib.sha256(sessao_["serial"].encode()).hexdigest().upper()
    nomes, prox = {}, None
    for _ in range(AMAZON_PAGINAS):
        e = dic(pedir("amazon", "POST", "https://gaming.amazon.com/api/distribution/entitlements", cab,
                      {"Operation": "GetEntitlements", "clientId": "Sonic", "syncPoint": None, "nextToken": prox, "maxResults": 50,
                       "productIdFilter": None, "keyId": AMAZON_CHAVE, "hardwareHash": hw}), "amazon")
        if not isinstance(e.get("entitlements"), list):
            raise mudou("amazon")
        for x in e["entitlements"]:
            p = x.get("product") if isinstance(x, dict) and isinstance(x.get("product"), dict) else {}
            if p.get("id") and p.get("title"):
                nomes.setdefault(str(p["id"]), str(p["title"]))
        prox = e.get("nextToken")
        if not prox:
            break
    return [jogo(f"amazon:{i}", n) for i, n in nomes.items()], [], dict(sessao_), {}


# ---------------------------------------------------------------- a EA (0.57.0): entrar no site da EA e colar o texto do acesso

# a página que dá o acesso de quem já entrou no site da EA (o cliente do site da EA); o acesso vale poucas horas e não renova
EA_ENTRAR = "https://accounts.ea.com/connect/auth?client_id=ORIGIN_JS_SDK&response_type=token&redirect_uri=nucleus:rest&prompt=none"
EA_GQL = "https://service-aggregation-layer.juno.ea.com/graphql"
EA_TOKEN_RE = re.compile(r'"access_token"\s*:\s*"([^"\s]{20,})"')
EA_VALE_H = 4
EA_CONTA = "query { me { player { displayName } } }"
EA_JOGOS = ("query($n: String) { me { ownedGameProducts(locale: \"DEFAULT\", entitlementEnabled: true, storefronts: [EA], "
            "type: [DIGITAL_FULL_GAME, PACKAGED_FULL_GAME], platforms: [PC], paging: {limit: 100, next: $n}) "
            "{ next items { originOfferId product { name gameSlug baseItem { title } } } } } }")
EA_HORAS = "query($s: [String!]) { me { recentGames(gameSlugs: $s) { items { gameSlug lastSessionEndDate totalPlayTimeSeconds } } } }"


def ea_entrar():
    return EA_ENTRAR, None


def ea_token(texto):
    """O acesso do que foi colado: o texto todo da página (com o access_token) ou só ele."""
    t = str(texto or "").strip()
    m = EA_TOKEN_RE.search(t)
    if m:
        return m.group(1)
    if "login_required" in t:
        raise ErroLoja("Entre primeiro no site da EA, ea.com, neste navegador. Depois, toque em Pegar o acesso da EA de novo.", "dados")
    if re.fullmatch(r"[\w\-.~+/=]{20,}", t):
        return t
    raise ErroLoja("Cole o texto que a página da EA mostrou, com o access_token.", "dados")


def _ea(acesso, query, variaveis=None):
    r = dic(pedir("ea", "POST", EA_GQL, {"Authorization": "Bearer " + acesso, "x-client-id": "EAX-JUNO-CLIENT", "Referer": "https://pc.ea.com/"},
                  {"query": query, "variables": variaveis or {}}), "ea")
    d = r.get("data")
    if r.get("errors") and not d:
        raise sessao("ea") if re.search(r"auth|token|login", json.dumps(r["errors"]), re.I) else mudou("ea")
    if not isinstance(d, dict) or not isinstance(d.get("me"), dict):
        raise mudou("ea")
    return d["me"]


def ea_conectar(campos):
    acesso = ea_token(campos.get("codigo"))
    try:
        me = _ea(acesso, EA_CONTA)
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("Esse acesso da EA não vale mais. Toque em Pegar o acesso da EA de novo e cole o texto novo.", "dados") from None
        raise
    p = me.get("player") if isinstance(me.get("player"), dict) else {}
    vale = (datetime.now(timezone.utc) + timedelta(hours=EA_VALE_H)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"acesso": acesso, "conta": str(p.get("displayName") or "")[:60] or "EA", "fim": fim(acesso), "vale_ate": vale}


def ea_sinc(sessao_, cache):
    """A biblioteca da EA (os jogos completos de PC) e as horas. O acesso da EA vale poucas horas e não renova: depois
    disso, entrar de novo (os jogos lidos ficam)."""
    if str(sessao_.get("vale_ate") or "") < datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"):
        raise ErroLoja("O acesso da EA vale poucas horas. Para ler de novo, toque em Pegar o acesso da EA. Os jogos lidos ficam.", "sessao")
    por, prox = {}, None
    for _ in range(PAGINAS_MAX):
        o = _ea(sessao_["acesso"], EA_JOGOS, {"n": prox}).get("ownedGameProducts")
        if not isinstance(o, dict) or not isinstance(o.get("items"), list):
            raise mudou("ea")
        for x in o["items"]:
            p = x.get("product") if isinstance(x, dict) and isinstance(x.get("product"), dict) else {}
            b = p.get("baseItem") if isinstance(p.get("baseItem"), dict) else {}
            if p.get("gameSlug") and (b.get("title") or p.get("name")):
                por.setdefault(str(p["gameSlug"]), str(b.get("title") or p["name"]))
        prox = o.get("next")
        if not prox:
            break
    horas, slugs = {}, list(por)
    for i in range(0, len(slugs), 50):
        try:
            r = _ea(sessao_["acesso"], EA_HORAS, {"s": slugs[i:i + 50]}).get("recentGames")
        except ErroLoja as e:
            if e.tipo != "mudou":
                raise
            break  # as horas que a EA não deu ficam sem (o resto vale)
        for h in (r.get("items") if isinstance(r, dict) else None) or []:
            if isinstance(h, dict) and h.get("gameSlug") in por:
                seg = _int(h.get("totalPlayTimeSeconds"))
                horas[h["gameSlug"]] = (seg // 60 if seg is not None else None, dia_iso(h.get("lastSessionEndDate")))
    jogos = [jogo(f"ea:{s}", n, *(horas.get(s) or (None, ""))) for s, n in por.items()]
    return jogos, [], dict(sessao_), {}


# ---------------------------------------------------------------- a Ubisoft (0.57.0): o e-mail e a senha só neste pedido

# a Ubisoft não tem página que devolva um código: o e-mail e a senha vão direto para a Ubisoft neste pedido e não ficam
# em lugar nenhum; fica só o rememberMeTicket (o «lembrar de mim»), como no Ubisoft Connect
UBI_APP = "82b650c0-6cb3-40c0-9f41-25a53b62b206"  # o Ubi-AppId do Ubisoft Connect para PC
UBI_API = "https://public-ubiservices.ubi.com"
UBI_JOGOS = "query { viewer { id ownedGames: games(filterBy: {isOwned: true}) { totalCount nodes { id spaceId name } } } }"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _ubi_sessao(autorizacao, extra=None, corpo=None):
    cab = dict({"Authorization": autorizacao, "Ubi-AppId": UBI_APP}, **(extra or {}))
    r = dic(pedir("ubisoft", "POST", f"{UBI_API}/v3/profiles/sessions", cab, corpo or {"rememberMe": True}, sessao_em=(400, 401)), "ubisoft")
    return r


def _ubi_fim(r):
    if not r.get("ticket") or not r.get("rememberMeTicket"):
        raise mudou("ubisoft")
    return {"renovar": str(r["rememberMeTicket"]), "conta": str(r.get("nameOnPlatform") or "")[:60] or "Ubisoft",
            "conta_id": str(r.get("userId") or ""), "fim": fim(str(r["rememberMeTicket"]))}


def ubisoft_conectar(campos):
    """Primeiro o e-mail e a senha (só neste pedido); com a verificação em 2 etapas, a Ubisoft pede o código, e o segundo
    Conectar manda só o código (com o bilhete de 2 etapas guardado até lá)."""
    pend = campos.get("_pendente") or {}
    codigo = re.sub(r"\D", "", str(campos.get("codigo2") or ""))
    if pend.get("t2fa") and codigo:
        try:
            r = _ubi_sessao("ubi_2fa_v1 t=" + str(pend["t2fa"]), {"Ubi-2FACode": codigo})
        except ErroLoja as e:
            if e.tipo == "sessao":
                raise ErroLoja("O código não confere ou demorou demais. Confira o código e toque em Conectar de novo.", "dados") from None
            raise
        return _ubi_fim(r)
    email, senha = str(campos.get("email") or "").strip(), str(campos.get("senha") or "")
    if not EMAIL_RE.match(email) or not senha:
        raise ErroLoja("Ponha o e-mail e a senha da conta Ubisoft.", "dados")
    basic = base64.b64encode(f"{email}:{senha}".encode()).decode()
    try:
        r = _ubi_sessao("Basic " + basic)
    except ErroLoja as e:
        if e.tipo == "sessao":
            raise ErroLoja("A Ubisoft não aceitou o e-mail e a senha.", "dados") from None
        raise
    if not r.get("ticket") and r.get("twoFactorAuthenticationTicket"):
        e = ErroLoja("A conta pede o código de 2 etapas. Ponha o código do app autenticador ou do e-mail e toque em Conectar.", "dois")
        e.pendente = {"t2fa": str(r["twoFactorAuthenticationTicket"])}
        raise e
    return _ubi_fim(r)


def ubisoft_sinc(sessao_, cache):
    """Os jogos da conta Ubisoft (os que ela tem). O «lembrar de mim» renova a sessão a cada volta. A Ubisoft não dá as horas."""
    r = _ubi_sessao("rm_v1 t=" + sessao_["renovar"])
    return com_sessao(dict(sessao_, **_ubi_fim(r)), lambda s, c: _ubi_ler(s, r), cache)


def _ubi_ler(s, r):
    cab = {"Authorization": "Ubi_v1 t=" + str(r["ticket"]), "Ubi-SessionId": str(r.get("sessionId") or ""), "Ubi-AppId": UBI_APP}
    g = dic(pedir("ubisoft", "POST", f"{UBI_API}/v1/profiles/me/uplay/graphql", cab, {"query": UBI_JOGOS}), "ubisoft")
    v = ((g.get("data") or {}).get("viewer") or {}) if isinstance(g.get("data"), dict) else {}
    o = v.get("ownedGames") if isinstance(v, dict) else None
    if not isinstance(o, dict) or not isinstance(o.get("nodes"), list):
        raise mudou("ubisoft")
    nomes = {}
    for x in o["nodes"]:
        if isinstance(x, dict) and x.get("id") and x.get("name"):
            nomes.setdefault(str(x["id"]), str(x["name"]))
    return [jogo(f"ubisoft:{i}", n) for i, n in nomes.items()], [], s, {}


# conectar(campos) -> sessao (com "conta" e "fim", para a tela); sinc(sessao, cache) -> (jogos, desejos, sessao, cache);
# entrar() -> (o endereço da página da loja, o que fica guardado até colar a volta)
LOJAS = {
    "steam": {"conectar": steam_conectar, "sinc": steam_sinc},
    "epic": {"conectar": epic_conectar, "sinc": epic_sinc, "entrar": epic_entrar},
    "gog": {"conectar": gog_conectar, "sinc": gog_sinc, "entrar": gog_entrar},
    "xbox": {"conectar": xbox_conectar, "sinc": xbox_sinc, "entrar": xbox_entrar},
    "amazon": {"conectar": amazon_conectar, "sinc": amazon_sinc, "entrar": amazon_entrar},
    "ea": {"conectar": ea_conectar, "sinc": ea_sinc, "entrar": ea_entrar},
    "ubisoft": {"conectar": ubisoft_conectar, "sinc": ubisoft_sinc},
}


def url_entrar(loja):
    f = LOJAS[loja].get("entrar")
    if not f:
        raise ErroLoja("Essa loja não tem página para entrar: ponha a chave.", "dados")
    return f()
