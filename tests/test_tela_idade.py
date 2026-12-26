"""OdisseIA 0.89.0, no navegador (a ideia OD-N01): a etiqueta da idade indicada nas capas e na ficha, o Até do Filtros das Mídias e o de O que
ver hoje. A casa é inventada (Ana e Beto)."""
import unittest

from tests import test_tela as T, test_tela_ingresso as I, test_tela_mais as M


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Idade(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def lista(self, **ajustes):
        self.casa(I.filme(1, "Rio Lua", idade="L", duracao=95), I.filme(2, "Vale Cinza", idade="12"), I.filme(3, "Farol Azul", idade="18"), I.filme(4, "Rua Sem Nome", idade=""), I.filme(5, "De antes"),
                  I.serie(1, "Mar Alto", idade="14"), I.jogo(1, "Ilha Azul"), **ajustes)

    SELOS = "() => Object.fromEntries([...document.querySelectorAll('#resultado .linha-tit, #resultado .cz')].map(l => [l.querySelector('.t-g b, .cz-nome').textContent, (l.querySelector('.idade') || {}).textContent || '']))"
    NOMES = "() => [...document.querySelectorAll('#resultado .t-g b, #resultado .cz-nome')].map(x => x.textContent).sort()"

    def midias(self, pg):
        pg.click("[data-v=buscar] >> visible=true")
        pg.wait_for_selector("#resultado :is(.tit, .cz)")

    def test_a_etiqueta_nas_capas(self):
        for largura, tema in ((320, "light"), (390, "dark"), (1280, "light")):
            with self.subTest(largura=largura):
                self.lista()
                pg = self.abrir(largura, tema)
                self.midias(pg)
                self.assertEqual(pg.evaluate(self.SELOS), {"Rio Lua": "L", "Vale Cinza": "12", "Farol Azul": "18", "Rua Sem Nome": "", "De antes": "", "Mar Alto": "14", "Ilha Azul": ""})
                self.assertEqual(pg.get_attribute("#resultado .idade >> nth=0", "aria-label")[:14], "Idade indicada")
                # as capas com e sem a etiqueta, do mesmo tamanho e na mesma linha
                self.assertEqual(len(pg.evaluate("() => [...new Set([...document.querySelectorAll('#resultado .capa, #resultado .cz-quadro')].map(x => { const r = x.getBoundingClientRect(); return `${Math.round(r.width)}x${Math.round(r.height)}`; }))]")), 1)
                if largura < 1000:
                    self.assertEqual(len(pg.evaluate("() => [...new Set([...document.querySelectorAll('#resultado .capa')].map(x => Math.round(x.getBoundingClientRect().left)))]")), 1)
                self.padrao(pg, "as Mídias com a idade")
                pg.close()

    def test_a_ficha(self):
        self.lista()
        pg = self.abrir()
        for nome, selo, sem in (("Farol Azul", "18", False), ("Rua Sem Nome", "", True), ("De antes", "", False), ("Ilha Azul", "", False)):
            self.midias(pg)
            pg.click(f"#resultado .tit:has-text('{nome}')")
            pg.wait_for_selector(".folha .topo-tit")
            self.assertEqual((pg.locator(".folha .info .idade").all_inner_texts(), pg.locator(".folha .capa-i").count()), ([selo] if selo else [], 0), nome)
            self.assertEqual("Sem idade indicada no Brasil" in pg.inner_text(".folha .info"), sem, nome)
            self.padrao(pg, "a ficha com a idade")
            pg.go_back()
            pg.wait_for_selector(".folha", state="detached")

    def test_o_ate_do_filtros(self):
        self.lista()
        for largura in (320, 1280):
            pg = self.abrir(largura)
            self.midias(pg)
            self.assertEqual(pg.locator("[data-k=ate]").all_inner_texts(), ["Todas", "Livre", "Até 6", "Até 10", "Até 12", "Até 14", "Até 16", "Até 18"])
            for ate, nomes in (("L", ["Rio Lua"]), ("12", ["Rio Lua", "Vale Cinza"]), ("16", ["Mar Alto", "Rio Lua", "Vale Cinza"]), ("18", ["Farol Azul", "Mar Alto", "Rio Lua", "Vale Cinza"])):
                pg.click(f"[data-k=ate][data-v='{ate}']")
                pg.wait_for_function("n => document.querySelectorAll('#resultado .t-g b, #resultado .cz-nome').length === n", arg=len(nomes))
                self.assertEqual(pg.evaluate(self.NOMES), nomes, "sem a idade, e o jogo, ficam de fora")
            self.padrao(pg, "o Filtros com o Até")
            pg.click("[data-k=ate][data-v='12']")
            pg.click("[data-a=filtros]")
            self.assertIn("Até 12 anos", pg.inner_text(".filtros-h"))
            pg.click("[data-a=filtros]")
            pg.click("[data-k=tipo][data-v=jogo]")
            pg.wait_for_selector("#resultado :is(.tit, .cz):has-text('Ilha Azul')")
            self.assertEqual(pg.locator("[data-k=ate]").count(), 0, "só com os jogos, o Até sai e não vale")
            pg.close()
        self.casa(I.filme(1, "Rio Lua"), I.jogo(1, "Ilha Azul"))
        pg = self.abrir()
        self.midias(pg)
        self.assertEqual(pg.locator("[data-k=ate]").count(), 0, "sem nenhuma idade lida, sem o Até")

    def test_o_sortear(self):
        self.lista(quem=False)
        pg = self.abrir()
        self.midias(pg)
        pg.click("[data-k=ate][data-v='12']")
        pg.click("[data-v=agora] >> visible=true")
        pg.click("#quero [data-a=sorteio]")
        pg.wait_for_selector(".folha .sorte-nome")
        self.assertEqual(pg.get_attribute("[data-a=sorte-ate][data-v='12']", "aria-pressed"), "true", "começa pelo Até do Filtros")
        vistos = set()
        for _ in range(6):
            vistos.add(pg.inner_text(".folha .sorte-nome"))
            self.assertIn(pg.inner_text(".folha .info .idade"), ("L", "12"))
            pg.click("[data-a=sorte-outro]")
        self.assertEqual(vistos, {"Rio Lua", "Vale Cinza"})
        pg.click("[data-a=sorte-ate][data-v='L']")
        pg.wait_for_selector(".folha .sorte-nome:has-text('Rio Lua')")
        self.assertEqual(pg.locator("[data-a=sorte-outro]").count(), 0)
        self.padrao(pg, "O que ver hoje com a idade")
        self.casa(I.filme(2, "Vale Cinza", idade="12"), I.filme(3, "Farol Azul", idade="18"), quem=False)
        pg = self.abrir()
        pg.click("#quero [data-a=sorteio]")
        pg.click("[data-a=sorte-ate][data-v='L']")
        self.assertEqual(pg.inner_text(".folha .vazio"), "Nada no Quero ver com essas escolhas. Mude o tempo ou a idade.")


if __name__ == "__main__":
    unittest.main()
