"""0.63.0 (a revisão _revisao/sensores.md; o dono: «pode seguir em todas sim»): o sensor.odisseia_sai_hoje (SE-OD1), o
binary_sensor.odisseia_promocao (SE-OD2) e a volta dos sensores depois de o Home Assistant reiniciar (SE-VA2: o
rodada_sensores). Títulos inventados."""
import io
import json
import os
import unittest
import urllib.error
from datetime import date
from unittest import mock

from tests import apoio
from tests.apoio import S

HOJE = date(2026, 11, 24)


class Base(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.addCleanup(S._sensores.update, sig=None, em=0.0, tirados=set(), pub=set(), visto=0.0)
        S._sensores.update(sig=None, em=0.0, tirados=set(), pub=set(), visto=0.0)

    def casa(self, *titulos, **ajustes):
        d = S.ler()
        d["titulos"] = [S.R.limpar_titulo(t) for t in titulos]
        d["ajustes"].update(ajustes)
        S.salvar(d)
        return S.ler()


class SaiHoje(Base):
    def test_os_episodios_e_os_jogos_de_hoje(self):
        d = self.casa(
            {"id": "t00000001", "tipo": "serie", "nome": "Mar de Estrelas", "situacao": "quero", "temp": 1, "ep": 3,
             "temporadas": [{"n": 1, "episodios": 8}], "proximo": {"data": "2026-11-24", "temp": 1, "ep": 5}},
            {"id": "t00000002", "tipo": "serie", "nome": "Vale Quieto", "situacao": "visto", "temp": 1, "ep": 6,
             "temporadas": [{"n": 1, "episodios": 6}], "proximo": {"data": "2026-11-24", "temp": 2, "ep": 1}},
            {"id": "t00000003", "tipo": "serie", "nome": "Rio Lento", "situacao": "quero", "temp": 1, "ep": 1,
             "temporadas": [{"n": 1, "episodios": 8}], "proximo": {"data": "2026-11-25", "temp": 1, "ep": 2}},
            {"id": "t00000004", "tipo": "jogo", "nome": "Corrida no Vale", "situacao": "quero", "data": "2026-11-24"},
            {"id": "t00000005", "tipo": "jogo", "nome": "Ilha Antiga", "situacao": "visto", "data": "2026-11-24"},
            {"id": "t00000006", "tipo": "jogo", "nome": "Torre Alta", "situacao": "quero", "data": "2026-12-01"})
        s = S.estados_sensores(d, HOJE)[S.SENSOR_SAI_HOJE]
        self.assertEqual(s["state"], 3)
        self.assertEqual(s["attributes"]["itens"], [
            {"titulo": "Mar de Estrelas", "episodio": "T1 E5", "tipo": "serie"},
            {"titulo": "Vale Quieto", "episodio": "T2 E1", "tipo": "serie"},
            {"titulo": "Corrida no Vale", "episodio": None, "tipo": "jogo"}], "a série em Visto entra; o jogo jogado, não")
        a = s["attributes"]
        self.assertEqual((a["friendly_name"], a["unit_of_measurement"], a["state_class"], a["icon"]),
                         ("OdisseIA: sai hoje", "itens", "measurement", "mdi:calendar-star"))

    def test_nada_sai_hoje(self):
        d = self.casa({"id": "t00000004", "tipo": "jogo", "nome": "Corrida no Vale", "situacao": "quero", "data": "2026-11-30"})
        s = S.estados_sensores(d, HOJE)[S.SENSOR_SAI_HOJE]
        self.assertEqual((s["state"], s["attributes"]["itens"], s["attributes"]["icon"]), (0, [], "mdi:calendar-blank"))

    def test_so_com_as_series_os_filmes_ou_os_jogos(self):
        d = self.casa()
        d["ajustes"]["tipos"].update(serie=False, jogo=True)
        self.assertIn(S.SENSOR_SAI_HOJE, S.estados_sensores(d, HOJE))
        d["ajustes"]["tipos"].update(serie=False, jogo=False, filme=True)
        self.assertIn(S.SENSOR_SAI_HOJE, S.estados_sensores(d, HOJE), "0.85.0: a estreia dos filmes conta também")
        d["ajustes"]["tipos"].update(filme=False, livro=True)
        self.assertNotIn(S.SENSOR_SAI_HOJE, S.estados_sensores(d, HOJE))
        self.assertIn(S.SENSOR_SAI_HOJE, S.sensores_fora(d))


class Promocao(Base):
    def precos(self, jogos):
        with open(S.PRECOS_ARQ, "w", encoding="utf-8") as f:
            json.dump({"jogos": jogos}, f)
        self.addCleanup(lambda: os.path.exists(S.PRECOS_ARQ) and os.remove(S.PRECOS_ARQ))

    def test_os_jogos_em_promocao_o_maior_desconto_primeiro(self):
        d = self.casa({"id": "t00000004", "tipo": "jogo", "nome": "Corrida no Vale", "situacao": "quero"},
                      {"id": "t00000005", "tipo": "jogo", "nome": "Torre Alta", "situacao": "quero"},
                      {"id": "t00000006", "tipo": "jogo", "nome": "Ilha Antiga", "situacao": "quero"}, precos=True)
        self.precos({
            "t00000004": {"atual": {"valor": 19.9, "moeda": "BRL", "loja": "Loja Azul", "corte": 50}, "menor": {"valor": 19.9, "moeda": "BRL"}},
            "t00000005": {"atual": {"valor": 9.9, "moeda": "BRL", "loja": "Loja Verde", "corte": 80}, "menor": {"valor": 9.5, "moeda": "BRL"}},
            "t00000006": {"atual": {"valor": 50.0, "moeda": "BRL", "loja": "Loja Azul", "corte": 10}, "menor": {"valor": 20.0, "moeda": "BRL"}}})
        s = S.estados_sensores(d, HOJE)[S.SENSOR_PROMOCAO]
        self.assertEqual((s["state"], s["attributes"]["quantidade"], s["attributes"]["icon"]), ("on", 2, "mdi:sale"))
        self.assertEqual(s["attributes"]["itens"], [
            {"nome": "Torre Alta", "loja": "Loja Verde", "preco": 9.9, "moeda": "BRL", "desconto": 80},
            {"nome": "Corrida no Vale", "loja": "Loja Azul", "preco": 19.9, "moeda": "BRL", "desconto": 50}], "a Ilha Antiga está longe do menor de todos")
        self.assertEqual(s["attributes"]["friendly_name"], "OdisseIA: jogo em promoção")

    def test_sem_promocao_fica_desligado(self):
        d = self.casa({"id": "t00000004", "tipo": "jogo", "nome": "Corrida no Vale", "situacao": "quero"}, precos=True)
        s = S.estados_sensores(d, HOJE)[S.SENSOR_PROMOCAO]
        self.assertEqual((s["state"], s["attributes"]["quantidade"], s["attributes"]["itens"], s["attributes"]["icon"]),
                         ("off", 0, [], "mdi:tag-outline"))

    def test_so_com_o_menor_preco_e_os_jogos(self):
        d = self.casa()
        self.assertNotIn(S.SENSOR_PROMOCAO, S.estados_sensores(d, HOJE))
        d["ajustes"]["precos"] = True
        self.assertIn(S.SENSOR_PROMOCAO, S.estados_sensores(d, HOJE))
        d["ajustes"]["tipos"]["jogo"] = False
        self.assertIn(S.SENSOR_PROMOCAO, S.sensores_fora(d))

    def test_ligar_o_menor_preco_publica_de_novo(self):
        self.casa(sensores=True)
        corridas = []
        with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: corridas.append((target, k.get("kwargs"))))):
            S.mudar_ajustes({"precos": True})
        self.assertIn((S.publicar_sensores, {"forcar": True}), corridas)


