"""OdisseIA 0.86.0 (as ideias OD-R44 e OD-R46, aprovadas pelo dono em 25/12): o que sai nos próximos 30 dias, para a agenda da casa (o
share/odisseia/integracao.json que a CronologIA lê), e o «Cada um no seu»: cada pessoa de Quem com o episódio em que parou. Tudo
inventado (Ana e Beto); o hoje é 24/11/2026."""
import json
import os
import unittest
from unittest import mock

from tests import apoio, test_saem as SA
from tests.apoio import S

R, F, HOJE, ANA, BETO = SA.R, SA.F, SA.HOJE, SA.ANA, SA.BETO


def mar(**mais):  # uma temporada de 8, com 5 no ar
    return SA.serie(1, "Mar Alto", "2026-12-01", "2026-11-17", **dict({"quem": [ANA, BETO], "temp": 1, "ep": 3}, **mais))


def em(n):
    return {"temp": 1 if n else 0, "ep": n}


class Regras(unittest.TestCase):
    def t(self, **mais):
        return R.limpar_titulo(mar(**mais))

    def muda(self, t, **campos):
        return R.mudar(t, campos, {ANA, BETO, "person.davi"}, apoio.HOJE)

    def test_cada_um_comeca_onde_a_casa_parou(self):
        t = self.t()
        self.assertNotIn("cada", t, "desligado de início")
        self.assertEqual((R.cada_um(t), R.onde_parou(t, ANA)), ([], (1, 3)))
        self.muda(t, cada=True)
        self.assertEqual(t["cada"], {ANA: em(3), BETO: em(3)})
        self.muda(t, temp=1, ep=5, pessoa=ANA)
        self.assertEqual([R.onde_parou(t, p) for p in (ANA, BETO, None, "person.davi")], [(1, 5), (1, 3), (1, 5), (1, 5)], "a casa: quem está mais à frente")
        self.assertEqual((R.faltam(R.vista(t, ANA)), R.faltam(R.vista(t, BETO)), R.seguinte(R.vista(t, BETO))), (0, 2, (1, 4)))
        self.muda(t, cada=True)
        self.assertEqual(t["cada"], {ANA: em(5), BETO: em(3)}, "ligar de novo não apaga")
        self.muda(t, temp=0, pessoa=ANA)
        self.assertEqual((t["temp"], t["ep"], t["cada"][ANA]), (1, 3, em(0)))
        self.muda(t, ep=4)
        self.assertEqual(t["cada"], {ANA: em(4), BETO: em(4)}, "sem dizer de quem: o de todos")
        self.assertEqual(R.limpar_titulo(json.loads(json.dumps(t)))["cada"], t["cada"])
        d = {"ajustes": {"quem": False}}
        self.assertEqual((R.cada_um(t), R.cada_um(t, d)), ([ANA, BETO], []), "sem o Marcar quem vê, não vale")
        self.muda(t, cada=False)
        self.assertEqual(("cada" in t, t["temp"], t["ep"]), (False, 1, 4))

    def test_quem_entra_e_quem_sai(self):
        t = self.muda(self.muda(self.t(), cada=True), temp=1, ep=5, pessoa=ANA)
        self.muda(t, quem_tira=[ANA])
        self.assertEqual((R.cada_um(t), R.onde_parou(t, BETO)), ([], (1, 3)), "uma pessoa só: o Parou em é o dela")
        self.muda(t, ep=4)
        self.muda(t, quem_poe=[ANA])
        self.assertEqual([R.onde_parou(t, p) for p in (ANA, BETO)], [(1, 5), (1, 4)], "quem volta segue de onde parou")
        self.muda(t, quem_poe=["person.davi"])
        self.assertEqual((R.onde_parou(t, "person.davi"), t["ep"]), ((0, 0), 5), "quem chega começa do início")
        self.muda(t, quem=[])
        self.assertEqual((t["temp"], t["ep"]), (1, 5))
        t["cada"] = {ANA: em(5)}
        self.muda(t, quem=[BETO, "person.davi"])
        self.assertEqual([R.onde_parou(t, p) for p in t["quem"]], [(1, 5), (1, 5)], "ninguém de antes: de onde a casa parou")

    def test_o_que_nao_vale(self):
        t = self.t(quem=[ANA])
        for campos in ({"cada": True}, {"temp": 1, "ep": 2, "pessoa": ANA}, {"temp": 1, "ep": 9}):
            with self.assertRaises(R.ErroRegra):
                self.muda(t, **campos)
        with self.assertRaises(R.ErroRegra):
            self.muda(R.limpar_titulo(SA.tit(2, "filme", "Rio Lua", quem=[ANA, BETO])), cada=True)
        torto = R.limpar_titulo(mar(cada={ANA: {"temp": 1}, BETO: 7, "beto": em(2), "person.davi": em(2)}))
        self.assertEqual(torto["cada"], {ANA: em(0), BETO: em(0), "person.davi": em(2)})
        self.assertNotIn("cada", R.limpar_titulo(mar(cada=[1])))

    def test_o_proximo_de_cada_um_e_o_fim(self):
        t = self.muda(dict(self.t(fim=True), proximo=None), cada=True)
        R.proximo_ep(t, apoio.HOJE, ANA)
        R.proximo_ep(t, apoio.HOJE, ANA)
        self.assertEqual((t["cada"], t["situacao"]), ({ANA: em(5), BETO: em(3)}, "quero"), "o fim de uma pessoa não é o da casa")
        with self.assertRaises(R.ErroRegra):
            R.proximo_ep(t, apoio.HOJE, ANA)
        R.proximo_ep(t, apoio.HOJE, BETO)
        R.proximo_ep(t, apoio.HOJE, BETO)
        self.assertEqual((t["situacao"], t["visto_em"]), ("visto", HOJE), "todos chegaram")
        t = self.muda(self.t(), cada=True)
        self.muda(t, situacao="visto")
        self.assertEqual(t["cada"], {ANA: em(5), BETO: em(5)})

    def test_escrito_a_mao_com_menos_episodios(self):
        t = dict(self.t(), cada={ANA: em(7), BETO: em(2)}, ep=7)
        d = {"titulos": [t], "ajustes": {"tipos": {"serie": True}}, "categorias": {"serie": []}}
        R.escrever(d, {"id": t["id"], "nome": "Mar Alto", "temporadas": 1, "episodios": 4}, [], apoio.HOJE)
        self.assertEqual((t["cada"], t["temp"], t["ep"]), ({ANA: em(0), BETO: em(2)}, 1, 2))


