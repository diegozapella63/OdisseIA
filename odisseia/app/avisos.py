"""Os avisos no celular (0.52.0: as Novidades dos jogos), como nos outros apps da família (o PADROES.md, «Pessoas, não
aparelhos»; o avisos.py do EconomIA e do GerencIA): o app olha para a pessoa, nunca para um aparelho escolhido aqui. Os
celulares de uma pessoa são os do app Home Assistant entre os rastreadores dela (Configurações › Pessoas): o rastreador
device_tracker.<aparelho> tem o aviso notify.mobile_app_<aparelho>. O título começa pelo nome do app, o ícone pequeno é o
do app, e o toque abre a tela (/app/<slug>/<caminho>). Só biblioteca padrão."""
import os
import re
import socket
import time

PESSOA_RE = re.compile(r"^person\.[a-z0-9_]+$")
CELULAR_RE = re.compile(r"^mobile_app_[a-z0-9_]+$")
CACHE_S = 60
APP, ICONE = "OdisseIA", "mdi:movie-open-play-outline"
# fora do Home Assistant (no computador e nos testes): Ana com celular, Beto sem
EXEMPLO = [{"id": "person.ana", "nome": "Ana", "user_id": "u-ana", "celulares": ["mobile_app_celular_da_ana"]},
           {"id": "person.beto", "nome": "Beto", "user_id": "u-beto", "celulares": []}]


def celulares(rastreadores, servicos):
    """Os avisos (mobile_app_*, os que existem em notify) destes rastreadores: device_tracker.x → mobile_app_x."""
    out = []
    for t in rastreadores if isinstance(rastreadores, list) else []:
        alvo = "mobile_app_" + re.sub(r"^device_tracker\.", "", str(t))
        if alvo in servicos and alvo not in out:
            out.append(alvo)
    return out


def endereco_app(host=None):
    """O endereço do app no Home Assistant, para o toque no aviso abrir a tela: o contêiner a1b2c3d4-odisseia é
    /app/a1b2c3d4_odisseia; fora do Home Assistant, None. ODISSEIA_HOST troca o nome do contêiner (testes)."""
    host = host if host is not None else (os.environ.get("ODISSEIA_HOST") or socket.gethostname())
    return "/app/" + host.replace("-", "_") if re.fullmatch(r"[a-z0-9]+-odisseia", host or "") else None


def titulo_do_app(titulo):
    t = str(titulo or "").strip()
    return t if t.startswith(APP + " · ") else f"{APP} · {t}" if t else APP


class Avisos:
    """As pessoas da casa e os celulares delas, e o envio. rest(metodo, caminho, corpo) fala com a API REST do Home
    Assistant; simulado (fora dele): as pessoas de EXEMPLO, e o aviso fica em enviados, sem sair."""

    def __init__(self, rest, log, simulado=False):
        self.rest, self.log, self.simulado = rest, log, simulado
        self.cache = None  # (quando, pessoas)
        self.enviados = []  # os do simulado: [(celular, título, mensagem, dados)]

    def pessoas(self, forcar=False):
        """[{"id": "person.ana", "nome", "user_id", "celulares": [...]}], pelo nome."""
        if self.simulado:
            return [dict(p) for p in EXEMPLO]
        if not forcar and self.cache and time.time() - self.cache[0] < CACHE_S:
            return self.cache[1]
        servicos = set()
        for dom in self.rest("GET", "/services") or []:
            if isinstance(dom, dict) and dom.get("domain") == "notify":
                servicos = {k for k in (dom.get("services") or {}) if CELULAR_RE.match(k)}
        out = []
        for st in self.rest("GET", "/states") or []:
            ei = str((st or {}).get("entity_id") or "")
            if PESSOA_RE.match(ei):
                a = st.get("attributes") or {}
                out.append({"id": ei, "nome": a.get("friendly_name") or ei[7:], "user_id": str(a.get("user_id") or ""),
                            "celulares": celulares(a.get("device_trackers"), servicos)})
        out.sort(key=lambda p: p["nome"].lower())
        self.cache = (time.time(), out)
        return out

    def enviar(self, alvos, texto, tag, caminho="", canal="Novidades dos jogos"):
        """Manda o aviso para estes celulares (notify.mobile_app_*); devolve quantos o Home Assistant aceitou."""
        url = endereco_app()
        url = url + caminho if url else None
        dados = {"tag": tag, "group": "odisseia", "channel": canal, "notification_icon": ICONE,
                 **({"url": url, "clickAction": url} if url else {})}
        n = 0
        for alvo in alvos:
            corpo = {"title": titulo_do_app(texto["title"]), "message": texto["message"], "data": dados}
            try:
                if self.simulado:
                    self.enviados.append((alvo, corpo["title"], corpo["message"], dados))
                else:
                    self.rest("POST", f"/services/notify/{alvo}", corpo)
                n += 1
                self.log(f"Aviso para {alvo}: {corpo['title']}")
            except Exception as e:  # noqa: BLE001 (um celular que falha não para os outros)
                self.log(f"Aviso para {alvo}: {e}")
        return n
