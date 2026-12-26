"""OdisseIA 0.88.0 (a ideia OD-N03, aprovada pelo dono em 26/12: «Só nos streamings da casa»): os nomes das assinaturas que o GerencIA
manda (um de mentira, com a chave) viram os streamings marcados, o que a pessoa decide manda, e um título do Quero ver que entra num
deles avisa uma vez, no Horário. Tudo inventado (Ana e Beto); o hoje é 24/11/2026."""
import datetime
import json
import os
import threading
import unittest
from datetime import datetime as DT
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

from tests import apoio, test_saem as SAEM
from tests.apoio import S

import ferramentas as F
import streamings as ST

R = S.R
HOJE, ANA, BETO = apoio.HOJE[:10], "person.ana", "person.beto"
tit = SAEM.tit
AS_10 = DT.fromisoformat(HOJE + "T10:00:00")


def onde(*assina, gratis=(), alugar=()):
    return {"assinatura": list(assina), "gratis": list(gratis), "alugar": list(alugar), "comprar": []}


class GerenciaFalso:
    """O GerencIA de mentira: só a rota das assinaturas, com a chave."""

    def __init__(self):
        self.nomes, self.status, self.pedidos, self.corpo = [], 200, [], None
        dono = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                dono.pedidos.append((self.path, self.headers.get("X-App")))
                st = dono.status if self.headers.get("Authorization") == "Bearer chave-de-teste" else 401
                b = dono.corpo if dono.corpo is not None else json.dumps({"versao": "1.203.0", "assinaturas": dono.nomes}).encode()
                self.send_response(st)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def publicar(self, **mais):
        os.makedirs(os.path.dirname(S.GERENCIA_ARQ), exist_ok=True)
        with open(S.GERENCIA_ARQ, "w", encoding="utf-8") as f:
            json.dump(dict({"app": "gerencia", "url": self.url, "ip_url": None, "chave": "chave-de-teste", "assinaturas": "/api/integracao/assinaturas"}, **mais), f)

    def fechar(self):
        self.srv.shutdown()
        self.srv.server_close()


class Nomes(unittest.TestCase):
    def test_o_nome_da_assinatura_diz_o_servico(self):
        um = lambda n: ST.de_assinaturas([n], ["Reserva Imovision", "Plex"])  # noqa: E731
        for nome, servico in (("Netflix Premium", "Netflix"), ("NETFLIX", "Netflix"), ("Amazon Prime", "Prime Video"), ("Prime", "Prime Video"), ("HBO Max", "HBO Max"), ("Max", "HBO Max"),
                              ("Plano Max anual", "HBO Max"), ("Disney+", "Disney+"), ("Disney Plus Padrão com Anúncios", "Disney+"), ("Globo Play", "Globoplay"), ("Apple One", "Apple TV+"),
                              ("Paramount Plus", "Paramount+"), ("Claro tv+ streaming", "Claro tv+"), ("Reserva Imovision mensal", "Reserva Imovision")):
            self.assertEqual(um(nome), [servico], nome)
        for nome in ("Claude Max", "iPhone 17 Pro Max", "Spotify Família", "Prime Gaming", "Academia do Beto", "", None):
            self.assertEqual(um(nome), [], nome)
        self.assertEqual(um("Combo Disney+ e HBO Max"), ["Disney+", "HBO Max"])

    def test_um_nome_so_para_o_mesmo_servico(self):
        t = R.limpar_titulo(tit(1, "filme", "Rio Lua", plataforma="Apple TV", onde=onde("Apple TV", "Claro video", "Netflix", alugar=["Apple TV"])))
        self.assertEqual(t["onde"]["assinatura"], ["Apple TV+", "Claro tv+", "Netflix"])
        self.assertEqual((t["onde"]["alugar"], t["plataforma"]), (["Apple TV"], "Apple TV+"), "para alugar, a Apple TV é a loja")
        R.aplicar_detalhes(t, {"onde": onde("Paramount Plus Premium")}, apoio.HOJE)
        self.assertEqual(t["onde"]["assinatura"], ["Paramount+"])

    def test_limpar(self):
        self.assertEqual(ST.limpar_decisoes({"Netflix": True, " Max ": False, "": True, "MUBI": "sim"}), {"Netflix": True, "HBO Max": False})
        self.assertEqual(ST.limpar_decisoes([1]), {})
        self.assertEqual(ST.limpar_nomes(["Netflix", 7, " ", "Netflix"]), ["Netflix"])
        self.assertEqual(ST.limpar_nomes("Netflix"), [])


