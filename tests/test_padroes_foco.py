"""0.30.0, dois padrões da família (o PADROES.md) e o Abrir tudo do Agora, lidos no app.js, no styles.css, no teclas.js e
no selectsheet.js:

- «O contorno do foco só com o teclado» (o dono: "percebi que o foco em vários campos fica muito estranho"): o teclas.js
  marca o jeito da última mexida no data-foco do <html>; o CSS só desenha o contorno com o teclado, e nas linhas por dentro.
- «Passar o mouse não pinta nada» (o dono: "olha a borda quando passo com mouse… revisar todos os apps"): nenhum :hover
  pinta, fora as linhas da barra lateral.
- No Agora, o Abrir tudo e o Fechar tudo dos cartões (o InventarIA 1.138.0: "opção para abrir e retrair tudo aqui").
"""
import re
import unittest
from pathlib import Path

WWW = Path(__file__).resolve().parent.parent / "odisseia" / "app" / "www"
ler = lambda nome: (WWW / nome).read_text(encoding="utf-8").replace("\r\n", "\n")

PODE = {"cursor", "text-decoration", "text-decoration-line", "text-underline-offset", "opacity"}
LATERAL = re.compile(r"^\.side-link:hover(, \.side-list:hover)?$")  # 0.76.0: as Categorias também são linhas da barra do lado


def hovers(css):
    """Cada regra com :hover: (seletor, [propriedades])."""
    for m in re.finditer(r":hover", css):
        i = m.start()
        a = max(css.rfind("}", 0, i), css.rfind("{", 0, i), css.rfind(";", 0, i), css.rfind("`", 0, i))
        b = css.find("{", i)
        c = css.find("}", b)
        sel = " ".join(css[a + 1:b].split())
        yield sel, [p.split(":")[0].strip() for p in css[b + 1:c].split(";") if ":" in p]


class Foco(unittest.TestCase):
    def test_o_teclas_marca_o_jeito_da_ultima_mexida(self):
        t = ler("teclas.js")
        self.assertIn('window.addEventListener("pointerdown", () => marcarFoco("ponteiro"), true);', t)
        self.assertIn('if (e.key === "Tab" || (/^(Arrow|Page)|^(Home|End)$/.test(e.key) && !escrevendo(ativo()))) marcarFoco("teclado");', t)

    def test_o_contorno_so_com_o_teclado(self):
        css = ler("styles.css")
        self.assertIn(":focus-visible { outline: 2px solid var(--accent-text); outline-offset: 2px; }", css)
        self.assertIn('html:not([data-foco="teclado"]) :focus-visible,\nhtml:not([data-foco="teclado"]) :has(> input:focus-visible) { outline: none !important; }', css)
        self.assertIn(".linha:focus-visible, .side-link:focus-visible, .menu-row:focus-visible, .linha-tit > .tit:focus-visible { outline-offset: -2px; }", css)
        self.assertIn('html[data-foco="teclado"] .ss-opt:focus-visible{background:var(--ss-soft2)}', ler("selectsheet.js"))


class Mouse(unittest.TestCase):
    def test_passar_o_mouse_nao_pinta_nada(self):
        for nome in ("styles.css", "selectsheet.js"):
            for sel, props in hovers(ler(nome)):
                if "@media (hover" in sel or LATERAL.search(sel):
                    continue
                with self.subTest(arquivo=nome, sel=sel):
                    self.assertEqual([p for p in props if p not in PODE], [])


class Escolhas(unittest.TestCase):
    def test_a_busca_que_nao_acha_diz_a_frase_da_familia(self):
        self.assertIn('nada.textContent = "Nada com esse nome. Tente outra palavra.";', ler("selectsheet.js"))


class Agora(unittest.TestCase):
    def test_o_abrir_tudo_dos_cartoes(self):
        app = ler("app.js")
        agora = app[app.index("function telaAgora()"):app.index("/* ---------- Buscar */")]
        self.assertIn("""h += '<div class="dobrar-linha agora-dobrar"><button type="button" class="dobrar-tudo" data-cabecas=".card > .rot" data-escopo="#app" data-min="1" hidden></button></div>';""", agora)
        self.assertLess(agora.index("agora-dobrar"), agora.index('<div class="g-mosaico">${corpo}'), "antes dos cartões")


if __name__ == "__main__":
    unittest.main()
