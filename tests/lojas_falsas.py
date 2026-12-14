"""As lojas de mentira (0.54.0): a Steam, o IsThereAnyDeal, a CheapShark e as promoções da Epic (0.55.0: a Epic e a GOG), com jogos, pessoas e
chaves inventados. Liga no lugar do lojas.PEDIR; guarda cada pedido (o teste confere que o desligado não pede nada).

    falsas = Falsas(); falsas.ligar(teste)   # troca o PEDIR até o fim do teste
    falsas.falha["steam"] = 401              # a loja responde 401 (a chave ou a sessão acabou)
    falsas.mudou.add("steam")                # a loja responde outra coisa (mudou o acesso)
"""
import json
from datetime import datetime, timedelta, timezone
from unittest import mock
from urllib.parse import parse_qs, unquote, urlparse

CHAVE_STEAM = "0F" * 16
CHAVE_ITAD = "itad" + "0" * 36
STEAMID = "76561190000000001"
VANITY = "ana_joga"
JOGOS_STEAM = [
    {"appid": 900001, "name": "Rio de Pedra", "playtime_forever": 754, "rtime_last_played": 1795176000},  # 2026-11-20
    {"appid": 900002, "name": "Coral Runner", "playtime_forever": 95, "rtime_last_played": 1790942400},   # 2026-10-02
    {"appid": 900003, "name": "Ventos de Sal™", "playtime_forever": 0, "rtime_last_played": 0},
    {"appid": 900004, "name": "Torre do Relógio", "playtime_forever": 1200, "rtime_last_played": 1795435200},
]
DESEJOS = [{"appid": 900010, "priority": 1, "date_added": 1760000000}, {"appid": 900011, "priority": 2, "date_added": 1760000000}]
LOJA_STEAM = {900010: {"name": "Farol Distante", "best_purchase_option": {"final_price_in_cents": 5990, "formatted_final_price": "R$ 59,90"}},
              900011: {"name": "Ilha dos Ventos", "best_purchase_option": {"final_price_in_cents": 1999, "original_price_in_cents": 7996, "discount_pct": 75}}}
ITAD_IDS = {"Farol Distante": "itad-farol", "Torre do Relógio 3": "itad-torre3", "app/900010": "itad-farol", "app/900011": "itad-ilha"}
ITAD_PRECOS = {
    "itad-farol": {"current": {"shop": {"id": 61, "name": "Steam"}, "price": {"amount": 59.9, "currency": "BRL"}, "cut": 0, "url": "https://itad.example/farol"},
                   "lowest": {"shop": {"id": 61, "name": "Steam"}, "price": {"amount": 29.95, "currency": "BRL"}, "cut": 50, "timestamp": "2026-06-30T17:00:00+00:00"}},
    "itad-ilha": {"current": {"shop": {"id": 50, "name": "Loja Sol"}, "price": {"amount": 18.0, "currency": "BRL"}, "cut": 77, "url": "https://itad.example/ilha"},
                  "lowest": {"shop": {"id": 61, "name": "Steam"}, "price": {"amount": 17.0, "currency": "BRL"}, "cut": 78, "timestamp": "2026-03-01T17:00:00+00:00"}},
    "itad-torre3": {"current": None, "lowest": None},
}
CS_JOGOS = {"900010": [{"gameID": "5001", "external": "Farol Distante"}], "900011": [{"gameID": "5002", "external": "Ilha dos Ventos"}],
            "Torre do Relógio 3": [{"gameID": "5003", "external": "Torre do Relogio 3"}, {"gameID": "5004", "external": "Torre do Relógio 3 Trilha"}]}
CS_PRECOS = {"5001": {"info": {"title": "Farol Distante"}, "cheapestPriceEver": {"price": "7.49", "date": 1750000000},
                      "deals": [{"storeID": "1", "dealID": "farol1", "price": "14.99", "retailPrice": "14.99", "savings": "0.000000"}]},
             "5002": {"info": {"title": "Ilha dos Ventos"}, "cheapestPriceEver": {"price": "3.99", "date": 1740000000},
                      "deals": [{"storeID": "7", "dealID": "ilha7", "price": "3.99", "retailPrice": "19.99", "savings": "80.040020"},
                                {"storeID": "1", "dealID": "ilha1", "price": "4.99", "retailPrice": "19.99", "savings": "75.03"}]},
             "5003": {"info": {"title": "Torre do Relogio 3"}, "cheapestPriceEver": {"price": "29.99", "date": 1760000000}, "deals": []}}
