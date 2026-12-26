"""0.59.0 (o dono: «tem que ter como configurar os dois [Claude e Gemini] e em todos os apps… lá nas caixas de seleção das
IAs»; «só no correria»): o Claude e o Gemini do CorrerIA nas caixas Para conversar e Para ler fotos (central_ia.py, igual
nos apps em Python, e o caminho único do server.py), contra um CorrerIA de mentira em 127.0.0.1 (sem rede): o central.json,
as caixas com e sem ele e sem a opção CorrerIA, o corpo e os cabeçalhos, o url e depois o ip_url, cada erro, as fotos em
base64, a escolhida que saiu (nunca outra no lugar), a de pesquisar (pelo CorrerIA, não) e o Uso da IA com os tokens de
verdade e o custo. Pessoas e títulos inventados."""
import ast
import base64
import json
import os
import shutil
import tempfile
import threading
import time
import unittest
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

from tests import apoio
from tests.apoio import S
import central_ia as C  # noqa: E402  (o apoio põe odisseia/app no caminho)

IA = S.IA
JPG = apoio.CAPAS["/viagem.jpg"]
USO = {"entrada": 1200, "saida": 300, "custo_usd": 0.0042}
SAIU = "O Claude pelo CorrerIA não está mais disponível. Ligue em Mais › Configurações › Integrações › CorrerIA e confira as Chaves para os apps no CorrerIA."


class CorreriaFalso:
    """O CorrerIA de mentira: responder(corpo) -> (status, json ou bytes, cabeçalhos) ou ("dorme", segundos); guarda os
    pedidos (caminho, cabeçalhos, corpo) em .pedidos."""

    def __init__(self, responder=None):
        self.responder = responder or (lambda corpo: (200, {"data": {"resposta": "Oi, Ana!"}, "ia": corpo["ia"], "modelo": "modelo-x", "uso": USO}, {}))
        self.pedidos = []
        dono = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                corpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                dono.pedidos.append((self.path, dict(self.headers), corpo))
                r = dono.responder(corpo)
                if r[0] == "dorme":
                    time.sleep(r[1])
                    r = (200, {"data": "tarde"}, {})
                status, resp, cab = r
                dados = resp if isinstance(resp, bytes) else json.dumps(resp).encode()
                try:
                    self.send_response(status)
                    for k, v in dict({"Content-Type": "application/json"}, **cab).items():
                        self.send_header(k, v)
                    self.send_header("Content-Length", str(len(dados)))
                    self.end_headers()
                    self.wfile.write(dados)
                except OSError:
                    pass  # quem pediu já desistiu (o tempo esgotado)

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def fechar(self):
        self.srv.shutdown()
        self.srv.server_close()


def central(arq, url, ip_url=None, ia=("correria.claude", "correria.gemini"), rota="/api/central/gerar", pesquisar=False):
    """O share/correria/central.json que o CorrerIA grava (inventado: as chaves ficam lá; aqui, nada). pesquisar (0.64.0):
    o CorrerIA que pesquisa na internet."""
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    nomes = {"correria.claude": "Claude (pelo CorrerIA)", "correria.gemini": "Gemini (pelo CorrerIA)"}
    with open(arq, "w", encoding="utf-8") as f:
        json.dump({"versao": 1, "url": url, "ip_url": ip_url, "gerar": {"rota": rota, **({"pesquisar": True} if pesquisar else {})},
                   "ia": [{"id": i, "nome": nomes.get(i, i), "modelo": "modelo-" + i[9:]} for i in ia]}, f)
    return arq


def pasta(teste):
    """Uma pasta só do teste, apagada no fim dele (também quando falha)."""
    p = tempfile.mkdtemp(prefix="odisseia-central-")
    teste.addCleanup(shutil.rmtree, p, True)
    return p


def com_fala(arq, **mais):
    """O central.json do CorrerIA 1.164.0 com a chave do Gemini: ele também passa a fala para texto."""
    with open(arq, encoding="utf-8") as f:
        c = json.load(f)
    c["transcrever"] = {"id": "correria.gemini", "nome": "Gemini (pelo CorrerIA)", "modelo": "gemini-transcribe-1", "rota": "/api/central/transcrever", **mais}
    with open(arq, "w", encoding="utf-8") as f:
        json.dump(c, f)


