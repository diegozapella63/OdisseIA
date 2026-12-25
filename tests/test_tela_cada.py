"""OdisseIA 0.86.0, no navegador (a ideia OD-R46, aprovada pelo dono em 25/12: «Quando Ana está no episódio 5 e Beto no 3, cada um vê
onde parou»): o Cada um no seu da ficha e o Continuar vendo de quem está na tela. A casa é inventada (Ana e Beto) e o hoje é 24/11/2026."""
import unittest
from unittest import mock

from tests import test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S

ANA, BETO = "person.ana", "person.beto"
LINHAS = "() => [...document.querySelectorAll('.folha [data-a=cada-p]')].map(x => x.textContent.trim())"


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Cada(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def ficha(self, pg):
        pg.click("[data-a=abrir]:has-text('Mar Alto')")
        pg.wait_for_selector(".folha .ep-box")

    def cada(self):
        return {p.split(".")[1]: e["ep"] for p, e in S.ler()["titulos"][0]["cada"].items()}

    def test_a_ficha(self):
        for largura in (320, 390, 1280):
            with self.subTest(largura=largura):
                self.casa(dict(I.serie(1, "Mar Alto", "2026-12-01"), quem=[ANA, BETO], temp=1, ep=1), quem=True)
                pg = self.abrir(largura)
                self.ficha(pg)
                self.assertEqual((pg.evaluate(LINHAS), pg.get_attribute(".folha [data-a=cada-um]", "aria-checked")), ([], "false"), "desligado de início")
                self.padrao(pg, "a ficha sem o Cada um no seu")
                pg.click(".folha [data-a=cada-um]")
                pg.wait_for_selector(".folha [data-a=cada-p]")
                self.assertEqual(pg.evaluate(LINHAS), ["Ana · T1 E1", "Beto · T1 E1"])
                self.assertIn("Ana", pg.inner_text(".folha [data-a=cada-p].on"), "a de quem está na tela")
                pg.click(".folha [data-a=proximo]:has-text('Vi o T1 E2')")
                pg.wait_for_selector(".folha [data-a=cada-p]:has-text('Ana · T1 E2')")
                pg.click(".folha [data-a=cada-p]:has-text('Beto')")
                pg.wait_for_selector(".folha [data-a=cada-p].on:has-text('Beto')")
                self.assertEqual(pg.input_value("#f-ep"), "1")
                pg.wait_for_selector(".folha [data-a=proximo]:has-text('Beto viu o T1 E2')")
                pg.select_option("#f-ep", "4")
                pg.wait_for_selector(".folha [data-a=cada-p]:has-text('Beto · T1 E4')")
                pg.wait_for_selector("#toast:has-text('Mar Alto: Beto parou em T1 E4.')")
                self.assertEqual(self.cada(), {"ana": 2, "beto": 4})
                self.assertIn("Em dia com o que já saiu.", pg.inner_text(".folha .ep-info"))
                pg.select_option("#f-temp", "0")
                pg.wait_for_selector(".folha [data-a=cada-p]:has-text('Beto · nenhum episódio')")
                self.assertEqual((self.cada(), S.ler()["titulos"][0]["ep"]), ({"ana": 2, "beto": 0}, 2))
                self.padrao(pg, "a ficha com o Cada um no seu")
                pg.click(".folha [data-a=cada-um]")
                pg.wait_for_selector(".folha [data-a=cada-p]", state="detached")
                self.assertNotIn("cada", S.ler()["titulos"][0])
                pg.close()

    def test_o_continuar_vendo_de_quem_esta_na_tela(self):
        cada = {ANA: {"temp": 1, "ep": 4}, BETO: {"temp": 1, "ep": 2}}
        serie = dict(I.serie(1, "Mar Alto", "2026-12-01"), quem=[ANA, BETO], temp=1, ep=4, cada=cada)
        for eu, meta, botao in ((ANA, "parou em T1 E4", 0), (BETO, "parou em T1 E2 · faltam 2", 1), ("", "parou em T1 E4", 0)):
            with self.subTest(eu=eu), mock.patch.object(S, "eu", lambda u, eu=eu: eu):
                self.casa(serie, quem=True)
                pg = self.abrir(390)
                pg.wait_for_selector("#vendo .tit")
                self.assertIn(meta, pg.inner_text("#vendo .tit"))
                self.assertEqual(pg.locator("#vendo [data-a=proximo]").count(), botao)
                if botao:
                    pg.click("#vendo [data-a=proximo]")
                    pg.wait_for_selector("#vendo .tit:has-text('parou em T1 E3 · faltam 1')")
                    self.assertEqual(self.cada(), {"ana": 4, "beto": 3})
                pg.close()
        self.casa(dict(serie, cada={ANA: cada[ANA], BETO: {"temp": 0, "ep": 0}}), quem=True)
        with mock.patch.object(S, "eu", lambda u: BETO):
            pg = self.abrir(390)
            pg.wait_for_selector("[data-a=abrir]:has-text('Mar Alto')")
            self.assertEqual(pg.locator("#vendo").count(), 0, "quem não começou não está vendo")


if __name__ == "__main__":
    unittest.main()
