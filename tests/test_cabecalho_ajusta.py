"""0.35.0 (o dono: "deixar o cabeçalho dos outros apps igual do correria, onde ele se adequa ao tamanho da tela, do zoom"):
no computador, o alto é uma grade como o do CorrerIA: o OdisseIA e o título à esquerda, os botões à direita, que quebram a
linha e, sem lugar para os nomes (a janela estreita, o zoom), o Conversar e o Falar ficam só com o ícone (o Adicionar fica
com o nome). A coluna dos botões guarda o lugar deles, e um título comprido quebra em vez de ficar embaixo deles.
"""
import os
import re
import unittest

WWW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "odisseia", "app", "www")


def ler(nome):
    with open(os.path.join(WWW, nome), encoding="utf-8") as f:
        return re.sub(r"\s+", " ", f.read())


CSS = ler("styles.css")
APP = ler("app.js")


class TestCabecalhoAjusta(unittest.TestCase):
    def test_os_botoes_numa_caixa(self):
        self.assertIn('</p><div class="top-acts">', APP)
        self.assertIn(".mh-row > .top-acts { display: contents; }", CSS)

    def test_a_grade_com_o_minimo_dos_botoes(self):
        self.assertRegex(CSS, r"\.cab-tela \{ display: grid; grid-template-columns: minmax\(0, max-content\) minmax\(240px, 1fr\);")
        self.assertIn(".cab-tela > .mh-row { display: contents; }", CSS)

    def test_os_botoes_quebram_a_linha_e_medem_a_largura(self):
        self.assertRegex(CSS, r"\.cab-tela \.mh-row > \.top-acts \{ grid-column: 2; grid-row: 1 / span 3;[^}]*flex-wrap: wrap; justify-content: flex-end;[^}]*min-width: 0; container-type: inline-size; \}")

    def test_sem_lugar_so_o_icone(self):
        self.assertRegex(CSS, r"@container \(max-width: 340px\) \{[^@]*\.mh-row \.top-acts > \.chat-top \.top-lbl, \.mh-row \.top-acts > \.mic-top \.top-lbl \{ display: none; \}")


if __name__ == "__main__":
    unittest.main()
