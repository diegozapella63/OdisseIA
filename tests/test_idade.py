"""OdisseIA 0.89.0 (a ideia OD-N01): a idade indicada no Brasil, da mesma resposta dos detalhes do TMDB (sem pedido a mais), a volta que a
traz para o que já estava na lista e as ferramentas do CorrerIA. O TMDB é de mentira e a casa, inventada."""
import unittest
from datetime import datetime
from unittest import mock

from tests import apoio, test_saem as SAEM
from tests.apoio import S
from tests.test_tmdb import cliente

import ferramentas as F
import tmdb as T

R = S.R
tit = SAEM.tit


def br(*notas, campo="certification"):
    return {"results": [{"iso_3166_1": "BR", "release_dates": [{campo: n} for n in notas]}]}


class DoTMDB(unittest.TestCase):
    def test_no_mesmo_pedido(self):
        n = len(apoio.TMDB.pedidos)
        self.assertEqual(cliente().detalhes("filme", 101)["idade"], "12", "o cinema disse 10 e o streaming, 12: vale a maior; a dos Estados Unidos, não")
        self.assertEqual(cliente().detalhes("serie", 202)["idade"], "14", "A14, a que a emissora deu")
        self.assertEqual([cliente().detalhes("filme", 103)["idade"], cliente().detalhes("serie", 204)["idade"]], ["", ""])
        ps = apoio.TMDB.pedidos[n:]
        self.assertEqual([p[1]["append_to_response"] for p in ps], ["watch/providers,release_dates", "watch/providers,content_ratings"] * 2, "um pedido por título")

    def test_como_o_brasil_escreve(self):
        for v, i in (("L", "L"), ("Livre", "L"), ("AL", "L"), ("6", "6"), ("A10", "10"), ("12 anos", "12"), (" 14 ", "14"), ("a16", "16"), ("18", "18"), ("PG-13", ""), ("8", ""), ("", ""), (None, ""), (12, "12")):
            self.assertEqual(T.idade_br(v), i, v)
        self.assertEqual(T.idade({"release_dates": br("L", "", "6", "x")}, "filme"), "6")
        for torto in ({}, {"release_dates": []}, {"release_dates": {"results": "x"}}, {"release_dates": {"results": ["x", {"iso_3166_1": "BR", "release_dates": ["y"]}, {"iso_3166_1": "BR"}]}}):
            self.assertEqual(T.idade(torto, "filme"), "")
        for torto in ({}, {"content_ratings": {"results": [None, {"iso_3166_1": "BR"}]}}):
            self.assertEqual(T.idade(torto, "serie"), "")


class NaLista(SAEM.Base):
    def test_o_campo(self):
        ler = lambda **k: R.limpar_titulo(tit(1, "filme", "Rio Lua", **k))["idade"]  # noqa: E731
        self.assertEqual([ler(), ler(idade=""), ler(idade="12"), ler(idade="PG"), ler(idade=12)], [None, "", "12", None, None])
        self.assertNotIn("idade", R.limpar_titulo(tit(1, "jogo", "Ilha Azul", idade="12")))
        t = R.limpar_titulo(tit(1, "filme", "Rio Lua", idade="12"))
        R.aplicar_detalhes(t, {"idade": ""}, apoio.HOJE)
        self.assertEqual(t["idade"], "", "a fonte tirou")
        R.aplicar_detalhes(t, {"nome": "Rio Lua"}, apoio.HOJE)
        self.assertEqual(t["idade"], "")
        self.assertEqual([R.idade_txt(i) for i in ("L", "16", "", None)], ["Livre", "16 anos", "", ""])
        self.assertEqual([R.cabe_na_idade({"idade": i}, "12") for i in ("L", "6", "10", "12", "14", "18", "", None)], [True] * 4 + [False] * 4)

    def test_quem_ja_estava_ganha_na_volta(self):
        fresco = datetime.now().isoformat(timespec="seconds")
        self.casa(tit(1, "filme", "Farol Distante", tmdb=103, tmdb_em=fresco, capa_tmdb=""), tit(2, "filme", "A Grande Viagem", tmdb=101, tmdb_em=fresco, idade="10"), tit(3, "filme", "Escrito à mão", tmdb=None),
                  tit(4, "serie", "Mar de Estrelas", tmdb=202, situacao="visto", tmdb_em="2026-01-01T00:00:00"), tit(5, "jogo", "Ilha Azul"))
        self.assertEqual([S.falta_idade(t) for t in S.ler()["titulos"]], [True, False, False, True, False])
        feitos = []
        with mock.patch.object(S, "chave_tmdb", return_value=apoio.CHAVE), mock.patch.object(S, "atualizar", side_effect=feitos.append), mock.patch.object(S.time, "sleep"), \
                mock.patch.object(S, "sem_capa_no_disco", return_value=False):
            S.uma_volta()
            self.assertEqual(feitos, ["t0000d004", "t0000d001"], "primeiro o que já ia ser atualizado; o que tem a idade, não")
            self.casa(*[tit(i, "filme", f"Filme {i}", tmdb=1000 + i, tmdb_em=fresco) for i in range(80)])
            feitos.clear()
            S.uma_volta()
            self.assertEqual(len(feitos), 30, "até 30 por volta, como sempre")


class Ferramentas(SAEM.Base):
    def usa(self, nome, **a):
        return S.usar_ferramenta({"nome": nome, "argumentos": a})["texto"]

    def test_ate_a_idade(self):
        self.casa(tit(1, "filme", "Rio Lua", idade="10"), tit(2, "filme", "Torre", idade="16"), tit(3, "serie", "Mar Alto", idade=""), tit(4, "jogo", "Ilha Azul"), tit(5, "filme", "Vale Cinza"), tit(6, "filme", "Sol", idade="L"))
        txt = self.usa("sugerir", idade_ate="12", quantos=10)
        self.assertEqual([n for n in ("Rio Lua", "Torre", "Mar Alto", "Ilha Azul", "Vale Cinza", "Sol") if n in txt], ["Rio Lua", "Sol"], "sem a idade (e o jogo, que não tem), fica de fora")
        self.assertIn("Rio Lua · filme · 10 anos", txt)
        txt = self.usa("buscar", idade_ate="16")
        self.assertTrue(txt.startswith("3 títulos:"), txt)
        self.assertIn("Torre · filme · quero ver · 16 anos", txt)
        self.assertIn("1 títulos:", self.usa("buscar", idade_ate="L"))
        self.assertIn("Idade indicada no Brasil: 10 anos.", self.usa("ver", titulo="Rio Lua"))
        self.assertIn("Idade indicada no Brasil: livre.", self.usa("ver", titulo="Sol"))
        self.assertIn("Idade indicada no Brasil: sem.", self.usa("ver", titulo="Mar Alto"))
        self.assertNotIn("Idade", self.usa("ver", titulo="Vale Cinza") + self.usa("ver", titulo="Ilha Azul"))
        with self.assertRaises((F.ErroFerramenta, ValueError)):
            self.usa("buscar", idade_ate="13")


if __name__ == "__main__":
    unittest.main()
