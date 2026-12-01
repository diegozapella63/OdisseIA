"""A tela do OdisseIA no que o tests/test_tela.py não passa: as chaves do TMDB e do IGDB (trocar, cancelar, apagar), os
Dados (criar backup, restaurar, importar, começar do zero), a janela de um título (a situação, quem vê, apagar e o
Cancelar), as perguntas prontas da Conversa (fechar os grupos, a nova, o Padrão), a Memória da IA, o tema e as respostas
que falham. O mesmo servidor, o TMDB e o IGDB de mentira (títulos inventados) do tests/test_tela.py."""
import io
import json
import unittest
import zipfile

from tests import apoio, test_tela as T
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Mais(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp

    def abrir(self, largura=390, tema="dark", antes=None):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme=tema)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        # todos os avisos (o #toast), em ordem: dois que chegam juntos não se perdem
        pg.add_init_script("""addEventListener('DOMContentLoaded', () => { const t = document.querySelector('#toast'); window.__avisos = [];
            if (t) new MutationObserver(() => { const x = t.querySelector('.toast-t'); if (x) window.__avisos.push(x.textContent); }).observe(t, { childList: true, subtree: true }); });""")
        if antes:
            antes(pg)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        return pg

    def viu(self, pg, texto):
        pg.wait_for_function("t => (window.__avisos || []).includes(t)", arg=texto)

    def config(self, pg, aba=None):
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.wait_for_selector("#app .abas")
        if aba:
            pg.click(f"[data-a=aba][data-v={aba}]")
            pg.wait_for_selector(f"[data-a=aba][data-v={aba}].on")

    def test_chaves_do_tmdb_e_do_igdb(self):
        """O TMDB com a chave: Trocar abre o campo com o Cancelar; Salvar vazio pede a chave; Apagar tira. O IGDB: sem os dois
        campos, o aviso; com a conta, Trocar e Cancelar; Apagar tira."""
        pg = self.abrir()
        self.config(pg)
        pg.click("#tmdb [data-a=chave-trocar]")
        pg.click("#tmdb [data-a=chave-salvar]")
        self.viu(pg, "Cole a chave do TMDB.")
        pg.click("#tmdb [data-a=chave-cancelar]")
        pg.wait_for_selector("#tmdb [data-a=chave-trocar]")
        pg.click("#tmdb [data-a=chave-apagar]")
        pg.wait_for_selector("#tmdb #f-chave")
        self.assertEqual(pg.locator("#tmdb [data-a=chave-cancelar]").count(), 0, "sem chave, sem o Cancelar")
        pg.fill("#f-chave", apoio.CHAVE)
        pg.click("#tmdb [data-a=chave-salvar]")
        self.viu(pg, "Chave do TMDB funcionando.")
        pg.click("#igdb [data-a=igdb-salvar]")
        self.viu(pg, "Cole o Client ID e o Client Secret.")
        pg.fill("#f-igdb-id", apoio.IGDB_ID)
        pg.fill("#f-igdb-segredo", apoio.IGDB_SEGREDO)
        pg.click("#igdb [data-a=igdb-salvar]")
        self.viu(pg, "Conta do IGDB funcionando.")
        pg.click("#igdb [data-a=igdb-trocar]")
        pg.wait_for_selector("#igdb #f-igdb-id")
        pg.click("#igdb [data-a=igdb-cancelar]")
        pg.wait_for_selector("#igdb [data-a=igdb-trocar]")
        pg.click("#igdb [data-a=igdb-apagar]")
        pg.wait_for_selector("#igdb #f-igdb-id")
        self.assertIn("Client ID", pg.inner_text("#igdb"))

    def test_dados_backup_restaurar_importar_e_zerar(self):
        """Dados: Criar backup e restaurar ele pela janela Backups (Cancelar e Restaurar), importar um arquivo do Exportar (a
        confirmação, Cancelar e Importar), Começar do zero (Cancelar e Apagar tudo) e a versão que ficou antes."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        pg = self.abrir()
        self.config(pg, "dados")
        pg.click("#backup [data-a=backup]")
        self.viu(pg, "Backup criado")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha .zips li")
        pg.click(".folha .zips [data-a=conf]")
        pg.click(".folha [data-a=conf-nao]")
        pg.click(".folha .zips [data-a=conf]")
        pg.click(".folha [data-a=restaurar]")
        self.viu(pg, "Backup restaurado")
        # importar o próprio Exportar
        zipado = pg.evaluate("fetch('api/dados/exportar').then(r => r.arrayBuffer()).then(b => Array.from(new Uint8Array(b)))")
        self.assertTrue(zipfile.is_zipfile(io.BytesIO(bytes(zipado))))
        pg.click("#importar [data-a=escolher]")
        pg.set_input_files("#dados-arquivo", files=[{"name": "odisseia-backup.zip", "mimeType": "application/zip", "buffer": bytes(zipado)}])
        pg.wait_for_selector("#importar .conf-box")
        self.assertIn("odisseia-backup.zip", pg.inner_text("#importar"))
        pg.click("#importar [data-a=conf-nao]")
        pg.wait_for_selector("#importar [data-a=escolher]")
        pg.set_input_files("#dados-arquivo", files=[{"name": "odisseia-backup.zip", "mimeType": "application/zip", "buffer": bytes(zipado)}])
        pg.click("#importar [data-a=importar]")
        self.viu(pg, "Importado.")
        pg.click("#zerar [data-a=conf]")
        pg.click("#zerar [data-a=zerar]")
        self.viu(pg, "Tudo apagado. Uma cópia ficou em Versões anteriores.")
        self.assertEqual(S.ler()["titulos"], [])
        pg.click("[data-a=ver-zips][data-v=versoes]")
        pg.wait_for_selector(".folha .zips li")
        self.assertIn("antes de começar do zero", pg.inner_text(".folha .zips"))
        pg.click(".folha .zips li:first-child [data-a=conf]")
        pg.click(".folha [data-a=restaurar]")
        self.viu(pg, "Versão restaurada")
        self.assertEqual(len(S.ler()["titulos"]), 1, "a versão traz o título de volta")

    def test_titulo_situacao_quem_e_apagar(self):
        """A janela de um título: a situação (Visto), quem vê (um e depois todos), o Apagar pede a confirmação; o Cancelar
        fica; o Apagar tira da lista."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha .topo-tit")
        pg.click(".folha [data-a=sit][data-v=visto]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=visto].on")
        pg.click(".folha [data-a=quem][data-v='person.beto']")
        pg.wait_for_selector(".folha [data-a=quem][data-v='person.beto'].on")
        t = S.ler()["titulos"][0]
        self.assertEqual((t["situacao"], sorted(t["quem"])), ("visto", ["person.ana", "person.beto"]))
        pg.click(".folha [data-a=conf]")
        self.assertIn("da lista?", pg.inner_text(".folha .conf"))
        pg.click(".folha [data-a=conf-nao]")
        pg.wait_for_selector(".folha [data-a=conf]")
        pg.click(".folha [data-a=conf]")
        pg.click(".folha [data-a=apagar]")
        self.viu(pg, "Apagado.")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(S.ler()["titulos"], [])

    def test_perguntas_prontas_e_memoria(self):
        """Editar perguntas: os dois grupos fecham pelo título (o aparelho lembra), o Adicionar vazio não põe nada, uma nova
        entra; a Memória da IA: uma frase entra e sai pela lixeira; Verificar de novo a IA."""
        pg = self.abrir()
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha .conv-ideias")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        pg.click(".folha [data-a=perg-dobra][data-v=mais]")
        self.assertEqual(pg.locator(".folha .perg-modelo").count(), 0, "Mais perguntas fechado")
        pg.click(".folha [data-a=perg-dobra][data-v=prontas]")
        self.assertEqual(pg.locator(".folha .perg-txt").count(), 0, "Perguntas prontas fechado")
        pg.click(".folha [data-a=perg-dobra][data-v=prontas]")
        pg.click(".folha [data-a=perg-dobra][data-v=mais]")
        n = pg.locator(".folha .perg-txt").count()
        pg.click(".folha [data-a=perg-add]")
        self.assertEqual(pg.locator(".folha .perg-txt").count(), n, "vazia, nada entra")
        pg.fill("#perg-nova", "O que tem de bom hoje?")
        pg.click(".folha [data-a=perg-add]")
        pg.wait_for_function(f"document.querySelectorAll('.folha .perg-txt').length === {n + 1}")
        pg.click(".folha [data-a=perg-pronto]")
        pg.wait_for_selector(".folha [data-a=conv-ideia]:has-text('O que tem de bom hoje?')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.config(pg)
        pg.fill("#mem-texto", "Ana não gosta de terror")
        pg.click("[data-a=mem-add]")
        self.viu(pg, "Guardado na Memória da IA")
        pg.wait_for_selector("[data-a=mem-del]")
        pg.click("[data-a=mem-del]")
        pg.wait_for_selector("[data-a=mem-del]", state="detached")
        pg.click("[data-a=ia-verificar]")
        pg.wait_for_selector("#app .card")

    def test_tema_e_falhas(self):
        """O tema do aparelho (Claro e Escuro); e a resposta que falha: a Conversa que não abre, a Memória da IA que não grava."""
        pg = self.abrir(antes=lambda p: (p.route("**/api/conversa", lambda r: r.fulfill(status=500, json={"erro": "A conversa caiu."})),
                                         p.route("**/api/memoria-ia", lambda r: r.fulfill(status=500, json={"erro": "A memória caiu."}) if r.request.method == "POST" else r.continue_())))
        self.config(pg, "aparencia")
        pg.click("[data-a=tema][data-v=claro]")
        self.assertEqual(pg.get_attribute("html", "data-theme"), "light")
        pg.click("[data-a=tema][data-v=escuro]")
        self.assertEqual(pg.get_attribute("html", "data-theme"), "dark")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.fill("#mem-texto", "Uma frase")
        pg.click("[data-a=mem-add]")
        self.viu(pg, "A memória caiu.")
        pg.click("#app .chat-top")
        self.viu(pg, "A conversa caiu.")


if __name__ == "__main__":
    unittest.main()
