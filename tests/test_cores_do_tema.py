"""0.87.2: o verde, o amarelo e o vermelho dos avisos se leem nos dois temas: 4,5 de contraste no cartão e em cima da faixa da
própria cor (o limite de uma integração), pela conta das cores do styles.css. A régua mede as telas; aqui, também os estados que
ela não abre (o limite quase no fim, o limite estourado)."""
import os, re, unittest

CSS = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "odisseia", "app", "www", "styles.css"), encoding="utf-8").read()


def rgb(c):
    return [int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]


def mistura(cor, fundo, p):
    return [x * p + y * (1 - p) for x, y in zip(cor, fundo)]


def razao(a, b):
    def luz(c):
        r, g, b = (x / 255 / 12.92 if x / 255 <= 0.03928 else ((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    a, b = sorted((luz(a), luz(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def cores(bloco):
    """As cores de um tema: o nome e o hexadecimal, também o de início de um var(--ha-…)."""
    return {n: rgb(h) for n, h in re.findall(r"--([a-z0-9-]+):\s*(?:var\([^,]+,\s*)?(#[0-9a-fA-F]{6})", bloco)}


class CoresDoTema(unittest.TestCase):
    def test_o_verde_o_amarelo_e_o_vermelho_se_leem(self):
        escuro = cores(CSS[CSS.index(":root"):CSS.index(':root[data-theme="light"]')])
        claro = {**escuro, **cores(re.search(r':root\[data-theme="light"\] \{(.*?)\n\}', CSS, re.S).group(1))}
        for tema, c in (("claro", claro), ("escuro", escuro)):
            card2 = mistura(c["card"], c["text"], 0.95)
            for nome in ("good", "terc", "danger"):
                with self.subTest(tema=tema, cor=nome):
                    self.assertGreaterEqual(razao(c[nome], c["card"]), 4.5)
                    self.assertGreaterEqual(razao(c[nome], mistura(c[nome], card2, 0.12)), 4.5)


if __name__ == "__main__":
    unittest.main()
