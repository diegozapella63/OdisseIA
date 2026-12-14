"""O menor preço dos jogos e os jogos grátis da Epic (0.54.0; o dono: «o menor preço e o aviso de promoção dos jogos, e os
jogos grátis da Epic»).

O menor preço vem do IsThereAnyDeal (a chave grátis da casa; o Brasil, em reais) e, sem a chave, da CheapShark (sem conta;
só em dólar). De cada jogo: o melhor preço de agora (a loja, o desconto e o link) e o menor de todos. Em promoção: com
desconto e no menor de todos ou até 10% acima dele. O Grátis na Epic lê as promoções públicas da Epic (sem conta).

Aqui, só os pedidos e as regras; quem guarda (/data/precos.json) e avisa é o server.py. Só biblioteca padrão."""
import re
import unicodedata
import urllib.parse
from datetime import datetime, timezone

import lojas as LJ

ITAD = "https://api.isthereanydeal.com"
CS = "https://www.cheapshark.com/api/1.0"
EPIC_GRATIS = "https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions?locale=pt-BR&country=BR&allowCountries=BR"
EPIC_LOJA = "https://store.epicgames.com/pt-BR/p/"
ITAD_CHAVE_RE = re.compile(r"^[0-9A-Za-z]{20,64}$")
PERTO = 1.10        # até 10% acima do menor de todos ainda é promoção
CS_POR_VEZ = 20     # a CheapShark pede calma: até 20 jogos novos procurados por conferência (os outros na próxima)
CADA_NOMES = {0: "Só quando eu pedir", 1: "Todo dia", 3: "A cada 3 dias", 7: "Toda semana"}
EDICOES = re.compile(r"\b(game of the year|goty|definitive|deluxe|complete|ultimate|gold|standard|enhanced|digital deluxe)\s+edition\b"
                     r"|\bedicao\s+(definitiva|completa|deluxe|de luxo|jogo do ano)\b")