class Casa(SA.Base):
    def titulo(self):
        return S.ler()["titulos"][0]

    def vistos(self):
        return sum((S.prog_ler()["dias"].get(HOJE) or {}).get("ep", {}).values())

    def test_o_toque_o_desfazer_e_o_andamento(self):
        self.casa(mar(), quem=True)
        tid = self.titulo()["id"]
        antes = self.vistos()
        r = S.mudar_titulo({"acao": "mudar", "id": tid, "campos": {"cada": True}})
        self.assertNotIn("cada", r["antes"])
        S.mudar_titulo({"acao": "proximo", "id": tid, "ep": [1, 4], "pessoa": ANA})
        r = S.mudar_titulo({"acao": "proximo", "id": tid, "ep": [1, 4], "pessoa": ANA})
        self.assertIsNone(r["antes"], "o segundo toque de um toque duplo não anda")
        r = S.mudar_titulo({"acao": "proximo", "id": tid, "ep": [1, 4], "pessoa": BETO})
        self.assertEqual((self.titulo()["cada"], r["antes"]["cada"][BETO]), ({ANA: em(4), BETO: em(4)}, em(3)))
        self.assertEqual(self.vistos() - antes, 1, "o episódio que a casa viu conta uma vez")
        S.mudar_titulo({"acao": "desfazer", "id": tid, "antes": r["antes"]})
        self.assertEqual((self.titulo()["cada"], self.titulo()["ep"]), ({ANA: em(4), BETO: em(3)}, 4))
        for campos in ({"quem_tira": [ANA]}, {"quem_poe": [ANA]}):
            S.mudar_titulo({"acao": "mudar", "id": tid, "campos": campos})
        self.assertEqual((self.titulo()["ep"], self.vistos() - antes), (4, 1), "entrar e sair de Quem não é ver episódio")
        S.mudar_titulo({"acao": "desfazer", "id": tid, "antes": {"temp": 1, "ep": 3}})
        self.assertEqual(("cada" in self.titulo(), self.titulo()["ep"]), (False, 3))

    def chama(self, nome, pessoa=None, **a):
        d = S.ler()
        texto, gravou = F.chamar(nome, a, d, S.pessoas(), pessoa=pessoa, agora=apoio.HOJE)
        if gravou:
            S.salvar(d)
        return texto

    def test_as_ferramentas(self):
        self.casa(mar(), quem=True)
        with self.assertRaises(F.ErroFerramenta):
            self.chama("proximo_episodio", titulo="Mar Alto", de_quem="Beto")
        self.assertIn("Ana parou em T1 E3 (faltam 2), Beto parou em T1 E3 (faltam 2)", self.chama("marcar", titulo="Mar Alto", cada_um=True))
        self.assertIn("T1 E4 visto por Ana.", self.chama("proximo_episodio", ANA, titulo="Mar Alto"))
        self.assertIn("T1 E4 visto por Beto.", self.chama("proximo_episodio", ANA, titulo="Mar Alto", de_quem="Beto"))
        self.assertIn("Ana parou em T1 E4 (faltam 1), Beto não começou", self.chama("marcar", titulo="Mar Alto", temporada=0, de_quem="Beto"))
        with self.assertRaisesRegex(F.ErroFerramenta, "Diga de quem é o episódio .de_quem.: Ana ou Beto."):
            self.chama("proximo_episodio", titulo="Mar Alto")
        with self.assertRaisesRegex(F.ErroFerramenta, "episódio da temporada 1"):
            self.chama("marcar", BETO, titulo="Mar Alto", temporada=1)
        self.assertIn("em andamento, parou em T1 E4", self.chama("sugerir", quem=["Ana"]))
        self.assertNotIn("em andamento", self.chama("sugerir", quem=["Beto"]))
        self.assertIn("Beto parou em T1 E2", self.chama("marcar", titulo="Mar Alto", temporada=1, episodio=2, de_quem="todos"))
        self.assertIn(" · parou em T1 E2 · faltam 3", self.chama("marcar", titulo="Mar Alto", cada_um=False))
        self.assertIn("Beto parou em T1 E5", self.chama("marcar", BETO, titulo="Mar Alto", cada_um=True, episodio=5))
        self.casa(mar(cada={ANA: em(1), BETO: em(3)}), quem=False)
        self.assertIn("T1 E4 visto.", self.chama("proximo_episodio", titulo="Mar Alto"))
        with self.assertRaisesRegex(F.ErroFerramenta, "Marcar quem vê"):
            self.chama("marcar", titulo="Mar Alto", cada_um=True)

    def agenda(self):
        with open(S.INTEGRACAO_ARQ, encoding="utf-8") as f:
            return json.load(f)

    def test_a_agenda_da_casa(self):
        S._agenda["corpo"] = None
        self.casa(mar(quem=[BETO]), SA.tit(2, "filme", "Rio Lua", data=HOJE), SA.tit(3, "jogo", "Ilha Azul", data="2026-12-24", quem=[ANA, "person.sumiu"]),
                  SA.tit(4, "filme", "Vale Cinza", data="2026-12-25"), SA.tit(5, "filme", "Já visto", data=HOJE, situacao="visto"), quem=True)
        with mock.patch.dict(os.environ, {"ODISSEIA_HOST": "a1b2c3d4-odisseia"}):
            S.publicar_agenda()
            j = self.agenda()
            self.assertEqual((j["app"], j["versao"], j["painel"]), ("odisseia", S.VERSAO, "/app/a1b2c3d4_odisseia/"))
            self.assertEqual([(x["dia"], x["tipo"], x["titulo"], x["episodio"], x["quem"]) for x in j["saem"]],
                             [(HOJE, "filme", "Rio Lua", "", []), ("2026-12-01", "serie", "Mar Alto", "T1 E6", ["Beto"]), ("2026-12-24", "jogo", "Ilha Azul", "", ["Ana"])])
            with mock.patch.object(S, "_gravar") as g:
                S.publicar_agenda()
            g.assert_not_called()
            self.casa(SA.tit(2, "filme", "Rio Lua", data=HOJE, quem=[ANA]), quem=False)
            S.publicar_agenda()
            self.assertEqual([(x["titulo"], x["quem"]) for x in self.agenda()["saem"]], [("Rio Lua", [])], "sem o Marcar quem vê, sem nomes")
        with mock.patch.dict(os.environ, {"ODISSEIA_HOST": "meu-pc"}):
            S.publicar_agenda()
        self.assertIsNone(self.agenda()["painel"])
        os.remove(S.INTEGRACAO_ARQ)
        with mock.patch.object(S, "ler", return_value=S._NaoAbriu()):
            S.publicar_agenda()
        self.assertFalse(os.path.exists(S.INTEGRACAO_ARQ), "a lista que não abriu não vai")

    def test_o_laco_grava_e_nao_para(self):
        class Parar(BaseException):
            pass
        with mock.patch.object(S.time, "sleep", side_effect=[None, Parar()]), mock.patch.object(S, "rodada_sensores"), \
                mock.patch.object(S, "publicar_agenda", side_effect=[OSError("cheio"), None]) as g, mock.patch.object(S, "log") as log:
            with self.assertRaises(Parar):
                S.laco_sensores()
        self.assertEqual((g.call_count, log.call_count), (2, 1))


if __name__ == "__main__":
    unittest.main()
