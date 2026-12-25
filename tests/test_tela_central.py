"""0.59.0: o Claude e o Gemini pelo CorrerIA na tela (Mais › Configurações › Integrações › IA), com o servidor de verdade e o
CorrerIA de mentira do tests/test_central_ia.py: ligar «Usar com o CorrerIA» põe os dois nas caixas Para conversar e Para
ler fotos (na de pesquisar, 0.64.0, só com o CorrerIA que pesquisa); a escolhida que saiu fica na caixa só com o nome, que cabe fechada no celular de 390 px,
e o porquê vai no alto do cartão; o Uso da IA mostra os tokens de verdade, o custo e onde ficam o consumo e o limite."""
import os
import unittest

from tests import apoio, test_tela as T
from tests.apoio import S
from tests.test_central_ia import SAIU, USO, CorreriaFalso, central, com_fala

# o texto da opção escolhida cabe na caixa fechada (sem a seta): a largura do texto na fonte da caixa
CABE = """(sel) => { const s = document.querySelector(sel), c = getComputedStyle(s), o = s.options[s.selectedIndex];
  const g = document.createElement('canvas').getContext('2d'); g.font = `${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;
  const livre = s.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight);
  return { texto: o.textContent, largura: Math.ceil(g.measureText(o.textContent).width), livre: Math.floor(livre) }; }"""