class Base(SAEM.Base):
    def setUp(self):
        super().setUp()
        self.g = GerenciaFalso()
        self.addCleanup(self.g.fechar)
        S.GERENCIA_FALHA["dito"] = False

    def da_casa(self):
        return ST.da_casa(S.ler()["ajustes"])

    def estado(self):
        return self.pedir("GET", "/api/estado")[1]


class DoGerencia(Base):
    def test_ja_vem_marcados_e_a_pessoa_manda(self):
        self.casa(tit(1, "filme", "Rio Lua", onde=onde("Univer Vídeo", gratis=["Pluto TV"])))
        self.assertFalse(S.gerencia_volta(), "sem o arquivo do GerencIA, nada muda")
        self.assertEqual(self.estado()["streamings"], [*ST.CONHECIDOS, "Pluto TV", "Univer Vídeo"], "os conhecidos do Brasil e os dos títulos da casa")
        self.g.publicar()
        self.g.nomes = ["Netflix Premium", "HBO Max", "Spotify", "Univer Vídeo", 7]
        self.assertTrue(S.gerencia_volta())
        self.assertEqual(self.g.pedidos, [("/api/integracao/assinaturas", "OdisseIA")])
        a = self.estado()["ajustes"]
        self.assertEqual((a["servicos_gerencia"], a["servicos"], self.da_casa()), (["Netflix", "HBO Max", "Univer Vídeo"], {}, ["Netflix", "HBO Max", "Univer Vídeo"]))
        with open(S.DADOS_ARQ, encoding="utf-8") as f:
            self.assertNotIn("Spotify", f.read(), "o que não é streaming nem fica guardado")
        self.assertFalse(S.gerencia_volta(), "a mesma leitura não grava de novo")
        self.pedir("POST", "/api/ajustes", {"servicos": {"Netflix": False, "Prime Video": True, "HBO Max": True}})
        self.assertEqual(S.ler()["ajustes"]["servicos"], {"Netflix": False, "Prime Video": True}, "só o que difere do GerencIA é decisão")
        self.assertEqual(self.da_casa(), ["Prime Video", "HBO Max", "Univer Vídeo"])
        self.g.nomes = ["Netflix Premium", "Disney+"]
        S.gerencia_volta()
        self.assertEqual(self.da_casa(), ["Prime Video", "Disney+"], "a nova entra marcada, a cancelada sai, e a decisão fica")
        self.pedir("POST", "/api/ajustes", {"servicos": {"Netflix": True, "Prime Video": False}})
        self.assertEqual((S.ler()["ajustes"]["servicos"], self.da_casa()), ({}, ["Netflix", "Disney+"]), "voltou ao que o GerencIA diz")
        for torto in ({}, [], {"Netflix": "sim"}, {" ": True}):
            self.assertEqual(self.pedir("POST", "/api/ajustes", {"servicos": torto})[0], 400)

    def test_fechado_vale_a_ultima_leitura(self):
        self.g.publicar()
        self.g.nomes = ["Netflix"]
        S.gerencia_volta()
        for quebra in ({"status": 401}, {"status": 503}, {"status": 200, "corpo": b"<html>"}, {"status": 200, "corpo": b'{"assinaturas": 3}'}, {"status": 200, "corpo": b"[]"}):
            self.g.__dict__.update(quebra)
            with mock.patch.object(S, "log") as log:
                S.GERENCIA_FALHA["dito"] = False
                self.assertEqual((S.gerencia_volta(), S.gerencia_volta()), (False, False), quebra)
                self.assertEqual(log.call_count, 1, "um aviso só no registro")
            self.assertEqual(self.da_casa(), ["Netflix"], quebra)
        self.g.publicar(url="http://127.0.0.1:9", ip_url=self.g.url)
        self.g.__dict__.update(status=200, corpo=None, nomes=["Disney+"])
        self.assertTrue(S.gerencia_volta(), "o segundo endereço vale")
        for sem in ({"assinaturas": None}, {"assinaturas": "http://fora/x"}, {"chave": ""}, {"url": None}):
            self.g.publicar(**sem)
            self.g.pedidos.clear()
            self.assertEqual((S.gerencia_volta(), self.g.pedidos), (False, []), "um GerencIA de antes da 1.203.0, ou um arquivo torto")
        self.assertEqual(self.da_casa(), ["Disney+"])

    def test_os_dados_que_nao_abriram_ficam_como_estao(self):
        self.g.publicar()
        self.g.nomes = ["Netflix"]
        with open(S.DADOS_ARQ, "w", encoding="utf-8") as f:
            f.write("{quebrado")
        self.assertFalse(S.gerencia_volta())
        self.assertEqual(S.entrou_volta(AS_10), 0)

    def test_o_laco_nunca_para(self):
        class Fim(Exception):
            pass
        with mock.patch.object(S.time, "sleep", side_effect=[None, Fim]), mock.patch.object(S, "gerencia_volta", side_effect=ValueError("oi")), \
                mock.patch.object(S, "entrou_volta") as volta, mock.patch.object(S, "log") as log:
            with self.assertRaises(Fim):
                S.laco_streamings()
        self.assertEqual((volta.call_count, log.call_count), (1, 1))


