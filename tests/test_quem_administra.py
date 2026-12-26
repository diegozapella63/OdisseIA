"""0.77.0 (o combinado dos 8 apps; o dono: "sim para todos"): só quem administra o Home Assistant importa, restaura e apaga tudo.
O servidor confere antes de olhar o que veio; a tela não mostra esses cartões e botões a quem não administra. Exportar e
criar backup continuam para todos. A casa inventada: a Ana administra, o Beto não."""
import base64
import json
import unittest
from unittest import mock

from tests import apoio, test_revisao_final as RF, test_tela as T, test_tela_mais as M
from tests.apoio import S

CASA = [{"id": "u-ana", "is_owner": True, "group_ids": ["system-admin"]}, {"id": "u-beto", "is_owner": False, "group_ids": ["system-users"]}]
SO = "Só quem administra o Home Assistant "
NAO_ABRIU = "Não consegui abrir os dados guardados. Nada foi apagado. "


class NoServidor(RF.Base):
    def setUp(self):
        super().setUp()
        self.responde(CASA)

    def responde(self, r):
        """O Home Assistant de mentira responde quem são as pessoas (r) ou, com um erro, não responde."""
        def perguntar(url, token, comando, timeout=10):
            self.assertEqual(comando, {"type": "config/auth/list"})
            if isinstance(r, Exception):
                raise r
            return r
        p = mock.patch.object(S.ws_ha, "perguntar", perguntar)
        p.start()
        self.addCleanup(p.stop)

    def como(self, quem, rota, corpo, metodo="POST"):
        return apoio.pedir(self.base, metodo, "/api/dados/" + rota, corpo, cab={"X-Remote-User-Id": quem})

    def test_so_quem_administra_importa_restaura_e_apaga(self):
        self.chave()
        v = self.versao(("filme", 101))
        st, d = self.como("u-beto", "backup", {})  # um só: dois no mesmo segundo têm o mesmo nome, e fica o mais novo
        self.assertEqual(st, 200, "criar o backup é de todos")
        backup = d["nome"]
        zip_ = base64.b64encode(self.get("/api/dados/exportar")[1]).decode()
        self.add("serie", 202)
        casa = lambda: (sorted(self.nomes()), [x["nome"] for x in S.versoes()])  # noqa: E731
        antes = casa()
        pedidos = (("importar", {"arquivo": zip_}, "importa dados."), ("importar", {"arquivo": "isto não é base64!"}, "importa dados."),
                   ("importar", {"arquivo": "A" * (5 << 20)}, "importa dados."), ("restaurar", {"origem": "versao", "nome": v["nome"]}, "restaura uma cópia."),
                   ("restaurar", {"origem": "backup", "nome": backup}, "restaura uma cópia."), ("zerar", {"confirmar": True}, "apaga tudo."), ("zerar", {}, "apaga tudo."))
        for quem in ("u-beto", "u-que-saiu"):
            for rota, corpo, fim in pedidos:
                with self.subTest(quem=quem, rota=rota, corpo=str(corpo)[:40]):
                    self.assertEqual((self.como(quem, rota, corpo), casa()), ((403, {"erro": SO + fim}), antes))
        st, z = self.como("u-beto", "exportar", None, "GET")
        self.assertEqual((st, z[:2]), (200, b"PK"), "e exportar também")
        # sem ninguém identificado, só no computador de quem programa
        self.assertIsNone(S.recusa_dados("/api/dados/zerar", ""))
        with mock.patch.object(S, "DEV", False):
            self.assertEqual(S.recusa_dados("/api/dados/zerar", ""), (403, SO + "apaga tudo."))
            self.assertIsNone(S.recusa_dados("/api/dados/backup", ""), "a rota de todos não pergunta nada")
        # sem a resposta do Home Assistant, ninguém apaga na dúvida
        self.responde(OSError("caiu"))
        nao_sei = (503, {"erro": "Não consegui conferir quem administra o Home Assistant. Espere um pouco e tente de novo."})
        for rota, corpo, _ in pedidos:
            self.assertEqual(self.como("u-ana", rota, corpo), nao_sei)
        self.assertEqual(casa(), antes)
        self.responde(CASA)
        self.assertEqual(self.como("u-ana", "zerar", {})[0], 400, "quem administra ainda confirma")
        self.assertEqual(self.como("u-ana", "restaurar", {"origem": "backup", "nome": backup})[0], 200)
        self.assertEqual(self.nomes(), ["A Grande Viagem"])
        self.assertEqual((self.como("u-ana", "zerar", {"confirmar": True})[0], self.nomes()), (200, []))
        self.assertEqual((self.como("u-ana", "importar", {"arquivo": zip_})[0], self.nomes()), (200, ["A Grande Viagem"]))

    def test_o_tamanho_do_pedido_que_nao_e_numero(self):
        """A recusa não depende do que veio: com um Content-Length quebrado, a pessoa recebe a mesma frase."""
        import http.client
        c = http.client.HTTPConnection("127.0.0.1", int(self.base.rsplit(":", 1)[1]), timeout=10)
        self.addCleanup(c.close)
        c.putrequest("POST", "/api/dados/zerar")
        c.putheader("Content-Length", "muito")
        c.putheader("X-Remote-User-Id", "u-beto")
        c.endheaders()
        r = c.getresponse()
        self.assertEqual((r.status, json.loads(r.read())), (403, {"erro": SO + "apaga tudo."}))


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class NaTela(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    abrir, viu, config = M.Mais.abrir, M.Mais.viu, M.Mais.config
    TODOS = ["exportar", "backup", "assistidos", "importar", "versoes", "onde", "zerar"]

    def na_casa(self, usuario, largura=390, estado=None, dados=True):
        """O OdisseIA dentro do Home Assistant, com essa pessoa: o quadro do app, já em Configurações › Dados."""
        quem = f", user: {json.dumps(usuario)}" if usuario else ""
        casa = f"""<!doctype html><html><body style="margin:0"><home-assistant></home-assistant>
<iframe id="app" src="/" style="width:{largura}px;height:800px;border:0"></iframe>
<script>document.querySelector('home-assistant').hass = {{ themes: {{ darkMode: false }}{quem} }};</script></body></html>"""
        pg = self.nav.new_page(viewport={"width": largura, "height": 800})
        self.addCleanup(pg.close)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        pg.route("**/casa-falsa.html", lambda r: r.fulfill(body=casa, content_type="text/html"))
        if estado:
            pg.route("**/api/estado", lambda r: r.fulfill(json=dict(r.fetch().json(), **estado)))
        pg.add_init_script("localStorage.setItem('odisseia-aba', 'dados')")
        pg.goto(self.base + "/casa-falsa.html")
        app = next(f for f in pg.frames if f != pg.main_frame)
        app.wait_for_selector("#app .card")
        if dados:
            app.click("#lado [data-v=mais]" if largura >= 1000 else "#nav [data-v=mais]")
            app.click("[data-a=ir-config]")
            app.wait_for_selector("#exportar")
        return app

    def cartoes(self, app):
        return app.evaluate("() => [...document.querySelectorAll('#app .card')].map(c => c.id)")

    def test_quem_nao_administra(self):
        for largura in (320, 390, 1280):
            with self.subTest(largura=largura):
                app = self.na_casa({"id": "u-beto", "is_admin": False}, largura)
                self.assertEqual(self.cartoes(app), ["exportar", "backup", "assistidos", "onde"], "o Importar o que já vi só acrescenta: é de todos")
                self.assertEqual([t.strip() for t in app.locator("#app .card:not(#assistidos) .btn").all_inner_texts()], ["Baixar ZIP", "Baixar Excel", "Criar backup"])
                self.assertNotRegex(app.locator("#app").inner_text(), "Apagar tudo|Importar(?! o que já vi)|Versões anteriores|Ver backups")
                # os dois na mesma hora: a tela se redesenha logo depois de abrir, e um botão que já saiu mede zero
                bt, cartao = app.evaluate("() => ['#backup .btn', '#backup'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.width]; })")
                self.assertAlmostEqual(bt[1], 280 if largura == 1280 else cartao[1] - 2 * (bt[0] - cartao[0]), delta=1.5, msg="sozinho, como os outros botões do cartão")
                self.assertTrue(app.evaluate("() => document.documentElement.scrollWidth <= innerWidth"))

    def test_quem_administra_e_quem_nao_se_sabe(self):
        for usuario in ({"id": "u-ana", "is_admin": True}, {"id": "u-ana"}, None):
            with self.subTest(usuario=usuario):
                app = self.na_casa(usuario)
                self.assertEqual(self.cartoes(app), self.TODOS)
                self.assertEqual(app.locator("#backup .btn").count(), 2)

    def test_o_recado_dos_dados_que_nao_abriram(self):
        """O cartão no Agora e na aba Dados: quem não administra lê a quem pedir, sem um botão que não vai funcionar."""
        for adm, fim, botoes in ((False, "Quem administra o Home Assistant pode restaurar uma versão.", []), (True, "Restaure um backup ou importe um arquivo.", ["Ver backups"])):
            with self.subTest(adm=adm):
                app = self.na_casa({"id": "u-1", "is_admin": adm}, estado={"nao_abriu": True, "titulos": []}, dados=False)
                self.assertEqual((app.inner_text("#nao-abriu .lead"), [t.strip() for t in app.locator("#nao-abriu .btn").all_inner_texts()]), (NAO_ABRIU + fim, botoes))
                app.click("#nav [data-v=mais]")
                app.click("[data-a=ir-config]")
                app.wait_for_selector("#exportar")
                self.assertEqual(app.locator("#nao-abriu .lead").first.inner_text(), NAO_ABRIU + fim)
        for adm, botoes in ((False, ["Entendi"]), (True, ["Entendi", "Ver versões"])):
            with self.subTest(voltou=adm):
                app = self.na_casa({"id": "u-1", "is_admin": adm}, estado={"voltou": "2026-12-20T21:15:00"}, dados=False)
                self.assertEqual([t.strip() for t in app.locator("#voltou .btn").all_inner_texts()], botoes)

    def test_a_recusa_do_servidor_aparece_inteira(self):
        """Sem saber quem é, os botões aparecem; o servidor recusa, e a tela diz a frase dele, sem mais nada."""
        frase = SO + "apaga tudo."
        pg = self.abrir()
        self.config(pg, "dados")
        pg.route("**/api/dados/zerar", lambda r: r.fulfill(status=403, json={"erro": frase}))
        pg.click("#zerar [data-a=conf]")
        pg.click("#zerar [data-a=zerar]")
        self.viu(pg, frase)


if __name__ == "__main__":
    unittest.main()