CS_LOJAS = [{"storeID": "1", "storeName": "Steam"}, {"storeID": "7", "storeName": "GOG"}]


# 0.55.0: a Epic e a GOG de mentira (o código colado, a biblioteca, os nomes e as horas)
EPIC_CODIGO = "e" + "0" * 30 + "1"
EPIC_PAGINAS = {
    "0": {"records": [{"namespace": "n-coral", "catalogItemId": "c-coral", "appName": "CoralApp", "sandboxName": "Live"},
                      {"namespace": "ue", "catalogItemId": "c-asset", "appName": "UmPacote"},
                      {"namespace": "n-coral", "catalogItemId": "c-coral-trajes", "appName": "CoralTrajes"}],
          "responseMetadata": {"nextCursor": "1"}},
    "1": {"records": [{"namespace": "n-farol", "catalogItemId": "c-farol", "appName": "FarolApp"}], "responseMetadata": {}},
}
EPIC_CATALOGO = {
    "c-coral": {"id": "c-coral", "title": "Coral Runner", "categories": [{"path": "games"}]},
    "c-coral-trajes": {"id": "c-coral-trajes", "title": "Coral Runner: Trajes", "categories": [{"path": "addons"}], "mainGameItem": {"id": "c-coral"}},
    "c-farol": {"id": "c-farol", "title": "Farol Distante", "categories": [{"path": "games"}]},
}
GOG_CODIGO = "gogcodigo" + "0" * 20
GOG_PRODUTOS = {"1207000001": {"id": 1207000001, "title": "Ventos de Sal", "game_type": "game"},
                "1207000002": {"id": 1207000002, "title": "Ilha dos Ventos", "game_type": "game"},
                "1207000003": {"id": 1207000003, "title": "Ventos de Sal: Trilha", "game_type": "dlc"}}
GOG_HORAS = {"1207000001": {"time_sum": 125, "last_session_date": "2026-11-02T20:00:00+00:00"}}


def _promocoes_epic(hoje):
    """As promoções da Epic: Coral Runner e um jogo misterioso grátis agora; Farol Distante grátis na semana que vem."""
    ini, fim = (hoje - timedelta(days=2)).strftime("%Y-%m-%dT16:00:00.000Z"), (hoje + timedelta(days=4)).strftime("%Y-%m-%dT16:00:00.000Z")
    prox = (hoje + timedelta(days=4)).strftime("%Y-%m-%dT16:00:00.000Z"), (hoje + timedelta(days=11)).strftime("%Y-%m-%dT16:00:00.000Z")
    oferta = lambda a, b, pct=0: [{"promotionalOffers": [{"startDate": a, "endDate": b, "discountSetting": {"discountType": "PERCENTAGE", "discountPercentage": pct}}]}]
    return {"data": {"Catalog": {"searchStore": {"elements": [
        {"id": "e-coral", "title": "Coral Runner", "productSlug": "coral-runner/home", "promotions": {"promotionalOffers": oferta(ini, fim), "upcomingPromotionalOffers": []}},
        {"id": "e-misterio", "title": "Jogo Misterioso", "productSlug": "", "urlSlug": "mysterygame-01", "catalogNs": {"mappings": []},
         "promotions": {"promotionalOffers": oferta(ini, fim), "upcomingPromotionalOffers": []}},
        {"id": "e-rio", "title": "Rio de Pedra", "catalogNs": {"mappings": [{"pageSlug": "rio-de-pedra", "pageType": "productHome"}]},
         "promotions": {"promotionalOffers": oferta(ini, fim, 50), "upcomingPromotionalOffers": []}},
        {"id": "e-farol", "title": "Farol Distante", "offerMappings": [{"pageSlug": "farol-distante", "pageType": "productHome"}],
         "promotions": {"promotionalOffers": [], "upcomingPromotionalOffers": oferta(*prox)}},
        {"id": "e-sem", "title": "Ventos de Sal", "promotions": None},
    ]}}}}