class Entrou(Base):
    """O aviso de um título do Quero ver que entra num streaming da casa."""

    def lista(self, *titulos, **ajustes):
        return self.casa(*titulos, **dict({"ser_aviso": True, "ser_para": [ANA], "quem": True, "servicos": {"Netflix": True, "HBO Max": True}}, **ajustes))

    def entra(self, i, *servicos):
        d = S.ler()
        next(t for t in d["titulos"] if t["id"] == f"t0000d{i:03d}")["onde"] = dict(onde(*servicos), link="")
        S.salvar(d)

    def msgs(self):
        return [(x[1], x[2]) for x in S.AVISOS.enviados]

    def test_uma_vez_por_titulo_e_streaming(self):
        self.lista(tit(1, "filme", "Rio Lua", onde=onde("Netflix")), tit(2, "serie", "Torre"), tit(3, "filme", "Do Beto", quem=[BETO]), tit(4, "filme", "Já visto", situacao="visto"), tit(5, "jogo", "Ilha Azul"))
        self.assertEqual((S.entrou_volta(AS_10), self.msgs()), (0, []), "a primeira leitura não avisa nada")
        for i in (2, 3, 4):
            self.entra(i, "Netflix", "MUBI")
        self.assertEqual(S.entrou_volta(DT.fromisoformat(HOJE + "T09:50:00")), 0, "antes do Horário, só anota")
        self.assertEqual(S.entrou_volta(AS_10), 1)
        self.assertEqual(self.msgs(), [("OdisseIA · 🍿 Dá para ver agora", "Torre: Netflix")], "só o streaming da casa, só o que é da Ana")
        self.entra(2, "Netflix", "HBO Max")
        self.entra(1, "Netflix", "HBO Max")
        self.assertEqual(S.entrou_volta(AS_10 + datetime.timedelta(minutes=30)), 0, "um aviso por dia")
        amanha = AS_10 + datetime.timedelta(days=1)
        self.assertEqual(S.entrou_volta(amanha), 1)
        self.assertEqual(self.msgs()[-1], ("OdisseIA · 🍿 Dá para ver agora: 2 títulos", "Rio Lua: HBO Max\nTorre: HBO Max"))
        self.entra(2)
        S.entrou_volta(amanha)
        self.entra(2, "Netflix")
        self.assertEqual(S.entrou_volta(amanha + datetime.timedelta(days=1)), 0, "saiu e voltou: já avisou uma vez")

    def test_o_que_entra_de_noite_espera_o_dia_seguinte(self):
        self.lista(tit(1, "filme", "Rio Lua"))
        S.entrou_volta(AS_10)
        self.entra(1, "Netflix")
        self.assertEqual(S.entrou_volta(DT.fromisoformat(HOJE + "T23:40:00")), 0)
        self.assertEqual(S.entrou_volta(AS_10 + datetime.timedelta(days=1)), 1)

    def test_o_streaming_que_acabou_de_ser_marcado_so_anota(self):
        self.lista(tit(1, "filme", "Rio Lua", onde=onde("Prime Video")), tit(2, "filme", "Torre"))
        S.entrou_volta(AS_10)
        self.pedir("POST", "/api/ajustes", {"servicos": {"Prime Video": True}})
        self.assertEqual((S.entrou_volta(AS_10), self.msgs()), (0, []), "marcar o Prime não avisa tudo o que já estava lá")
        self.entra(2, "Prime Video")
        self.assertEqual(S.entrou_volta(AS_10), 1)
        self.assertEqual(self.msgs()[0][1], "Torre: Prime Video")

    def test_desligado_ou_sem_ninguem_so_anota(self):
        for ajuste in ({"ser_aviso": False}, {"ser_para": []}, {"servicos": {}}):
            S.AVISOS.enviados.clear()
            self.lista(tit(1, "filme", "Rio Lua"), **ajuste)
            S.entrou_volta(AS_10)
            self.entra(1, "Netflix")
            self.assertEqual(S.entrou_volta(AS_10), 0)
            d = S.ler()
            d["ajustes"].update(ser_aviso=True, ser_para=[ANA], servicos={"Netflix": True, "HBO Max": True})
            S.salvar(d)
            self.assertEqual((S.entrou_volta(AS_10), self.msgs()), (0, []), f"ligar depois não traz o de antes: {ajuste}")
            os.remove(S.ENTROU_ARQ)

    def test_sem_celular_a_fila_fica_e_o_que_saiu_nao_avisa(self):
        self.lista(tit(1, "filme", "Rio Lua"), tit(2, "filme", "Torre"), ser_para=[BETO])
        S.entrou_volta(AS_10)
        self.entra(1, "Netflix")
        self.entra(2, "Netflix")
        self.assertEqual(S.entrou_volta(AS_10), 0, "o Beto não tem celular")
        self.assertEqual(sorted(S.entrou_ler()["fila"]), ["t0000d001", "t0000d002"])
        d = S.ler()
        d["ajustes"]["ser_para"] = [ANA]
        d["titulos"][1]["situacao"] = "visto"
        S.salvar(d)
        with mock.patch.object(S.AVISOS, "pessoas", side_effect=ValueError("sem o Home Assistant")):
            self.assertEqual(S.entrou_volta(AS_10), 0)
        self.assertEqual(S.entrou_volta(AS_10), 1)
        self.assertEqual(self.msgs(), [("OdisseIA · 🍿 Dá para ver agora", "Rio Lua: Netflix")])

    def test_texto_e_memoria_torta(self):
        t = S.entrou_texto([(f"Filme {i}", ["Netflix", "HBO Max"]) for i in range(9)])
        self.assertEqual((t["title"], t["message"].split("\n")[0], t["message"].split("\n")[-1]), ("🍿 Dá para ver agora: 9 títulos", "Filme 0: Netflix e HBO Max", "e mais 3"))
        for torto in ("[]", "{", '{"casa": 3, "vistos": [], "fila": {"t1": 4}}'):
            with open(S.ENTROU_ARQ, "w", encoding="utf-8") as f:
                f.write(torto)
            self.assertEqual(S.entrou_ler(), {"casa": [], "vistos": {}, "fila": {}, "dia": ""})

    def test_pelas_opcoes(self):
        st, r = self.pedir("POST", "/api/ajustes", {"ser_aviso": True, "ser_hora": "20:30", "ser_para": [ANA]})
        self.assertEqual((st, r["ajustes"]["ser_hora"], r["ajustes"]["ser_para"]), (200, "20:30", [ANA]))
        self.assertEqual(len(self.pedir("GET", "/api/novidades/pessoas")[1]["pessoas"]), 2)
        self.assertEqual(self.pedir("POST", "/api/avisos", {"acao": "testar", "qual": "ser"}), (200, {"celulares": 1}))
        self.assertEqual(self.msgs()[-1], ("OdisseIA · 🍿 Dá para ver agora", "Filme de exemplo: Netflix"))
        with mock.patch.object(S.AVISOS, "enviar", return_value=0):
            self.assertIn("não aceitou", self.pedir("POST", "/api/avisos", {"acao": "testar", "qual": "ser"})[1]["erro"])


