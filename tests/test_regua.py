"""A régua da família (tests/regua.py) no OdisseIA: cada tela com nomes de 60 letras, em 320, 390 e 1280 px, nos dois temas."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regua import Regua
from tests import apoio
from tests.apoio import S


def clica(*alvos):
    """Cada alvo é um botão a tocar, um depois do outro (o que está à vista, na barra de baixo ou na do lado)."""
    def ir(pg):
        for a in alvos:
            pg.evaluate("(a) => { const L = [...document.querySelectorAll(a)], b = L.find((x) => x.getClientRects().length) || L[0]; if (!b) throw new Error('sem ' + a); b.click(); }", a)
            pg.wait_for_timeout(250)
    return ir


def aba(v):
    return clica("#nav [data-v=mais], #lado [data-v=mais]", "#app [data-a=ir-config]", f"#app [data-a=aba][data-v={v}]")


def mais(t):
    return clica("#nav [data-v=mais], #lado [data-v=mais]", f"#app [data-a=ir-{t}], #lado [data-v={t}]")


NAV = "#nav [data-v={0}], #lado [data-v={0}]"
TELAS = [("Agora", clica(NAV.format("agora"))), ("Mídias", clica(NAV.format("buscar"))), ("Concluídos", clica(NAV.format("vistos"))), ("Mais", clica(NAV.format("mais"))), ("Categorias", mais("categorias")),
         ("Gráficos", mais("graficos")), ("Relatório", mais("relatorio")), ("Integrações", aba("integracoes")), ("Dados", aba("dados")), ("Aparência", aba("aparencia")), ("Opções", aba("opcoes")), ("Sobre", clica("#nav [data-v=mais], #lado [data-v=mais]", "#app [data-a=sobre]")),
         ("um título", clica(NAV.format("agora"), "#app [data-a=abrir][data-id]"))]


class ReguaDaFamilia(unittest.TestCase):
    def test_todas_as_telas(self):
        url = apoio.Servidor.subir()
        apoio.limpar()
        apoio.fixar_hoje(self)
        S.guardar_chave(apoio.CHAVE)
        for t in ({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, {"tipo": "filme", "tmdb": 103, "situacao": "visto"}, {"tipo": "serie", "tmdb": 202, "situacao": "quero"}):
            S.adicionar(t, "person.ana")
        erros = Regua(url + "/", TELAS, pronto="#app .card", fora=["Ana", "Beto"], aceitos=[]).medir()
        self.assertEqual(erros, [], "\n" + "\n".join(erros))


if __name__ == "__main__":
    unittest.main()