# ---------------------------------------------------------------------------------------------------------------
class TestModulo(unittest.TestCase):
    """O central_ia.py sozinho (o mesmo do GerencIA e do InventarIA, byte a byte)."""

    def setUp(self):
        self.arq = os.path.join(pasta(self), "correria", "central.json")
        self.cr = CorreriaFalso(lambda corpo: (200, {"data": "lido", "ia": corpo["ia"], "modelo": "modelo-x", "uso": USO}, {}))
        self.addCleanup(self.cr.fechar)
        self.logs = []

    def gerar(self, ia="correria.claude", pedido=None, arquivos=(), timeout=5):
        return C.gerar(self.arq, ia, "chave-de-teste-1234", "odisseia", pedido or {"task_name": "t", "instructions": "i"}, arquivos,
                       timeout=timeout, log=self.logs.append)

    def erro(self, responder, **kw):
        self.cr.responder = responder
        with self.assertRaises(C.Erro) as e:
            self.gerar(**kw)
        return e.exception.codigo, str(e.exception)

    def test_falar_pelo_gemini(self):
        """CorrerIA 1.164.0: o Gemini de lá na Fala para texto: o nome dele, o áudio em base64, o texto e cada erro."""
        pcm = b"\0\1" * 8000
        self.assertEqual((C.fala(None), C.fala(self.arq)), ("", ""), "a opção CorrerIA desligada; sem o arquivo")
        central(self.arq, self.cr.url)
        self.assertEqual(C.fala(self.arq), "", "o CorrerIA antigo, ou sem a chave do Gemini")
        for arq in (None, self.arq):
            with self.assertRaises(C.Erro) as e:
                C.transcrever(arq, "k", "app-x", pcm)
            self.assertEqual((e.exception.codigo, str(e.exception)), ("gone", C.saiu("correria.gemini")))
        com_fala(self.arq, rota="/x?y=1")
        self.assertEqual(C.fala(self.arq), "", "uma rota estranha não vale")
        com_fala(self.arq, nome=" ")
        self.assertEqual(C.fala(self.arq), "Gemini pelo CorrerIA", "o nome de reserva")
        com_fala(self.arq)
        self.assertEqual(C.fala(self.arq), "Gemini (pelo CorrerIA)")
        self.cr.responder = lambda corpo: (200, {"texto": " Comprar leite. ", "modelo": "gemini-transcribe-1", "uso": USO}, {})
        self.assertEqual(C.transcrever(self.arq, "chave-de-teste-1234", "app-x", pcm), {"texto": "Comprar leite.", "modelo": "gemini-transcribe-1", "uso": USO})
        rota, cab, corpo = self.cr.pedidos[-1]
        cab = {k.lower(): v for k, v in cab.items()}
        self.assertEqual((rota, cab["authorization"], cab["x-app"], list(corpo)), ("/api/central/transcrever", "Bearer chave-de-teste-1234", "app-x", ["audio"]))
        self.assertEqual(base64.b64decode(corpo["audio"]), pcm)
        for resposta, codigo, texto in (((503, {}, {}), "central_fora", "O Gemini pelo CorrerIA não respondeu. Tente de novo."),
                                        ((200, {"outro": 1}, {}), "formato", "O Gemini pelo CorrerIA não respondeu no formato esperado. Tente de novo."),
                                        ((429, {"espera": 120}, {}), "cota", "O limite do dia no CorrerIA acabou. Tente de novo em 2 min."),
                                        ((401, {}, {}), "central_negou", C.NEGOU)):
            self.cr.responder = lambda corpo, r=resposta: r
            with self.assertRaises(C.Erro) as e:
                C.transcrever(self.arq, "k", "app-x", pcm)
            self.assertEqual((e.exception.codigo, str(e.exception)), (codigo, texto))

    def test_o_arquivo_fica_ao_lado_da_pasta_do_app(self):
        self.assertEqual(C.arquivo("/share/odisseia"), os.path.join("/share", "correria", "central.json"))
        self.assertEqual(C.arquivo("/share/odisseia/"), os.path.join("/share", "correria", "central.json"))
        self.assertEqual(S.CENTRAL_ARQ, os.path.join(os.path.dirname(S.SHARE_DIR.rstrip("/\\")), "correria", "central.json"))

    def test_ler_o_central_json(self):
        self.assertIsNone(C.ler(self.arq), "sem o arquivo: o CorrerIA sem chave nenhuma")
        self.assertIsNone(C.ler(None))
        os.makedirs(os.path.dirname(self.arq), exist_ok=True)
        for ruim in ("{", "[]", "3"):
            with open(self.arq, "w") as f:
                f.write(ruim)
            self.assertIsNone(C.ler(self.arq), ruim)
        central(self.arq, "http://correria:8099/", "http://10.0.0.5:8099")
        self.assertEqual(C.ler(self.arq), {"url": "http://correria:8099", "ip_url": "http://10.0.0.5:8099", "rota": "/api/central/gerar",
                                           "ia": [{"id": "correria.claude", "nome": "Claude (pelo CorrerIA)", "modelo": "modelo-claude"},
                                                  {"id": "correria.gemini", "nome": "Gemini (pelo CorrerIA)", "modelo": "modelo-gemini"}]})
        with open(self.arq, "w") as f:  # só os dois ids, sem repetir; o nome de reserva
            json.dump({"url": "http://x:1", "gerar": {"rota": "/g"}, "ia": [{"id": "correria.gemini", "nome": "  Gemini   lá "}, {"id": "correria.gemini"},
                                                                          {"id": "ai_task.outra"}, "x", {"id": "correria.claude", "nome": " ", "modelo": 3}]}, f)
        self.assertEqual(C.ler(self.arq)["ia"], [{"id": "correria.gemini", "nome": "Gemini lá", "modelo": ""},
                                                 {"id": "correria.claude", "nome": "Claude pelo CorrerIA", "modelo": ""}])
        for c in ({"url": "http://x:1", "ia": [{"id": "correria.claude"}]}, {"url": "ftp://x", "gerar": {"rota": "/g"}, "ia": [{"id": "correria.claude"}]},
                  {"url": "http://x:1", "gerar": {"rota": "/g?x=1"}, "ia": [{"id": "correria.claude"}]}, {"url": "http://x:1", "gerar": {"rota": "/g"}, "ia": {}}):
            with open(self.arq, "w") as f:
                json.dump(c, f)
            self.assertEqual(C.opcoes(self.arq), [], c)

    def test_opcoes_e_espera(self):
        self.assertEqual(C.opcoes(None), [], "a opção CorrerIA desligada no app")
        central(self.arq, self.cr.url, ia=("correria.gemini",))
        self.assertEqual(C.opcoes(self.arq), [{"id": "correria.gemini", "nome": "Gemini (pelo CorrerIA)", "imagens": True, "central": True, "modelo": "modelo-gemini"}])
        self.assertFalse(C.eh_central("ai_task.claude") or C.eh_central(None) or C.eh_central(["correria.claude"]))
        for seg, txt in ((45, "45 s"), (60, "1 min"), (700, "12 min"), (3600, "1 h"), (12000, "3 h 20 min"), (0, ""), (None, ""), ("depois", ""), (float("nan"), "")):
            self.assertEqual(C.espera_texto(seg), txt, seg)

    def test_o_corpo_os_cabecalhos_e_os_anexos(self):
        central(self.arq, self.cr.url)
        r = self.gerar("correria.gemini", {"task_name": "OdisseIA", "instructions": "Leia.", "structure": {"n": {"selector": {"number": {}}}}, "entity_id": "x"},
                       [(JPG, "image/jpeg"), ("data:image/png;base64," + base64.b64encode(JPG).decode(), "image/png", "  capa   nova.png ")])
        self.assertEqual(r, {"data": "lido", "ia": "correria.gemini", "modelo": "modelo-x", "uso": USO})
        caminho, cab, corpo = self.cr.pedidos[-1]
        self.assertEqual((caminho, cab["Authorization"], cab["X-App"], cab["Content-Type"]),
                         ("/api/central/gerar", "Bearer chave-de-teste-1234", "odisseia", "application/json"))
        self.assertEqual(corpo["anexos"], [{"nome": "arquivo-1.jpg", "tipo": "image/jpeg", "base64": base64.b64encode(JPG).decode()},
                                           {"nome": "capa nova.png", "tipo": "image/png", "base64": base64.b64encode(JPG).decode()}])
        self.assertNotIn("entity_id", corpo)
        self.assertEqual(C.anexos([(b"x", None)])[0]["tipo"], "image/jpeg", "sem o tipo: foto")
        for arquivos in ([(JPG, "image/jpeg")] * 6, [(b"GIF", "image/bmp")], [("A" * (28 * 1024 * 1024), "image/jpeg")]):
            self.assertEqual(self.erro(self.cr.responder, arquivos=arquivos), ("invalid_format", C.LIMITE))
        self.assertEqual(len(self.cr.pedidos), 1, "nada mais foi")
        self.cr.responder = lambda c: (200, {"data": "texto", "uso": {"entrada": "x", "saida": -3, "custo_usd": "0.5"}}, {})
        self.assertEqual(self.gerar(), {"data": "texto", "ia": "correria.claude", "modelo": "", "uso": {"entrada": 0, "saida": 0, "custo_usd": 0.5}})
        # 0.60.2: o mês da tabela de preços do CorrerIA passa quando vale
        for pd, esperado in (("2026-11", {"precos_de": "2026-11"}), ("2026-13", {}), ("novembro", {}), (202611, {})):
            self.cr.responder = lambda c, pd=pd: (200, {"data": "texto", "uso": {"custo_usd": 0.5, "precos_de": pd}}, {})
            self.assertEqual(self.gerar()["uso"], dict({"entrada": 0, "saida": 0, "custo_usd": 0.5}, **esperado), pd)
        self.assertFalse(any("chave-de-teste" in x for x in self.logs), "o log nunca tem a chave")

    def test_url_ip_url_e_o_tempo(self):
        central(self.arq, f"http://127.0.0.1:{apoio.porta_livre()}", self.cr.url)
        self.assertEqual(self.gerar()["data"], "lido", "o url não atende: vai pelo ip_url")
        central(self.arq, self.cr.url, self.cr.url)
        self.gerar()
        self.assertEqual(len(self.cr.pedidos), 2, "os dois iguais: uma vez só")
        lento = CorreriaFalso(lambda c: ("dorme", 1.5))
        self.addCleanup(lento.fechar)
        central(self.arq, lento.url, self.cr.url)
        self.assertEqual(self.erro(self.cr.responder, timeout=0.4), ("central_fora", C.FORA))
        self.assertEqual((len(lento.pedidos), len(self.cr.pedidos)), (1, 2), "o CorrerIA pode já estar gerando: não pede de novo")
        self.assertIn("a central não respondeu", self.logs[-1])
        central(self.arq, f"http://127.0.0.1:{apoio.porta_livre()}", f"http://127.0.0.1:{apoio.porta_livre()}")
        self.assertEqual(self.erro(self.cr.responder), ("central_fora", C.FORA), "ninguém atende")

    def test_a_resposta_cortada_nao_pede_de_novo(self):
        """A resposta que se corta no meio: o CorrerIA já gerou, e pelo outro endereço a casa pagava duas vezes. O erro cortado vale
        pelo código."""
        cortado = CorreriaFalso(lambda c: (200, b'{"data": {', {"Content-Length": "5000"}))
        self.addCleanup(cortado.fechar)
        central(self.arq, cortado.url, self.cr.url)
        with self.assertRaises(C.Erro) as e:
            self.gerar()
        self.assertEqual((e.exception.codigo, str(e.exception)), ("central_fora", "A IA pelo CorrerIA não respondeu. Tente de novo."))
        self.assertEqual((len(cortado.pedidos), len(self.cr.pedidos)), (1, 0))
        cortado.responder = lambda c: (403, b'{"erro": "a cha', {"Content-Length": "5000"})
        with self.assertRaises(C.Erro) as e:
            self.gerar()
        self.assertEqual(e.exception.codigo, "central_negou")

    def test_cada_erro_e_a_que_saiu(self):
        self.assertEqual(self.erro(self.cr.responder), ("gone", SAIU), "sem o arquivo")
        central(self.arq, self.cr.url)
        casos = [
            ((429, {"erro": "Limite do dia.", "espera": 12000}, {}), ("cota", "O limite do dia no CorrerIA acabou. Tente de novo em 3 h 20 min.")),
            ((429, {"erro": "Limite do dia."}, {"Retry-After": "45"}), ("cota", "O limite do dia no CorrerIA acabou. Tente de novo em 45 s.")),
            ((429, b"", {}), ("cota", "O limite do dia no CorrerIA acabou. Tente de novo mais tarde.")),
            ((401, {"erro": "A chave não confere."}, {}), ("central_negou", C.NEGOU)),
            ((403, {"erro": "Os apps não podem usar as chaves."}, {}), ("central_negou", C.NEGOU)),
            ((400, {"erro": "Anexo  grande demais."}, {}), ("central_recusou", "O CorrerIA recusou o pedido: Anexo grande demais.")),
            ((400, {}, {}), ("central_recusou", "O CorrerIA recusou o pedido.")),
            ((502, {"erro": "O provedor recusou."}, {}), ("central_fora", C.FORA)),
            ((500, b"<html>", {}), ("central_fora", C.FORA)),
            ((200, {"texto": "sem data"}, {}), ("formato", C.FORMATO)),
            ((200, b"nada de JSON", {}), ("formato", C.FORMATO)),
        ]
        for resp, esperado in casos:
            self.assertEqual(self.erro(lambda c, r=resp: r), esperado, resp)
        # 0.60.0 (os textos da família, «sim, pode seguir»): o erro passageiro termina com «Tente de novo.»
        self.assertEqual((C.FORA, C.FORMATO), ("A IA pelo CorrerIA não respondeu. Tente de novo.",
                                               "A IA pelo CorrerIA não respondeu no formato esperado. Tente de novo."))
        self.assertIn("respondeu 400 (Anexo grande demais)", "\n".join(self.logs), "o log diz o status e o erro do CorrerIA")
        central(self.arq, self.cr.url, ia=("correria.gemini",))
        self.assertEqual(self.erro(self.cr.responder), ("gone", SAIU), "o arquivo sem ela")
        with self.assertRaises(C.Erro) as e:
            C.gerar(None, "correria.gemini", "k", "odisseia", {})
        self.assertEqual(str(e.exception), SAIU.replace("Claude", "Gemini"), "a opção CorrerIA desligada no app")


