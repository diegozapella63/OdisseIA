"""0.31.0, o contrato «Adicionar pelo CorrerIA», na tela: o OdisseIA num quadro da mesma origem (como o CorrerIA abre),
com ?novo=<tipo>&janela=1, mostra só a janela do + naquele tipo, avisa a página em volta ({novo: pronto | salvo | fechou,
tipo}), obedece à ordem {novo: fechar} e não põe nenhuma entrada no histórico; o caminho /novo/<tipo> (o link do painel
do Home Assistant) abre o app com o Adicionar daquele tipo. A página em volta é de mentira (servida pelo route do
Playwright, na origem do servidor de teste); o servidor, o TMDB e o IGDB de mentira (títulos inventados) são os do
tests/test_tela.py, em portas livres."""
import unittest

from tests import apoio, test_tela as T
from tests.apoio import S

# a página em volta: o quadro, a lista dos avisos (só os do quadro, da mesma origem) e o Home Assistant no alto (o tema)
MOLDURA = """<!doctype html><html><body style="margin:0"><home-assistant></home-assistant>
<iframe id="q" src="SRC" style="width:600px;height:700px;border:0"></iframe>
<script>document.querySelector('home-assistant').hass = { themes: { darkMode: false } };
window.avisos = [];
addEventListener('message', e => { if (e.origin === location.origin && e.source === document.querySelector('#q').contentWindow) avisos.push(e.data); });
window.ordem = d => document.querySelector('#q').contentWindow.postMessage(d, location.origin);</script></body></html>"""


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class AdicionarPeloCorrerIA(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp

    def moldura(self, src, antes=None, esperar="pronto"):
        """A página em volta com o OdisseIA no quadro; devolve (a página, o quadro) depois do primeiro aviso."""
        pg = self.nav.new_page(viewport={"width": 1100, "height": 820}, color_scheme="dark")
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.prontos = []  # os pedidos que já voltaram
        pg.on("requestfinished", lambda r: self.prontos.append(r.url))
        self.addCleanup(pg.close)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        pg.route("**/correria-falso.html", lambda r: r.fulfill(body=MOLDURA.replace("SRC", src), content_type="text/html"))
        if antes:
            antes(pg)
        pg.goto(self.base + "/correria-falso.html", wait_until="domcontentloaded")  # o quadro abre depois (o aviso diz)
        self.historico = pg.evaluate("history.length")
        q = next(f for f in pg.frames if f != pg.main_frame)
        if esperar:
            self.aviso(pg, esperar, tempo=20000)  # a primeira página da turma também abre o Chromium
        return pg, q

    def app_rodou(self, pg):
        """O app.js do quadro rodou até o fim (o __tecladoCalmo é a última coisa dele): as mensagens já são ouvidas."""
        pg.wait_for_function("() => (document.querySelector('#q').contentWindow || {}).__tecladoCalmo === true", timeout=20000)

    def avisos(self, pg):
        return pg.evaluate("avisos")

    def aviso(self, pg, novo, n=None, tempo=None):
        """Espera o aviso (o n-ésimo da lista, ou qualquer um) e o devolve."""
        pg.wait_for_function("([novo, n]) => n == null ? avisos.some(a => a.novo === novo) : avisos.length > n && avisos[n].novo === novo", arg=[novo, n], timeout=tempo)
        return next(a for a in self.avisos(pg) if a["novo"] == novo)

    def sem_historico(self, pg, q):
        # o histórico do quadro é o mesmo da página em volta (o do navegador): nem uma entrada a mais
        self.assertEqual([pg.evaluate("history.length"), q.evaluate("history.length")], [self.historico] * 2, "nenhuma entrada no histórico")

    def test_so_a_janela_e_quero_ver_salva(self):
        """A página é a janela do + (Filmes escolhido): sem o resto do app, o fundo do cartão, o tema do Home Assistant;
        o Quero ver numa capa grava de verdade e avisa salvo com o nome."""
        pg, q = self.moldura("/?novo=filme&janela=1")
        self.assertEqual(self.avisos(pg), [{"novo": "pronto", "tipo": "filme"}])
        self.assertEqual(q.inner_text(".folha-tt"), "Adicionar")
        self.assertEqual(q.get_attribute("[data-a=add-tipo].on", "data-v"), "filme", "já no tipo pedido")
        for fora in ("#app", "#nav", "#lado", "#janela .veu"):
            self.assertFalse(q.is_visible(fora), fora + ": só a janela")
        caixa = q.evaluate("(() => { const r = document.querySelector('.folha').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        self.assertEqual([round(x) for x in caixa], [0, 0, 600, 700], "a janela ocupa a página toda")
        fundo, folha, sombra = q.evaluate("""[getComputedStyle(document.body).backgroundColor, getComputedStyle(document.querySelector('.folha')).backgroundColor,
            getComputedStyle(document.querySelector('.folha')).boxShadow]""")
        self.assertEqual((fundo, sombra), (folha, "none"), "o fundo da página é o do cartão, sem a sombra da janela")
        self.assertEqual(q.evaluate("document.documentElement.dataset.theme"), "light", "o tema do Home Assistant (a página do alto)")
        q.wait_for_selector(".cartazes .cz")
        q.click("[aria-label='Quero ver A Grande Viagem']")
        self.assertEqual(self.aviso(pg, "salvo", 1), {"novo": "salvo", "tipo": "filme", "nome": "A Grande Viagem"})
        self.assertEqual([(t["nome"], t["situacao"]) for t in S.ler()["titulos"]], [("A Grande Viagem", "quero")])
        self.sem_historico(pg, q)

    def test_ja_vi_e_as_colecoes_salvam(self):
        """O Já vi, a coleção inteira na capa e a da janela da coleção (aberta por cima) também avisam salvo."""
        pg, q = self.moldura("/?novo=serie&janela=1")
        q.click("[aria-label='Já vi Mar de Estrelas']")
        self.assertEqual(self.aviso(pg, "salvo", 1), {"novo": "salvo", "tipo": "serie", "nome": "Mar de Estrelas"})
        self.assertEqual(S.ler()["titulos"][0]["situacao"], "visto")
        pg, q = self.moldura("/?novo=filme&janela=1")
        q.click("[data-a=add-lista][data-v=colecoes]")
        q.click(".cz:has-text('Coleção A Grande Viagem') [data-a=cz-col-todos][data-v=quero]")
        self.assertEqual(self.aviso(pg, "salvo", 1)["nome"], "Coleção A Grande Viagem")
        pg, q = self.moldura("/?novo=filme&janela=1")
        q.click("[data-a=add-lista][data-v=colecoes]")
        q.click(".cz:has-text('Coleção A Grande Viagem') .cz-capa")
        q.click(".folha [data-a=col-todos][data-v=visto]")
        self.assertEqual(self.aviso(pg, "salvo", 1)["nome"], "Coleção A Grande Viagem")
        self.assertEqual(sorted((t["nome"], t["situacao"]) for t in S.ler()["titulos"]),
                         [("A Grande Viagem", "visto"), ("A Grande Viagem 2", "visto"), ("A Grande Viagem 3", "quero"), ("Mar de Estrelas", "visto")],
                         "a coleção em Quero ver, depois Já vi todos nos que saíram, e a série vista")
        self.sem_historico(pg, q)

    def test_a_ficha_criada_ali_salva_ao_fechar(self):
        """O toque na capa põe em Quero ver e abre a ficha por cima: ainda sem aviso; a caixa da temporada (o selectsheet)
        abre e fecha sem entrada no histórico; a ordem fechar fecha a ficha, e aí vem o salvo."""
        pg, q = self.moldura("/?novo=serie&janela=1")
        # o que ainda chega (a lista, a IA) desenha a janela de novo: com a caixa aberta, ela ficaria com a caixa de antes
        q.wait_for_selector(".cartazes .cz")
        while not any("/api/ia" in u for u in self.prontos):
            pg.wait_for_timeout(50)
        q.click(".cz:has-text('Mar de Estrelas') .cz-capa")
        q.wait_for_selector(".folha .topo-tit")
        self.assertEqual(q.inner_text(".folha-tt"), "Mar de Estrelas")
        self.assertEqual(S.ler()["titulos"][0]["situacao"], "quero")
        q.click("#f-temp", force=True)  # a caixa deixa o toque passar (pointer-events: none) e o selectsheet.js abre a dele
        q.click(".ss-opt:has-text('Temporada 2')")
        q.wait_for_selector(".ss-wrap", state="detached")
        q.wait_for_function("() => document.querySelector('#f-temp').value === '2'")
        self.assertEqual(q.inner_text(".folha-tt"), "Mar de Estrelas", "a caixa fechou e a ficha ficou")
        self.sem_historico(pg, q)
        self.assertEqual([a["novo"] for a in self.avisos(pg)], ["pronto"], "a ficha aberta ainda não é o fim")
        pg.evaluate("ordem({novo: 'fechar'})")
        self.assertEqual(self.aviso(pg, "salvo", 1), {"novo": "salvo", "tipo": "serie", "nome": "Mar de Estrelas"})
        q.wait_for_selector(".folha #add-q")
        self.sem_historico(pg, q)

    def test_a_ficha_apagada_ali_nao_salva(self):
        """Criou pelo toque na capa e apagou na ficha: nada foi criado; fechar o Adicionar avisa fechou."""
        pg, q = self.moldura("/?novo=filme&janela=1")
        q.click(".cz-capa[aria-label='A Grande Viagem 2']")
        q.wait_for_selector(".folha .topo-tit")
        q.click(".folha-pe [data-a=conf]")
        q.click(".folha-pe [data-a=apagar]")
        q.wait_for_selector(".folha #add-q")
        self.assertEqual(S.ler()["titulos"], [])
        q.click(".folha .fechar")
        self.assertEqual(self.aviso(pg, "fechou", 1), {"novo": "fechou", "tipo": "filme"})
        self.assertNotIn("salvo", [a["novo"] for a in self.avisos(pg)])

    def test_fechar_sem_salvar(self):
        """O X avisa fechou; a ordem fechar também; uma mensagem que não é a ordem, ou que não vem da página em volta, não
        fecha; e o fechou vem uma vez só."""
        pg, q = self.moldura("/?novo=filme&janela=1")
        q.click(".folha .fechar")
        self.assertEqual(self.aviso(pg, "fechou", 1), {"novo": "fechou", "tipo": "filme"})
        q.wait_for_selector(".folha", state="detached")
        pg, q = self.moldura("/?novo=serie&janela=1")
        pg.evaluate("ordem({novo: 'outra'})")
        q.evaluate("window.postMessage({novo: 'fechar'}, location.origin)")
        q.evaluate("history.forward()")  # sem nada à frente na pilha da memória: não leva a página em volta a lugar nenhum
        q.wait_for_timeout(300)
        self.assertTrue(q.is_visible(".folha"), "só a página em volta manda")
        pg.evaluate("ordem({novo: 'fechar'})")
        self.assertEqual(self.aviso(pg, "fechou", 1), {"novo": "fechou", "tipo": "serie"})
        pg.evaluate("ordem({novo: 'fechar'})")
        q.wait_for_timeout(300)
        self.assertEqual([a["novo"] for a in self.avisos(pg)], ["pronto", "fechou"])
        self.assertEqual(S.ler()["titulos"], [])
        self.sem_historico(pg, q)

    def test_aberta_sozinha(self):
        """O endereço da janela aberto direto, sem a página em volta: a janela abre, salva e fecha sem erro (sem a quem
        avisar), e sem entrada no histórico."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800})
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(pg.close)
        pg.goto(self.base + "/?novo=serie&janela=1")
        n = pg.evaluate("history.length")
        pg.click("[aria-label='Quero ver Casa no Morro']")
        pg.wait_for_selector(".cz:has-text('Casa no Morro') .cz-sit")
        self.assertEqual([t["nome"] for t in S.ler()["titulos"]], ["Casa no Morro"])
        pg.click(".folha .fechar")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(pg.evaluate("history.length"), n)
        self.assertEqual(self.erros, [])

    def test_tipo_que_nao_ha(self):
        """Um tipo desligado (os livros começam desligados), sem a conta (os jogos sem o IGDB) ou que o app não tem: fechou,
        com o erro, e nada de janela."""
        for tipo in ("livro", "jogo", "nada"):
            pg, q = self.moldura(f"/?novo={tipo}&janela=1", esperar="fechou")
            self.assertEqual(self.avisos(pg), [{"novo": "fechou", "tipo": tipo, "erro": "tipo"}], tipo)
            self.assertEqual(q.locator(".folha").count(), 0, tipo)

    def test_a_ordem_antes_de_abrir(self):
        """A ordem fechar enquanto a janela ainda abre (o estado não chegou): fechou, e a janela não abre depois."""
        presos = []
        pg, q = self.moldura("/?novo=filme&janela=1", antes=lambda p: p.route("**/api/estado", lambda r: presos.append(r)), esperar=None)
        self.app_rodou(pg)
        pg.evaluate("ordem({novo: 'fechar'})")
        self.assertEqual(self.aviso(pg, "fechou", 0), {"novo": "fechou", "tipo": "filme"})
        while not presos:
            pg.wait_for_timeout(50)
        presos[0].continue_()
        q.wait_for_function("() => document.body.dataset.tela === 'agora'")
        self.assertEqual(q.locator(".folha").count(), 0)
        self.assertEqual([a["novo"] for a in self.avisos(pg)], ["fechou"])

    def test_o_caminho_novo_no_painel(self):
        """No painel do Home Assistant (home-assistant/properties), /novo/<tipo> abre o app com o Adicionar daquele tipo e a
        entrada no histórico de sempre; também quando o caminho chega antes do estado; um tipo desligado abre em Tudo."""
        presos = []
        pg, q = self.moldura("/", antes=lambda p: p.route("**/api/estado", lambda r: presos.append(r) if not presos else r.continue_()), esperar=None)
        self.app_rodou(pg)
        mandar = lambda p: pg.evaluate("p => document.querySelector('#q').contentWindow.postMessage({type: 'home-assistant/properties', route: {path: p}}, '*')", p)
        mandar("/novo/serie")
        while not presos:
            pg.wait_for_timeout(50)
        presos[0].continue_()
        q.wait_for_selector(".folha #add-q")
        self.assertEqual(q.get_attribute("[data-a=add-tipo].on", "data-v"), "serie")
        self.assertTrue(q.is_visible("#app"), "o app inteiro, não só a janela")
        self.assertEqual(q.evaluate("history.state.folha"), 1, "a entrada no histórico de sempre")
        self.assertEqual(self.avisos(pg), [{"type": "home-assistant/subscribe-properties"}], "fora do modo janela, só o pedido de sempre ao painel")
        q.click(".folha .fechar")
        q.wait_for_selector(".folha", state="detached")
        mandar("/novo/livro")
        q.wait_for_selector(".folha #add-q")
        self.assertEqual(q.get_attribute("[data-a=add-tipo].on", "data-v"), "", "os livros desligados: Tudo")
        mandar("/novo/filme/")
        q.wait_for_function("() => document.querySelector('[data-a=add-tipo].on').dataset.v === 'filme'")
        self.assertEqual(q.locator(".folha").count(), 1, "com o app já aberto, a mesma janela, no tipo novo")


if __name__ == "__main__":
    unittest.main()
