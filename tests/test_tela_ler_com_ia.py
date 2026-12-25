"""0.72.0 (o dono: "senti falta no odisseia no f2 ele ter a opção de colar mensagem, ler com IA"): no Adicionar (o + e o
F2), com a IA ligada, o Colar mensagem e o Ler com IA; o que a IA achou aparece em capas, como a busca. A IA simulada lê
cada linha da mensagem como um nome. Títulos inventados."""
import unittest

from tests import apoio
from tests.apoio import S

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "sem o playwright")
class TestLerComIA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = apoio.Servidor.subir()
        cls.pw = sync_playwright().start()
        cls.nav = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.nav.close()
        cls.pw.stop()

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        S.guardar_chave(apoio.CHAVE)
        self.erros = []

    def abrir(self, largura=390):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme="dark")
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        return pg

    def caixas(self, pg):
        return pg.evaluate("""[...document.querySelectorAll('.add-ia .btn')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.width), Math.round(r.height), b.textContent.trim()]; })""")

    def test_colar_mensagem(self):
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                pg = self.abrir(largura)
                pg.keyboard.press("F2")
                pg.wait_for_selector(".folha .add-ia")
                cx = self.caixas(pg)
                self.assertEqual([c[3] for c in cx], ["Colar mensagem", "Ler com IA", "Escrever à mão"])
                if largura > 700:
                    self.assertEqual(cx[2][:3], cx[0][:3], "0.78.0: os três na mesma linha")
                else:
                    self.assertGreater(cx[2][0], cx[0][0])
                    self.assertGreater(cx[2][1], 2 * cx[0][1], "o terceiro na linha toda")
                self.assertEqual(cx[0][0], cx[1][0], "lado a lado")
                self.assertEqual((cx[0][1], cx[0][2]), (cx[1][1], cx[1][2]), "do mesmo tamanho")
                self.assertGreaterEqual(cx[0][2], 50)
                self.assertLessEqual(pg.evaluate("document.documentElement.scrollWidth"), largura)
                pg.click('[data-a="add-colar"]')
                pg.wait_for_selector("#add-colar-txt")
                pg.go_back()
                pg.wait_for_selector(".folha .add-ia")
                self.assertEqual(pg.locator("#add-colar-txt").count(), 0, "o Voltar volta ao Adicionar")
                pg.click('[data-a="add-colar"]')
                pg.click('[data-a="add-colar-ler"]')
                pg.wait_for_selector("#add-colar-txt")  # vazia: fica e pede a mensagem
                pg.fill("#add-colar-txt", "Farol Distante\nNada Que Exista Aqui")
                pg.click('[data-a="add-colar-ler"]')
                pg.wait_for_selector(".add-lidos")
                self.assertEqual(pg.inner_text(".add-lidos"), "Achei 1 título na mensagem.")
                self.assertIn("Não achei: Nada Que Exista Aqui", pg.inner_text(".folha"))
                self.assertEqual(pg.locator(".folha .cz-nome").all_inner_texts(), ["Farol Distante"])
                pg.click('.folha [data-a="cz-quero"]')
                pg.wait_for_selector('.folha [data-a="cz-quero"][aria-pressed="true"]')
                self.assertEqual([t["nome"] for t in S.ler()["titulos"]], ["Farol Distante"])
                # 0.78.0 (o dono, com o print: "quase comendo a letra entre o botão e o nome do jogo")
                vao = pg.evaluate("document.querySelector('[data-a=add-lidos-x]').getBoundingClientRect().top - document.querySelector('.folha .cartazes').getBoundingClientRect().bottom")
                self.assertGreaterEqual(vao, 16)
                pg.click('[data-a="add-lidos-x"]')
                pg.wait_for_selector(".listas-prontas")
                pg.go_back()
                pg.wait_for_function("!document.querySelector('.folha')")
                self.assertTrue(pg.url.startswith(self.base), "o Voltar fecha o Adicionar e fica no app")
                self.assertEqual(self.erros, [])
                apoio.limpar()
                S.guardar_chave(apoio.CHAVE)

    def test_ler_foto_e_ia_desligada(self):
        pg = self.abrir()
        pg.click("#nav .add")
        pg.wait_for_selector(".folha .add-ia")
        # 0.74.0: a tela desenhada de novo com o seletor aberto (a lista que acabou de abrir) não perde a foto escolhida
        with pg.expect_file_chooser() as escolha:
            pg.click('[data-a="add-ler"]')
        pg.evaluate("document.querySelector('#add-ler-foto').replaceWith(document.querySelector('#add-ler-foto').cloneNode())")
        escolha.value.set_files(files=[{"name": "capa.jpg", "mimeType": "image/jpeg", "buffer": apoio.CAPAS["/viagem.jpg"]}])
        pg.wait_for_selector(".add-lidos")
        self.assertIn("na foto", pg.inner_text(".add-lidos"))
        self.assertEqual(self.erros, [])
        pg.close()
        S.mudar_ajustes({"ia": False})
        pg = self.abrir()
        pg.click("#nav .add")
        pg.wait_for_selector(".listas-prontas")
        self.assertEqual([x.strip() for x in pg.locator(".add-ia .btn").all_inner_texts()], ["Escrever à mão"], "sem a IA, sem os dois botões dela")


if __name__ == "__main__":
    unittest.main()
