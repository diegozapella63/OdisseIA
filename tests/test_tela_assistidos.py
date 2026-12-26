"""OdisseIA 0.90.0, no navegador (a ideia OD-N02): Dados › Importar o que já vi: os passos de cada serviço, a pergunta da data, a procura com o
Parar, a conferência (Certos, Dúvidas e Não achei) e o Desfazer. O TMDB é de mentira e a casa é inventada (Ana e Beto)."""
import threading
import unittest
from unittest import mock

from tests import apoio, test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S

import tmdb as TM

HISTORICO = ('Title,Date\n"Mar de Estrelas: Temporada 1: À Deriva",21/11/2026\n"Mar de Estrelas: Temporada 1: A Partida",20/11/2026\nA Grande Viagem,25/12/2024\nThe Long Trip 2,24/12/2024\n'
             '"Casa no Morro: Temporada 1: Episódio 2",13/01/2024\n"Casa no Morro: Temporada 1: Episódio 1",12/01/2024\nFarol,11/01/2024\nTítulo que Ninguém Conhece,10/01/2024\n')


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Assistidos(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def setUp(self):
        I.Ingresso.setUp(self)
        S.guardar_chave(apoio.CHAVE)
        S.PROCURA["p"] = None
        S.esquecer_importacao()
        self.addCleanup(S.PROCURA.update, p=None)
        self.addCleanup(S.esquecer_importacao)

    def dados(self, largura=390, tema="light"):
        pg = self.abrir(largura, tema)
        pg.evaluate("localStorage.setItem('odisseia-aba', 'dados')")
        pg.reload()
        pg.click("[data-v=mais] >> visible=true")
        pg.click("#app [data-a=ir-config]")
        pg.wait_for_selector("#exportar")
        return pg

    def arquivo(self, pg, texto, nome="NetflixViewingHistory.csv"):
        with pg.expect_file_chooser() as f:
            pg.click(".folha [data-a=ass-arquivo]")
        f.value.set_files({"name": nome, "mimeType": "text/csv", "buffer": texto.encode()})

    def nomes(self):
        return {t["nome"]: (t["situacao"], t.get("visto_em"), t.get("ep"), t["quem"]) for t in S.ler()["titulos"]}

    def test_da_netflix_ate_o_desfazer(self):
        for largura, tema in ((390, "light"), (320, "dark"), (1280, "light")):
            with self.subTest(largura=largura):
                self.casa(quem=True)
                pg = self.dados(largura, tema)
                self.assertEqual(pg.locator("#assistidos .escolha").all_inner_texts(), ["Netflix", "Prime Video", "Outro"])
                if largura > 1000:
                    self.assertEqual(len({round(b["y"]) for b in (x.bounding_box() for x in pg.locator("#assistidos .escolha").all())}), 1, "no computador, os três numa linha")
                self.padrao(pg, "o cartão Importar o que já vi")
                pg.click("#assistidos [data-v=netflix]")
                self.assertEqual(pg.get_attribute(".folha .passos a", "href"), "https://www.netflix.com/settings/viewed")
                self.assertEqual(pg.locator(".folha [data-a=ass-quem].on").all_inner_texts(), ["Ana"], "quem está usando já vem marcado")
                self.arquivo(pg, HISTORICO)
                pg.wait_for_selector(".folha [data-a=ass-marcar]")
                self.assertEqual(pg.locator(".folha [data-a=ass-aba]").all_inner_texts(), ["Certos 4", "Dúvidas 1", "Não achei 1"])
                linha = pg.inner_text(".folha .tit:has-text('Mar de Estrelas')").split("\n")
                self.assertEqual([x for x in linha if x], ["Mar de Estrelas", "Série · 2023 · 21/11/2026", "Parou em T1 E2"])
                self.assertIn("Série inteira", pg.inner_text(".folha .tit:has-text('Casa no Morro')"))
                self.assertEqual(pg.inner_text("[data-a=ass-gravar]"), "Importar 4 títulos")
                self.padrao(pg, "os Certos")
                pg.click(".folha .tit:has-text('A Grande Viagem 2')")
                self.assertEqual(pg.inner_text("[data-a=ass-gravar]"), "Importar 3 títulos")
                pg.click("[data-a=ass-todos]")
                self.assertTrue(pg.is_disabled("[data-a=ass-gravar]"))
                pg.click("[data-a=ass-todos]")
                self.assertEqual(pg.inner_text("[data-a=ass-gravar]"), "Importar 4 títulos")
                pg.click(".folha .tit:has-text('A Grande Viagem 2')")
                pg.click("[data-a=ass-aba][data-v=duvida]")
                pg.click("[data-a=ass-opcao]")
                self.assertEqual((pg.get_attribute("[data-a=ass-opcao]", "aria-pressed"), pg.inner_text("[data-a=ass-gravar]")), ("true", "Importar 4 títulos"))
                pg.click("[data-a=ass-opcao]")
                self.assertEqual(pg.inner_text("[data-a=ass-gravar]"), "Importar 3 títulos", "tocar de novo desmarca")
                pg.click("[data-a=ass-opcao]")
                self.padrao(pg, "as Dúvidas")
                pg.click("[data-a=ass-aba][data-v=nada]")
                pg.wait_for_selector(".folha .mem-lista li")
                self.assertIn("Título que Ninguém Conhece", pg.inner_text(".folha .mem-lista"))
                self.assertEqual(S.ler()["titulos"], [], "nada entrou até aqui")
                pg.click("[data-a=ass-gravar]")
                pg.wait_for_selector(".folha", state="detached")
                pg.wait_for_selector(".ass-ultima")
                self.assertIn("24/11/2026: 4 títulos entraram.", pg.inner_text(".ass-ultima"))
                n = self.nomes()
                self.assertEqual(n["Mar de Estrelas"], ("quero", None, 2, ["person.ana"]))
                self.assertEqual((n["Farol Distante"][:2], n["Casa no Morro"][:3]), (("visto", "2024-01-11"), ("visto", "2024-01-13", 2)))
                self.assertNotIn("A Grande Viagem 2", n)
                pg.click(".ass-ultima [data-a=conf]")
                self.assertIn("4 títulos saem da lista", pg.inner_text(".ass-ultima"))
                self.padrao(pg, "a pergunta do Desfazer")
                pg.click("[data-a=ass-desfazer]")
                pg.wait_for_selector(".ass-ultima", state="detached")
                self.assertEqual(self.nomes(), {})
                pg.close()

    def test_a_pergunta_da_data_e_o_erro(self):
        self.casa(quem=False)
        pg = self.dados()
        pg.click("#assistidos [data-v=netflix]")
        self.assertEqual(pg.locator(".folha [data-a=ass-quem]").count(), 0, "sem o Marcar quem vê, não pergunta de quem é")
        self.arquivo(pg, "<!doctype html><p>a página salva")
        pg.wait_for_selector(".folha .status.erro")
        self.assertIn("Não achei títulos neste arquivo", pg.inner_text(".folha .status.erro"))
        self.arquivo(pg, "Title,Date\nA Grande Viagem,03/04/2024\n")
        pg.wait_for_selector("[data-a=ass-ordem]")
        self.assertEqual(pg.locator("[data-a=ass-ordem]").all_inner_texts(), ["3 de abril de 2024", "4 de março de 2024"])
        self.assertIn("03/04/2024", pg.inner_text(".folha"))
        self.padrao(pg, "a pergunta da data")
        pg.click("[data-a=ass-ordem][data-v=dma]")
        pg.wait_for_selector("[data-a=ass-marcar]")
        self.assertIn("03/04/2024", pg.inner_text("[data-a=ass-marcar]"))
        pg.click(".folha-pe [data-v=ass-cancelar]")
        pg.click(".folha-pe [data-a=conf-nao]")
        pg.click(".folha-pe [data-v=ass-cancelar]")
        pg.click(".folha-pe [data-v=cancelar]")
        pg.wait_for_selector(".folha .passos")
        self.assertIsNone(S.PROCURA["p"])
        pg.close()

    def test_o_prime_e_a_lista_colada(self):
        d = self.casa(I.filme(1, "A Grande Viagem", tmdb=101, situacao="visto"), I.filme(2, "Farol Distante", tmdb=103, situacao="visto", visto_em="2024-01-01"))
        del d
        pg = self.dados()
        pg.click("#assistidos [data-v=prime]")
        self.assertEqual(pg.locator(".folha a").evaluate_all("as => as.map(a => a.href)"), ["https://github.com/caret-collective/watch-history-exporter-for-amazon-prime-video", "https://www.primevideo.com/settings/watch-history"])
        self.padrao(pg, "os passos do Prime Video")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "", "nada abre o teclado sozinho")
        pg.click("[data-a=ass-ler]")
        self.assertEqual(pg.get_attribute("#ass-texto", "aria-invalid"), "true")
        pg.fill("#ass-texto", "25 de dezembro de 2025\nMar de Estrelas - Temporada 1\nEpisódios assistidos\nEpisódio 3: O Sinal\nExcluir episódios do histórico de exibição\nA Grande Viagem\nFarol Distante\n")
        pg.click("[data-a=ass-ler]")
        pg.wait_for_selector("[data-a=ass-marcar]")
        self.assertEqual(pg.locator("[data-a=ass-aba]").count(), 0, "só os certos: sem as abas")
        self.assertIn("1 título já está na lista, sem nada a mudar.", pg.inner_text(".folha"))
        self.assertIn("Na lista: ganha o dia", pg.inner_text(".folha .tit:has-text('A Grande Viagem')"))
        self.assertIn("Parou em T1 E3", pg.inner_text(".folha .tit:has-text('Mar de Estrelas')"))
        pg.click("[data-a=ass-gravar]")
        pg.wait_for_selector(".ass-ultima")
        self.assertIn("1 título entrou e 1 título da lista mudou.", pg.inner_text(".ass-ultima"))
        self.assertEqual(self.nomes()["A Grande Viagem"][1], "2025-12-25")
        pg.click("#assistidos [data-v=outro]")
        self.assertEqual(pg.input_value("#ass-texto"), "", "o texto de antes não fica")
        pg.close()

    def test_a_procura_segue_com_a_janela_fechada(self):
        self.casa()
        solta, n = threading.Event(), []

        def procurar(_s, nome, tipo=""):
            n.append(nome)
            if len(n) > 70:
                solta.wait(30)
            return [{"tmdb": len(n) + 1000, "tipo": "filme", "nome": nome, "original": nome, "ano": 2020, "capa": "", "votos": 5}]
        with mock.patch.object(TM.TMDB, "procurar", procurar):
            pg = self.dados()
            pg.click("#assistidos [data-v=outro]")
            pg.fill("#ass-texto", "\n".join(f"Cidade {i}" for i in range(100)))
            pg.click("[data-a=ass-ler]")
            pg.wait_for_selector(".folha [role=progressbar]")
            self.padrao(pg, "a procura")
            pg.click(".folha [data-a=fechar] >> nth=-1")
            pg.wait_for_selector(".folha", state="detached")
            self.assertRegex(pg.inner_text("#assistidos .status"), r"Procurando… \d+ de 100")
            pg.click("#assistidos [data-a=ass-abrir]")
            pg.click("[data-a=ass-ir][data-v=parar]")
            pg.wait_for_selector("[data-a=ass-ir][data-v=continuar]")
            self.assertRegex(pg.inner_text(".folha .status"), r"Parei em \d+ de 100\.")
            solta.set()
            pg.click("[data-a=ass-ir][data-v=continuar]")
            pg.wait_for_selector("[data-a=ass-gravar]:has-text('100 títulos')", timeout=20000)
            pg.wait_for_selector("[data-a=ass-mais]")
            self.assertEqual((pg.locator("[data-a=ass-marcar]").count(), pg.inner_text("[data-a=ass-mais]"), pg.inner_text("[data-a=ass-gravar]")), (60, "Ver mais (40)", "Importar 100 títulos"))
            pg.click("[data-a=ass-mais]")
            pg.wait_for_function("() => document.querySelectorAll('[data-a=ass-marcar]').length === 100")
            # sem o TMDB na hora de guardar: nada entra, e a tela diz
            with mock.patch.object(TM.TMDB, "detalhes", side_effect=TM.ErroTMDB("Não consegui falar com o TMDB agora.")):
                pg.click("[data-a=ass-gravar]")
                pg.wait_for_selector(".folha .status.erro")
            self.assertEqual((pg.inner_text(".folha .status.erro"), self.nomes()), ("Não consegui falar com o TMDB agora.", {}))
            pg.close()

    def test_quando_o_cartao_aparece(self):
        self.casa()
        S.guardar_chave("")
        pg = self.dados()
        self.assertIn("Falta a chave do TMDB.", pg.inner_text("#assistidos"))
        self.assertEqual(pg.locator("#assistidos .escolha").count(), 0)
        pg.close()
        self.casa(historico=False)
        pg = self.dados()
        self.assertEqual(pg.locator("#assistidos").count(), 0, "sem guardar o que foi concluído, não há onde pôr")
        pg.close()
        self.casa(tipos={"filme": False, "serie": False, "jogo": True, "livro": True})
        pg = self.dados()
        self.assertEqual(pg.locator("#assistidos").count(), 0)
        pg.close()


if __name__ == "__main__":
    unittest.main()
