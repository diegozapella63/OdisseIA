"""OdisseIA 0.46.0 (o dono: "acho que em telas maiores essas telas de adicionar de todos os apps poderiam ter largura pelo
menos o dobro maior… isso vale para TODOS os APPS"; o PADROES.md, «Janelas largas»): no computador, as janelas de
adicionar e de editar até 1280 px; a Conversa, os Backups, as Versões e a coleção com os 600 px.
"""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = re.sub(r"\s+", " ", (RAIZ / "odisseia/app/www/styles.css").read_text(encoding="utf-8"))
JS = (RAIZ / "odisseia/app/www/app.js").read_text(encoding="utf-8")


class TestJanelasLargas(unittest.TestCase):
    def test_so_as_de_adicionar_e_editar(self):
        self.assertIn("const FOLHAS_LARGAS = ['adicionar', 'titulo', 'sit-titulo', 'mao', 'cat-titulo', 'categoria', 'lote'];", JS)
        pinta = JS[JS.index("function pintarJanela()"):JS.index("function pintarJanela()") + 3000]
        self.assertIn("const larga = FOLHAS_LARGAS.includes(f.tipo);", pinta)
        self.assertIn("${larga ? ' larga' : ''}", pinta)
        for tipo in ("conversa", "backups", "versoes", "colecao"):
            self.assertNotIn(f"'{tipo}'", JS[JS.index("const FOLHAS_LARGAS"):JS.index("function pintarJanela()")])

    def test_ate_1280_so_no_computador(self):
        regra = "@media (min-width: 1000px) { .folha.larga { width: min(1280px, calc(100vw - var(--side-w) - 48px)); max-width: none; } }"
        self.assertIn(regra, CSS)
        # depois da regra dos 600 px, para valer por cima dela
        self.assertLess(CSS.index("width: 600px;"), CSS.index(regra))
        # dentro do CorrerIA (a janela sozinha), a folha continua na tela toda
        self.assertIn("html.janela #janela .folha { inset: 0; width: auto;", CSS)


if __name__ == "__main__":
    unittest.main()
