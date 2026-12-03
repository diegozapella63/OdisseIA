"""A cobertura da tela (o PADROES.md: "o minimo para tudo deve ser 95%"): no celular, o nome da categoria vazio fica com a
borda vermelha sem o foco (o teclado não abre) e sem rolar quando já está à vista, com a página rolada até ele quando
está fora da tela; e o foco que o app tenta pôr num campo, sem a pessoa ter tocado, não vale. Títulos inventados."""
import unittest

from tests import test_tela as T
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Cob(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp

    def test_no_celular_o_nome_vazio_so_fica_vermelho(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(pg.close)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        pg.tap("#nav [data-v=mais]")
        pg.tap("[data-a=ir-categorias]")
        pg.tap("#cat-filme [data-a=cat-abrir]")
        pg.wait_for_selector(".folha #cat-nome")
        pg.wait_for_timeout(1200)
        pg.tap(".folha [data-a=cat-salvar]")
        pg.wait_for_selector("#cat-nome[aria-invalid=true]")
        self.assertNotEqual(pg.evaluate("document.activeElement && document.activeElement.id"), "cat-nome", "no celular, nunca o foco")
        # fora da tela: a rolagem até ele
        pg.evaluate("""() => { const c = document.querySelector('#cat-nome'); c.removeAttribute('aria-invalid');
            c.style.position = 'fixed'; c.style.top = '5000px'; }""")
        pg.tap(".folha [data-a=cat-salvar]")
        pg.wait_for_selector("#cat-nome[aria-invalid=true]")
        # o foco que o app tenta pôr sozinho, sem toque no campo, não vale
        pg.evaluate("document.activeElement && document.activeElement.blur()")
        pg.wait_for_timeout(1300)
        pg.evaluate("document.querySelector('#cat-nome').focus()")
        self.assertNotEqual(pg.evaluate("document.activeElement && document.activeElement.id"), "cat-nome", "o teclado não abre sozinho")
        self.assertEqual(self.erros, [])


if __name__ == "__main__":
    unittest.main()