def norm(nome):
    """O nome para comparar as lojas: sem acento, maiúscula, ™ e ®, pontuação e o nome da edição."""
    s = unicodedata.normalize("NFKD", re.sub("[\u2122\u00ae\u00a9]", " ", str(nome or ""))).encode("ascii", "ignore").decode().lower()
    s = EDICOES.sub(" ", s)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def _valor(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return round(x, 2) if x >= 0 else None


def dinheiro(valor, moeda):
    """R$ 19,90 ou US$ 4,99."""
    if valor is None:
        return ""
    s = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("R$ " if moeda == "BRL" else "US$ " if moeda == "USD" else f"{moeda} ") + s


def em_promocao(p):
    """Com desconto e no menor de todos (ou até 10% acima)."""
    a, m = (p or {}).get("atual"), (p or {}).get("menor")
    return bool(a and m and a.get("corte", 0) > 0 and a.get("valor") is not None and m.get("valor") is not None
                and a["valor"] <= m["valor"] * PERTO + 0.005)


# ---------------------------------------------------------------- IsThereAnyDeal

def _q(chave, **extra):
    return urllib.parse.urlencode(dict({"key": chave}, **extra))


def itad_ids(chave, alvos, cache):
    """Os números do ITAD (uuid) dos jogos: pelo da Steam, quando se sabe, senão pelo nome. cache: {"a:<appid>" ou
    "n:<nome>": uuid ou ""}; só pede os que faltam."""
    appids = [a["appid"] for a in alvos if a.get("appid") and f"a:{a['appid']}" not in cache]
    if appids:
        r = LJ.dic(LJ.pedir("itad", "POST", f"{ITAD}/lookup/id/shop/61/v1?{_q(chave)}", corpo=[f"app/{a}" for a in appids]), "itad")
        for a in appids:
            cache[f"a:{a}"] = str(r.get(f"app/{a}") or "")
    nomes = [a["nome"] for a in alvos if not cache.get(f"a:{a.get('appid')}") and f"n:{norm(a['nome'])}" not in cache]
    nomes = list(dict.fromkeys(nomes))
    if nomes:
        r = LJ.dic(LJ.pedir("itad", "POST", f"{ITAD}/lookup/id/title/v1?{_q(chave)}", corpo=nomes), "itad")
        for n in nomes:
            cache[f"n:{norm(n)}"] = str(r.get(n) or "")
    return {a["k"]: cache.get(f"a:{a.get('appid')}") or cache.get(f"n:{norm(a['nome'])}") or "" for a in alvos}


def _itad_preco(x):
    if not isinstance(x, dict):
        return None
    p = x.get("price") if isinstance(x.get("price"), dict) else {}
    v = _valor(p.get("amount"))
    if v is None:
        return None
    loja = x.get("shop") if isinstance(x.get("shop"), dict) else {}
    return {"valor": v, "moeda": str(p.get("currency") or "BRL")[:3], "loja": str(loja.get("name") or "")[:40],
            "corte": max(0, min(100, int(x.get("cut") or 0))) if isinstance(x.get("cut"), (int, float)) else 0,
            "link": str(x.get("url") or "") if str(x.get("url") or "").startswith("https://") else "",
            "em": LJ.dia_iso(x.get("timestamp"))}


def itad_precos(chave, ids, agora):
    """{k: preço} pelo overview do ITAD (o melhor de agora e o menor de todos), no Brasil."""
    uuids = sorted({u for u in ids.values() if u})
    por_uuid = {}
    for i in range(0, len(uuids), 200):
        r = LJ.dic(LJ.pedir("itad", "POST", f"{ITAD}/games/overview/v2?{_q(chave, country='BR')}", corpo=uuids[i:i + 200]), "itad")
        for p in r.get("prices") or []:
            if isinstance(p, dict) and p.get("id"):
                urls = p.get("urls") if isinstance(p.get("urls"), dict) else {}
                por_uuid[p["id"]] = {"fonte": "itad", "atual": _itad_preco(p.get("current")), "menor": _itad_preco(p.get("lowest")),
                                     "link": str(urls.get("game") or "") if str(urls.get("game") or "").startswith("https://") else "", "em": agora}
    return {k: por_uuid[u] for k, u in ids.items() if u in por_uuid}


# ---------------------------------------------------------------- CheapShark (sem conta, em dólar)

def cs_ids(alvos, cache, por_vez=CS_POR_VEZ):
    """Os números da CheapShark (gameID): pelo da Steam ou pelo nome igual; até por_vez novos (os outros na próxima)."""
    feitos = 0
    for a in alvos:
        ch = f"a:{a['appid']}" if a.get("appid") else f"n:{norm(a['nome'])}"
        if ch in cache or feitos >= por_vez:
            continue
        feitos += 1
        q = {"steamAppID": a["appid"]} if a.get("appid") else {"title": a["nome"], "limit": 5}
        r = LJ.pedir("cheapshark", "GET", f"{CS}/games?" + urllib.parse.urlencode(q))
        if not isinstance(r, list):
            raise LJ.mudou("cheapshark")
        achou = [x for x in r if isinstance(x, dict) and x.get("gameID")]
        if not a.get("appid"):
            achou = [x for x in achou if norm(x.get("external")) == norm(a["nome"])]
        cache[ch] = str(achou[0]["gameID"]) if achou else ""
    return {a["k"]: cache.get(f"a:{a['appid']}" if a.get("appid") else f"n:{norm(a['nome'])}") or "" for a in alvos}


def cs_lojas():
    r = LJ.pedir("cheapshark", "GET", f"{CS}/stores")
    if not isinstance(r, list):
        raise LJ.mudou("cheapshark")
    return {str(x.get("storeID")): str(x.get("storeName") or "")[:40] for x in r if isinstance(x, dict)}


def cs_precos(ids, nomes_lojas, agora):
    """{k: preço} pelos números da CheapShark (25 por pedido): a oferta mais barata de agora e o menor de todos."""
    gids = sorted({g for g in ids.values() if g})
    por_gid = {}
    for i in range(0, len(gids), 25):
        r = LJ.dic(LJ.pedir("cheapshark", "GET", f"{CS}/games?" + urllib.parse.urlencode({"ids": ",".join(gids[i:i + 25])})), "cheapshark")
        for gid, g in r.items():
            if not isinstance(g, dict):
                continue
            ofertas = [x for x in (g.get("deals") or []) if isinstance(x, dict) and _valor(x.get("price")) is not None]
            ofertas.sort(key=lambda x: _valor(x["price"]))
            atual = None
            if ofertas:
                o = ofertas[0]
                atual = {"valor": _valor(o["price"]), "moeda": "USD", "loja": nomes_lojas.get(str(o.get("storeID")), ""),
                         "corte": max(0, min(100, round(_valor(o.get("savings")) or 0))),
                         "link": "https://www.cheapshark.com/redirect?" + urllib.parse.urlencode({"dealID": o.get("dealID") or ""}), "em": ""}
            cp = g.get("cheapestPriceEver") if isinstance(g.get("cheapestPriceEver"), dict) else {}
            menor = {"valor": _valor(cp.get("price")), "moeda": "USD", "loja": "", "corte": 0, "link": "", "em": LJ.dia_unix(cp.get("date"))} if _valor(cp.get("price")) is not None else None
            por_gid[str(gid)] = {"fonte": "cheapshark", "atual": atual, "menor": menor, "link": "", "em": agora}
    return {k: por_gid[g] for k, g in ids.items() if g in por_gid}


# ---------------------------------------------------------------- Grátis na Epic (as promoções públicas, sem conta)

def _slug(e):
    for lista in (e.get("catalogNs", {}).get("mappings") if isinstance(e.get("catalogNs"), dict) else None, e.get("offerMappings")):
        for m in lista if isinstance(lista, list) else []:
            if isinstance(m, dict) and m.get("pageType") == "productHome" and m.get("pageSlug"):
                return str(m["pageSlug"])
    s = str(e.get("productSlug") or "")
    s = s[:-5] if s.endswith("/home") else s
    return s or str(e.get("urlSlug") or "")


def _quando(v):
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None


def epic_gratis(agora=None):
    """Os jogos grátis agora na Epic: [{"id", "nome", "ate" (AAAA-MM-DDTHH:MM, UTC), "link"}], pelo fim."""
    agora = agora or datetime.now(timezone.utc)
    r = LJ.dic(LJ.pedir("epic_gratis", "GET", EPIC_GRATIS), "epic_gratis")
    try:
        elems = r["data"]["Catalog"]["searchStore"]["elements"]
    except (KeyError, TypeError):
        raise LJ.mudou("epic_gratis") from None
    out = []
    for e in elems if isinstance(elems, list) else []:
        if not isinstance(e, dict) or not e.get("title"):
            continue
        promos = (e.get("promotions") or {}).get("promotionalOffers") if isinstance(e.get("promotions"), dict) else None
        for grupo in promos if isinstance(promos, list) else []:
            for o in (grupo or {}).get("promotionalOffers") or [] if isinstance(grupo, dict) else []:
                ini, fim_ = _quando((o or {}).get("startDate")), _quando((o or {}).get("endDate"))
                pct = ((o or {}).get("discountSetting") or {}).get("discountPercentage")
                if ini and fim_ and ini <= agora <= fim_ and pct == 0:
                    slug = _slug(e)
                    out.append({"id": str(e.get("id") or e["title"])[:80], "nome": " ".join(str(e["title"]).split())[:160],
                                "ate": fim_.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M"),
                                "link": EPIC_LOJA + urllib.parse.quote(slug) if slug and "mystery" not in slug.lower() else "https://store.epicgames.com/pt-BR/free-games"})
    vistos, unicos = set(), []
    for g in sorted(out, key=lambda g: (g["ate"], g["nome"])):
        if g["id"] not in vistos:
            vistos.add(g["id"])
            unicos.append(g)
    return unicos


# ---------------------------------------------------------------- os textos dos avisos e da ferramenta

def preco_txt(p):
    """«R$ 19,90 na Nuuvem (−75%); o menor de todos: R$ 17,90»."""
    a, m = (p or {}).get("atual"), (p or {}).get("menor")
    if not a:
        return "sem oferta agora"
    s = dinheiro(a["valor"], a["moeda"]) + (f" na {a['loja']}" if a.get("loja") else "") + (f" (−{a['corte']}%)" if a.get("corte") else "")
    if m:
        s += "; o menor de todos" if a["valor"] <= m["valor"] + 0.005 else f"; o menor de todos: {dinheiro(m['valor'], m['moeda'])}"
    return s


def ate_txt(iso):
    """«até 18/12»."""
    try:
        d = datetime.fromisoformat(iso).replace(tzinfo=timezone.utc).astimezone()
    except ValueError:
        return ""
    return "até " + d.strftime("%d/%m")


def aviso_promocao(itens):
    """O aviso no celular: [(nome, preço)] dos que entraram em promoção."""
    if not itens:
        return None
    linhas = [f"• {n}: {preco_txt(p)}" for n, p in itens[:5]]
    if len(itens) > 5:
        linhas.append(f"• e mais {len(itens) - 5}")
    return {"title": "Jogo em promoção" if len(itens) == 1 else f"{len(itens)} jogos em promoção", "message": "\n".join(linhas)}


def aviso_gratis(itens):
    """O aviso dos novos grátis na Epic."""
    if not itens:
        return None
    return {"title": "Grátis na Epic", "message": "\n".join(f"• {g['nome']}, {ate_txt(g['ate'])}" for g in itens[:5])}
