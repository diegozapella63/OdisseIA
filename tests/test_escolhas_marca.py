"""0.32.0, dois padrões da família (o PADROES.md), lidos no app.js e no styles.css:

- «Escolhas em botões» (o dono: "colocar os botões no modelo padrão… esse jeito sem borda não fica bom"; "Em todo lugar"):
  as barras de escolhas (.seg, .modo, .temas) são feitas de botões com a borda, a marcada cheia na cor do app.
- «O alto das telas» (o dono: "quando eu clicar no ícone (vale para todos apps) ir para a janela inicial"): o ícone e o
  nome do app, no alto e na barra lateral, são o botão que leva ao Agora.
"""
import os
import re
import unittest

WWW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "odisseia", "app", "www")


def ler(nome):
    with open(os.path.join(WWW, nome), encoding="utf-8") as f:
        return f.read()


CSS = ler("styles.css")
APP = ler("app.js")


def regra(sel):
    m = re.search(r"^" + re.escape(sel) + r"\s*\{([^}]*)\}", CSS, re.M)
    assert m, sel
    return m.group(1)


class Escolhas(unittest.TestCase):
    def test_as_barras_sem_fundo_cinza(self):
        for sel in (".seg", ".modo", ".temas"):
            r = regra(sel)
            self.assertNotIn("background", r, sel)
            self.assertNotIn("padding", r, sel)

    def test_cada_botao_com_borda_e_o_marcado_na_cor_do_app(self):
        for sel in (".seg", ".modo", ".temas"):
            self.assertIn("border: 1.5px solid var(--line-2)", regra(sel + " button"), sel)
            on = regra(sel + " button.on")
            self.assertIn("background: var(--accent)", on, sel)
            self.assertIn("color: var(--on-accent)", on, sel)
            self.assertNotIn("box-shadow", on, sel)
            self.assertNotIn(':root[data-theme="dark"] ' + sel + " button.on", CSS)
        self.assertIn("color: inherit", regra(".temas button.on .ic"))

    def test_as_pessoas_duas_por_linha(self):
        self.assertIn("repeat(2, minmax(0, 1fr))", regra(".escolhas"))


class Icones(unittest.TestCase):
    def test_nenhum_css_esconde_o_icone_de_um_botao(self):
        """0.75.0 (o dono: "Cadê os ícones no botão adicionar? Todo. Botões devem ter ícone"; o PADROES.md: nenhum CSS esconde o
        ícone de um botão por falta de lugar): quem decide, medindo, é só o semcorte.js. Só as abas das Configurações podem."""
        some = []
        for sels, corpo in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)):
            if not re.search(r"display:\s*none", corpo):
                continue
            for s in re.split(r",(?![^()]*\))", sels):
                fim = re.split(r"[\s>+~]+(?![^()]*\))", s.strip())[-1]  # o que a regra esconde: o último pedaço do seletor
                if re.match(r"svg\b", fim) or re.search(r"\.(ic|[\w-]*-ic|ic-[\w-]+)(?![\w-])", re.sub(r":(not|has|is|where)\([^()]*\)", "", fim)):
                    some.append(s.strip())
        self.assertEqual(some, [".abas-wrap.cfg .abas .ic-s"])


class Marca(unittest.TestCase):
    def test_o_alto_e_a_barra_lateral_levam_ao_agora(self):
        # 0.40.0: a classe é ir-inicio (a .marca é a marca redonda do Selecionar)
        botao = ('<button type="button" class="{} ir-inicio" data-a="ir" data-v="agora" tabindex="-1" '
                 'aria-label="Ir para o Agora" title="Agora">${{ICONE_APP}}Odisse<span>IA</span></button>')
        self.assertIn(botao.format("brand"), APP)
        self.assertIn(botao.format("side-brand").replace("Odisse<span>IA</span>", "${CURTO ? '' : 'Odisse<span>IA</span>'}"), APP)  # recolhida, só o ícone
        self.assertNotIn('<span class="brand">', APP)
        self.assertNotIn('<div class="side-brand">', APP)
        self.assertIn("ir: el => ir(el.dataset.v),", APP)
        self.assertIn("tela: 'agora'", APP)

    def test_o_botao_nao_muda_o_desenho(self):
        r = regra("button.ir-inicio")
        self.assertNotIn("font", r)
        self.assertIn("display: block; width: 100%", regra("button.side-brand.ir-inicio"))


if __name__ == "__main__":
    unittest.main()