class Ferramentas(Base):
    def usa(self, nome, **a):
        return S.usar_ferramenta({"nome": nome, "argumentos": a})["texto"]

    def test_as_mesmas_coisas_pelo_correria(self):
        self.casa(tit(1, "filme", "Rio Lua", onde=onde("Netflix", "MUBI")), tit(2, "filme", "Torre", onde=onde("HBO Max", alugar=["Netflix"])), tit(3, "serie", "Mar Alto", onde=onde(gratis=["Pluto TV"])),
                  tit(4, "jogo", "Ilha Azul"), tit(5, "livro", "O Farol"))
        self.assertIn("Torre", self.usa("sugerir", quantos=10), "sem nenhum marcado, tudo como antes")
        with self.assertRaisesRegex(F.ErroFerramenta, "Nenhum streaming da casa marcado"):
            self.usa("buscar", da_para_ver_agora=True)
        self.assertNotIn("Nos streamings da casa", self.usa("ver", titulo="Torre"))
        self.assertIn("Prime Video marcado nos streamings da casa; Netflix marcado", self.usa("mudar_opcoes", marcar_streamings=["amazon prime video", "netflix"]))
        op = json.loads(self.usa("opcoes"))
        self.assertEqual((op["streamings_da_casa"], op["streamings_do_gerencia"], op["avisar_quando_entra"]), (["Netflix", "Prime Video"], [], False))
        txt = self.usa("sugerir", quantos=10)
        self.assertEqual([n for n in ("Rio Lua", "Torre", "Mar Alto", "Ilha Azul", "O Farol") if n in txt], ["Rio Lua", "Ilha Azul", "O Farol"], "o jogo e o livro não têm streaming: continuam")
        self.assertIn("Torre", self.usa("sugerir", servico="max"), "pedindo um serviço, vale ele")
        self.assertIn("só nos streamings da casa (Netflix, Prime Video)", self.usa("sugerir", tipo="serie"))
        txt = self.usa("buscar", da_para_ver_agora=True)
        self.assertTrue(txt.startswith("1 títulos:") and "assinatura: Netflix, MUBI" in txt, txt)
        self.assertIn("Nos streamings da casa: Netflix.", self.usa("ver", titulo="Rio Lua"))
        self.assertIn("Nos streamings da casa: em nenhum.", self.usa("ver", titulo="Torre"))
        self.assertIn("desmarcado", self.usa("mudar_opcoes", desmarcar_streamings=["prime"], avisar_quando_entra=True))
        self.assertEqual((self.da_casa(), S.ler()["ajustes"]["ser_aviso"]), (["Netflix"], True))
        with self.assertRaisesRegex(F.ErroFerramenta, "Não conheço o streaming «Rádio Lua». Os que dá para marcar: Netflix, "):
            self.usa("mudar_opcoes", marcar_streamings=["Rádio Lua"])


if __name__ == "__main__":
    unittest.main()