class Falsas:
    def __init__(self):
        self.chamadas = []
        self.falha = {}       # loja → status
        self.mudou = set()    # lojas que respondem outra coisa
        self.privado = False  # o perfil da Steam fechado
        self.hoje = datetime(2026, 11, 24, 10, tzinfo=timezone.utc)
        self.gratis = None    # troca a lista do Grátis na Epic (os elementos)
        self.epic_volta = self.gog_volta = 1  # o refresh que vale agora (a Epic e a GOG dão um novo a cada volta)
        self.falha_host = {}    # 0.55.0: um endereço só que falha (host → status)
        self.mudou_host = set()  # e um que responde outra coisa

    def ligar(self, teste):
        import lojas
        p = mock.patch.object(lojas, "PEDIR", self.pedir)
        p.start()
        teste.addCleanup(p.stop)
        return self

    def lojas_chamadas(self):
        return {self.loja(u) for _, u in self.chamadas}

    @staticmethod
    def loja(url):
        h = urlparse(url).netloc
        h = {"api.steampowered.com": "steam", "api.isthereanydeal.com": "itad", "www.cheapshark.com": "cheapshark",
             "store-site-backend-static-ipv4.ak.epicgames.com": "epic_gratis"}.get(h, h)
        return "epic" if h.endswith("epicgames.com") else "gog" if h.endswith("gog.com") else h

    def pedir(self, metodo, url, cab, corpo, tempo):
        self.chamadas.append((metodo, url))
        loja, h = self.loja(url), urlparse(url).netloc
        if h in self.falha_host:
            return self.falha_host[h], b"{}"
        if h in self.mudou_host:
            return 200, b'{"outra": "coisa"}'
        if loja in self.falha:
            return self.falha[loja], b'{"erro": "falso"}'
        if loja in self.mudou:
            return 200, b'{"outra": "coisa"}' if loja != "cheapshark" else b'"outra coisa"'
        r = getattr(self, "_" + loja.replace(".", "_"), None)
        if not r:
            return 404, b""
        st, dado = r(metodo, urlparse(url), parse_qs(urlparse(url).query), self.corpo(corpo), cab)
        return st, json.dumps(dado).encode("utf-8")

    @staticmethod
    def corpo(c):
        """O corpo do pedido: o JSON ou, no formulário (a Epic), o texto."""
        if not c:
            return None
        try:
            return json.loads(c)
        except ValueError:
            return c.decode("utf-8")

    # a Steam
    def _steam(self, metodo, u, q, corpo, cab):
        p = u.path
        if "key" in q and q["key"][0] != CHAVE_STEAM:
            return 403, {}
        if p.startswith("/ISteamUser/ResolveVanityURL"):
            return 200, {"response": {"steamid": STEAMID, "success": 1} if q["vanityurl"][0] == VANITY else {"success": 42, "message": "No match"}}
        if p.startswith("/ISteamUser/GetPlayerSummaries"):
            return 200, {"response": {"players": [{"steamid": STEAMID, "personaname": "Ana"}]}}
        if p.startswith("/IPlayerService/GetOwnedGames"):
            if self.privado:
                return 200, {"response": {}}
            return 200, {"response": {"game_count": len(JOGOS_STEAM), "games": JOGOS_STEAM}}
        if p.startswith("/ISteamUserStats/GetPlayerAchievements"):
            if q["appid"][0] == "900001":
                return 200, {"playerstats": {"success": True, "achievements": [{"apiname": f"a{i}", "achieved": 1 if i < 10 else 0} for i in range(40)]}}
            return 400, {"playerstats": {"error": "Requested app has no stats", "success": False}}
        if p.startswith("/IWishlistService/GetWishlist"):
            return 200, {"response": {"items": DESEJOS}}
        if p.startswith("/IStoreBrowseService/GetItems"):
            ids = [x["appid"] for x in json.loads(q["input_json"][0])["ids"]]
            return 200, {"response": {"store_items": [dict(LOJA_STEAM[a], appid=a) for a in ids if a in LOJA_STEAM]}}
        return 404, {}

    # o IsThereAnyDeal
    def _itad(self, metodo, u, q, corpo, cab):
        if u.path.startswith("/lookup/id/"):
            return 200, {x: ITAD_IDS.get(x) for x in corpo}
        if u.path.startswith("/games/overview/v2"):
            if q.get("key", [""])[0] != CHAVE_ITAD:
                return 403, {}
            return 200, {"prices": [dict(ITAD_PRECOS[x], id=x, urls={"game": f"https://isthereanydeal.com/game/{x}/"}) for x in corpo if x in ITAD_PRECOS], "bundles": []}
        return 404, {}

    # a CheapShark
    def _cheapshark(self, metodo, u, q, corpo, cab):
        if u.path.endswith("/stores"):
            return 200, CS_LOJAS
        if "steamAppID" in q:
            return 200, CS_JOGOS.get(q["steamAppID"][0], [])
        if "title" in q:
            return 200, CS_JOGOS.get(unquote(q["title"][0]), [])
        if "ids" in q:
            return 200, {g: CS_PRECOS[g] for g in q["ids"][0].split(",") if g in CS_PRECOS}
        return 404, {}

    # as promoções da Epic
    def _epic_gratis(self, metodo, u, q, corpo, cab):
        r = _promocoes_epic(self.hoje)
        if self.gratis is not None:
            r["data"]["Catalog"]["searchStore"]["elements"] = self.gratis
        return 200, r


    # a Epic (0.55.0): a sessão, a biblioteca (com um pacote da Unreal e um DLC, que ficam de fora), os nomes e as horas
    def _epic(self, metodo, u, q, corpo, cab):
        h, p = u.netloc, u.path
        if h.startswith("account-public-service"):
            f = parse_qs(corpo if isinstance(corpo, str) else "")
            if f.get("grant_type") == ["authorization_code"] and f.get("code") != [EPIC_CODIGO]:
                return 400, {"errorCode": "errors.com.epicgames.account.oauth.authorization_code_not_found"}
            if f.get("grant_type") == ["refresh_token"] and f.get("refresh_token") != ["epic-renovar-" + str(self.epic_volta)]:
                return 400, {"errorCode": "errors.com.epicgames.account.auth_token.invalid_refresh_token"}
            self.epic_volta += 1
            return 200, {"access_token": "epic-acesso", "refresh_token": "epic-renovar-" + str(self.epic_volta), "account_id": "conta-epic-1",
                         "displayName": "AnaJoga", "token_type": "bearer"}
        if cab.get("Authorization") != "bearer epic-acesso":
            return 401, {}
        if "/bulk/items" in p:
            cid = q["id"][0]
            return 200, {cid: EPIC_CATALOGO[cid]} if cid in EPIC_CATALOGO else {}
        if p.endswith("/items"):
            pag = q.get("cursor", ["0"])[0]
            return 200, EPIC_PAGINAS[pag]
        if "/playtime/" in p:
            return 200, [{"accountId": "conta-epic-1", "artifactId": "CoralApp", "totalTime": 10800}, {"artifactId": "RioApp", "totalTime": 600}]
        return 404, {}

    # a GOG (0.55.0): a sessão (um refresh novo a cada volta), os jogos, os nomes e as horas
    def _gog(self, metodo, u, q, corpo, cab):
        h, p = u.netloc, u.path
        if h == "auth.gog.com":
            if q.get("grant_type") == ["authorization_code"] and q.get("code") != [GOG_CODIGO]:
                return 400, {"error": "invalid_grant"}
            if q.get("grant_type") == ["refresh_token"] and q.get("refresh_token") != ["gog-renovar-" + str(self.gog_volta)]:
                return 400, {"error": "invalid_grant"}
            self.gog_volta += 1
            return 200, {"access_token": "gog-acesso", "refresh_token": "gog-renovar-" + str(self.gog_volta), "user_id": "4800000001", "expires_in": 3600}
        if h == "api.gog.com":
            i = p.rsplit("/", 1)[1]
            return (200, GOG_PRODUTOS[i]) if i in GOG_PRODUTOS else (404, {})
        if cab.get("Authorization") != "bearer gog-acesso":
            return 401, {}
        if p == "/userData.json":
            return 200, {"username": "ana_gog", "galaxyUserId": "4800000001"}
        if p == "/user/data/games":
            return 200, {"owned": [int(i) for i in GOG_PRODUTOS] + [1207000009]}
        if h == "gameplay.gog.com":
            i = p.split("/")[2]
            return (200, GOG_HORAS[i]) if i in GOG_HORAS else (404, {})
        return 404, {}