class Volta(Base):
    """SE-VA2: o Home Assistant que reiniciou esquece os sensores; o laço confere a cada 5 minutos."""

    def roda(self, agora, get=None):
        enviados = []
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_post", lambda c, corpo, timeout=0: enviados.append(c)), \
                mock.patch.object(S, "ha_get", side_effect=get) as g, mock.patch.object(S.urllib.request, "urlopen", lambda req, timeout=0: io.BytesIO(b"")):
            S.rodada_sensores(agora=agora)
        return enviados, g

    def test_um_sumido_manda_todos_de_novo(self):
        self.casa(sensores=True)
        enviados, g = self.roda(1000.0)
        self.assertEqual(len(enviados), 6, "a primeira volta manda todos")
        self.assertEqual(g.call_count, 0, "ainda nenhum mandado: nada a conferir")
        enviados, g = self.roda(1100.0, get=urllib.error.HTTPError("u", 404, "Not Found", None, io.BytesIO(b"")))
        self.assertEqual((len(enviados), g.call_count), (0, 0), "antes dos 5 minutos: nem pergunta")
        enviados, g = self.roda(1400.0, get=urllib.error.HTTPError("u", 404, "Not Found", None, io.BytesIO(b"")))
        self.assertEqual(g.call_args[0][0], "/states/sensor.odisseia_concluidos_no_mes", "o primeiro em ordem alfabética")
        self.assertEqual(len(enviados), 6, "sumiu: manda todos de novo na hora")

    def test_o_que_existe_ou_fora_do_ar_nao_manda(self):
        self.casa(sensores=True)
        self.roda(1000.0)
        enviados, g = self.roda(1400.0, get=lambda c: {"state": "1"})
        self.assertEqual((len(enviados), g.call_count), (0, 1), "está lá: nada muda")
        enviados, g = self.roda(1800.0, get=urllib.error.URLError("fora"))
        self.assertEqual((len(enviados), g.call_count), (0, 1), "fora do ar: a volta seguinte vê")
        enviados, g = self.roda(2200.0, get=urllib.error.HTTPError("u", 500, "Erro", None, io.BytesIO(b"")))
        self.assertEqual(len(enviados), 0, "outro erro não é sumido")

    def test_sem_home_assistant_nao_pergunta(self):
        with mock.patch.object(S, "ha_get") as g:
            S.rodada_sensores(agora=1000.0)
        self.assertEqual(g.call_count, 0)

    def test_tirar_esquece_os_mandados(self):
        self.casa(sensores=True)
        self.roda(1000.0)
        self.assertTrue(S._sensores["pub"])
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S.urllib.request, "urlopen", lambda req, timeout=0: io.BytesIO(b"")):
            S.remover_sensores()
        self.assertEqual(S._sensores["pub"], set())

    def test_o_laco_chama_a_rodada(self):
        class Parar(BaseException):
            pass
        with mock.patch.object(S.time, "sleep", side_effect=[None, None, Parar()]), \
                mock.patch.object(S, "rodada_sensores", side_effect=[RuntimeError("falhou"), None]) as r, mock.patch.object(S, "log"):
            with self.assertRaises(Parar):
                S.laco_sensores()
        self.assertEqual(r.call_count, 2, "o erro de uma volta não para o laço")


if __name__ == "__main__":
    unittest.main()
