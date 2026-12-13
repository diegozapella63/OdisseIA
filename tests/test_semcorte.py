"""OdisseIA 0.44.0 (o dono, com os prints do Lançamentos e do Recebimento cortados no celular: "os textos nunca devem cortar
nos botões, em todos os apps, coloca no padrão"): o semcorte.js (igual em todos os apps) confere os botões quando a tela
muda. Uma fileira que não cabe (a letra maior do celular) leva o nome para a linha de baixo, diminui a letra e só então
perde o ícone (0.48.0, o dono: "Botões devem ter ícone"): nenhum botão corta o texto; com a largura de volta, os botões voltam ao de sempre. E a janela sem a linha
dobrada no alto (o dono: "E essas linhas duplicadas no topo da tela?"). O servidor e o TMDB de mentira do tests/test_tela.py."""
import os
import unittest

from tests import apoio, test_tela as T
from tests import test_tela_mais as M

SEL = ".seg > button, .modo > button, .btn, .escolha, .chip"
CORTADOS = """(sel) => [...document.querySelectorAll(sel)].filter(b => b.offsetParent && b.textContent.trim()
  && window.semCorte.corta(b)).map(b => b.textContent.replace(/\\s+/g, ' ').trim())"""
FILEIRA = """() => { const d = document.createElement('div'); d.className = 'seg'; d.id = 'sc-teste';
  d.style.cssText = 'display:flex;gap:6px;width:300px;margin:10px';
  d.innerHTML = ['Lançamentos', 'Recebimento', 'Categorias'].map(t => `<button type="button" style="flex:1 1 0;min-width:0;white-space:nowrap;overflow:hidden;font-size:15px;padding:0 6px;display:flex;align-items:center;gap:5px"><svg width="18" height="18"></svg>${t}</button>`).join('');
  document.body.prepend(d); }"""


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class SemCorte(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    abrir = M.Mais.abrir

    def test_nenhum_botao_corta(self):
        pg = self.abrir(largura=320, tema="light")
        self.assertEqual(pg.evaluate("() => typeof window.semCorte"), "object")
        for v in ("agora", "buscar", "vistos"):
            pg.click(f"#nav [data-v={v}]")
            pg.wait_for_timeout(150)
            self.assertEqual(pg.evaluate(CORTADOS, SEL), [], f"{v}: nenhum botão corta")
        # 0.49.0: os Gráficos e o Relatório (o Mostrar itens ao lado do Baixar PDF, em 320 px)
        for v in ("graficos", "relatorio"):
            pg.click("#nav [data-v=mais]")
            pg.click(f"[data-a=ir-{v}]")
            pg.wait_for_selector("#g-resumo .vazio")  # a lista vazia: o Resumo diz
            pg.wait_for_timeout(150)
            self.assertEqual(pg.evaluate(CORTADOS, SEL), [], f"{v}: nenhum botão corta")
        pg.evaluate(FILEIRA)
        pg.wait_for_function("() => [...document.querySelectorAll('#sc-teste > button')].every(b => b.classList.contains('sc-quebra'))")
        self.assertEqual(pg.evaluate(CORTADOS, "#sc-teste > button"), [], "a fileira estreita: nenhum botão corta")
        self.assertTrue(pg.evaluate("() => [...document.querySelectorAll('#sc-teste > button.sc-sem-ic')].every(b => parseFloat(b.style.fontSize) <= 12.01)"),
                        "o ícone sai só depois da letra em 80%")
        pg.evaluate("() => { document.getElementById('sc-teste').style.width = '600px'; window.semCorte.conferir(document); }")
        self.assertEqual(pg.evaluate("() => document.querySelectorAll('#sc-teste .sc-sem-ic').length"), 0, "com lugar, o ícone volta")
        pg.evaluate("() => document.getElementById('sc-teste').remove()")
        # a janela: a linha do Abrir tudo logo embaixo do título fica sem o traço
        css = open(os.path.join(apoio.RAIZ, "odisseia/app/www/styles.css"), encoding="utf-8").read()
        self.assertIn(".folha-corpo > .dobrar-linha.dt-janela:first-child::before { background: transparent; }", css)


if __name__ == "__main__":
    unittest.main()