# ---------------------------------------------------------------------------------------------------------------
class ComCorreria(unittest.TestCase):
    """O server.py de verdade com o CorrerIA de mentira (a IA simulada faz as vezes só da tarefa de IA do Home Assistant)."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        self.cr = CorreriaFalso()
        self.addCleanup(self.cr.fechar)
        central(S.CENTRAL_ARQ, self.cr.url)
        self.addCleanup(lambda: os.path.exists(S.CENTRAL_ARQ) and os.remove(S.CENTRAL_ARQ))
        # a Memória da IA lida fica guardada 30 s (memoria_ia.py): a frase deste teste não aparece no próximo
        self.addCleanup(S.memoria_ia._GUARDADO.clear)

    def pedir(self, metodo, rota, corpo=None):
        return apoio.pedir(self.base, metodo, rota, corpo)

    def ajustar(self, **aj):
        st, r = self.pedir("POST", "/api/ajustes", aj)
        self.assertEqual(st, 200, r)
        return r

    def falar(self, texto, **mais):
        st, r = self.pedir("POST", "/api/conversa", dict({"texto": texto}, **mais))
        self.assertEqual(st, 200, r)
        return r["mensagens"][-1]["texto"]

    def ids(self, i=None):
        return [e["id"] for e in (i or self.pedir("GET", "/api/ia")[1])["entidades"]]


class TestNoServidor(ComCorreria):
    def test_as_caixas_com_e_sem_o_central_json_e_a_opcao(self):
        self.assertEqual(self.ids(), ["ai_task.simulada"], "sem a opção CorrerIA: só as do Home Assistant")
        self.ajustar(correria=True)
        i = self.pedir("GET", "/api/ia")[1]
        self.assertEqual(i["entidades"][1:], [{"id": "correria.claude", "nome": "Claude pelo CorrerIA", "imagens": True, "central": True, "modelo": "modelo-claude"},
                                              {"id": "correria.gemini", "nome": "Gemini pelo CorrerIA", "imagens": True, "central": True, "modelo": "modelo-gemini"}],
                         "o nome é o de todos os apps, curto para a caixa do celular")
        self.assertNotIn("chave", json.dumps(i), "nenhuma chave vai para a tela")
        os.remove(S.CENTRAL_ARQ)
        self.assertEqual(self.ids(), ["ai_task.simulada"], "sem o central.json (o CorrerIA sem chave nenhuma)")

    def test_a_ia_de_cada_uso_aceita_o_correria(self):
        # 0.64.0: a de pesquisar também (antes, só a de conversar e a de ler fotos)
        self.ajustar(ia_conversa="correria.claude", ia_fotos="correria.gemini", ia_pesquisa="correria.claude")
        a = S.ler()["ajustes"]
        self.assertEqual((a["ia_conversa"], a["ia_fotos"], a["ia_pesquisa"]), ("correria.claude", "correria.gemini", "correria.claude"))
        for k, v in (("ia_pesquisa", "correria.outro"), ("ia_conversa", "correria.outro"), ("ia_fotos", "correria.")):
            st, r = self.pedir("POST", "/api/ajustes", {k: v})
            self.assertEqual(st, 400, (k, v))
        for k in ("ia_conversa", "ia_pesquisa"):
            self.assertIn("o Claude ou o Gemini pelo CorrerIA", self.pedir("POST", "/api/ajustes", {k: "x"})[1]["erro"])
        # o arquivo com um valor que não vale (à mão): volta para vazia; o do CorrerIA fica
        d = S.ler()
        d["ajustes"].update(ia_pesquisa="correria.gemini", ia_fotos="correria.outro")
        a = S.R.limpar_dados(d)["ajustes"]
        self.assertEqual((a["ia_pesquisa"], a["ia_fotos"]), ("correria.gemini", ""))

    def test_a_conversa_pelo_claude(self):
        self.ajustar(correria=True, ia_conversa="correria.claude")
        self.pedir("POST", "/api/memoria-ia", {"acao": "nova", "texto": "Sexta é dia de filme"})
        with mock.patch.object(S, "ha_post", side_effect=AssertionError("nunca o Home Assistant")):
            self.assertEqual(self.falar("Oi"), "Oi, Ana!")
        caminho, cab, corpo = self.cr.pedidos[-1]
        self.assertEqual((caminho, cab["Authorization"], cab["X-App"]), ("/api/central/gerar", "Bearer " + S.CORRERIA.chave(), "odisseia"),
                         "a chave do correria.json daqui")
        self.assertEqual((corpo["ia"], corpo["task_name"]), ("correria.claude", "OdisseIA: Conversa por chat"), "0.68.1: o nome do Uso da IA")
        self.assertTrue(corpo["instructions"].startswith(S.IA_SO_MATERIAL + "\n\n" + S.memoria_ia.para_a_ia(S.MEMORIA_ARQ)),
                        "a guarda na frente e logo depois a Memória da IA")
        self.assertNotIn("anexos", corpo)
        i = self.pedir("GET", "/api/ia")[1]
        self.assertEqual((i["pronta"], i["saiu"]), (True, ""))
        # o Uso da IA: os tokens de verdade e o custo
        u = self.pedir("GET", "/api/uso")[1]
        self.assertEqual((u["ultimas"][0]["ia"], u["ultimas"][0]["tokens"], u["ultimas"][0]["custo_usd"]), ("correria.claude", 1500, 0.0042))
        self.assertEqual((u["hoje"]["tokens"], u["hoje"]["custo_usd"], u["semana"]["custo_usd"], u["mes"]["custo_usd"]), (1500, 0.0042, 0.0042, 0.0042))

    def test_fotos_pelo_gemini_em_base64_sem_a_pasta_media(self):
        self.ajustar(correria=True, ia_fotos="correria.gemini")
        foto = base64.b64encode(JPG).decode()
        with mock.patch.object(S, "MEDIA_ROOT", os.path.join(apoio.PASTA, "sem-media")), \
                mock.patch.object(S, "ha_post", side_effect=AssertionError("nunca o Home Assistant")):
            self.assertEqual(self.falar("o que é isto?", anexos=[{"tipo": "image/jpeg", "b64": foto}, {"tipo": "image/png", "b64": foto}]), "Oi, Ana!")
            corpo = self.cr.pedidos[-1][2]
            self.assertEqual((corpo["ia"], [(a["nome"], a["tipo"]) for a in corpo["anexos"]]),
                             ("correria.gemini", [("arquivo-1.jpg", "image/jpeg"), ("arquivo-2.png", "image/png")]))
            self.assertEqual(base64.b64decode(corpo["anexos"][0]["base64"]), JPG)
            # mais de 5 fotos: pelo CorrerIA não vão (o texto diz), e nada é pedido
            n = len(self.cr.pedidos)
            self.assertEqual(self.falar("e estas?", anexos=[{"tipo": "image/jpeg", "b64": foto}] * 6), C.LIMITE)
            self.assertEqual(len(self.cr.pedidos), n)
        self.assertEqual(self.pedir("GET", "/api/uso")[1]["hoje"]["tipos"], {"foto": 2})

    def test_a_escolhida_que_saiu_nunca_vira_outra(self):
        self.ajustar(correria=True, ia_conversa="correria.claude")
        os.remove(S.CENTRAL_ARQ)  # a chave saiu do CorrerIA
        i = self.pedir("GET", "/api/ia?novo=1")[1]
        self.assertEqual((i["pronta"], i["motivo"], i["saiu"], i["conversa"]), (False, SAIU, SAIU, "correria.claude"), "fica escolhida, sem IA")
        with mock.patch.object(S, "ha_post", side_effect=AssertionError("nunca outra no lugar")):
            self.assertEqual(self.falar("Oi"), SAIU)
        central(S.CENTRAL_ARQ, self.cr.url)
        self.ajustar(correria=False)  # a opção CorrerIA desligada aqui: o mesmo
        with self.assertRaises(IA.ErroIA) as e:
            S.ia_chamar("conversa", "Oi")
        self.assertEqual((str(e.exception), e.exception.status), (SAIU, 409))
        self.assertEqual(self.cr.pedidos, [], "nada foi ao CorrerIA")
        # a de fotos que saiu, com a de conversar do Home Assistant: a IA segue pronta e o cartão diz qual saiu
        self.ajustar(correria=True, ia_conversa="", ia_fotos="correria.gemini")
        central(S.CENTRAL_ARQ, self.cr.url, ia=("correria.claude",))
        i = self.pedir("GET", "/api/ia")[1]
        self.assertEqual((i["pronta"], i["saiu"]), (True, SAIU.replace("Claude", "Gemini")))

    def test_fora_do_home_assistant_so_o_correria(self):
        self.ajustar(correria=True)
        with mock.patch.object(S, "IA_MOCK", False), mock.patch.object(S, "TOKEN", ""):
            i = S.ia_info(True)
            self.assertEqual((self.ids(i), i["pronta"], i["motivo"]), (["correria.claude", "correria.gemini"], False, "Fora do Home Assistant não há IA."))
            self.ajustar(ia_conversa="correria.gemini")
            self.assertTrue(S.ia_info()["pronta"], "o Gemini pelo CorrerIA não precisa do Home Assistant")
            with mock.patch.object(S, "ia_entidades", side_effect=OSError("sem rede")):
                i = S.ia_info()
            self.assertEqual((self.ids(i), i["pronta"]), (["correria.claude", "correria.gemini"], True), "o Home Assistant que falha não tira o CorrerIA")

    def test_cada_erro_com_o_status_e_o_uso(self):
        self.ajustar(correria=True, ia_conversa="correria.claude")
        for resp, status, texto in (((429, {"erro": "Limite.", "espera": 12000}, {}), 429, "O limite do dia no CorrerIA acabou. Tente de novo em 3 h 20 min."),
                                    ((401, {"erro": "não"}, {}), 502, C.NEGOU), ((503, {}, {}), 502, C.FORA), ((200, {"data": None}, {}), 502, S.IA_FORA)):
            self.cr.responder = lambda c, r=resp: r
            with self.assertRaises(IA.ErroIA) as e:
                S.ia_chamar("conversa", "Oi")
            self.assertEqual((getattr(e.exception, "status", 502), str(e.exception)), (status, texto))
        with self.assertRaises(IA.ErroIA) as e:
            S.ia_chamar("foto", "Veja", "fotos", [(JPG, "image/jpeg")] * 6)
        self.assertEqual(e.exception.status, 400)
        u = self.pedir("GET", "/api/uso")[1]["hoje"]
        self.assertEqual((u["chamadas"], u["cota"], u["erros"]), (5, 1, 4), "o limite do dia de lá conta como sem cota")
        self.assertEqual(self.pedir("GET", "/api/uso")[1]["ultimas"][-1]["resultado"], "cota")
        self.assertNotIn("custo_usd", self.pedir("GET", "/api/uso")[1]["ultimas"][0], "com erro, sem custo")

    def test_a_de_pesquisar_nunca_e_a_do_correria(self):
        self.ajustar(correria=True, ia_conversa="correria.claude", tipos={"jogo": True}, novidades=True)
        texto = "O Claude pelo CorrerIA não pesquisa na internet: escolha a IA Para pesquisar na internet em Configurações › Integrações › IA."
        with self.assertRaises(IA.ErroIA) as e:
            S.ia_ent(S.ler(), "pesquisa")
        self.assertEqual((str(e.exception), e.exception.status), (texto, 409))
        self.assertEqual(S.agente("person.ana").usar(IA.PESQUISA, {"pesquisa": "críticas"}), ("A pesquisa na internet não deu certo: " + texto, True))
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "person.ana")
        jogo = next(t for t in S.ler()["titulos"] if t["tipo"] == "jogo")
        with self.assertRaises(IA.ErroIA) as e:
            S.nov_pedir(jogo)
        self.assertEqual(str(e.exception), texto, "as Novidades dos jogos também param, com o texto")
        self.assertEqual(self.cr.pedidos, [], "nada foi ao CorrerIA")
        self.ajustar(ia_pesquisa="ai_task.simulada")
        self.assertEqual(S.ia_ent(S.ler(), "pesquisa"), "ai_task.simulada")

    def test_pesquisar_pelo_correria_que_pesquisa(self):
        """0.64.0 (o dono: «nao aparece a opção no pesquisar na internet para o claude direto pelo correria»): com o
        pesquisar no central.json, a de pesquisar pelo CorrerIA vai com o pesquisar (a busca na web de lá), sem fotos."""
        central(S.CENTRAL_ARQ, self.cr.url, pesquisar=True)
        self.ajustar(correria=True, ia_conversa="correria.claude")
        ents = self.pedir("GET", "/api/ia")[1]["entidades"]
        self.assertTrue(all(e.get("pesquisar") for e in ents if e.get("central")), "as do CorrerIA dizem que pesquisam")
        self.assertEqual(S.ia_ent(S.ler(), "pesquisa"), "correria.claude", "a vazia é a de conversar, que agora pesquisa")
        self.cr.responder = lambda c: (200, {"data": "Saiu a temporada nova.", "ia": c["ia"], "modelo": "m", "uso": USO}, {})
        self.assertEqual(S.pesquisar_internet("a série da Ana"), "Saiu a temporada nova.")
        caminho, cab, corpo = self.cr.pedidos[-1]
        self.assertEqual((corpo["ia"], corpo.get("pesquisar"), corpo.get("arquivos", [])), ("correria.claude", True, []), "com o pesquisar, sem anexos")
        self.assertIn("Pesquisa: a série da Ana", corpo["instructions"])
        # a conversa não vai com o pesquisar
        self.cr.responder = lambda c: (200, {"data": {"resposta": "Oi, Ana!"}, "ia": c["ia"], "modelo": "m", "uso": USO}, {})
        self.falar("Oi")
        self.assertNotIn("pesquisar", self.cr.pedidos[-1][2])
        # a escolhida para pesquisar, o Gemini: vai a ele
        self.ajustar(ia_pesquisa="correria.gemini")
        self.cr.responder = lambda c: (200, {"data": "Achei.", "ia": c["ia"], "modelo": "m", "uso": USO}, {})
        S.pesquisar_internet("críticas")
        self.assertEqual((self.cr.pedidos[-1][2]["ia"], self.cr.pedidos[-1][2]["pesquisar"]), ("correria.gemini", True))
        self.assertEqual(self.pedir("GET", "/api/ia")[1]["saiu"], "")
        # o CorrerIA que deixou de pesquisar: a escolhida para pesquisar saiu, com o texto, e nada vai para lá
        central(S.CENTRAL_ARQ, self.cr.url)
        n = len(self.cr.pedidos)
        with self.assertRaises(IA.ErroIA) as e:
            S.pesquisar_internet("críticas")
        self.assertEqual(str(e.exception), C.saiu("correria.gemini"))
        self.assertEqual(len(self.cr.pedidos), n, "nada foi ao CorrerIA")
        self.assertEqual(self.pedir("GET", "/api/ia")[1]["saiu"], C.saiu("correria.gemini"), "o cartão diz por quê")

    def test_0_82_0_falar_pelo_gemini(self):
        """O Gemini do CorrerIA na Fala para texto: mais uma opção da lista, só para quem a escolhe; o áudio vai ao CorrerIA, e
        os tokens e o custo ficam no Uso da IA."""
        pcm = b"\0\1" * 16000
        com_fala(S.CENTRAL_ARQ)
        fala = lambda: self.pedir("GET", "/api/ia")[1]["fala"]  # noqa: E731
        antes = [o["id"] for o in fala()["opcoes"]]
        self.assertNotIn("correria.gemini", antes, "a opção CorrerIA desligada")
        self.ajustar(correria=True)
        self.assertEqual(fala()["opcoes"][len(antes):], [{"id": "correria.gemini", "nome": "Gemini pelo CorrerIA"}], "no fim, com o nome das caixas das IAs")
        self.assertNotEqual(fala()["nome"], "Gemini pelo CorrerIA", "o automático nunca é o Gemini")
        self.assertEqual(self.pedir("POST", "/api/ajustes", {"fala": "correria.claude"})[0], 400)
        self.ajustar(fala="correria.gemini")
        self.assertEqual((fala()["pronta"], fala()["nome"], fala()["escolha_sumiu"]), (True, "Gemini pelo CorrerIA", False))
        self.cr.responder = lambda corpo: (200, {"texto": "Quais séries estão em andamento?", "uso": USO}, {})
        self.assertEqual(self.pedir("POST", "/api/fala", pcm), (200, {"texto": "Quais séries estão em andamento?"}))
        rota, _, corpo = self.cr.pedidos[-1]
        self.assertEqual((rota, base64.b64decode(corpo["audio"])), ("/api/central/transcrever", pcm))
        c = self.pedir("GET", "/api/uso")[1]["ultimas"][0]
        self.assertEqual((c["tipo"], c["ia"], c["tokens"], c["custo_usd"], c["resultado"]), ("voz", "correria.gemini", 1500, 0.0042, "ok"))
        for resposta, texto, fim in (((200, {"texto": " ", "uso": USO}, {}), "Não entendi o áudio.", "ok"),
                                     ((429, {"espera": 120}, {}), "O limite do dia no CorrerIA acabou. Tente de novo em 2 min.", "cota"),
                                     ((503, {}, {}), "O Gemini pelo CorrerIA não respondeu. Tente de novo.", "erro")):
            self.cr.responder = lambda corpo, r=resposta: r
            self.assertEqual(self.pedir("POST", "/api/fala", pcm), (400, {"erro": texto}))
            self.assertEqual(self.pedir("GET", "/api/uso")[1]["ultimas"][0]["resultado"], fim)
        self.ajustar(correria=False)
        self.assertEqual((fala()["escolha_sumiu"], [o["id"] for o in fala()["opcoes"]]), (True, antes), "a que saiu: o automático, e a tela diz")

    def test_a_simulada_e_so_a_do_home_assistant(self):
        self.assertTrue(S.simulada())
        self.ajustar(correria=True, ia_fotos="correria.gemini")
        self.assertEqual((S.simulada(False), S.simulada(True)), (True, False))
        self.ajustar(ia_conversa="correria.claude", ia_fotos="")
        self.assertEqual((S.simulada(False), S.simulada(True)), (False, False))
        with mock.patch.object(S, "IA_MOCK", False):
            self.assertFalse(S.simulada())


class TestUsoIA(unittest.TestCase):
    """O Uso da IA (o uso.py é igual no CorrerIA: o acerto do CorrerIA fica no UsoIA do server.py)."""

    def setUp(self):
        self.u = S.UsoIA(os.path.join(pasta(self), "uso_ia.json"))

    def test_0_60_2_o_mes_da_tabela_de_precos(self):
        # 0.60.2 (o dono: «Pode colocar o mês»): o mês da tabela de preços do último dia deste mês que trouxe um
        self.u.registrar("conversa", 0, 0, 1.0, None, datetime(2026, 11, 2, 9, 0), ia="correria.claude", uso=dict(USO, precos_de="2026-10"))
        self.u.registrar("conversa", 0, 0, 1.0, None, datetime(2026, 11, 20, 9, 0), ia="correria.claude", uso=dict(USO, precos_de="2026-11"))
        self.u.registrar("conversa", 0, 0, 1.0, None, datetime(2026, 11, 5, 9, 0), ia="correria.claude", uso=USO)
        self.assertEqual(self.u.resumo(date(2026, 11, 24))["mes"]["precos_de"], "2026-11")
        self.assertNotIn("precos_de", self.u.resumo(date(2026, 12, 1))["mes"], "o de novembro não vale em dezembro")

    def test_os_tokens_de_verdade_o_custo_e_a_cota(self):
        agora = datetime(2026, 11, 24, 10, 0)
        self.u.registrar("conversa", 4000, 400, 1.0, None, agora, ia="ai_task.x")
        self.u.registrar("conversa", 4000, 400, 2.0, None, agora, ia="correria.claude", uso=USO)
        self.u.registrar("conversa", 400, 0, 0.5, "O limite do dia no CorrerIA acabou. Tente de novo em 3 h.", agora, ia="correria.claude", cota=True)
        self.u.registrar("conversa", 4000, 400, 2.0, None, datetime(2026, 11, 1, 9, 0), ia="correria.gemini", uso={"entrada": 10, "saida": 5, "custo_usd": 0.5})
        self.u.registrar("conversa", 4000, 400, 2.0, None, datetime(2026, 10, 31, 9, 0), ia="correria.gemini", uso={"entrada": 10, "saida": 0})
        r = self.u.resumo(date(2026, 11, 24))
        self.assertEqual((r["hoje"]["chamadas"], r["hoje"]["tokens"], r["hoje"]["cota"], r["hoje"]["erros"]), (3, 1100 + 1500 + 100, 1, 0))
        self.assertEqual((r["hoje"]["custo_usd"], r["semana"]["custo_usd"], r["mes"]["custo_usd"]), (0.0042, 0.0042, 0.5042))
        # 0.60.0: o custo e os tokens de cada tipo no mês, para a lista do Uso da IA (outubro e os sem custo não entram)
        self.assertEqual(r["mes"]["custo_tipos"], {"conversa": {"usd": 0.5042, "tokens": 1515}})
        self.assertEqual(self.u.resumo(date(2026, 12, 1))["mes"]["custo_tipos"], {})
        self.assertNotIn("precos_de", r["mes"], "0.60.2: sem o mês da tabela de preços, a nota fica sem ele")
        ult = self.u.ler()["ultimas"]
        self.assertEqual([(x["tokens"], x.get("custo_usd"), x["resultado"]) for x in ult],
                         [(10, None, "ok"), (15, 0.5, "ok"), (100, None, "cota"), (1500, 0.0042, "ok"), (1100, None, "ok")])


class TestCaminhoUnico(unittest.TestCase):
    def test_o_caminho_unico(self):
        """Toda chamada à IA passa pelo ia_chamar: um lugar só (o _ia_pedir, que só ele chama) pede o ai_task.generate_data,
        monta os anexos da pasta media e pede à central do CorrerIA."""
        app = os.path.dirname(S.__file__)
        for nome in sorted(os.listdir(app)):
            if nome.endswith(".py") and nome not in ("server.py", "central_ia.py"):
                with open(os.path.join(app, nome), encoding="utf-8") as f:
                    arvore = ast.parse(f.read())
                textos = [n.value for n in ast.walk(arvore) if isinstance(n, ast.Constant) and isinstance(n.value, str) and "/services/ai_task/" in n.value]
                self.assertEqual(textos, [], nome)
        with open(os.path.join(app, "server.py"), encoding="utf-8") as f:
            arvore = ast.parse(f.read())
        onde = {}
        docs = {id(f.body[0].value) for f in ast.walk(arvore) if isinstance(f, ast.FunctionDef) and ast.get_docstring(f)}
        for fn in (n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)):
            for n in ast.walk(fn):
                if isinstance(n, ast.Constant) and id(n) not in docs and isinstance(n.value, str) and ("generate_data" in n.value or "media-source://" in n.value):
                    onde.setdefault(fn.name, []).append(n.value[:30])
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("gerar", "_ia_pedir") or \
                        isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_ia_pedir":
                    onde.setdefault(fn.name, []).append(ast.unparse(n.func))
        self.assertEqual({k: sorted(v) for k, v in onde.items()},
                         {"_ia_pedir": ["/services/ai_task/generate_dat", "central_ia.gerar", "media-source://media_source/lo"], "ia_chamar": ["_ia_pedir"]},
                         "um lugar só")


if __name__ == "__main__":
    unittest.main()
