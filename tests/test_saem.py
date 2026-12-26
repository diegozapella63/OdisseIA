"""OdisseIA 0.85.0 (as ideias OD-R42, OD-R43 e OD-R03, aprovadas pelo dono em 25/12): a estreia dos filmes junto dos episódios e dos
jogos (a data do Brasil, o sensor, as ferramentas), o aviso no celular no dia em que sai algo da lista (um por dia, cada pessoa com o
que é dela) e o tempo no sugerir. Tudo inventado (Ana e Beto); o hoje é 24/11/2026."""
import datetime
import json
import os
import unittest
from datetime import datetime as DT
from unittest import mock

from tests import apoio
from tests.apoio import S

import tmdb as TM

R, F = S.R, S.ferramentas if hasattr(S, "ferramentas") else __import__("ferramentas")
HOJE, ANA, BETO = apoio.HOJE[:10], "person.ana", "person.beto"
HD = datetime.date.fromisoformat(HOJE)


def tit(i, tipo, nome, **mais):
    return dict({"id": f"t0000d{i:03d}", "tipo": tipo, "nome": nome, "situacao": "quero", "quem": []}, **mais)


def serie(i, nome, proximo=None, ultimo=None, **mais):
    e = lambda d, n, m=0: dict({"data": d, "temp": 1, "ep": n, "nome": ""}, **({"min": m} if m else {}))
    return tit(i, "serie", nome, temporadas=[{"n": 1, "episodios": 8}], proximo=proximo and e(proximo, 6), ultimo=ultimo and e(ultimo, 5), **mais)