OPCOES = "os => os.map(o => o.textContent)"
NOTA_CENTRAL = "Claude e Gemini pelo CorrerIA: o consumo e o custo ficam no Uso da IA do CorrerIA; o limite de cada app, em Chaves para os apps."
GEMINI = "Gemini: veja o consumo e o limite no Google AI Studio, em Dashboard › Usage. O saldo fica em Billing."


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class TelaCentral(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    padrao = T.TestTela.padrao

    def setUp(self):
        T.TestTela.setUp(self)
        self.cr = CorreriaFalso()
        self.addCleanup(self.cr.fechar)
        central(S.CENTRAL_ARQ, self.cr.url)

    def abrir(self, largura=390, tema="dark"):
        pg = T.TestTela.abrir(self, largura, tema)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#ia .status:not(.manual)")
        return pg

    def opcoes(self, pg, sel):
        return pg.eval_on_selector_all(f"{sel} option", OPCOES)

    def status(self, pg, texto):
        pg.wait_for_function("t => [...document.querySelectorAll('#ia .status')].some(p => p.textContent === t)", arg=texto)

    def test_as_caixas_a_escolhida_e_a_que_saiu(self):
        pg = self.abrir()
        self.assertEqual(self.opcoes(pg, "#ia-conversa"), ["Padrão do Home Assistant", "IA simulada (teste)"], "sem o CorrerIA ligado: só as do Home Assistant")
        pg.click("#correria [data-a=aj][data-k=correria]")
        pg.wait_for_function("() => document.querySelectorAll('#ia-conversa option').length === 4")
        # 0.60.0 (os textos da família, «sim, pode seguir»): o texto de cima e, ligado e sem pedido, o que fazer
        self.assertIn("Veja e mude a lista da casa pela Conversa do CorrerIA, pelo WhatsApp ou por outra IA.", pg.inner_text("#correria"))
        self.assertEqual(pg.inner_text("#correria .correria-uso"), "Nenhum pedido. Faça um pedido na Conversa do CorrerIA.")
        self.assertEqual(self.opcoes(pg, "#ia-conversa"), ["Padrão do Home Assistant", "IA simulada (teste)", "Claude pelo CorrerIA", "Gemini pelo CorrerIA"])
        self.assertEqual(self.opcoes(pg, "#ia-fotos"), ["Igual à de conversar", "IA simulada (teste)", "Claude pelo CorrerIA", "Gemini pelo CorrerIA"])
        self.assertEqual(self.opcoes(pg, "#ia-pesquisa"), ["Igual à de conversar", "IA simulada (teste)"], "pelo CorrerIA, a IA não busca na web")
        pg.select_option("#ia-conversa", "correria.claude")
        self.status(pg, "Pronta. Usando Claude pelo CorrerIA.")
        self.assertEqual(S.ler()["ajustes"]["ia_conversa"], "correria.claude")
        self.assertIn("O Claude pelo CorrerIA não pesquisa na internet: escolha aqui uma do Home Assistant com a busca na web.", pg.inner_text("#ia"))
        os.remove(S.CENTRAL_ARQ)  # a chave saiu do CorrerIA
        pg.click("#ia [data-a=ia-verificar]")
        self.status(pg, SAIU)
        self.assertEqual(pg.eval_on_selector("#ia .status", "p => p.className"), "status erro", "o porquê no alto do cartão")
        self.assertEqual((self.opcoes(pg, "#ia-conversa")[-1], pg.input_value("#ia-conversa")), ("Claude pelo CorrerIA", "correria.claude"),
                         "fica escolhida, só com o nome: nunca outra no lugar")
        cabe = pg.evaluate(CABE, "#ia-conversa")
        self.assertEqual(cabe["texto"], "Claude pelo CorrerIA")
        self.assertLessEqual(cabe["largura"], cabe["livre"], f"390 px: o nome cabe na caixa fechada ({cabe})")
        self.padrao(pg, "a IA com o CorrerIA")
        # desligar o CorrerIA: as dois saem das caixas, a escolhida fica
        central(S.CENTRAL_ARQ, self.cr.url)
        pg.click("#correria [data-a=aj][data-k=correria]")
        pg.wait_for_function("() => document.querySelectorAll('#ia-fotos option').length === 2")
        self.status(pg, SAIU)
        self.assertEqual(self.opcoes(pg, "#ia-conversa"), ["Padrão do Home Assistant", "IA simulada (teste)", "Claude pelo CorrerIA"])

    def test_pesquisar_pelo_correria_que_pesquisa(self):
        """0.64.0 (o dono: «nao aparece a opção no pesquisar na internet para o claude direto pelo correria»): com o CorrerIA
        que pesquisa, o Claude e o Gemini de lá também na caixa Para pesquisar na internet, e a nota fala só das do Home
        Assistant."""
        central(S.CENTRAL_ARQ, self.cr.url, pesquisar=True)
        pg = self.abrir()
        pg.click("#correria [data-a=aj][data-k=correria]")
        pg.wait_for_function("() => document.querySelectorAll('#ia-pesquisa option').length === 4")
        self.assertEqual(self.opcoes(pg, "#ia-pesquisa"), ["Igual à de conversar", "IA simulada (teste)", "Claude pelo CorrerIA", "Gemini pelo CorrerIA"])
        pg.select_option("#ia-conversa", "correria.claude")
        self.status(pg, "Pronta. Usando Claude pelo CorrerIA.")
        self.assertEqual(pg.inner_text("#ia .nota"), "Para pesquisar, as IAs do Home Assistant precisam da busca na web ligada lá.",
                         "a de conversar pelo CorrerIA pesquisa: sem o aviso de antes")
        pg.select_option("#ia-pesquisa", "correria.gemini")
        pg.wait_for_function("() => document.querySelector('#ia-pesquisa').value === 'correria.gemini'")
        for _ in range(50):
            if S.ler()["ajustes"]["ia_pesquisa"] == "correria.gemini":
                break
            pg.wait_for_timeout(100)
        self.assertEqual(S.ler()["ajustes"]["ia_pesquisa"], "correria.gemini", "a de pesquisar pelo CorrerIA, guardada")
        self.padrao(pg, "pesquisar pelo CorrerIA")

    def test_falar_pelo_gemini(self):
        """0.82.0: o Gemini do CorrerIA na Fala para texto; escolhido, a tela diz para onde o áudio vai."""
        com_fala(S.CENTRAL_ARQ)
        pg = self.abrir(320, "light")
        self.assertNotIn("Gemini pelo CorrerIA", self.opcoes(pg, "#fala-motor"), "sem o Usar com o CorrerIA")
        pg.click("#correria [data-a=aj][data-k=correria]")
        pg.wait_for_selector("#fala-motor option[value='correria.gemini']", state="attached")
        self.assertEqual(self.opcoes(pg, "#fala-motor")[-1], "Gemini pelo CorrerIA")
        self.assertEqual(pg.locator("#falar .campo .ajuda").count(), 0)
        pg.select_option("#fala-motor", "correria.gemini")
        pg.wait_for_selector("#falar .campo .ajuda")
        self.assertEqual(pg.inner_text("#falar .campo .ajuda"), "O áudio vai para o Google. No nível grátis, o Google usa o áudio para melhorar os produtos dele.")
        self.assertEqual(pg.inner_text("#falar .status"), "Pronto para ouvir · Transcreve com Gemini pelo CorrerIA.")
        self.assertEqual(S.ler()["ajustes"]["fala"], "correria.gemini")
        self.padrao(pg, "Falar pelo Gemini, 320 px")

    def test_a_de_fotos_que_saiu_e_o_uso_da_ia(self):
        central(S.CENTRAL_ARQ, self.cr.url, ia=("correria.claude",))
        S.mudar_ajustes({"correria": True, "ia_fotos": "correria.gemini"})
        S.USO.registrar("conversa", 4000, 400, 2.0, None, ia="correria.claude", uso=USO)
        S.USO.registrar("conversa", 4000, 400, 1.0, None, ia="ai_task.simulada")
        pg = self.abrir(320, "light")
        self.status(pg, SAIU.replace("Claude", "Gemini"))
        self.assertEqual(pg.eval_on_selector_all("#ia .status", "ps => ps.map(p => p.textContent)"),
                         ["Pronta. Usando a padrão do Home Assistant.", SAIU.replace("Claude", "Gemini")], "a IA segue pronta; o cartão diz qual saiu")
        self.assertEqual((self.opcoes(pg, "#ia-fotos")[-1], pg.input_value("#ia-fotos")), ("Gemini pelo CorrerIA", "correria.gemini"))
        cabe = pg.evaluate(CABE, "#ia-fotos")
        self.assertLessEqual(cabe["largura"], cabe["livre"], f"320 px: o nome cabe ({cabe})")
        pg.wait_for_selector("#uso-ia .uso-tiles")
        pg.click("#uso-ia details.uso-ult:not(.uso-onde) summary")  # 0.68.1: a dobra Onde ver o consumo e o saldo vem antes
        ult = pg.eval_on_selector_all("#uso-ia details.uso-ult:not(.uso-onde) li", "ls => ls.map(l => l.innerText.replace(/\\s+/g, ' '))")
        self.assertIn("Claude pelo CorrerIA", ult[1])
        self.assertIn("2 s · 1,5 mil tokens · US$ 0,0042 ·", ult[1], "os tokens de verdade (sem o ≈) e o custo")
        self.assertIn("≈ 1,1 mil tokens ·", ult[0], "pelo Home Assistant, os tokens estimados e sem custo")
        self.assertNotIn("US$", ult[0])
        notas = pg.text_content("#uso-ia")  # 0.68.1: as notas ficam na dobra fechada
        self.assertIn("Quantas vezes o app usou a IA, dia a dia.", notas)
        self.assertIn(NOTA_CENTRAL, notas)
        self.assertNotIn("Claude Console", notas, "o Claude pelo CorrerIA não é o do Claude Console")
        self.padrao(pg, "o Uso da IA com o CorrerIA, 320 px")

    def test_o_uso_da_ia_so_pelo_correria(self):
        """0.60.0 (o dono: "quando coloquei as opções DIRETO na ia ele deixou somente aquele informativo lá embaixo, que é o
        certo … ajustar em todos os apps"): a de conversar pelo CorrerIA (a de ler fotos e a de pesquisar, vazias, são a de
        conversar, e a de pesquisar pelo CorrerIA não pesquisa): só a nota do CorrerIA, mesmo com pedidos de antes ao
        Gemini do Home Assistant. Com a de pesquisar no Home Assistant, a nota do Gemini volta. Os Últimos pedidos sempre
        por último, depois das notas."""
        S.mudar_ajustes({"correria": True, "ia_conversa": "correria.claude"})
        S.USO.registrar("conversa", 4000, 400, 2.0, None, ia="correria.claude", uso=USO)
        S.USO.registrar("pesquisa", 4000, 400, 1.0, None, ia="ai_task.google_gemini")
        pg = self.abrir()
        pg.wait_for_selector("#uso-ia .uso-tiles")
        # 0.68.1: sem a nota embaixo do custo (o dono: «pode tirar fora esse comentário»): todas as notas do cartão
        NOTAS = "() => [...document.querySelectorAll('#uso-ia .nota')].map(p => p.textContent)"
        # 0.68.1 (o dono: "coloca isso dentro de uma sessão de informação retrátil"): as notas na dobra Onde ver o consumo e o saldo
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-onde", "d => [d.open, d.querySelector('summary').textContent.trim()]"), [False, "Onde ver o consumo e o saldo"])
        self.assertEqual(pg.evaluate(NOTAS), [NOTA_CENTRAL], "só a nota do CorrerIA")
        self.assertEqual(pg.eval_on_selector_all("#uso-ia .uso-custo li b", "bs => bs.map(b => b.textContent)"), ["OdisseIA: Conversa por chat"],
                         "0.68.1: o custo com o nome do app")
        self.assertEqual(pg.locator("#uso-ia .uso-tipos").count(), 0, "0.68.1: sem o Em 7 dias")
        self.assertIn("Conversa por chat e pesquisa na internet", pg.text_content("#uso-ia details.uso-ult:not(.uso-onde)"), "0.68.1: o nome do tipo")
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-ult:not(.uso-onde)", "d => d.nextElementSibling"), None, "os Últimos pedidos no fim")
        pg.select_option("#ia-pesquisa", "ai_task.simulada")
        pg.wait_for_function("n => document.querySelectorAll('#uso-ia .nota').length === n", arg=2)
        self.assertEqual(pg.evaluate(NOTAS), [NOTA_CENTRAL, GEMINI], "a de pesquisar pelo Home Assistant: o Gemini de antes conta")
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-ult:not(.uso-onde)", "d => d.nextElementSibling"), None)
        self.padrao(pg, "o Uso da IA só pelo CorrerIA")


if __name__ == "__main__":
    unittest.main()
