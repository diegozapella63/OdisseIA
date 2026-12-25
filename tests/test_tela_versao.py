"""0.87.0, na tela: o Novidades da versão, no Sobre (a que está rodando e, numa linha que dobra, as de antes), e o Criar backup sozinho, em
Configurações › Dados. O mesmo servidor de mentira do tests/test_tela.py; títulos inventados."""
import json
import unittest
from unittest import mock

from tests import apoio
from tests import test_tela as T
from tests.apoio import S

MEDIDAS = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), c = r('#versao'), l = r('#versao .versao-l'), d = r('#versoes-l');
  return { linha: Math.round(d.top - l.bottom), fim: Math.round(c.bottom - d.bottom), alto: Math.round(d.height) }; }"""


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Versao(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    padrao = T.TestTela.padrao

    def abrir(self, *toques, largura=390, tema="light", antes=None):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme=tema)
        self.addCleanup(pg.close)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        if antes:
            antes(pg)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        for s in ("#nav [data-v=mais]" if largura < 1000 else "#lado [data-v=mais]", *toques):
            pg.click(s)
        return pg

    def tearDown(self):
        self.assertEqual(self.erros, [], "nenhum erro na página")

    def test_novidades_da_versao(self):
        esta, *antes = S.DA_VERSAO
        for largura, tema in ((390, "light"), (320, "dark"), (1280, "dark")):
            with self.subTest(largura=largura):
                pg = self.abrir("[data-a=sobre]", largura=largura, tema=tema)
                pg.wait_for_selector("#versao")
                self.assertEqual(pg.evaluate("[...document.querySelectorAll('#app > *')].map(e => e.id || e.classList[0]).slice(-5)"),
                                 ["sobre-topo", "versao", "porque", "apps", "btn"], "logo embaixo da marca")
                self.assertEqual(pg.inner_text("#versao > .rot").strip(), "Novidades da versão")
                self.assertEqual(pg.locator("#versao .versao-n").all_inner_texts(), [f"Versão {S.VERSAO}"], "só a que está rodando")
                self.assertEqual(pg.locator("#versao .versao-l > li").count(), len(esta["itens"]))
                self.assertEqual(pg.locator("#versao .versao-l > li b").count(), sum(i.count("**") // 2 for i in esta["itens"]), "o que vem entre ** sai em negrito")
                self.assertNotIn("**", pg.inner_text("#versao"))
                self.assertEqual(pg.evaluate(MEDIDAS), {"linha": 12, "fim": 11, "alto": 40}, "com os 10 px de folga da linha, os 20 px de sempre no fim do cartão")
                # a linha abre e fecha as de antes, sem sair do lugar nem perder o foco
                # no meio da tela: conforme o tamanho da versão, a linha parava atrás da barra de baixo, e o toque do teste rolava a tela
                pg.evaluate("document.querySelector('#versoes-l').scrollIntoView({ block: 'center' })")
                alto = pg.evaluate("document.querySelector('#versoes-l').getBoundingClientRect().top")
                self.assertEqual((pg.get_attribute("#versoes-l", "aria-expanded"), pg.inner_text("#versoes-l").strip()), ("false", "Versões anteriores"))
                pg.click("#versoes-l")
                pg.wait_for_selector("#versao .versoes")
                self.assertEqual(pg.locator("#versao .versoes .versao-n").all_inner_texts(), [f"Versão {v['versao']}" for v in antes])
                self.assertEqual(pg.get_attribute("#versoes-l", "aria-expanded"), "true")
                self.assertAlmostEqual(pg.evaluate("document.querySelector('#versoes-l').getBoundingClientRect().top"), alto, delta=1)
                self.padrao(pg, f"Sobre, {largura} px")
                pg.click("#versoes-l")
                pg.wait_for_selector("#versao .versoes", state="detached")
                # o cartão fecha como os outros e entra na conta do Fechar tudo
                pg.wait_for_selector("#app .dobrar-tudo:has-text('Fechar tudo')")
                pg.click("#app .dobrar-tudo")
                pg.wait_for_selector("#versao.fechada")
                self.assertFalse(pg.locator("#versao .versao-l").is_visible())
                pg.close()

    def test_o_que_vem_do_arquivo_e_texto(self):
        """O negrito é só o par de **; o resto sai como está escrito. Sem versões, ou sem resposta, o Sobre fica sem o cartão."""
        def responde(**x):
            return lambda pg: pg.route("**/api/novidades/versao", lambda rota: rota.fulfill(**x))
        um = {"versoes": [{"versao": "9.9.9", "itens": ["**Lista**: agora <i>em duas</i> & três", "um ** solto"]}]}
        pg = self.abrir("[data-a=sobre]", antes=responde(json=um))
        pg.wait_for_selector("#versao")
        self.assertEqual(pg.locator("#versao .versao-l > li").all_inner_texts(), ["Lista: agora <i>em duas</i> & três", "um ** solto"])
        self.assertEqual((pg.locator("#versao li b").count(), pg.locator("#versao li i").count(), pg.locator("#versoes-l").count()), (1, 0, 0), "uma versão só: sem a linha")
        for x in ({"json": {"versoes": []}}, {"status": 500, "body": json.dumps({"erro": "não deu"})}):
            pg = self.abrir(antes=responde(**x))
            with pg.expect_response("**/api/novidades/versao"):
                pg.click("[data-a=sobre]")
            pg.wait_for_selector("#porque")
            pg.wait_for_timeout(200)
            self.assertEqual((pg.locator("#versao").count(), pg.locator("#toast.ver, #toast.on").count()), (0, 0), str(x))

    def test_criar_backup_sozinho(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        dados = ("[data-a=ir-config]", "[data-a=aba][data-v=dados]")
        sw = "#app .sw[data-k=backup_auto]"
        pg = self.abrir(*dados)
        pg.wait_for_selector(sw)
        self.assertEqual((pg.get_attribute(sw, "aria-checked"), pg.get_attribute(sw, "aria-label")), ("true", "Criar backup sozinho"), "ligado de início")
        self.assertEqual(pg.evaluate("s => [...document.querySelector(s).closest('.linha-sw').querySelectorAll(':scope > div > *')].map(e => e.textContent.trim())", sw),
                         ["Criar backup sozinho", "Um por semana. Ficam os 10 últimos."])
        # no cartão do backup, 18 px embaixo dos botões
        self.assertEqual(pg.evaluate("""s => { const l = document.querySelector(s).closest('.linha-sw'), a = l.previousElementSibling; return [a.className.split(' ')[0], l.closest('.card').querySelector('.rot').textContent.trim(),
            Math.round(l.getBoundingClientRect().top - a.getBoundingClientRect().bottom)]; }""", sw), ["acoes", "Backup na pasta share", 18])
        self.padrao(pg, "Dados")
        pg.click(sw)
        pg.wait_for_selector(sw + "[aria-checked=false]")
        self.assertFalse(S.ler()["ajustes"]["backup_auto"])
        self.assertEqual(S.backups(), [])
        # ligou de novo: já cria um, que aparece no Ver backups
        pg.click(sw)
        pg.wait_for_selector(sw + "[aria-checked=true]")
        for _ in range(50):
            if S.backups():
                break
            pg.wait_for_timeout(100)
        self.assertEqual(len(S.backups()), 1)
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector("#janela .zips li")
        self.assertIn(S.backups()[0]["nome"], pg.inner_text("#janela .zips"))
        for larg in (320, 1280):
            apoio.tamanho(pg, larg, 800)
            self.assertFalse(pg.evaluate("document.documentElement.scrollWidth > innerWidth"), f"{larg} px: nada sai da tela")

    def test_o_backup_sozinho_parado(self):
        """Com menos de 2 GB livres, o recado entre os botões e a chave, com 18 px dos dois lados; com a chave desligada, nada."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        dados, recado = ("[data-a=ir-config]", "[data-a=aba][data-v=dados]"), "#backup .status"
        pg = self.abrir(*dados)
        pg.wait_for_function("() => document.querySelector('#backup .sw')")
        self.assertEqual(pg.locator(recado).count(), 0, "com espaço, nenhum recado")
        with mock.patch.object(S, "espaco_livre", return_value=1_500_000_000):
            for largura in (320, 390, 1280):
                with self.subTest(largura=largura):
                    pg = self.abrir(*dados, largura=largura, tema="dark" if largura == 390 else "light")
                    pg.wait_for_selector(recado)
                    self.assertEqual(pg.inner_text(recado).strip(), "O backup sozinho está parado: há menos de 2\xa0GB livres no Home Assistant. Libere espaço.", "o 2 e o GB na mesma linha")
                    self.assertEqual(pg.evaluate("""s => { const r = document.querySelector(s), c = e => e.getBoundingClientRect(), a = r.previousElementSibling, d = r.nextElementSibling;
                        return [a.className.split(' ')[0], Math.round(c(r).top - c(a).bottom), d.className, Math.round(c(d).top - c(r).bottom)]; }""", recado), ["acoes", 18, "linha-sw", 18])
                    self.assertTrue(pg.is_enabled("#app [data-a=backup]"), "o botão continua valendo")
                    self.padrao(pg, "Dados, sem espaço")
            pg.click("#app .sw[data-k=backup_auto]")
            pg.wait_for_selector("#app .sw[data-k=backup_auto][aria-checked=false]")
            self.assertEqual(pg.locator(recado).count(), 0, "desligado, nada a dizer")

    def test_com_os_dados_sem_abrir(self):
        """A chave fica apagada, como o Criar backup: guardaria uma lista vazia."""
        def fora(pg):
            pg.route("**/api/estado", lambda rota: rota.fulfill(json=dict(rota.fetch().json(), nao_abriu=True, titulos=[])))
        pg = self.abrir("[data-a=ir-config]", "[data-a=aba][data-v=dados]", antes=fora)
        pg.wait_for_selector("#nao-abriu")
        self.assertTrue(pg.is_disabled("#app .sw[data-k=backup_auto]"))
        self.assertTrue(pg.is_disabled("#app [data-a=backup]"))


if __name__ == "__main__":
    unittest.main()