class Base(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        S.AVISOS.enviados.clear()
        if os.path.exists(S.SAI_ARQ):
            os.remove(S.SAI_ARQ)

    def casa(self, *titulos, **ajustes):
        d = S.ler()
        d["titulos"] = list(titulos)
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["ajustes"].update(ajustes)
        S.salvar(d)
        return S.ler()

    def pedir(self, metodo, rota, corpo=None, cab=None):
        return apoio.pedir(self.base, metodo, rota, corpo, cab)


class Estreia(Base):
    def test_a_data_do_brasil(self):
        def x(*paises, main="2026-01-01"):
            return {"release_date": main, "release_dates": {"results": [{"iso_3166_1": p, "release_dates": [{"type": t, "release_date": d + "T00:00:00.000Z"} for t, d in ds]} for p, ds in paises]}}
        us = ("US", [(3, "2026-10-01")])
        self.assertEqual(TM.estreia(x(us, ("BR", [(4, "2026-12-01"), (3, "2026-11-20"), (2, "2026-11-10"), (1, "2026-09-01")]))), "2026-11-10", "nos cinemas, a primeira; a pré-estreia não conta")
        self.assertEqual(TM.estreia(x(("BR", [(6, "2027-01-05"), (4, "2026-12-01"), (5, "2026-11-01")]))), "2026-12-01", "sem cinema, no streaming")
        self.assertEqual(TM.estreia(x(us)), "2026-01-01", "sem o Brasil, a principal")
        for torto in ({}, {"release_date": None, "release_dates": 7}, {"release_date": "logo", "release_dates": {"results": [None, {"iso_3166_1": "BR", "release_dates": None}]}}):
            self.assertEqual(TM.estreia(torto), "")

    def test_o_filme_guarda_a_data_e_ela_acompanha_a_fonte(self):
        t = S.adicionar({"tipo": "filme", "tmdb": 106, "situacao": "quero"}, ANA)["titulo"]
        self.assertEqual((t["data"], t["ano"]), ("2027-06-01", 2027))
        self.assertNotIn("data", {k: v for k, v in R.limpar_titulo(serie(1, "Mar Alto")).items() if v})
        R.aplicar_detalhes(t, {"data": ""}, apoio.HOJE)
        self.assertEqual(t["data"], "", "adiado, sem data nova: a antiga sai")
        self.assertEqual(R.limpar_titulo(tit(1, "filme", "Rio Lua", data="amanhã"))["data"], "")

    def test_o_laco_olha_todo_dia_o_que_vai_estrear(self):
        agora = DT.fromisoformat(HOJE + "T12:00:00")
        t = dict(R.limpar_titulo(tit(1, "filme", "Rio Lua")), tmdb=101, tmdb_em="2026-11-23T10:00:00")
        self.assertTrue(S.precisa_atualizar(dict(t, data="2027-01-01"), agora))
        self.assertTrue(S.precisa_atualizar(dict(t, data=""), agora))
        self.assertFalse(S.precisa_atualizar(dict(t, data="2020-01-01"), agora), "já estreou: de semana em semana")
        self.assertFalse(S.precisa_atualizar(dict(t, data="2027-01-01", situacao="visto"), agora))

    def test_o_que_sai_hoje_no_sensor_e_nas_ferramentas(self):
        d = self.casa(serie(1, "Mar Alto", ultimo=HOJE, proximo="2026-12-01"), serie(2, "Vento Sul", proximo="2026-11-27"), tit(3, "filme", "Rio Lua", data=HOJE),
                      tit(4, "jogo", "Ilha Azul", data=HOJE), tit(5, "filme", "Vale Cinza", data="2026-12-10"), tit(6, "filme", "Velho", data=HOJE, situacao="visto"), tit(7, "filme", "Antigo", data="2001-01-01"))
        self.assertEqual([(x, t["nome"]) for x, t in R.saem(d, HOJE, "2026-12-31")], [(HOJE, "Mar Alto"), (HOJE, "Rio Lua"), (HOJE, "Ilha Azul"), ("2026-11-27", "Vento Sul"), ("2026-12-10", "Vale Cinza")])
        s = S.estados_sensores(d, HD)[S.SENSOR_SAI_HOJE]
        self.assertEqual(s["state"], 3)
        self.assertEqual(s["attributes"]["itens"], [{"titulo": "Mar Alto", "episodio": "T1 E5", "tipo": "serie"}, {"titulo": "Rio Lua", "episodio": None, "tipo": "filme"}, {"titulo": "Ilha Azul", "episodio": None, "tipo": "jogo"}])
        r = json.loads(F.chamar("agora", {}, d, [], None, None, HOJE + "T20:00:00")[0])
        self.assertEqual([(x["texto"], x["detalhe"]) for x in r["linhas"][:3]], [("Mar Alto", "sai hoje: T1 E5"), ("Rio Lua", "sai hoje"), ("Ilha Azul", "sai hoje")])
        txt = F.chamar("resumo", {}, d, [], None, None, HOJE + "T20:00:00")[0]
        self.assertIn("Filmes que estreiam nos próximos 30 dias:\n- 24/11/2026: Rio Lua\n- 10/12/2026: Vale Cinza", txt)
        self.assertIn("- 24/11/2026: Mar Alto T1 E5\n- 27/11/2026: Vento Sul T1 E6", txt)
        self.assertIn("Sai em 10/12/2026.", F.chamar("ver", {"titulo": "Vale Cinza"}, d, [], None, None, HOJE + "T20:00:00")[0])
        so = self.casa(tit(3, "filme", "Rio Lua", data=HOJE), tipos={"filme": True, "serie": False, "jogo": False, "livro": False})
        self.assertNotIn(S.SENSOR_SAI_HOJE, S.sensores_fora(so), "só com os filmes, o sensor continua")
        self.assertEqual(S.estados_sensores(so, HD)[S.SENSOR_SAI_HOJE]["state"], 1)

    def test_o_agora_manda_mais_de_oito(self):
        """0.87.6: eram 8, e um quadro do CorrerIA dizia que não havia nada do que ficou de fora."""
        d = self.casa(*[tit(k, "filme", f"Filme {k}", data=HOJE) for k in range(1, 46)])
        r = json.loads(F.chamar("agora", {}, d, [], None, None, HOJE + "T20:00:00")[0])
        self.assertEqual((len(r["linhas"]), r["total"]), (40, 45))

    def test_sugerir_com_o_tempo(self):
        d = self.casa(tit(1, "filme", "Curto", duracao=80), tit(2, "filme", "Comprido", duracao=190), tit(3, "filme", "Sem saber"), tit(4, "filme", "Vai Estrear", duracao=80, data="2026-12-10"),
                      serie(5, "Meia Hora", ultimo="2026-11-01"), tit(6, "jogo", "Ilha Azul"))
        S_ = lambda **a: F.chamar("sugerir", dict({"quantos": 10}, **a), d, [], None, None, HOJE + "T20:00:00")[0]
        nomes = lambda txt: [x for x in ("Curto", "Comprido", "Sem saber", "Vai Estrear", "Meia Hora", "Ilha Azul") if x in txt]
        self.assertEqual(nomes(S_()), ["Curto", "Comprido", "Sem saber", "Meia Hora", "Ilha Azul"], "o que não estreou não entra")
        self.assertEqual(nomes(S_(minutos=90)), ["Curto", "Meia Hora"])
        self.assertEqual(nomes(S_(minutos=45)), [])
        d["titulos"][4]["ultimo"]["min"] = 45
        self.assertEqual(nomes(S_(minutos=45)), ["Meia Hora"])

    def test_quanto_dura_o_episodio(self):
        self.assertEqual(TM._ep({"season_number": 1, "episode_number": 2, "air_date": HOJE, "name": "Oi", "runtime": 45})["min"], 45)
        for m in (None, 0, "45", 9999):
            self.assertNotIn("min", TM._ep({"season_number": 1, "episode_number": 2, "air_date": HOJE, "name": "Oi", "runtime": m}))
        self.assertEqual(R._ep({"data": HOJE, "temp": 1, "ep": 2, "min": 45})["min"], 45)


class Aviso(Base):
    AS_10 = DT.fromisoformat(HOJE + "T10:00:00")

    def lista(self, **ajustes):
        return self.casa(serie(1, "Torre", proximo=HOJE, quem=[ANA]), tit(2, "filme", "Rio Lua", data=HOJE), tit(3, "jogo", "Ilha Azul", data=HOJE, quem=[BETO]),
                         **dict({"sai_aviso": True, "sai_para": [ANA, BETO], "quem": True}, **ajustes))

    def test_desligado_de_inicio(self):
        a = self.pedir("GET", "/api/estado")[1]["ajustes"]
        self.assertEqual((a["sai_aviso"], a["sai_hora"], a["sai_para"]), (False, "10:00", []))
        self.lista(sai_aviso=False)
        self.assertEqual((S.sai_volta(self.AS_10), S.AVISOS.enviados), (0, []))

    def test_um_por_dia_com_o_que_e_de_cada_pessoa(self):
        self.lista()
        self.assertEqual(S.sai_volta(DT.fromisoformat(HOJE + "T09:59:00")), 0, "antes do horário")
        with mock.patch.dict(os.environ, {"ODISSEIA_HOST": "a1b2c3d4-odisseia"}):
            self.assertEqual(S.sai_volta(self.AS_10), 1)
        alvo, titulo, msg, dados = S.AVISOS.enviados[0]
        self.assertEqual((alvo, titulo, msg), ("mobile_app_celular_da_ana", "OdisseIA · 🎬 Saem hoje 2 títulos", "Torre: T1 E6\nRio Lua: estreia do filme"), "o jogo é só do Beto, sem celular")
        self.assertEqual((dados["url"], dados["tag"]), ("/app/a1b2c3d4_odisseia/", "odisseia-sai"))
        self.assertEqual((S.sai_volta(self.AS_10), len(S.AVISOS.enviados)), (0, 1), "um por dia")
        self.assertEqual(S.sai_volta(self.AS_10 + datetime.timedelta(days=1)), 0, "amanhã não sai nada")

    def test_sem_marcar_quem_ve_todos_recebem_tudo(self):
        self.lista(quem=False, sai_para=[ANA])
        S.sai_volta(self.AS_10)
        self.assertEqual(S.AVISOS.enviados[0][2], "Torre: T1 E6\nRio Lua: estreia do filme\nIlha Azul: lançamento do jogo")

    def test_nenhum_celular_recebeu_tenta_de_novo(self):
        self.lista(sai_para=[BETO])
        self.assertEqual((S.sai_volta(self.AS_10), S.sai_dia()), (0, ""))
        self.lista()
        with mock.patch.object(S.AVISOS, "pessoas", side_effect=ValueError("sem o Home Assistant")):
            self.assertEqual((S.sai_volta(self.AS_10), S.sai_dia()), (0, ""))
        self.assertEqual((S.sai_volta(self.AS_10), S.sai_dia()), (1, HOJE))

    def test_muitos_no_mesmo_dia(self):
        self.casa(*[tit(i, "filme", f"Filme {i}", data=HOJE) for i in range(1, 10)], sai_aviso=True, sai_para=[ANA])
        S.sai_volta(self.AS_10)
        self.assertEqual(S.AVISOS.enviados[0][2].split("\n")[-1], "e mais 3")
        self.assertEqual(S.sai_texto([("Rio Lua", "filme", "")]), {"title": "🎬 Sai hoje", "message": "Rio Lua: estreia do filme"})

    def test_pela_tela_e_pelas_ferramentas(self):
        st, r = self.pedir("POST", "/api/ajustes", {"sai_aviso": True, "sai_hora": "18:30", "sai_para": [ANA]})
        self.assertEqual((st, r["ajustes"]["sai_hora"], r["ajustes"]["sai_para"]), (200, "18:30", [ANA]))
        self.assertEqual(self.pedir("POST", "/api/ajustes", {"sai_hora": "18:10"})[0], 400)
        self.assertEqual(len(self.pedir("GET", "/api/novidades/pessoas")[1]["pessoas"]), 2)
        self.assertEqual(self.pedir("POST", "/api/avisos", {"acao": "testar"}), (200, {"celulares": 1}))
        self.assertEqual(S.AVISOS.enviados[-1][1:3], ("OdisseIA · 🎬 Saem hoje 2 títulos", "Série de exemplo: T1 E2\nFilme de exemplo: estreia do filme"))
        self.assertIn("Nenhum celular", self.pedir("POST", "/api/avisos", {"acao": "testar"}, cab={"X-Remote-User-Id": "u-beto"})[1]["erro"])
        self.assertIn("não está ligada a uma pessoa", self.pedir("POST", "/api/avisos", {"acao": "testar"}, cab={"X-Remote-User-Id": "u-ninguem"})[1]["erro"])
        self.assertEqual(self.pedir("POST", "/api/avisos", {"acao": "x"})[0], 400)
        with mock.patch.object(S.AVISOS, "enviar", return_value=0):
            self.assertIn("não aceitou", self.pedir("POST", "/api/avisos", {"acao": "testar"})[1]["erro"])


if __name__ == "__main__":
    unittest.main()
