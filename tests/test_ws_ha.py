"""0.60.1: o ws_ha.py, a pergunta à API WebSocket do Home Assistant (os registros que acham o celular de cada pessoa),
contra o Home Assistant de mentira do tests/ws_falso.py. Os mesmos casos do test_voz.py do GerencIA."""
import json
import time
import unittest

from tests import apoio  # noqa: F401  (põe o app no caminho)
from tests.ws_falso import WSFalso, porta_fechada
import ws_ha

PIPES = {"pipelines": [{"id": "p1", "name": "Home Assistant"}], "preferred_pipeline": "p1"}


def resultado(cmd, res=PIPES):
    return [{"id": cmd["id"], "type": "result", "success": True, "result": res}]


class TestWebSocket(unittest.TestCase):
    def setUp(self):
        self.srvs = []

    def tearDown(self):
        for s in self.srvs:
            s.fechar()

    def ws(self, responder, **kw):
        s = WSFalso(responder, **kw)
        self.srvs.append(s)
        return s

    def test_pergunta_e_resposta(self):
        s = self.ws(resultado)
        self.assertEqual(ws_ha.perguntar(s.url, "token-teste", {"type": "assist_pipeline/pipeline/list"}), PIPES)
        textos = [json.loads(d) for op, _, d in s.recebido if op == 1]
        self.assertEqual(textos, [{"type": "auth", "access_token": "token-teste"}, {"id": 1, "type": "assist_pipeline/pipeline/list"}])
        self.assertTrue(all(mascarado for _, mascarado, _ in s.recebido), "o cliente mascara tudo")
        for _ in range(50):  # o servidor lê o fechamento logo depois
            if s.recebido[-1][0] == 8:
                break
            time.sleep(0.02)
        self.assertEqual(s.recebido[-1][0], 8, "e fecha no fim")

    def test_mensagens_grandes_nos_dois_sentidos(self):
        grande = {"x": "a" * 70000}
        s = self.ws(lambda cmd: resultado(cmd, {"eco": cmd.get("dados"), "media": "b" * 300}))
        r = ws_ha.perguntar(s.url, "token-teste", {"type": "eco", "dados": grande})
        self.assertEqual(r["eco"], grande)
        self.assertEqual(len(r["media"]), 300)
        s2 = self.ws(lambda cmd: resultado(cmd, cmd.get("dados")))
        self.assertEqual(ws_ha.perguntar(s2.url, "token-teste", {"type": "eco", "dados": "c" * 200}), "c" * 200)

    def test_ignora_outras_mensagens_responde_ping_e_junta_pedacos(self):
        s = self.ws(lambda cmd: [{"type": "event", "id": 7}, ("ping", b"oi"), ("partes", {"id": 1, "type": "result", "success": True, "result": [1, 2]})])
        self.assertEqual(ws_ha.perguntar(s.url, "token-teste", {"type": "x"}), [1, 2])
        pong = next(d for op, _, d in s.recebido if op == 10)
        self.assertEqual(pong, b"oi")

    def test_erros(self):
        casos = [
            (dict(responder=resultado, token="outro"), "recusou o acesso"),
            (dict(responder=lambda c: [{"id": 1, "type": "result", "success": False, "error": {"message": "Comando desconhecido"}}]), "Comando desconhecido"),
            (dict(responder=lambda c: [{"id": 1, "type": "result", "success": False}]), "recusou o pedido"),
            (dict(responder=lambda c: [("fechar",)]), "fechou a conexão"),
            (dict(responder=lambda c: [("cortar",)]), "fechou a conexão"),
            (dict(responder=resultado, http101=False), "não aceitou a conexão"),
        ]
        for kw, msg in casos:
            with self.subTest(msg=msg):
                s = self.ws(**kw)
                with self.assertRaisesRegex(ws_ha.ErroWS, msg):
                    ws_ha.perguntar(s.url, "token-teste", {"type": "x"}, timeout=3)

    def test_ninguem_escutando(self):
        with self.assertRaises(OSError):
            ws_ha.perguntar(f"ws://127.0.0.1:{porta_fechada()}/api/websocket", "t", {"type": "x"}, timeout=2)
