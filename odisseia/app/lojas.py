"""As bibliotecas de jogos das lojas (0.54.0; o dono: «E no odisseia fazer integrações já conhecidos, ea play, Ubisoft,
steam, Xbox, etc» e «puxar os jogos das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»).

Só lê: nunca compra, muda ou instala nada. Cada loja devolve os jogos no mesmo formato
({"id", "nome", "min", "ult", "conq", "appid"}: os minutos jogados, o dia em que jogou por último, as conquistas
[feitas, total] e o número da Steam, quando a loja sabe). A senha nunca fica: onde dá, a pessoa entra na página da própria
loja e cola de volta o código ou o endereço final; daqui só sai a sessão (a chave de renovar), que o server.py guarda em
/data (600). O acesso que não é oficial pode quebrar: a loja que muda responde «mudou» e o resto continua.

Todo pedido passa por PEDIR (os testes trocam por uma loja de mentira). Só biblioteca padrão."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

UA = "OdisseIA (Home Assistant)"
TEMPO = 25
NOMES = {"steam": "Steam", "itad": "IsThereAnyDeal", "cheapshark": "CheapShark", "epic_gratis": "Epic Games"}
# o artigo de cada uma («A Steam mudou o acesso»)
ARTIGO = {"steam": "A Steam", "itad": "O IsThereAnyDeal", "cheapshark": "A CheapShark", "epic_gratis": "A Epic"}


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
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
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
    raise ErroLoja("Cole o endereço do seu perfil da Steam (ou o número dele, que começa com 7656119).", "dados")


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

# conectar(campos) -> sessao (com "conta" e "fim", para a tela); sinc(sessao, cache) -> (jogos, desejos, sessao, cache);
# entrar() -> (o endereço da página da loja, o que fica guardado até colar a volta)
LOJAS = {
    "steam": {"conectar": steam_conectar, "sinc": steam_sinc},
}


def url_entrar(loja):
    f = LOJAS[loja].get("entrar")
    if not f:
        raise ErroLoja("Essa loja não tem página para entrar: ponha a chave.", "dados")
    return f()
