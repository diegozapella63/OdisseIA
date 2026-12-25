"""OdisseIA 0.84.0, as ideias aprovadas em 25/12 para as listas, no navegador de verdade: o Ordenar por, a parede de capas no computador, a
Situação no Alterar vários, a data em que viu, a foto do Escrever à mão e a planilha. A casa é inventada e o hoje é 24/11/2026."""
import unittest

from tests import apoio, test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S
from tests.test_listas import PNG

NOMES = "() => [...document.querySelectorAll('#app .lista-g :is(.t-g b, .cz-nome)')].map(b => b.textContent)"
F1, F2, F3 = (I.filme(1, "Rio Lua", ano=2001, duracao=95, criado="2026-11-03T10:00:00"), I.filme(2, "Alto Mar 10", ano=1999, duracao=140, criado="2026-11-01T10:00:00"),
              I.filme(3, "Alto Mar 2", criado="2026-11-02T10:00:00"))


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Listas(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def ir(self, largura, tela="buscar", tema="dark"):
        pg = self.abrir(largura, tema)
        pg.click(f"{'#nav' if largura < 1000 else '#lado'} [data-v={tela}]")
        pg.wait_for_selector("#app .lista-g .gcard")
        return pg

    def test_ordenar_por(self):
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                self.casa(F1, F2, F3, I.serie(1, "Torre", ano=2020, criado="2026-10-01T10:00:00"))
                pg = self.ir(largura)
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.alto-card > :is(.agrupar) .agrupar-l span:first-of-type')].map(x => x.textContent)"), ["Agrupar por", "Ordenar por", "Ver como"])
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.ordenar [data-a=ordenar]')].map(b => b.innerText.trim())"), ["Adicionado", "Nome", "Ano", "Duração"])
                quer = {"": ["Rio Lua", "Alto Mar 2", "Alto Mar 10", "Torre"], "data": ["Torre", "Alto Mar 10", "Alto Mar 2", "Rio Lua"], "nome": ["Alto Mar 2", "Alto Mar 10", "Rio Lua", "Torre"],
                        "ano": ["Torre", "Rio Lua", "Alto Mar 10", "Alto Mar 2"], "duracao": ["Rio Lua", "Alto Mar 10", "Alto Mar 2", "Torre"]}
                for k, ordem in quer.items():
                    if k:
                        pg.click(f".ordenar [data-v={k}]")
                    self.assertEqual(pg.evaluate(NOMES), ordem, k)
                pg.click(".ordenar [data-v=duracao]")
                self.assertEqual(pg.evaluate(NOMES), ["Alto Mar 10", "Rio Lua", "Alto Mar 2", "Torre"], "de novo no mesmo: ao contrário, e o que não tem o dado continua no fim")
                pg.click("#ordenar-l")
                self.assertEqual(pg.inner_text("#ordenar-l .agrupar-val"), "· Duração, mais longos")
                self.padrao(pg, "Mídias com o Ordenar por fechado")
                pg.reload()
                pg.wait_for_selector("#app .card")
                pg.click(f"{'#nav' if largura < 1000 else '#lado'} [data-v=buscar]")
                pg.wait_for_selector("#app .lista-g .gcard")
                self.assertEqual(pg.evaluate(NOMES)[0], "Alto Mar 10", "o aparelho lembra")
                # só com as séries não há duração: volta ao Adicionado, sem esquecer a escolhida
                pg.click("#fs-tipo-serie")
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.ordenar [data-a=ordenar]')].map(b => b.dataset.v)"), ["data", "nome", "ano"])
                pg.close()

    def test_nos_concluidos_pela_data(self):
        self.casa(*[dict(f, situacao="visto", visto_em=v) for f, v in ((F1, "2026-11-01"), (F2, "2026-11-20"), (F3, "2026-10-01"))])
        pg = self.ir(390, "vistos")
        pg.click("[data-a=hist][data-v=filme]")
        self.assertEqual((pg.inner_text(".ordenar .on"), pg.evaluate(NOMES)), ("Visto em", ["Alto Mar 10", "Rio Lua", "Alto Mar 2"]))
        pg.click(".ordenar .on")
        self.assertEqual(pg.evaluate(NOMES), ["Alto Mar 2", "Rio Lua", "Alto Mar 10"])
        pg.click("#ordenar-l")
        linha = "() => [...document.querySelectorAll('.agrupar-l')].map(l => [Math.round(l.getBoundingClientRect().height), (v => v ? v.scrollWidth <= v.clientWidth : true)(l.querySelector('.agrupar-val'))])"
        self.assertEqual(pg.evaluate(linha), [[40, True]] * 3, "fechada, o nome e o escolhido inteiros, numa linha só")
        pg.set_viewport_size({"width": 320, "height": 700})
        self.assertEqual([h for h, _ in pg.evaluate(linha)], [40] * 3)

    def test_a_parede_de_capas(self):
        self.casa(*[I.filme(i, f"Filme de nome comprido {i}", ano=2000 + i) for i in range(1, 12)], I.jogo(1, "Ilha Azul", jogando=True), I.serie(1, "Mar Alto", temp=1, ep=2),
                  I.filme(20, "Já visto", situacao="visto", visto_em="2026-11-01"))
        for tema in ("dark", "light"):
            with self.subTest(tema=tema):
                pg = self.ir(1280, tema=tema)
                self.assertEqual((pg.locator("#resultado .cartazes .cz").count(), pg.locator("#resultado .linha-tit").count()), (14, 0))
                larg = pg.evaluate("() => [...new Set([...document.querySelectorAll('#resultado .cz-capa')].map(c => Math.round(c.getBoundingClientRect().width)))]")
                self.assertTrue(len(larg) == 1 and 138 <= larg[0] <= 180, larg)
                self.padrao(pg, "a parede de capas")
                pg.close()
        pg = self.ir(1280)
        self.assertEqual(pg.inner_text("#resultado .cz:has-text('Já visto') .cz-sit"), "Visto")
        ep = pg.locator("#resultado .cz:has-text('Mar Alto') .cz-ep")
        self.assertEqual(ep.inner_text(), "T1 E3")
        ep.click()
        pg.wait_for_selector("#resultado .cz-ep >> text=T1 E4")
        self.assertEqual(next(t for t in S.ler()["titulos"] if t["tipo"] == "serie")["ep"], 3)
        pg.click("#resultado .cz:has-text('Ilha Azul') .cz-bt")
        pg.click(".folha [data-a=sit][data-v=quero]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertFalse(next(t for t in S.ler()["titulos"] if t["tipo"] == "jogo")["jogando"])
        # o Selecionar marca a capa; um tipo só de cada vez
        pg.click("[data-a=sel-comecar]")
        pg.click("#resultado .cz:has-text('Já visto') .cz-capa")
        self.assertEqual(pg.locator("#resultado .cz .marca.on").count(), 1)
        self.assertTrue(pg.is_disabled("#resultado .cz:has-text('Ilha Azul') .cz-capa"))
        self.assertEqual(pg.locator("#resultado .cz-bt, #resultado .cat-toque").count(), 0)
        pg.go_back()
        pg.click("#resultado .cz:has-text('Mar Alto') .cz-capa")
        pg.wait_for_selector(".folha .topo-tit")
        pg.keyboard.press("Escape")
        pg.click(".vercomo [data-v=lista]")
        self.assertEqual((pg.locator("#resultado .cz").count(), pg.locator("#resultado .curta").count()), (0, 14))
        self.assertEqual(self.ir(390).locator("#resultado .linha-tit .capa").count(), 14, "no celular, as linhas com a capa, como sempre")

    def test_a_data_em_que_viu(self):
        for largura in (320, 1280):
            with self.subTest(largura=largura):
                self.casa(dict(F1, situacao="visto", visto_em="2026-11-23"), F2)
                pg = self.ir(largura, "vistos")
                pg.click("#vistos :is(.tit, .cz-capa)")
                self.assertEqual(pg.inner_text("#visto-data"), "23/11/2026")
                pg.click("#visto-data")
                self.assertTrue(pg.is_disabled("#janela .cal-d[data-v='2026-11-25']"), "nada depois de hoje")
                self.assertTrue(pg.is_disabled("#cal-depois-j"))
                self.padrao(pg, "o mês na ficha")
                pg.click("#cal-antes-j")
                pg.click("#cal-tit-j")
                pg.click("#janela .cal-m[data-v='2026-09']")
                pg.click("#janela .cal-d[data-v='2026-09-05']")
                pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Rio Lua: visto em 05/09/2026.')")
                self.assertEqual((pg.inner_text("#visto-data"), pg.locator("#janela .cal").count(), pg.evaluate("document.activeElement.id")), ("05/09/2026", 0, "visto-data"))
                pg.click("#toast .toast-a")
                pg.wait_for_selector("#visto-data >> text=23/11/2026")
                pg.close()

    def test_varios_como_vistos(self):
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                self.casa(F1, F2, dict(F3, situacao="visto", visto_em="2026-01-02"))
                pg = self.ir(largura)
                pg.click("[data-a=sel-comecar]")
                pg.click("[data-a=sel-todos]")
                pg.click("[data-a=sel-alterar]")
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.folha .campo > .lbl, .folha .campo > .dobra-campo')].map(x => x.textContent.trim().split('·')[0])")[0], "Situação", "acima da Categoria e do Quem")
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.folha [data-a=lote-sit]')].map(x => x.textContent.trim())"), ["Manter", "Quero ver", "Visto"])
                self.assertTrue(pg.is_disabled("[data-a=lote-aplicar]"))
                pg.click(".folha [data-a=lote-sit][data-v=visto]")
                self.assertEqual(pg.inner_text("#visto-data"), "24/11/2026")
                self.padrao(pg, "Alterar com a Situação")
                pg.click("[data-a=lote-aplicar]")
                pg.wait_for_selector(".folha", state="detached")
                self.assertEqual({t["nome"]: t["visto_em"] for t in S.ler()["titulos"]}, {"Rio Lua": "2026-11-24", "Alto Mar 10": "2026-11-24", "Alto Mar 2": "2026-01-02"}, "sem escolher a data, a de quem já era visto fica")
                pg.click("#toast .toast-a")
                pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Desfeito')")
                self.assertEqual([t["situacao"] for t in S.ler()["titulos"]].count("visto"), 1)
                pg.click("[data-a=sel-todos]")
                pg.click("[data-a=sel-alterar]")
                pg.click(".folha [data-a=lote-sit][data-v=visto]")
                pg.click("#visto-data")
                pg.click("#janela .cal-d[data-v='2026-11-10']")
                pg.click("[data-a=lote-aplicar]")
                pg.wait_for_selector(".folha", state="detached")
                self.assertEqual({t["visto_em"] for t in S.ler()["titulos"]}, {"2026-11-10"})
                pg.close()
        # sem guardar o que foi concluído, não há Situação para mudar
        self.casa(F1, F2, historico=False)
        pg = self.ir(390)
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.wait_for_selector(".folha [data-a=lote-cat], .folha [data-a=lote-quem]")
        self.assertEqual(pg.locator(".folha [data-a=lote-sit]").count(), 0)

    def test_a_foto_do_escrever_a_mao(self):
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                self.casa(F1)
                pg = self.abrir(largura)
                pg.keyboard.press("F2")
                pg.click(".folha [data-a=add-mao]")
                pg.fill("#mao-nome", "Filme da casa")
                with pg.expect_file_chooser() as fc:
                    pg.click(".folha [data-a=mao-foto]")
                fc.value.set_files({"name": "capa.png", "mimeType": "image/png", "buffer": PNG})
                pg.wait_for_selector(".folha .mao-capa img")
                self.padrao(pg, "Escrever à mão com a foto")
                pg.click(".folha [data-a=mao-salvar]")
                pg.wait_for_selector(".folha .topo-tit img.capa")
                t = S.ler()["titulos"][0]
                self.assertEqual(t["capa"], t["id"] + ".jpg")
                self.assertTrue(pg.evaluate("() => document.querySelector('.folha .topo-tit img').getAttribute('src')").startswith(f"api/capa/{t['capa']}?v="), "a foto trocada não fica a de antes")
                pg.click(".folha [data-a=mao-editar]")
                pg.click(".folha [data-a=mao-sem-foto]")
                self.assertEqual(pg.locator(".folha .mao-capa").count(), 0)
                pg.click(".folha [data-a=mao-salvar]")
                pg.wait_for_selector(".folha .topo-tit span.capa")
                self.assertEqual(S.ler()["titulos"][0]["capa"], "")
                pg.close()

    def test_a_planilha_nos_dados(self):
        self.casa(F1)
        for largura in (390, 1280):
            pg = self.abrir(largura)
            pg.click(f"{'#nav' if largura < 1000 else '#lado'} [data-v=mais]")
            pg.click("[data-a=ir-config]")
            pg.click("[data-a=aba][data-v=dados]")
            pg.wait_for_selector("#exportar .exp-linha >> nth=1")
            self.assertEqual(pg.inner_text("#exportar .exp-linha >> nth=1 >> b"), "Planilha (Excel)")
            with pg.expect_download() as dl:
                pg.click("#exportar a:has-text('Baixar Excel')")
            self.assertEqual(dl.value.suggested_filename, "odisseia-lista-2026-11-24.xlsx")
            self.padrao(pg, "Dados")
            pg.close()


if __name__ == "__main__":
    unittest.main()
