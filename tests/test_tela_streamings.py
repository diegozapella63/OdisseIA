"""OdisseIA 0.88.0, no navegador (a ideia OD-N03): o cartão Streamings da casa nas Opções (os do GerencIA já marcados, a pessoa manda, o
aviso), o Dá para ver agora do Filtros das Mídias e O que ver hoje só com o que está neles. A casa é inventada (Ana e Beto)."""
import unittest

from tests import apoio, test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S

ANA, BETO = "person.ana", "person.beto"


def onde(*assina, **mais):
    return dict({"assinatura": list(assina), "gratis": [], "alugar": [], "comprar": []}, **mais)


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Streamings(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def lista(self, **ajustes):
        self.casa(I.filme(1, "Rio Lua", tmdb=101, onde=onde("Netflix", "MUBI")), I.filme(2, "Vale Cinza", onde=onde("HBO Max")), I.filme(3, "Só para alugar", onde=onde(alugar=["Netflix"])),
                  I.serie(1, "Mar Alto", tmdb=202, onde=onde("Univer Vídeo", gratis=["Netflix"])), I.jogo(1, "Ilha Azul"), I.filme(4, "Já visto", situacao="visto", onde=onde("Netflix")), **ajustes)

    def opcoes(self, pg):
        pg.click("[data-v=mais] >> visible=true")
        pg.click("#app [data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        pg.wait_for_selector("#streamings")

    MARCADOS = "() => [...document.querySelectorAll('#streamings .escolha.on')].map(b => b.innerText.replace(/\\s+/g, ' ').trim())"

    def test_o_cartao_nas_opcoes(self):
        for largura in (320, 390, 1280):
            with self.subTest(largura=largura):
                self.lista(servicos={}, servicos_gerencia=["Netflix", "HBO Max"], ser_aviso=False, ser_para=[], quem=True)
                pg = self.abrir(largura)
                self.opcoes(pg)
                self.assertEqual(pg.evaluate(self.MARCADOS), ["Netflix GerencIA", "HBO Max GerencIA"], "os do GerencIA já vêm marcados")
                self.assertEqual(pg.locator("#streamings .escolha").count(), 13, "os doze do Brasil e o Univer Vídeo, dos títulos")
                self.padrao(pg, "os Streamings da casa")
                self.assertEqual(set(pg.evaluate("() => [...document.querySelectorAll('#streamings .escolha')].map(b => Math.round(b.getBoundingClientRect().height))")), {50})
                pg.click("#streamings [data-v='Netflix']")
                pg.wait_for_selector("#streamings [data-v='Netflix'][aria-pressed=false]")
                pg.click("#streamings [data-v='Prime Video']")
                pg.wait_for_selector("#streamings [data-v='Prime Video'].on")
                self.assertEqual(pg.evaluate(self.MARCADOS), ["Prime Video", "HBO Max GerencIA"])
                self.assertEqual(S.ler()["ajustes"]["servicos"], {"Netflix": False, "Prime Video": True})
                self.assertEqual(pg.locator("#streamings .sub-box").count(), 0, "o aviso desligado de início")
                pg.click("#streamings .sw")
                pg.wait_for_selector("#streamings [data-a=nov-pessoa]")
                self.assertIn("Escolha quem recebe o aviso.", pg.inner_text("#streamings"))
                pg.click("#streamings [data-a=nov-pessoa]:has-text('Ana')")
                pg.wait_for_selector("#streamings [data-a=nov-pessoa].on")
                self.assertIn("Cada pessoa recebe o que está marcado para ela.", pg.inner_text("#streamings"))
                pg.select_option("#ser-hora", "20:00")
                pg.wait_for_function("() => document.querySelector('#ser-hora').value === '20:00'")
                S.AVISOS.enviados.clear()
                pg.click("#streamings [data-a=nov-testar]")
                pg.wait_for_selector("#toast:has-text('Aviso enviado')")
                self.assertIn("Dá para ver agora", S.AVISOS.enviados[-1][1])
                self.padrao(pg, "o aviso dos streamings")
                a = S.ler()["ajustes"]
                self.assertEqual((a["ser_aviso"], a["ser_hora"], a["ser_para"]), (True, "20:00", [ANA]))
                pg.close()

    def test_sem_nenhum_marcado_e_sem_filme_nem_serie(self):
        self.lista(servicos={}, servicos_gerencia=[])
        pg = self.abrir()
        self.opcoes(pg)
        self.assertEqual((pg.evaluate(self.MARCADOS), pg.locator("#streamings .sw").count()), ([], 0), "sem nenhum marcado, nem o aviso aparece")
        pg.click("#nav [data-v=buscar]")
        pg.wait_for_selector("#resultado :is(.tit, .cz)")
        self.assertEqual(pg.locator("[data-a=filtro-set][data-k=agora]").count(), 0)
        S.mudar_ajustes({"tipos": {"filme": False, "serie": False}})
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        pg.wait_for_selector("#controlar")
        self.assertEqual(pg.locator("#streamings").count(), 0, "só jogos e livros: sem o cartão")

    def nomes(self, pg):
        return sorted(pg.evaluate("() => [...document.querySelectorAll('#resultado .t-g b, #resultado .cz-nome')].map(x => x.textContent.trim())"))

    def test_o_filtro_da_para_ver_agora(self):
        for largura in (320, 1280):
            with self.subTest(largura=largura):
                self.lista(servicos={"Netflix": True}, servicos_gerencia=[])
                pg = self.abrir(largura)
                pg.click("[data-v=buscar] >> visible=true")
                pg.wait_for_selector("#resultado :is(.tit, .cz)")
                self.assertEqual(pg.locator("#resultado :is(.tit, .cz)").count(), 6)
                pg.click("[data-k=agora][data-v='1']")
                pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz)').length === 3")
                self.assertEqual(self.nomes(pg), ["Já visto", "Mar Alto", "Rio Lua"], "por assinatura ou de graça nele, nunca para alugar; o jogo fica de fora")
                self.padrao(pg, "o Filtros com o Dá para ver agora")
                pg.click("[data-a=filtros]")
                self.assertIn("Dá para ver agora", pg.inner_text(".filtros-val"))
                pg.click("[data-a=filtros]")
                pg.reload()
                pg.wait_for_selector("#app .card")
                pg.click("[data-v=buscar] >> visible=true")
                pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz)').length === 3")
                pg.click("[data-k=tipo][data-v=jogo]")
                pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz)').length === 1")
                self.assertEqual(pg.locator("[data-k=agora]").count(), 0, "só com os jogos, o filtro sai e não vale")
                pg.click("[data-k=tipo][data-v=filme]")
                pg.click("[data-k=situacao][data-v=quero]")
                pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz)').length === 1")
                pg.click("[data-k=agora][data-v='']")
                pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz)').length === 3")
                pg.close()

    def test_o_que_ver_hoje_so_nos_da_casa(self):
        self.lista(servicos={"Netflix": True}, servicos_gerencia=[], quem=False)
        pg = self.abrir()
        pg.click("#quero [data-a=sorteio]")
        pg.wait_for_selector(".folha .sorte-nome")
        vistos = {}
        for _ in range(6):
            vistos[pg.inner_text(".folha .sorte-nome")] = pg.inner_text(".folha .sorte-onde").strip()
            pg.click("[data-a=sorte-outro]")
        self.assertEqual(vistos, {"Rio Lua": "Netflix", "Mar Alto": "Netflix"}, "e diz só o streaming da casa")
        pg.click("[data-a=abrir-sorteado]")
        pg.wait_for_selector(".folha .onde")
        pg.go_back()
        S.mudar_ajustes({"servicos": {"Netflix": False, "MUBI": False, "Looke": True}})
        pg = self.abrir()
        pg.click("#quero [data-a=sorteio]")
        pg.wait_for_selector(".folha .vazio")
        self.assertIn("Nada do Quero ver está nos streamings da casa com essas escolhas. Mude o tempo.", pg.inner_text(".folha .vazio"))
        self.padrao(pg, "o sorteio sem nada")
        pg.click(".folha [data-a=ir-config]")
        pg.wait_for_selector("#streamings")
        S.mudar_ajustes({"servicos": {"Looke": False}})
        pg = self.abrir()
        pg.click("#quero [data-a=sorteio]")
        pg.wait_for_selector(".folha .sorte-nome")

    def test_a_ficha_mostra_todos(self):
        self.lista(servicos={"Netflix": True})
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado :is(.tit, .cz):has-text('Rio Lua')")
        pg.wait_for_selector(".folha .onde")
        self.assertIn("Netflix, MUBI", pg.inner_text(".folha .onde"))


if __name__ == "__main__":
    unittest.main()
