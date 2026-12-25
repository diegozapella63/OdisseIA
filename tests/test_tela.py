"""A tela num Chromium (playwright), com o servidor de verdade e o TMDB e o IGDB de mentira: adicionar, marcar o
episódio, os jogos, o Voltar do celular, Buscar, Vistos (Selecionar e Alterar), Categorias, Configurações, Sobre e o
padrão da família (ícones, nada passando da largura)."""
import unittest

from tests import apoio
from tests.apoio import S

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover (o GitHub instala; sem ele, o teste diz que pulou)
    sync_playwright = None


@unittest.skipIf(sync_playwright is None, "sem o playwright")
class TestTela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = apoio.Servidor.subir()
        cls.pw = sync_playwright().start()
        cls.nav = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.nav.close()
        cls.pw.stop()

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        S.guardar_chave(apoio.CHAVE)
        self.erros = []

    def abrir(self, largura=390, tema="dark"):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme=tema)
        pg.set_default_timeout(8000)  # um clique ou uma leitura que não acha o que procura desiste em 8 s, não nos 30 s do Playwright
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        apoio.filtros_abertos(pg)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        return pg

    def padrao(self, pg, onde):
        """O padrão da família: nada passa da largura, todo cartão começa com o ícone e todo botão com texto tem ícone."""
        self.assertLessEqual(pg.evaluate("document.documentElement.scrollWidth"), pg.viewport_size["width"], onde)
        sem = pg.evaluate("""[...document.querySelectorAll('.card')].filter(c => !c.querySelector(':scope > .rot .rot-ic svg')).map(c => c.id)""")
        self.assertEqual(sem, [], onde + ": cartão sem ícone")
        sem = pg.evaluate("""[...document.querySelectorAll('button.btn, a.btn, .escolha, .linha, .chip')].filter(b => b.textContent.trim() && !b.querySelector('svg, .dot')).map(b => b.textContent.trim())""")
        self.assertEqual(sem, [], onde + ": botão sem ícone")

    def test_adicionar_marcar_e_voltar(self):
        pg = self.abrir()
        self.assertIn("Vamos começar", pg.inner_text("#app"))
        self.padrao(pg, "Agora vazio")
        pg.click("#nav .add")
        pg.wait_for_selector(".cartazes .cz")
        self.assertEqual(pg.inner_text(".listas-prontas .on"), "Em alta", "abre nas listas prontas")
        self.assertFalse(pg.evaluate("document.activeElement.id === 'add-q'"), "sem o foco no campo: o teclado não sobe")
        self.padrao(pg, "Adicionar")
        pg.fill("#add-q", "estrelas")
        pg.wait_for_function("() => document.querySelectorAll('.cartazes .cz').length === 1")
        pg.click(".cz:has-text('Mar de Estrelas') .cz-capa")
        pg.wait_for_selector(".folha .topo-tit")
        self.assertEqual(pg.inner_text(".folha-tt"), "Mar de Estrelas")
        self.assertIn("on", pg.get_attribute(".escolha[data-v=quero]", "class"))
        self.assertEqual(pg.locator(".folha [data-a=sit]").count(), 2, "0.3.0: só Quero ver e Visto")
        self.assertEqual(pg.locator(".folha .estrelas").count(), 0, "0.3.0: a nota saiu")
        pg.click(".folha [data-a=proximo]")
        pg.wait_for_function("() => document.querySelector('#f-ep') && document.querySelector('#f-ep').value === '1'")
        self.assertEqual(pg.input_value("#f-temp"), "1")
        pg.click(".folha [data-a=quem-todos]")
        pg.wait_for_selector(".folha .escolha.on[data-a=quem-todos]")
        self.padrao(pg, "o título")
        t = S.ler()["titulos"][0]
        self.assertEqual((t["situacao"], t["temp"], t["ep"], t["quem"]), ("quero", 1, 1, ["person.ana", "person.beto"]))
        pg.go_back()
        pg.wait_for_selector(".folha #add-q")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        self.assertIn("Continuar vendo", pg.inner_text("#app"))
        self.assertIn("Novos episódios", pg.inner_text("#app"))
        pg.click("#vendo .mais1")
        pg.wait_for_function("() => document.querySelector('#vendo').textContent.includes('parou em T1 E2')")
        self.assertEqual(self.erros, [])

    def test_buscar_vistos_mais(self):
        for tipo, n, sit in (("serie", 202, "quero"), ("filme", 101, "visto"), ("filme", 103, "quero")):
            S.adicionar({"tipo": tipo, "tmdb": n, "situacao": sit}, "person.beto")
        pg = self.abrir(320, "light")
        self.padrao(pg, "Agora")
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator("#resultado .tit").count(), 3)
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="serie"]')
        pg.wait_for_function("() => document.querySelectorAll('#resultado .tit').length === 1")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v=""]')
        pg.click('[data-a="filtro-set"][data-k="situacao"][data-v="visto"]')
        pg.wait_for_function("() => document.querySelectorAll('#resultado .tit').length === 1")
        pg.click("[data-a=filtros]")
        self.assertFalse(pg.is_visible(".sfiltros-chips"), "o Filtros fecha e o aparelho lembra")
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=buscar]")
        self.assertFalse(pg.is_visible(".sfiltros-chips"))
        pg.click("[data-a=filtros]")
        # 0.27.0 (o PADROES.md, «O alto das listas»): a busca em cima e, embaixo, um cartão só com o Filtros, as caixas e o
        # Agrupar por, sem vão entre eles; 0.38.0: a busca na .busca-linha, com o Abrir tudo ao lado; 0.78.0: o Agrupar por
        # e o Ver como, cada um na sua linha, em qualquer largura
        self.assertEqual(pg.evaluate("[...document.querySelector('.sbar').children].map(c => c.className)"), ["busca-linha", "alto-card"])
        self.assertEqual(pg.locator(".sbar > .busca-linha > .busca #b-texto").count(), 1)
        self.assertEqual(pg.evaluate("[...document.querySelector('.sbar > .alto-card').children].map(c => c.className.replace(/ n\\d+$/, ''))"), ["filtros-h", "sfiltros-chips", "agrupar", "agrupar ordenar", "agrupar vercomo"], "0.50.0: o Ver como embaixo do Agrupar por")
        pg.fill("#b-texto", "zzz")
        self.assertIn("Nenhum título com esses filtros.", pg.inner_text("#resultado"))
        self.padrao(pg, "Mídias")
        self.assertEqual(pg.locator('[data-k="categoria"]').count(), 0, "0.5.0: com todos os tipos, a categoria fica inativa")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click('[data-a="filtro-set"][data-k="categoria"][data-v="__criar"]')  # sem nenhuma categoria, a caixa leva a criar
        pg.wait_for_function("() => document.querySelector('#app h1').textContent.includes('Categorias')")
        pg.go_back()
        pg.click("#nav [data-v=vistos]")
        self.assertIn("A Grande Viagem", pg.inner_text("#app"), "0.74.0: abre na primeira aba, Filmes (a ordem dos tipos é a mesma em todas as telas)")
        pg.click("[data-a=hist][data-v=serie]")
        self.assertIn("Nenhuma série vista", pg.inner_text("#app"))
        pg.click("[data-a=hist][data-v=filme]")
        self.assertIn("A Grande Viagem", pg.inner_text("#app"))
        self.padrao(pg, "Vistos")
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"), ["categorias", "graficos", "relatorio", "config", "sobre"], "0.27.0: no celular, o Mais tem tudo (0.74.0: na ordem dos outros apps)")
        pg.click("[data-a=ir-config]")
        self.assertIn("••••aaaa", pg.inner_text("#app"))
        self.assertIn("não é endossado nem certificado pelo TMDB", pg.inner_text("#tmdb"), "o crédito do TMDB fica no cartão dele")
        self.padrao(pg, "Integrações")
        for aba in ("dados", "aparencia", "opcoes"):
            pg.click(f"[data-a=aba][data-v={aba}]")
            pg.wait_for_timeout(150)
            self.padrao(pg, aba)
        pg.click("[data-a=aba][data-v=aparencia]")
        pg.click(".tsw[data-v=azul]")
        # a resposta do servidor desliga a Cor do dia (no dia em que a cor do dia é o azul, a cor já estava certa antes)
        pg.wait_for_selector("[data-a=aj][data-k=cor_dia][aria-checked=false]")
        pg.wait_for_function("() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim().toUpperCase() === '#62B5FF'")
        self.assertEqual(S.ler()["ajustes"]["cor"], "azul")
        pg.go_back()
        pg.click("[data-a=sobre]")
        self.assertIn("Este app · v" + S.VERSAO, pg.inner_text("#app"))
        self.assertEqual(pg.locator("#creditos").count(), 0, "0.4.0: De onde vêm os dados saiu do Sobre")
        self.padrao(pg, "Sobre")
        pg.go_back()
        pg.go_back()
        pg.wait_for_function("() => document.querySelector('#app h1').textContent.includes('Concluídos')")
        self.assertEqual(pg.get_attribute("#nav [data-v=vistos]", "aria-current"), "page", "o Voltar do celular volta tela por tela")
        self.assertIn("A Grande Viagem", pg.inner_text("#app"), "a aba de Vistos fica guardada")
        # 0.27.0 (PADROES.md, «O Adicionar sabe onde está»): o + abre no tipo da aba do Concluídos; do Agora, em Tudo
        aba = pg.evaluate("localStorage.getItem('odisseia-vistos') || 'serie'")
        pg.click("#nav .add")
        self.assertEqual(pg.get_attribute("[data-a=add-tipo].on", "data-v"), aba)
        pg.keyboard.press("Escape")
        pg.click("#nav [data-v=agora]")
        pg.click("#nav .add")
        self.assertEqual(pg.get_attribute("[data-a=add-tipo].on", "data-v"), "")
        pg.keyboard.press("Escape")
        self.assertEqual(self.erros, [])

    def test_ja_vi_e_colecao(self):
        pg = self.abrir()
        pg.click("#nav .add")
        pg.click("[data-a=add-lista][data-v=avaliados]")
        pg.click("[data-a=add-tipo][data-v=serie]")
        pg.wait_for_selector(".cartazes .cz-nome >> text=Mar de Estrelas")
        pg.click(".cz:has-text('Mar de Estrelas') [data-a=cz-visto]")
        pg.wait_for_selector(".cz.feito .cz-sit >> text=Visto")
        t = S.ler()["titulos"][0]
        self.assertEqual((t["situacao"], t["temp"], t["ep"]), ("visto", 2, 2), "a série inteira, até o último episódio que saiu")
        self.assertEqual(pg.locator(".cz.feito [data-a=cz-visto]").count(), 0, "vista: sem o Já vi")
        pg.click(".cz:has-text('Casa no Morro') [data-a=cz-quero]")
        pg.wait_for_selector(".cz:has-text('Casa no Morro') .cz-sit >> text=Quero ver")
        # 0.45.0 (o PADROES.md, «O botão que põe também tira»): no Quero ver, o marcador fica marcado e o mesmo toque tira,
        # com o Desfazer
        bt = ".cz:has-text('Casa no Morro') [data-a=cz-quero]"
        self.assertEqual(pg.get_attribute(bt, "aria-pressed"), "true", "na lista, o marcador marcado")
        self.assertTrue(pg.get_attribute(bt, "aria-label").startswith("Tirar do Quero ver"))
        pg.click(bt)
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('fora da lista')")
        self.assertFalse(any(t["nome"] == "Casa no Morro" for t in S.ler()["titulos"]), "o mesmo toque tira da lista")
        self.assertEqual(pg.get_attribute(bt, "aria-pressed"), "false", "fora da lista, o marcador de novo")
        self.assertEqual(pg.locator(".cz:has-text('Casa no Morro') .cz-sit").count(), 0)
        pg.click("#toast .toast-a")
        pg.wait_for_selector(".cz:has-text('Casa no Morro') .cz-sit >> text=Quero ver")
        self.assertTrue(any(t["nome"] == "Casa no Morro" and t["situacao"] == "quero" for t in S.ler()["titulos"]), "o Desfazer põe de volta")
        pg.click("[data-a=add-mais]")
        pg.wait_for_function("() => document.querySelectorAll('.cartazes .cz').length === 2 && !document.querySelector('[data-a=add-mais]')")  # a página 2 só tem um item estragado
        pg.click("[data-a=add-tipo][data-v='']")
        pg.fill("#add-q", "grande viagem")
        pg.wait_for_selector(".cz-nome >> text=Coleção A Grande Viagem")
        self.assertEqual(pg.locator(".cz:has-text('A Grande Viagem 3') [data-a=cz-visto]").count(), 0, "o que ainda não saiu não tem o Já vi")
        pg.click(".cz:has-text('Coleção A Grande Viagem') .cz-capa")
        pg.wait_for_selector(".folha [data-a=col-todos][data-v=visto]")
        self.assertIn("sai em 01/06/2027", pg.inner_text(".folha"))
        self.padrao(pg, "a coleção")
        pg.click(".folha [data-a=col-todos][data-v=visto]")
        pg.wait_for_function("() => document.querySelectorAll('.folha .cz.feito').length === 2")
        nomes = sorted((x["nome"], x["situacao"]) for x in S.ler()["titulos"] if x["tipo"] == "filme")
        self.assertEqual(nomes, [("A Grande Viagem", "visto"), ("A Grande Viagem 2", "visto")], "o que ainda não saiu fica de fora")
        pg.click(".folha .cz-capa >> nth=0")
        pg.wait_for_selector(".folha [data-a=abrir-colecao]")
        pg.go_back()
        pg.wait_for_selector(".folha [data-a=col-todos]")
        pg.go_back()
        pg.wait_for_selector(".folha #add-q")
        self.assertEqual(pg.input_value("#add-q"), "grande viagem", "o Voltar volta janela por janela")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(self.erros, [])

    def test_colecoes_no_mais(self):
        pg = self.abrir()
        pg.click("#nav .add")
        pg.click("[data-a=add-lista][data-v=populares]")
        pg.click("[data-a=add-tipo][data-v=filme]")
        pg.wait_for_selector(".cz:has-text('A Grande Viagem') [data-a=cz-colecao]")
        pg.click(".cz:has-text('A Grande Viagem 2') [data-a=cz-colecao]")
        pg.wait_for_selector(".folha [data-a=col-todos]")
        pg.go_back()
        pg.wait_for_selector(".folha [data-a=add-lista]")
        pg.click("[data-a=add-lista][data-v=colecoes]")
        pg.wait_for_selector(".cz:has-text('Coleção A Grande Viagem') [data-a=cz-col-todos][data-v=visto]")
        self.padrao(pg, "Coleções")
        pg.click(".cz:has-text('Coleção A Grande Viagem') [data-a=cz-col-todos][data-v=visto]")
        pg.wait_for_selector(".cz:has-text('Coleção A Grande Viagem') .cz-sit >> text=Visto")
        self.assertEqual(sorted((t["nome"], t["situacao"]) for t in S.ler()["titulos"]), [("A Grande Viagem", "visto"), ("A Grande Viagem 2", "visto")],
                         "Já vi todos direto na capa: só os que já saíram")
        self.assertIn("2 filmes postos na lista", pg.inner_text("#toast"))
        pg.click("[data-a=add-tipo][data-v=serie]")
        self.assertEqual(pg.locator("[data-a=add-lista][data-v=colecoes]").count(), 0, "nas séries, sem Coleções")
        self.assertEqual(self.erros, [])

    def test_categorias(self):
        """0.4.0: como no MemorIA: cada categoria com a cor dela; o toque abre o nome e a cor; a escolha no título, com a
        bolinha na cor, e a Nova ali mesmo."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-categorias]")
        pg.click("#cat-filme [data-a=cat-abrir]")
        pg.wait_for_selector(".folha #cat-nome")
        self.assertEqual(pg.get_attribute(".folha .tsw.on", "data-v"), "vermelho", "começa numa cor livre")
        pg.fill("#cat-nome", "Para ver em família")
        pg.click(".folha .tsw[data-v=azul]")
        self.padrao(pg, "Nova categoria")
        pg.focus("#cat-nome")
        pg.keyboard.press("Enter")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual([(c["nome"], c["cor"]) for c in S.ler()["categorias"]["filme"]], [("Para ver em família", "azul")])
        pg.click("#cat-filme .cat-linha:has-text('Para ver em família')")
        pg.wait_for_selector(".folha #cat-nome")
        pg.fill("#cat-nome", "Em família")
        pg.click(".folha .tsw[data-v=verde]")
        self.assertEqual(pg.inner_text(".folha [data-a=cat-salvar]").strip(), "Salvar", "a que já existe: Salvar")
        pg.click(".folha [data-a=cat-salvar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual([(c["nome"], c["cor"]) for c in S.ler()["categorias"]["filme"]], [("Em família", "verde")])
        self.padrao(pg, "Categorias")
        # 0.21.0 (PADROES.md: "o Adicionar do meio sabe onde está"): aqui, o + cria uma categoria, com o tipo à escolha.
        # 0.60.0: o nome é sempre Adicionar; a coisa vai no aria-label («Adicionar: nova categoria») e no title
        self.assertEqual(pg.get_attribute("#nav .add", "aria-label"), "Adicionar: nova categoria")
        self.assertIn(pg.get_attribute("#nav .add", "title"), ("Nova categoria", "Adicionar: nova categoria (F2)"), "com o mouse em cima, a dica do F2")
        pg.click("#nav .add")
        pg.wait_for_selector(".folha #cat-nome")
        self.assertEqual(pg.inner_text(".folha-tt"), "Nova categoria")
        self.assertGreater(pg.locator(".folha [data-a=cat-tipo]").count(), 1, "o tipo da categoria nova")
        pg.click(".folha [data-a=cat-tipo][data-v=filme]")
        # 0.40.3 (o dono: "os botões verdes de gravar, devem mostrar Adicionar, se de fato estou adicionando"): a nova, Adicionar
        self.assertEqual(pg.inner_text(".folha [data-a=cat-salvar]").strip(), "Adicionar")
        # 0.48.0 (o dono: "Cadê os adicionar e abrir outra?"): o Adicionar e abrir outro grava e deixa a janela limpa
        self.assertEqual(pg.inner_text(".folha [data-a=cat-outro]").strip(), "Adicionar e abrir outro")
        pg.fill("#cat-nome", "Dramas")
        pg.click(".folha [data-a=cat-outro]")
        pg.wait_for_function("() => document.querySelector('#cat-nome') && document.querySelector('#cat-nome').value === ''")
        self.assertEqual(pg.inner_text(".folha-tt"), "Nova categoria", "a janela fica aberta")
        self.assertIn("Adicionado. Pode adicionar o próximo.", pg.inner_text("#toast"))
        self.assertEqual([c["nome"] for c in S.ler()["categorias"]["filme"]], ["Em família", "Dramas"])
        pg.fill("#cat-nome", "Comédias")
        pg.click(".folha [data-a=cat-salvar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual([c["nome"] for c in S.ler()["categorias"]["filme"]], ["Em família", "Dramas", "Comédias"])
        pg.click("#cat-filme .cat-linha:has-text('Comédias')")
        pg.wait_for_selector(".folha #cat-nome")
        pg.click(".folha [data-a=conf]")
        pg.click(".folha [data-a=cat-apagar]")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav [data-v=agora]")
        self.assertEqual(pg.get_attribute("#nav .add", "aria-label"), "Adicionar")
        pg.click("#quero .tit")
        pg.click(".folha [data-a=cat] >> text=Em família")
        pg.wait_for_selector(".folha .escolha.cor.on >> text=Em família")
        self.assertEqual(S.ler()["titulos"][0]["categoria"], S.ler()["categorias"]["filme"][0]["id"])
        # 0.78.0 (o dono, com o print da ficha: "atirar esse botão da categoria daqui"): sem a Nova; as categorias nascem em Mais › Categorias
        self.assertEqual(pg.locator(".folha [data-a=cat-nova-t]").count(), 0)
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Clássicos"})
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.reload()
        pg.click("#quero .tit")
        pg.click(".folha [data-a=cat] >> text=Clássicos")
        pg.wait_for_selector(".folha .escolha.cor.on >> text=Clássicos")
        cs = S.ler()["categorias"]["filme"]
        self.assertEqual(([c["nome"] for c in cs], S.ler()["titulos"][0]["categoria"]), (["Em família", "Dramas", "Clássicos"], cs[2]["id"]))
        self.padrao(pg, "o título")
        pg.go_back()
        pg.wait_for_selector("#quero .cat-tag >> text=Clássicos")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-categorias]")
        pg.click("#cat-filme .cat-linha:has-text('Clássicos')")
        pg.click(".folha [data-a=conf]")
        self.assertIn("fica sem categoria", pg.inner_text(".folha"))
        pg.click(".folha [data-a=cat-apagar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(([c["nome"] for c in S.ler()["categorias"]["filme"]], S.ler()["titulos"][0]["categoria"]), (["Em família", "Dramas"], ""))
        self.assertEqual(self.erros, [])

    def test_vistos_selecionar_e_alterar(self):
        """0.4.0: Vistos (o que está salvo como visto), Capas ou Lista, o filtro da categoria e o Selecionar com o Alterar
        (a categoria e quem, com o Desfazer), como no InventarIA."""
        for n in (101, 105, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "visto"}, "person.ana")
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "visto"})
        d = S.ler()
        c = S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Sessão da tarde"})
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=filme]")
        self.assertEqual(pg.locator("#vistos .linha-tit").count(), 3)
        self.assertEqual(pg.inner_text("#vistos .linha-tit >> nth=0 >> .av"), "A", "quem fica na linha do título")
        pg.click("[data-a=modo][data-v=lista]")
        self.assertEqual(pg.locator("#vistos .curta").count(), 3)
        self.assertEqual(pg.locator("#vistos .capa").count(), 0, "a lista menor, sem as capas")
        self.padrao(pg, "Vistos em lista")
        pg.click("[data-a=sel-comecar]")
        pg.click("#vistos .tit:has-text('A Grande Viagem 2')")
        pg.click("#vistos .tit:has-text('Farol Distante')")
        self.assertEqual(pg.inner_text(".sel-n"), "2 selecionados")
        pg.click("[data-a=sel-alterar]")
        pg.wait_for_selector(".folha [data-a=lote-aplicar][disabled]")
        self.padrao(pg, "Alterar")
        pg.click(".folha [data-a=lote-cat] >> text=Sessão da tarde")
        pg.click(".folha [data-a=lote-quem][data-v=__ninguem__]")
        pg.click(".folha [data-a=lote-quem][data-v='person.beto']")
        pg.click(".folha [data-a=lote-aplicar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertIn("2 títulos alterados", pg.inner_text("#toast"))
        ts = {t["nome"]: t for t in S.ler()["titulos"]}
        self.assertEqual([(ts[n]["categoria"], ts[n]["quem"]) for n in ("A Grande Viagem 2", "Farol Distante")], [(c["id"], ["person.beto"])] * 2)
        self.assertEqual((ts["A Grande Viagem"]["categoria"], ts["A Grande Viagem"]["quem"]), ("", ["person.ana"]))
        self.assertEqual(pg.inner_text(".sel-n"), "Selecionar", "feita a alteração, os títulos ficam desmarcados")
        pg.click("#toast .toast-a")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Desfeito')")
        ts = {t["nome"]: t for t in S.ler()["titulos"]}
        self.assertEqual([(ts[n]["categoria"], ts[n]["quem"]) for n in ("A Grande Viagem 2", "Farol Distante")], [("", ["person.ana"])] * 2, "o Desfazer volta como era")
        pg.go_back()
        pg.wait_for_selector("[data-a=sel-comecar]")
        self.assertEqual(pg.locator("#vistos .marca").count(), 0, "o Voltar do celular sai do Selecionar")
        S.R.lote(d := S.ler(), [{"id": ts["Farol Distante"]["id"], "campos": {"categoria": c["id"]}}], None)
        S.salvar(d)
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=vistos]")
        self.assertEqual(pg.locator("#vistos .curta").count(), 3, "o aparelho lembra a Lista e a aba")
        # 0.50.0 (o dono: "padroniza os botões"): a categoria numa caixa, como nos Filtros do Buscar
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="%s"]' % (c["id"],))
        self.assertEqual(pg.locator("#vistos .linha-tit").count(), 1)
        # 0.69.0 (a skill padroes-tela; o dono: "as cores das categorias ... serve somente para o botão"): a categoria no Filtros
        # com a bolinha e, escolhida, na cor dela; o título do grupo e os botões com a medida do título de grupo e da escolha
        chip = '[data-a="filtro-set"][data-k="vcat"][data-v="%s"]' % (c["id"],)
        self.assertEqual(pg.evaluate("(s) => { const b = document.querySelector(s); return [b.classList.contains('cor'), !!b.querySelector('.dot'), b.style.getPropertyValue('--c') !== ''] }", chip), [True, True, True])
        cor = pg.evaluate("""(s) => { const b = document.querySelector(s), h = b.style.getPropertyValue('--c').trim().replace('#', '');
          const rgb = 'rgb(' + [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)).join(', ') + ')';
          return [getComputedStyle(b).borderTopColor, rgb, getComputedStyle(b).backgroundColor]; }""", chip)
        self.assertEqual(cor[0], cor[1], "escolhida, a borda na cor da categoria e não na do app")
        self.assertNotEqual(cor[2], "rgba(0, 0, 0, 0)", "escolhida, o fundo leva a cor da categoria")
        med = pg.evaluate("""() => { const f = (s, p) => getComputedStyle(document.querySelector(s))[p];
          const ch = '[data-a="filtro-set"][data-k="vcat"][data-v=""]', t = '.fg-l';
          return [f(t, 'fontSize'), f(t, 'fontWeight'), f(t, 'lineHeight'), Math.round(document.querySelector(t + ' svg').getBoundingClientRect().width),
                  Math.round(document.querySelector(ch).getBoundingClientRect().height), f(ch, 'borderTopWidth'), f(ch, 'borderTopLeftRadius'), f(ch, 'fontSize'), f(ch, 'fontWeight')]; }""")
        # a borda de 1.5px sai 1px numa tela de densidade 1 (o Chromium arredonda a borda ao pixel), como a da .escolha
        self.assertIn(med.pop(5), ("1px", "1.5px"))
        self.assertEqual(med, ["14px", "500", "18.2px", 18, 50, "12px", "14px", "500"], "o Filtros com a medida do título de grupo e da escolha")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="sem"]')
        self.assertEqual(pg.locator("#vistos .linha-tit").count(), 2)
        self.padrao(pg, "Vistos filtrados")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v=""]')
        pg.click("#vistos .tit >> nth=0", button="right")  # segurar o dedo começa o Selecionar com ele marcado
        self.assertEqual(pg.inner_text(".sel-n"), "1 selecionado")
        pg.click("[data-a=sel-todos]")
        self.assertEqual(pg.inner_text(".sel-n"), "3 selecionados")
        pg.click("[data-a=sel-todos]")
        self.assertEqual(pg.inner_text(".sel-n"), "Selecionar")
        pg.click("[data-a=sel-fim]")
        pg.wait_for_selector("[data-a=sel-comecar]")
        pg.click("#nav [data-v=buscar]")
        pg.click("[data-a=sel-comecar]")
        pg.click("#resultado .tit:has-text('Casa no Morro')")
        self.assertEqual(pg.locator("#resultado .linha-tit.fora").count(), 3, "uma seleção é de um tipo só")
        # 0.10.0 (o padrão da família): o Apagar ao lado do Alterar, com o Desfazer
        self.assertEqual(pg.eval_on_selector_all(".selbar .btn", "bs => bs.map(b => b.textContent.trim())"), ["Apagar", "Alterar 1 título"])
        pg.click("[data-a=sel-apagar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('1 título apagado')")
        self.assertNotIn("Casa no Morro", [t["nome"] for t in S.ler()["titulos"]])
        pg.wait_for_selector("[data-a=sel-comecar]")
        pg.click("#toast .toast-a")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Desfeito')")
        self.assertIn("Casa no Morro", [t["nome"] for t in S.ler()["titulos"]])
        pg.wait_for_selector("#resultado .tit:has-text('Casa no Morro')")
        self.assertEqual(self.erros, [])

    def test_categoria_na_linha_agrupar_e_campos(self):
        """0.5.0: a categoria tocável em cada linha (abre só a escolha dela), Agrupar por (a categoria ou o gênero, os grupos
        fecham), o Buscar com a categoria só com um tipo, a categoria de todos numa coleção e os campos das janelas que fecham."""
        for n in (101, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "visto"}, "person.ana")
        d = S.ler()
        c = S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Favoritos"})
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=vistos]")
        self.assertIn("Concluídos", pg.inner_text("#app h1"), "0.5.0: o nome que serve também para os jogos")
        pg.click("[data-a=hist][data-v=filme]")
        # 0.50.0: sem categoria, nada na linha (o «+ Categoria» tracejado saiu); escolhe-se na janela do título
        self.assertEqual(pg.locator("#vistos .linha-tit:has-text('Farol Distante') .cat-tag").count(), 0)
        pg.click("#vistos .tit:has-text('Farol Distante')")
        pg.wait_for_selector(".folha [data-a=cat]")
        self.assertEqual(pg.inner_text(".folha-tt"), "Farol Distante")
        pg.click(".folha [data-a=cat] >> text=Favoritos")
        pg.wait_for_selector(".folha [data-a=cat].on >> text=Favoritos")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(next(t for t in S.ler()["titulos"] if t["nome"] == "Farol Distante")["categoria"], c["id"])
        self.assertIn("Favoritos", pg.inner_text("#vistos .linha-tit:has-text('Farol Distante') .cat-tag"))
        self.assertEqual([t.strip() for t in pg.locator(".agrupar:not(.vercomo, .ordenar) .agrupar-seg button").all_inner_texts()], ["Categoria", "Gênero", "Nenhum"], "0.12.0: Categoria, Gênero e o Nenhum por último")
        # 0.12.0 (PADROES.md, "O alto das listas"): fora do cartão, logo embaixo do Filtros, as duas linhas do mesmo tamanho
        # 0.12.1: o Filtros fechado sempre diz o que vale (sem nada escolhido, a primeira caixa)
        aberto = pg.get_attribute(".sbar .filtros-h", "aria-expanded") == "true"
        if aberto:
            pg.click(".sbar .filtros-h")
        self.assertRegex(" ".join(pg.inner_text(".sbar .filtros-h").split()), r"^Filtros · .+", "fechado, o que vale ao lado")
        if aberto:
            pg.click(".sbar .filtros-h")
        fh, ah = pg.locator(".sbar .filtros-h").bounding_box(), pg.locator(".sbar .agrupar-l >> nth=0").bounding_box()
        self.assertTrue(abs(fh["height"] - ah["height"]) < 1 and pg.evaluate("getComputedStyle(document.querySelector('.agrupar-l')).fontSize") == "15px", f"Filtros e Agrupar por iguais ({fh}, {ah})")
        vh = pg.locator(".sbar #vercomo-l").bounding_box()
        self.assertLess(abs(vh["height"] - ah["height"]), 1, "o Ver como do tamanho do Agrupar por")
        # 0.27.0 (o dono: "colocar os filtros e o agrupar por dentro de algum card para ficar com as bordas padrões dos apps"):
        # um cartão só, com o fundo, a borda, os cantos e o respiro dos cartões do app; as categorias abertas dentro dele
        # 0.50.0: embaixo do Agrupar por, o Ver como (as Capas e a Lista), uma linha como ele
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.sbar > .alto-card > *')].map(c => c.className)"), ["filtros-h", "sfiltros-chips", "agrupar", "agrupar ordenar", "agrupar vercomo"])
        estilo = "(s => [s.backgroundColor, s.borderTopWidth, s.borderTopColor, s.borderTopLeftRadius])(getComputedStyle(document.querySelector(%r)))"
        self.assertEqual(pg.evaluate(estilo % ".sbar > .alto-card"), pg.evaluate(estilo % "#vistos .gcard"), "o cartão com o visual dos outros")
        self.assertEqual(pg.evaluate("(s => [s.paddingTop, s.paddingBottom, s.paddingLeft])(getComputedStyle(document.querySelector('.sbar > .alto-card')))"),
                         ["4px", "4px", "14px"], "0.50.0: o respiro do .alto-lista dos outros apps")
        if aberto:
            pg.click(".sbar .filtros-h")
        fh, ah = pg.locator(".sbar .filtros-h").bounding_box(), pg.locator(".sbar .agrupar-l >> nth=0").bounding_box()
        self.assertLess(abs(fh["y"] + fh["height"] - ah["y"]), 1, "fechado o Filtros, o Agrupar por logo embaixo, sem vão")
        if aberto:
            pg.click(".sbar .filtros-h")
        larg = pg.evaluate("[...document.querySelectorAll('.agrupar .agrupar-seg')].map(g => [...g.querySelectorAll('button')].map(b => Math.round(b.getBoundingClientRect().width)))")
        self.assertEqual([len(set(g)) for g in larg], [1, 1, 1], f"em cada linha, as escolhas do mesmo tamanho ({larg})")
        pg.click("[data-a=agrupar][data-v=categoria]")
        # 0.50.0 (o dono: "Deleta o «Filmes vistos»… daí os cards de dentro viram os principais"): cada grupo é um cartão
        grupos = "[...document.querySelectorAll('#vistos .gcard > .rot')].map(g => [g.querySelector('h2').textContent.trim(), g.querySelector('.cont').textContent.trim()])"
        self.assertEqual(pg.evaluate(grupos), [["Favoritos", "1 filme"], ["Sem categoria", "1 filme"]], "a contagem fora do título (na tela, só o número)")
        self.assertEqual(pg.locator("#vistos .gcard > .rot .rot-ic.cor").count(), 1, "a categoria com o ícone na cor dela")
        # 0.74.0: o Concluídos também tem o Procurar, com o Fechar tudo ao lado, como o Buscar. O dobrartudo.js mostra o botão no
        # quadro seguinte ao desenho da lista (requestAnimationFrame): ler antes dele, no GitHub, dava a linha sem ele
        pg.wait_for_selector(".sbar > .busca-linha > .dobrar-tudo:not([hidden])")
        self.assertEqual(pg.inner_text(".sbar > .busca-linha > .dobrar-tudo").strip(), "Fechar tudo")
        self.assertEqual(" ".join(pg.inner_text("#vistos > .ssum").split()), "2 filmes Selecionar", "a contagem e o Selecionar")
        pg.fill("#v-texto", "farol")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#vistos .linha-tit .t-nome, #vistos .linha-tit .t-n, #vistos .linha-tit b')].map(b => b.textContent.trim())[0]"), "Farol Distante", "o Procurar do Concluídos")
        self.assertEqual(pg.locator("#vistos .linha-tit").count(), 1)
        pg.fill("#v-texto", "zzz")
        self.assertIn("Nada com esse nome. Tente outra palavra.", pg.inner_text("#app"))
        pg.click("[data-a=v-limpar]")
        self.assertEqual((pg.input_value("#v-texto"), pg.locator("#vistos .linha-tit").count()), ("", 2), "o Limpar")
        pg.click(".agrupar-l")
        self.assertTrue(pg.is_hidden(".agrupar-seg") and pg.inner_text(".agrupar-val").strip() == "· Categoria", "o título fecha o bloco, com o escolhido ao lado")
        pg.click(".agrupar-l")
        pg.click("[data-a=agrupar][data-v=genero]")
        self.assertEqual(pg.evaluate(grupos), [["Aventura", "1 filme"], ["Suspense", "1 filme"]], "o primeiro gênero de cada um")
        pg.click("#vistos .gcard > .rot >> text=Aventura")
        pg.wait_for_selector("#vistos .gcard.fechada")
        self.assertEqual(pg.locator("#vistos .linha-tit:visible").count(), 1, "o grupo fecha")
        self.padrao(pg, "Concluídos agrupados")
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=vistos]")
        self.assertEqual((pg.locator("#vistos .gcard").count(), pg.locator("#vistos .gcard.fechada").count()), (2, 1), "o aparelho lembra")
        pg.click("[data-a=agrupar][data-v='']")
        # 0.48.0 (o dono: "Abrir e fechar tudo deve sempre aparecer, mesmo quando marcado nenhum"): o Nenhum num grupo só
        pg.wait_for_selector("#vistos .gcard h2 >> text=Filmes")
        self.assertEqual(pg.locator("#vistos .gcard h2").all_inner_texts(), ["Filmes"], "Nenhum: um cartão só, com o nome da aba (quantos são, a linha de cima diz)")
        pg.wait_for_selector(".sbar .dobrar-tudo:not([hidden])")
        self.assertEqual(pg.locator(".sbar .dobrar-tudo:not([hidden])").count(), 1, "Nenhum: o Abrir tudo à vista")
        # a categoria de todos numa coleção; os campos das janelas fecham pelo título
        pg.click("#nav .add")
        pg.fill("#add-q", "grande viagem")
        pg.click(".cz:has-text('Coleção A Grande Viagem') .cz-capa")
        pg.wait_for_selector(".folha [data-a=col-cat]")
        self.padrao(pg, "a coleção com a categoria")
        pg.click(".folha [data-a=col-cat] >> text=Favoritos")
        pg.click(".folha [data-a=col-todos][data-v=visto]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Categoria de todos: Favoritos')")
        self.assertEqual(sorted((t["nome"], t["categoria"] == c["id"]) for t in S.ler()["titulos"] if t["nome"].startswith("A Grande")),
                         [("A Grande Viagem", True), ("A Grande Viagem 2", True)], "os novos e os que já estavam")
        pg.wait_for_selector(".folha .cz .cat-tag >> text=Favoritos")
        pg.click(".folha .dobra-campo >> text=3 filmes")
        self.assertFalse(pg.is_visible(".folha .cartazes"), "o campo fecha pelo título")
        pg.go_back()
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit >> nth=0")
        pg.click(".folha .dobra-campo >> text=Quem")
        self.assertTrue(pg.locator(".folha .campo:has(.dobra-campo:has-text('Quem'))").evaluate("c => c.classList.contains('fechado')"))
        # 0.8.0: fechado, o escolhido ao lado do título (Quem · Ana); aberto, não
        val = pg.locator(".folha .dobra-campo:has-text('Quem') .fl-val")
        self.assertTrue(val.is_visible() and val.inner_text().startswith("· "), f"Quem fechado: o escolhido ao lado ({val.inner_text() if val.count() else ''})")
        sit = pg.locator(".folha .dobra-campo:has-text('Situação') .fl-val")
        self.assertFalse(sit.is_visible(), "aberto, sem o escolhido no título")
        # 0.12.2: fechado sem nada escrito, «Nenhuma» (as Notas, a Observação) ou «Nenhum»
        vazios = pg.evaluate("[...document.querySelectorAll('.folha .dobra-campo')].map(r => [r.dataset.campo, (r.querySelector('.fl-val') || {}).textContent || ''])")
        self.assertTrue(all(v.startswith("· ") for _, v in vazios), f"todo campo tem o que vale, também o vazio ({vazios})")
        self.padrao(pg, "o título com um campo fechado")
        pg.go_back()
        pg.click("#resultado .tit >> nth=1")
        self.assertTrue(pg.locator(".folha .campo:has(.dobra-campo:has-text('Quem'))").evaluate("c => c.classList.contains('fechado')"), "fechado em todos os títulos")
        self.assertEqual(self.erros, [])

    def test_jogos(self):
        """0.4.0: os jogos pelo IGDB: a conta em Integrações, as listas, Já joguei, a coleção inteira e Onde jogar."""
        pg = self.abrir()
        self.assertIn("Conecte a conta grátis da Twitch", pg.inner_text("#comeco"), "sem a conta do IGDB, o Vamos começar diz o passo")
        pg.click("#comeco [data-a=ir-config]")
        pg.fill("#f-igdb-id", apoio.IGDB_ID)
        pg.fill("#f-igdb-segredo", apoio.IGDB_SEGREDO)
        pg.keyboard.press("Enter")
        pg.wait_for_selector("#igdb .status:not(.erro)")
        self.assertEqual(S.conta_igdb(), (apoio.IGDB_ID, apoio.IGDB_SEGREDO))
        self.padrao(pg, "Integrações com o IGDB")
        pg.click("#nav .add")
        pg.click("[data-a=add-tipo][data-v=jogo]")
        pg.wait_for_selector(".cz:has-text('Ilha dos Ventos')")
        # 0.29.0 (o PADROES.md, «Toda busca igual»): dentro, só «Procurar»; o que ele acha vai no nome
        self.assertEqual((pg.get_attribute("#add-q", "placeholder"), pg.get_attribute("#add-q", "aria-label")), ("Procurar", "Procurar pelo nome do jogo"))
        self.assertEqual(pg.inner_text("[data-a=add-lista][data-v=populares]"), "Mais jogados")
        pg.click(".cz:has-text('Torre do Relógio 2') [data-a=cz-visto]")
        pg.wait_for_selector(".cz:has-text('Torre do Relógio 2') .cz-sit >> text=Jogado")
        pg.click(".cz:has-text('Torre do Relógio 2') [data-a=cz-colecao]")
        pg.wait_for_selector(".folha [data-a=col-todos][data-v=visto]")
        self.assertIn("Já joguei todos", pg.inner_text(".folha-pe"))
        self.padrao(pg, "a coleção de jogos")
        pg.click(".folha [data-a=col-todos][data-v=visto]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Saga da Torre')")
        self.assertIn("1 jogo posto na lista como Jogado", pg.inner_text("#toast"))
        pg.go_back()
        pg.fill("#add-q", "ilha")
        pg.wait_for_selector(".cz:has-text('Ilha dos Ventos') [data-a=cz-quero]")
        pg.click(".cz:has-text('Ilha dos Ventos') .cz-capa")
        pg.wait_for_selector(".folha .topo-tit")
        self.assertIn("Quero jogar", pg.inner_text(".folha [data-a=sit][data-v=quero]"))
        # 0.50.0: as plataformas em português, para tocar em onde a casa joga
        self.assertEqual(pg.locator(".folha [data-a=plataforma]").all_inner_texts(), ["Switch", "Navegador"])
        self.padrao(pg, "o jogo")
        pg.click(".folha [data-a=atualizar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('IGDB')")
        pg.go_back()
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav [data-v=agora]")
        self.assertIn("Quero jogar", pg.inner_text("#app"))
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=jogo]")
        self.assertEqual(pg.locator("#vistos .linha-tit").count(), 2)
        self.assertEqual(sorted(t["nome"] for t in S.ler()["titulos"] if t["situacao"] == "visto"), ["Torre do Relógio", "Torre do Relógio 2"])
        self.assertEqual(self.erros, [])

    def test_livros(self):
        """0.16.0: os livros pela Open Library: ligar em Opções, a busca, Já li, o título com o autor e o código de barras."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, color_scheme="dark")
        pg.set_default_timeout(8000)
        self.addCleanup(pg.close)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        # uma câmera e um leitor de código de barras de mentira (o ISBN inventado de A Torre de Vidro)
        pg.add_init_script("""
            navigator.mediaDevices.getUserMedia = async () => document.createElement('canvas').captureStream();
            window.BarcodeDetector = class { async detect() { return [{ rawValue: '123' }, { rawValue: '9786500000023' }]; } };
        """)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        self.assertEqual(pg.get_attribute("[data-a=aj-tipo][data-k=livro]", "aria-checked"), "false", "os livros começam desligados")
        pg.click("[data-a=aj-tipo][data-k=livro]")
        pg.wait_for_selector("[data-a=aj-tipo][data-k=livro][aria-checked=true]")
        self.padrao(pg, "Opções com os livros")
        pg.click("#nav .add")
        pg.click("[data-a=add-tipo][data-v=livro]")
        pg.wait_for_selector("[data-a=add-codigo]")
        self.assertEqual(pg.get_attribute("#add-q", "aria-label"), "Procurar pelo nome do livro, autor ou ISBN")
        self.assertEqual(pg.locator("[data-a=add-lista]").count(), 0, "os livros não têm listas prontas")
        self.assertIn("Open Library", pg.inner_text(".folha .credito"))
        self.padrao(pg, "Adicionar livros")
        pg.fill("#add-q", "farol das")
        pg.wait_for_selector(".cz:has-text('O Farol das Marés')")
        self.assertIn("Ana Autora", pg.inner_text(".cz"))
        self.assertIn("api/img/ol_M/5001.jpg", pg.get_attribute(".cz img", "src"))
        self.assertEqual(pg.get_attribute(".cz [data-a=cz-visto]", "aria-label"), "Já li O Farol das Marés")
        pg.click(".cz [data-a=cz-visto]")
        pg.wait_for_selector(".cz .cz-sit >> text=Lido")
        pg.click(".cz .cz-capa")
        pg.wait_for_selector(".folha .topo-tit")
        folha = pg.inner_text(".folha:last-of-type")
        for txt in ("Quero ler", "Lido", "Autor", "Ana Autora", "320 páginas", "ISBN 9786500000016", "Open Library", "Uma faroleira"):
            self.assertIn(txt, folha)
        self.assertNotIn("Onde assistir", folha)
        self.padrao(pg, "o livro")
        pg.click(".folha [data-a=atualizar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Open Library')")
        pg.go_back()
        pg.wait_for_selector("#add-q")
        # o código de barras: a câmera abre por cima, o número vai para a busca e o Voltar fecha a câmera
        pg.click("[data-a=add-limpar]")
        pg.click("[data-a=add-codigo]")
        pg.wait_for_selector(".cz:has-text('A Torre de Vidro')")
        self.assertEqual(pg.input_value("#add-q"), "9786500000023")
        self.assertEqual(pg.locator(".cod-cam").count(), 0)
        pg.click(".cz [data-a=cz-quero]")
        pg.wait_for_selector(".cz .cz-sit >> text=Quero ler")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav [data-v=agora]")
        self.assertIn("A Torre de Vidro", pg.inner_text("#quero-ler"))
        self.assertIn("Beto Escritor", pg.inner_text("#quero-ler"))
        self.padrao(pg, "Agora com os livros")
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=livro]")
        self.assertIn("O Farol das Marés", pg.inner_text("#vistos"))
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-categorias]")
        self.assertIn("Livros", pg.inner_text("#app"))
        self.assertEqual(self.erros, [])

    def test_codigo_de_barras_sem_camera(self):
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": False, "serie": False, "jogo": False, "livro": True}
        S.salvar(d)
        pg = self.nav.new_page(viewport={"width": 320, "height": 700}, color_scheme="light")
        pg.set_default_timeout(8000)
        self.addCleanup(pg.close)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        pg.add_init_script("delete window.BarcodeDetector; window.BarcodeDetector = undefined; delete window.BarcodeDetector;")
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.assertEqual(pg.locator("#comeco [data-v=integracoes]").count(), 0, "só os livros: não falta conta nenhuma")
        pg.click("#nav .add")
        pg.wait_for_selector("[data-a=add-codigo]")
        self.assertEqual(pg.locator("[data-a=add-tipo]").count(), 0)
        pg.click("[data-a=add-codigo]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent === 'Não consegui abrir a câmera. Você pode escolher uma foto ou escrever o número do código.'")
        self.assertEqual(pg.locator(".cod-cam").count(), 0)
        self.padrao(pg, "Adicionar só com os livros, em 320 px")
        self.assertEqual(self.erros, [])

    def test_dados_backups_e_versoes_em_janelas(self):
        """0.20.0 (PADROES.md): Criar backup e Ver backups lado a lado; Ver backups e Ver versões abrem janelas, com a data
        «às» a hora; restaurar fecha a janela; o Apagar tudo do Começar do zero em vermelho, também na confirmação."""
        import re
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        S.fazer_backup()
        S.guardar_versao("antes de importar")
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=dados]")
        pg.wait_for_selector("#backup [data-a=ver-zips]")
        dois = pg.eval_on_selector_all("#backup .acoes.dois > .btn", "bs => bs.map(b => [b.textContent.trim(), b.className, Math.round(b.getBoundingClientRect().width), Math.round(b.getBoundingClientRect().top)])")
        self.assertEqual([x[0] for x in dois], ["Criar backup", "Ver backups"])
        self.assertEqual(dois[0][2:], dois[1][2:], "lado a lado, do mesmo tamanho")
        self.assertIn("pri", dois[0][1], "só o Criar backup cheio")
        self.assertIn("out", dois[1][1])
        self.assertEqual(pg.locator("#app ul.zips").count(), 0, "a lista não fica no cartão")
        self.assertEqual(pg.locator("#versoes [data-a=ver-zips][data-v=versoes]").count(), 1, "Ver versões sempre à vista")
        self.assertEqual(pg.inner_text("#exportar .exp-linha a.btn").strip(), "Baixar ZIP")
        self.padrao(pg, "Dados")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha ul.zips li")
        self.assertEqual(pg.inner_text(".folha-tt"), "Backups")
        self.assertRegex(pg.inner_text(".folha ul.zips li b"), r"^\d\d/\d\d/\d{4} às \d\d:\d\d$")
        self.assertIn(".zip", pg.inner_text(".folha ul.zips li small"))
        self.padrao(pg, "a janela Backups")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        self.assertIn("Backup na pasta share", pg.inner_text("#app"), "o Voltar fecha a janela e fica em Dados")
        pg.click("[data-a=ver-zips][data-v=versoes]")
        pg.wait_for_selector(".folha ul.zips li")
        self.assertEqual(pg.inner_text(".folha-tt"), "Versões anteriores")
        self.assertIn("antes de importar", pg.inner_text(".folha"))
        pg.click(".folha ul.zips li:first-child [data-a=conf]")
        pg.click(".folha [data-a=restaurar]")
        pg.wait_for_selector(".folha", state="detached")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Versão restaurada')")
        # Começar do zero: o Apagar tudo em vermelho; na confirmação, o único vermelho
        pg.click("#zerar [data-a=conf]")
        bt = pg.eval_on_selector_all("#zerar .conf-box .btn", "bs => bs.map(b => [b.textContent.trim(), b.className, getComputedStyle(b).color])")
        self.assertEqual([b[0] for b in bt], ["Cancelar", "Apagar tudo"])
        self.assertIn("perigo", bt[1][1])
        self.assertNotEqual(bt[0][2], bt[1][2], "só o Apagar tudo em vermelho")
        self.padrao(pg, "a confirmação do Começar do zero")
        pg.click("#zerar [data-a=zerar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Tudo apagado')")
        self.assertEqual(S.ler()["titulos"], [])
        self.assertIn("antes de começar do zero", [v["motivo"] for v in S.versoes()])
        self.assertEqual(self.erros, [])

    def test_categorias_unicas(self):
        """0.17.0: Opções › Categorias únicas: uma lista só em Mais › Categorias, e o filtro do Buscar vale com todos os tipos."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"})
        d = S.ler()
        for tipo in ("filme", "serie"):
            S.R.mudar_categorias(d, {"acao": "nova", "tipo": tipo, "nome": "Favoritos"})
        for t in d["titulos"]:
            t["categoria"] = d["categorias"][t["tipo"]][0]["id"]
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator('[data-k="categoria"]').count(), 0, "cada tipo com as suas: sem o tipo, a categoria fica inativa")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        # 0.20.0 (PADROES.md): embaixo da chave, o que ela faz, ligada ou não
        self.assertIn("Uma lista só de categorias, para todos os tipos.", pg.inner_text("#cat-unicas"))
        pg.click("[data-a=aj-cat]")
        pg.wait_for_selector("[data-a=aj-cat][aria-checked=true]")
        self.assertIn("Uma lista só de categorias, para todos os tipos.", pg.inner_text("#cat-unicas"))
        self.padrao(pg, "Opções com as Categorias únicas")
        pg.go_back()
        pg.click("[data-a=ir-categorias]")
        pg.wait_for_selector("#cat-todas")
        self.assertEqual(pg.locator(".card").count(), 1, "uma lista só")
        self.assertEqual(pg.locator("#cat-todas .cat-linha:not(.nova)").count(), 1, "as duas Favoritos viraram uma")
        self.assertIn("2 títulos", pg.inner_text("#cat-todas"))
        pg.click("#nav [data-a=adicionar]")  # 0.23.1: o + da barra cria a categoria
        pg.fill("#cat-nome", "Clássicos")
        pg.click("[data-a=cat-salvar]")
        pg.wait_for_function("() => document.querySelectorAll('#cat-todas .cat-linha:not(.nova)').length === 2")
        self.padrao(pg, "Categorias únicas")
        self.assertEqual([c["nome"] for c in S.ler()["categorias"]["jogo"]], ["Favoritos", "Clássicos"])
        pg.click("#nav [data-v=buscar]")
        self.assertGreater(pg.locator('[data-k="categoria"]').count(), 0, "uma lista só: a categoria vale com todos os tipos")
        pg.click('[data-a="filtro-set"][data-k="categoria"]:text-is("Favoritos")')
        pg.wait_for_function("() => document.querySelectorAll('#resultado .linha-tit, #resultado .cz').length === 2")
        self.assertEqual(self.erros, [])

    def test_busca_pergunta_e_teclado(self):
        """0.23.0 (o PADROES.md): a busca rápida nas Configurações, «Salvar as mudanças?», a Nova categoria no fim, o Conversar
        e o Falar com o nome e a Conversa na lateral no computador, e o Tab preso na janela."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        d = S.ler()
        S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Favoritos"})
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.fill("#bq-config", "tema")
        pg.wait_for_function("() => !!document.querySelector('#tema') && !document.querySelector('[data-a=aba]')")
        vis = pg.evaluate("[...document.querySelectorAll('#app > .cfg-grade > section.card')].filter(c => !c.hidden).map(c => c.id)")
        self.assertEqual(vis, ["tema"], "procurando, os cartões de todas as abas, só o que casa")
        pg.fill("#bq-config", "zzzz")
        pg.wait_for_selector("[data-bq-vazio=config]:not([hidden])")
        pg.click("[data-a=bq-limpar][data-v=config]")
        pg.wait_for_selector("[data-a=aba]")
        # a Nova categoria no fim da lista, e a pergunta ao fechar com mudança
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-categorias]")
        self.assertEqual(pg.locator("#cat-filme .nova-fim").count(), 0, "com categorias, sem a Nova no fim: o + da barra cria")
        self.assertEqual(pg.get_attribute("#nav [data-a=adicionar]", "aria-label"), "Adicionar: nova categoria")
        pg.click("#cat-filme .cat-linha:has-text('Favoritos')")
        pg.click(".folha .fechar")
        pg.wait_for_function("() => !document.querySelector('#janela .folha')")  # sem mudança, fecha direto
        pg.click("#cat-filme .cat-linha:has-text('Favoritos')")
        pg.fill("#cat-nome", "Os favoritos")
        pg.click(".folha .fechar")
        pg.wait_for_selector(".sair-caixa")
        # 0.25.1 (o PADROES.md; o dono: "O voltar deve fechar a tela"): o Voltar com a pergunta aberta fecha a janela sem salvar
        pg.go_back()
        pg.wait_for_function("() => !document.querySelector('.sair-caixa') && !document.querySelector('#janela .folha')")
        self.assertEqual(S.ler()["categorias"]["filme"][0]["nome"], "Favoritos", "sem salvar")
        pg.click("#cat-filme .cat-linha:has-text('Favoritos')")
        pg.fill("#cat-nome", "Os favoritos")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".sair-caixa")
        pg.click("[data-a=sair-salvar]")
        pg.wait_for_function("() => !document.querySelector('#janela .folha')")
        self.assertEqual(S.ler()["categorias"]["filme"][0]["nome"], "Os favoritos")
        # no computador: o nome ao lado do ícone, a Conversa na lateral e o Tab dentro da janela
        pc = self.abrir(largura=1280)
        self.assertEqual(pc.inner_text(".mh-row .chat-top").strip(), "Conversar")
        pc.click(".mh-row .chat-top")
        pc.wait_for_selector(".folha.conversa")
        r = pc.evaluate("(() => { const b = document.querySelector('.folha.conversa').getBoundingClientRect(); return [b.top, Math.round(innerWidth - b.right), Math.round(b.height - innerHeight)]; })()")
        self.assertEqual(r, [0, 0, 0], "a Conversa na lateral direita, da altura da tela")
        pc.keyboard.press("Escape")
        pc.click("#lado [data-v=mais]")
        # 0.27.0 (o dono: "se as opções aparecem na barra lateral na tela, não faz sentido aparecer no mais"): no computador, o
        # Mais sem as telas da barra lateral (0.49.0: os Gráficos e o Relatório); estreita, a barra some e o Mais fica com tudo
        mais = "[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"
        lado = pc.evaluate("[...document.querySelectorAll('#lado [data-a=ir]')].map(b => b.dataset.v)")
        self.assertEqual(set(pc.evaluate(mais)) & set(lado), set())
        self.assertEqual(pc.evaluate(mais), ["categorias", "config", "sobre"])
        apoio.tamanho(pc, 390, 800)
        pc.wait_for_function("() => !getComputedStyle(document.querySelector('#lado')).display.startsWith('flex')")
        pc.wait_for_function(f"() => {mais}.length === 5")  # o change do matchMedia chega depois do CSS
        self.assertEqual(pc.evaluate(mais), ["categorias", "graficos", "relatorio", "config", "sobre"], "no celular, o Mais tem tudo")
        apoio.tamanho(pc, 1280, 800)
        pc.wait_for_function("() => getComputedStyle(document.querySelector('#lado')).display === 'flex'")
        pc.wait_for_function(f"() => {mais}.length === 3")  # o change do matchMedia chega depois do CSS
        self.assertEqual(pc.evaluate(mais), ["categorias", "config", "sobre"], "a largura volta e o Mais desenha de novo")
        pc.click("[data-a=ir-categorias]")
        self.assertEqual(pc.get_attribute("#cat-filme .rot", "tabindex"), "-1", "o título que fecha fica fora do Tab")
        pc.click("#cat-filme .cat-linha:has-text('favoritos')")
        pc.wait_for_function("() => document.activeElement && document.activeElement.classList.contains('folha')")
        for _ in range(25):
            pc.keyboard.press("Tab")
            self.assertTrue(pc.evaluate("!!document.activeElement.closest('#janela .folha')"), "o Tab fica na janela")
        self.assertEqual(self.erros, [])

    def test_o_que_controlar(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"})
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        pg.click("[data-a=aj-tipo][data-k=filme]")
        pg.wait_for_selector("[data-a=aj-tipo][data-k=filme][aria-checked=false]")
        pg.click("[data-a=aj-tipo][data-k=jogo]")
        pg.wait_for_selector("[data-a=aj-tipo][data-k=serie][disabled]")
        self.assertIn("Pelo menos um fica ligado.", pg.inner_text("#controlar"))
        self.assertFalse(S.ler()["ajustes"]["tipos"]["filme"])
        self.padrao(pg, "Opções")
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator('[data-k="tipo"]').count(), 0, "com um tipo só, sem a escolha do tipo")
        self.assertNotIn("A Grande Viagem", pg.inner_text("#resultado"))
        pg.click("#nav [data-v=vistos]")
        self.assertEqual(pg.locator("[data-a=hist]").count(), 0)
        pg.click("#nav .add")
        pg.wait_for_selector(".cartazes .cz")
        self.assertEqual(pg.locator("[data-a=add-tipo]").count(), 0)
        self.assertEqual(self.erros, [])

    def test_sem_chave_e_computador(self):
        S.guardar_chave("")
        pg = self.abrir(1280)
        self.assertIn("Vamos começar", pg.inner_text("#app"))
        self.assertTrue(pg.is_visible("#lado"))
        self.assertFalse(pg.is_visible("#nav"))
        # 0.24.0: no computador, o Adicionar fica no alto, à direita, em laranja (saiu da barra lateral)
        self.assertEqual(pg.locator("#lado [data-a=adicionar]").count(), 0)
        pg.click(".add-top[data-a=adicionar]")
        self.assertIn("Falta a chave do TMDB", pg.inner_text(".folha"))
        pg.click(".folha [data-a=ir-config]")
        pg.wait_for_selector("#f-chave")
        pg.fill("#f-chave", apoio.CHAVE)
        pg.click("[data-a=chave-salvar]")
        # o status do cartão do TMDB (as Integrações têm outros, o da IA e o do Falar, já à vista antes de salvar)
        pg.wait_for_selector("#tmdb .status:not(.erro)")
        self.assertEqual(S.chave_tmdb(), apoio.CHAVE)
        self.assertEqual(self.erros, [])

    def test_vamos_comecar(self):
        """0.80.0 (o começo igual nos 8 apps): a casa nova tem um cartão só: uma frase, o passo certo e até três opções, com os
        botões iguais, um por linha no celular; sem as contas, o passo é elas; com as contas, o Adicionar; e some com o
        primeiro título."""
        MEDE = """() => { const c = document.querySelector('#comeco'), bs = [...c.querySelectorAll('.comeco-acts > .btn')].map(b => { const r = b.getBoundingClientRect(); return [b.textContent.trim(), Math.round(r.left), Math.round(r.width), Math.round(r.height)]; });
        return { titulo: c.querySelector('h2').textContent.trim(), dobra: c.classList.contains('dobra') || !!c.querySelector('[data-dobra]'), frases: c.querySelectorAll('p').length, bs, sobra: document.documentElement.scrollWidth - innerWidth }; }"""
        S.guardar_chave("")
        for w in (320, 390, 1280):
            with self.subTest(largura=w):
                pg = self.abrir(w)
                v = pg.evaluate(MEDE)
                self.assertEqual((v["titulo"], v["dobra"], v["frases"], v["sobra"]), ("Vamos começar", False, 1, 0))
                self.assertEqual([b[0] for b in v["bs"]], ["Conectar as contas", "Adicionar", "Ligar os livros", "Importar backup"])
                self.assertEqual(({b[3] for b in v["bs"]}, len({b[2] for b in v["bs"]})), ({50}, 1), v)
                self.assertEqual(len({b[1] for b in v["bs"]}), 1 if w < 1000 else 4, v)
        S.guardar_chave(apoio.CHAVE)
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        pg = self.abrir()
        self.assertEqual([pg.inner_text("#comeco p").strip(), pg.inner_text("#comeco .btn.nova").strip()], ["Adicione o que a casa quer ver ou jogar.", "Adicionar"])
        pg.click('#comeco [data-v=dados]')
        pg.wait_for_selector("#importar", state="visible")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.beto")
        self.assertEqual(self.abrir().locator("#comeco").count(), 0, "com o primeiro título, some")

    def test_o_adicionar_do_alto_diz_sempre_adicionar(self):
        """0.60.0 (o dono: "na verdade em todos os apps o botão de adicionar lá do topo não pode ficar sendo renomeado, deve
        sempre se chamar Adicionar"): no computador (1280 px), o botão laranja do alto de cada tela diz exatamente
        «Adicionar», com a ação da tela; em Mais › Categorias, que cria uma coisa só, o aria-label diz «Adicionar: nova
        categoria» e o title, «Nova categoria» (como o botaoAdicionar do CorrerIA); nas outras, os dois Adicionar."""
        TOPO = """() => { const b = [...document.querySelectorAll('.mh-row .add-top')];
          return b.length && [b[0].innerText.trim(), b[0].dataset.a, b[0].getAttribute('aria-label'), b[0].getAttribute('title'), b.length]; }"""
        TITULO = "t => { const h = document.querySelector('.cab-tela h1'); return !!h && h.innerText.trim() === t; }"
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        pg = self.abrir(1280)
        todas = ["Adicionar", "adicionar", "Adicionar", "Adicionar", 1]
        for como, titulo, esperado in (
                (None, "Agora", todas), ("#lado [data-v=buscar]", "Mídias", todas), ("#lado [data-v=vistos]", "Concluídos", todas),
                ("#lado [data-v=graficos]", "Gráficos", todas), ("#lado [data-v=relatorio]", "Relatório", todas),
                ("#lado [data-v=mais]", "Mais", todas),
                (".linha[data-tela=categorias]", "Categorias", ["Adicionar", "adicionar", "Adicionar: nova categoria", "Nova categoria", 1]),
                ("#lado [data-v=mais]", "Mais", todas), (".linha[data-tela=config]", "Configurações", todas),
                ("#lado [data-v=mais]", "Mais", todas), (".linha[data-tela=sobre]", "Sobre", todas)):
            if como:
                pg.click(como)
            pg.wait_for_function(TITULO, arg=titulo)
            self.assertEqual(pg.evaluate(TOPO), esperado, f"{titulo}: o botão do alto diz Adicionar")
        # 0.60.0 (o CorrerIA 1.138.1): no Sobre, o CorrerIA «na Conversa»
        self.assertIn("Pergunte e peça a qualquer app, na Conversa ou no WhatsApp.", pg.inner_text("#app"))
        # a ação continua a de cada tela: em Categorias, a Nova categoria; no Sobre, o Adicionar dos títulos
        pg.click(".mh-row .add-top")
        pg.wait_for_selector(".folha .listas-prontas")
        self.assertEqual(pg.inner_text(".folha-tt"), "Adicionar")
        pg.keyboard.press("Escape")
        pg.wait_for_function("() => !document.querySelector('#janela .folha')")
        pg.click("#lado [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.wait_for_function(TITULO, arg="Categorias")
        pg.click(".mh-row .add-top")
        pg.wait_for_selector(".folha #cat-nome")
        self.assertEqual(pg.inner_text(".folha-tt"), "Nova categoria")
        self.assertEqual(self.erros, [])

    def test_falar_pequeno_e_o_f3_que_fecha_a_conversa(self):
        """0.60.0 (o dono: "a tela do falar pode ficar bem menor, para todos os apps"): no computador, a janela do Falar tem
        até 440 px, no meio da área ao lado da barra lateral, com o microfone, os textos e o Pronto dentro e nada cortado; no
        celular (390 px), a largura toda, como antes. E (o dono: "se eu aperto f3 ele abre o conversa, mas quando aperto f3 de
        novo ele não fecha a conversa"): o F3 abre a Conversa e, com ela aberta, fecha pelo caminho do X (sai a entrada do
        histórico)."""
        FALAR = """() => { const f = document.querySelector('.folha').getBoundingClientRect(), c = document.querySelector('.folha-corpo');
          const dentro = s => { const r = document.querySelector(s).getBoundingClientRect(); return r.left >= f.left && r.right <= f.right; };
          const lado = document.querySelector('#lado'), l = lado && getComputedStyle(lado).display !== 'none' ? lado.getBoundingClientRect().right : 0;
          return { largura: Math.round(f.width), meio: Math.round(f.left + f.width / 2 - (l + (document.documentElement.clientWidth - l) / 2)), corta: c.scrollWidth > c.clientWidth,
                   dentro: ['#voz-mic', '.voz-estado', '#voz-pronto'].every(dentro) }; }"""
        for largura, esperado in ((1280, 440), (390, 390)):
            pg = self.nav.new_page(viewport={"width": largura, "height": 800})
            pg.set_default_timeout(8000)
            self.addCleanup(pg.close)
            pg.on("pageerror", lambda e: self.erros.append(str(e)))
            pg.add_init_script("""
                navigator.mediaDevices.getUserMedia = async () => {
                  const ac = new AudioContext(), o = ac.createOscillator(), d = ac.createMediaStreamDestination();
                  o.connect(d); o.start(); return d.stream;
                };
            """)
            pg.goto(self.base + "/")
            pg.click("#app .mic-top")
            pg.wait_for_selector(".folha.falar .voz-estado >> text=Ouvindo")
            pg.wait_for_timeout(300)  # a janela já no lugar
            m = pg.evaluate(FALAR)
            self.assertEqual(m["largura"], esperado, f"{largura} px: a largura do Falar ({m})")
            self.assertLessEqual(abs(m["meio"]), 2, f"{largura} px: no meio ({m})")
            self.assertTrue(m["dentro"] and not m["corta"], f"{largura} px: tudo dentro, nada cortado ({m})")
            pg.click(".folha [data-a=fechar]")
            pg.wait_for_selector(".folha", state="detached")
            if largura == 390:
                continue
            # o F3: abre a Conversa; de novo, fecha (sem entrada a mais no histórico)
            pg.keyboard.press("F3")
            pg.wait_for_selector(".folha.conversa")
            self.assertTrue(pg.evaluate("!!(history.state && history.state.folha)"))
            n = pg.evaluate("history.length")
            pg.keyboard.press("F3")
            pg.wait_for_selector(".folha", state="detached")
            pg.wait_for_function("() => !(history.state && history.state.folha)")
            pg.keyboard.press("F3")
            pg.wait_for_selector(".folha.conversa")
            self.assertEqual(pg.evaluate("history.length"), n, "abrir de novo usa a mesma entrada")
            pg.click(".folha [data-a=fechar]")
            pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(self.erros, [])

    def test_falar_adiciona_titulos(self):
        """0.22.0 (o PADROES.md: "o Falar abre o «adicionar falando» do app, não a Conversa"); 0.50.0 (o dono: "O falar do
        odisseia está fora do padrão"; o EconomIA 1.107.0): o microfone do alto abre a janela Falar, ouvindo: o microfone
        com o nível, o tempo e só o Pronto embaixo (sem Cancelar); o Pronto manda a fala e o nome falado abre no
        Adicionar, na busca, para conferir; o X fecha. Um microfone e a fala de mentira."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800})
        pg.set_default_timeout(8000)
        self.addCleanup(pg.close)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        pg.add_init_script("""
            navigator.mediaDevices.getUserMedia = async () => {
              const ac = new AudioContext(), o = ac.createOscillator(), d = ac.createMediaStreamDestination();
              o.connect(d); o.start(); return d.stream;
            };
        """)
        pg.route("**/api/fala", lambda r: r.fulfill(status=200, content_type="application/json", body='{"texto": "Farol Distante."}'))
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .mic-top")
        self.assertEqual(pg.get_attribute("#app .mic-top", "aria-label"), "Falar: adicionar título falando")
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha .voz-estado >> text=Ouvindo")
        self.assertEqual(pg.inner_text(".folha .folha-tt"), "Falar")
        self.assertEqual(pg.locator(".folha.conversa").count(), 0, "não abre a Conversa")
        self.assertEqual([b.strip() for b in pg.locator(".folha .acoes .btn").all_inner_texts()], ["Pronto"], "só o Pronto embaixo")
        self.assertEqual(pg.locator(".folha .folha-cab .folha-ic svg").count(), 1, "o título com o ícone do microfone")
        self.padrao(pg, "Falar ouvindo")
        # o som já chegando (o nível no microfone) e o tempo andando; só então os 0,7 s: o app pede 0,4 s gravados
        pg.wait_for_function("() => (document.querySelector('#voz-mic') || {style: {getPropertyValue: () => ''}}).style.getPropertyValue('--nivel') !== ''")
        pg.wait_for_function("() => /^0:0[1-9]$/.test(document.querySelector('#voz-tempo').textContent)")
        pg.wait_for_timeout(300)
        pg.click("#voz-pronto")
        pg.wait_for_function("() => (document.querySelector('#add-q') || {}).value === 'Farol Distante'")
        self.assertEqual(pg.inner_text(".folha .folha-tt"), "Adicionar", "o que se falou abre no Adicionar, para conferir")
        pg.wait_for_selector(".cz:has-text('Farol Distante')")
        # o X fecha a janela e o microfone para
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha .voz-estado >> text=Ouvindo")
        pg.click(".folha [data-a=fechar]")
        pg.wait_for_selector(".folha", state="detached")
        # 0.22.1 (o PADROES.md; o dono: "se eu clico em voltar enquanto está gravando não deve sair do app, só deve parar de gravar")
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha .voz-estado >> text=Ouvindo")
        pg.go_back()
        pg.wait_for_selector(".folha .voz-estado >> text=Toque no microfone e fale")
        self.assertEqual((pg.locator(".folha").count(), pg.inner_text(".folha .folha-tt")), (1, "Falar"), "o Voltar só para o microfone; a janela fica")
        self.assertTrue(pg.is_disabled("#voz-pronto"), "parado, o Pronto espera")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(self.erros, [])

    def test_a_ia_conversa_falar_e_integracoes(self):
        """0.7.0 (o dono: "no topo das telas opções de chat e de falar igual os outros apps"): no alto de toda tela, a Conversa
        e o Falar; a Conversa com as perguntas prontas, a resposta, o Sim e o Não, Nova conversa e o Voltar do celular; em
        Integrações, IA, Memória da IA, Falar e Uso da IA; Usar IA desligado tira tudo. A IA simulada."""
        pg = self.abrir()
        pg.wait_for_selector("#app .chat-top")
        for tela in ("buscar", "vistos", "mais"):
            pg.click(f"#nav [data-v={tela}]")
            pg.wait_for_selector("#app .chat-top")
            self.assertEqual(pg.locator("#app .mic-top").count(), 1, f"{tela}: o Falar no alto")
        self.assertIn("olá, ana", pg.inner_text("#app .eyebrow").lower())
        pg.click("#nav [data-v=agora]")
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha.conversa .conv-ideias")
        self.assertEqual(pg.inner_text(".folha-tt"), "Conversa")
        self.assertEqual(pg.locator(".folha [data-a=conv-falar]").count(), 1, "o campo vazio: o Falar no lugar do Enviar")
        self.padrao(pg, "a Conversa vazia")
        pg.fill("#conv-texto", "quero ver Farol Distante")
        pg.wait_for_selector(".folha [data-a=conv-enviar]:not([disabled])")
        pg.click(".folha [data-a=conv-enviar]")
        pg.wait_for_selector(".folha .msg-sim")
        self.assertIn("Vou fazer isto:", pg.inner_text(".folha .msgs"))
        self.assertEqual(pg.input_value("#conv-texto"), "")
        self.padrao(pg, "a Conversa com o Sim")
        pg.click(".folha [data-a=conv-sim][data-v='1']")
        pg.wait_for_selector(".folha .msg-dec")
        self.assertIn("Feito:", pg.inner_text(".folha .msgs"))
        self.assertEqual([t["nome"] for t in S.ler()["titulos"]], ["Farol Distante"])
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('Farol Distante')")
        # aberta de novo, a conversa guardada; Nova conversa recomeça
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha .msgs .msg.eu")
        pg.click(".folha [data-a=conv-nova]")
        pg.wait_for_selector(".folha .conv-ideias")
        # 0.10.0 (o padrão da família): 6 perguntas prontas à vista e, em Editar perguntas, as Mais perguntas (20 modelos)
        self.assertEqual(pg.locator(".folha [data-a=conv-ideia]").count(), 6)
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        self.assertEqual((pg.locator(".folha .perg-txt").count(), pg.locator(".folha .perg-modelo").count()), (6, 20))
        self.padrao(pg, "Editar perguntas")
        pg.click(".folha .perg-modelo >> nth=0")
        pg.click(".folha [data-a=perg-tirar][data-v='0']")
        pg.click(".folha [data-a=perg-pronto]")
        pg.wait_for_function("() => !document.querySelector('.folha .perg-ed')")
        self.assertEqual(pg.locator(".folha [data-a=conv-ideia]").count(), 6, "uma tirada, um modelo posto")
        self.assertEqual(pg.inner_text(".folha [data-a=conv-ideia] >> nth=5"), "O que a casa viu este mês?")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        pg.go_back()  # o Voltar do celular fecha o Editar perguntas, não a Conversa
        pg.wait_for_function("() => !document.querySelector('.folha .perg-ed')")
        self.assertEqual(pg.locator(".folha.conversa").count(), 1)
        pg.click(".folha [data-a=perg-editar]")
        pg.click(".folha [data-a=perg-padrao]")
        pg.click(".folha [data-a=perg-pronto]")
        pg.wait_for_function("() => !document.querySelector('.folha .perg-ed')")
        self.assertEqual(pg.inner_text(".folha [data-a=conv-ideia] >> nth=0"), "O que tem de novo para ver?")
        pg.click(".folha [data-a=conv-ideia]")
        pg.wait_for_selector(".folha .msg.ia:not(.pensando)")
        self.assertIn("Pelo que vi", pg.inner_text(".folha .msgs"))
        # com mensagens, o ✨ ao lado da caixa abre as perguntas; o Voltar fecha só elas
        pg.click(".folha [data-a=perg-rapidas]")
        pg.wait_for_selector(".folha .conv-rapidas [data-a=conv-ideia]")
        pg.go_back()
        pg.wait_for_function("() => !document.querySelector('.folha .conv-rapidas')")
        self.assertEqual(pg.locator(".folha.conversa").count(), 1)
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # Integrações: IA, Memória da IA, Falar e Uso da IA, na ordem da família
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.wait_for_selector("#uso-ia .status")
        pg.wait_for_function("() => !/Carregando/.test(document.querySelector('#uso-ia').innerText)")  # no GitHub, às vezes ainda carregando
        self.assertIn("Sem dados de uso ainda.", pg.inner_text("#uso-ia"), "a IA simulada não conta")
        ids = pg.evaluate("[...document.querySelectorAll('#app .card')].map(c => c.id)")
        fontes = [x for x in ("tmdb", "igdb") if x in ids]  # o TMDB e o IGDB, com o tipo deles ligado
        lojas = ["lojas", "precos", "gratis"] if "igdb" in ids else []  # 0.54.0: as lojas e os preços, com os jogos ligados; 0.74.0: as lojas num cartão só
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#lojas .loja')].map(c => c.id)"), ["loja-" + k for k in S.R.LOJAS] if lojas else [])
        self.assertEqual(ids[ids.index("correria"):], ["correria", "ia", "memoria-ia", "falar", "uso-ia", *fontes, *lojas, "sensores"])
        self.assertIn("Pronta. Usando a padrão do Home Assistant.", pg.inner_text("#ia"))
        self.assertIn("Pronto para ouvir", pg.inner_text("#falar"))
        # 0.9.0 (o dono: "cadê a opção para alterar o falar igual os outros apps?"): a Fala para texto
        self.assertEqual(pg.eval_on_selector_all("#fala-motor option", "os => os.map(o => o.textContent)"),
                         ["Automático: Fala simulada (teste)", "Fala simulada (teste)", "Outra fala simulada"])
        pg.select_option("#fala-motor", "stt.outra_simulada")
        pg.wait_for_function("() => document.querySelector('#falar').innerText.includes('Transcreve com Outra fala simulada')")
        self.assertEqual(S.ler()["ajustes"]["fala"], "stt.outra_simulada")
        # 0.9.0: os sensores no Home Assistant, desligados de início; ligados, a lista deles
        self.assertIn("aparece no Home Assistant, para usar em painéis e automações", pg.inner_text("#sensores"))
        self.assertNotIn("Desligado", pg.inner_text("#sensores"), "0.20.0: sem «Desligado» embaixo da chave")
        pg.click("[data-a=aj][data-k=sensores]")
        pg.wait_for_selector("#sensores .sensor-row")
        self.assertIn("sensor.odisseia_proximo_episodio", pg.inner_text("#sensores"))
        self.assertTrue(S.ler()["ajustes"]["sensores"])
        self.padrao(pg, "os sensores")
        self.assertIn("O que você escreve aqui a IA lembra em toda conversa, em todos os apps.", pg.inner_text("#memoria-ia"))
        pg.fill("#mem-texto", "Sexta é dia de filme")
        pg.click("[data-a=mem-add]")
        pg.wait_for_selector(".mem-lista li")
        self.assertIn("Sexta é dia de filme", pg.inner_text(".mem-lista"))
        self.padrao(pg, "Integrações com a IA")
        pg.click("[data-a=aj][data-k=ia]")
        pg.wait_for_function("() => !document.querySelector('#memoria-ia')")
        self.assertEqual(pg.locator("#app .chat-top").count(), 0, "Usar IA desligado: a Conversa some")
        self.assertEqual(pg.locator("#sensores").count(), 1, "os sensores não dependem da IA")
        self.assertFalse(S.ler()["ajustes"]["ia"])
        self.assertEqual(self.erros, [])

    def test_0_47_configuracoes_em_duas_colunas(self):
        """0.47.0 (o dono: "amei a ideia de duas colunas nas config. faz em TODOS os apps na config."): no computador, os
        cartões de cada aba das Configurações em duas colunas; 0.47.1 (o dono: "deixar os cards sempre alinhados igual
        fizemos no ronda… eles sempre 'encerram' junto"): em linhas de dois, os dois de cada linha terminando juntos; a busca
        com um cartão só usa a largura toda; no celular, um embaixo do outro."""
        import os
        pc = self.abrir(largura=1280)
        pc.click("#lado [data-v=mais]")
        pc.click("[data-a=ir-config]")
        pc.click("[data-a=aba][data-v=dados]")
        # as colunas, se toda linha tem no máximo dois, se os dois de cada linha (abertos) terminam juntos e se há uma linha de dois
        mede = """() => { const g = document.querySelector('#app .cfg-grade'), cs = [...g.children].filter(c => !c.hidden && c.getClientRects().length)
            .map(c => ({r: c.getBoundingClientRect(), f: c.classList.contains('fechada')}));
          const xs = new Set(cs.map(c => Math.round(c.r.left))).size, ls = {};
          cs.forEach(c => (ls[Math.round(c.r.top)] = ls[Math.round(c.r.top)] || []).push(c));
          const pares = Object.values(ls).filter(l => l.length === 2);
          return [xs, Object.values(ls).every(l => l.length <= 2), pares.filter(l => !l[0].f && !l[1].f).every(l => Math.abs(l[0].r.bottom - l[1].r.bottom) <= 1), pares.length > 0]; }"""
        # nenhum botão sai do cartão dele (o cartão tem meia largura)
        fora = """() => { const f = []; for (const p of document.querySelectorAll('#app .cfg-grade > section.card')) { const r = p.getBoundingClientRect(); if (!r.width) continue;
          for (const b of p.querySelectorAll('.btn, button.pri, button.sec')) { const q = b.getBoundingClientRect(); if (q.width && (q.left < r.left - 1 || q.right > r.right + 1)) f.push((b.textContent || '').trim()); } } return f; }"""
        pc.wait_for_timeout(500)
        self.assertEqual(pc.evaluate(mede), [2, True, True, True], "Dados: em linhas de dois, cada par terminando junto")
        self.assertEqual(pc.evaluate(fora), [], "Dados: os botões dentro dos cartões")
        for aba in ("integracoes", "aparencia", "opcoes", "dados"):
            pc.click(f"[data-a=aba][data-v={aba}]")
            pc.wait_for_timeout(500)
            self.assertEqual(pc.evaluate(fora), [], f"{aba}: os botões dentro dos cartões")
            self.assertEqual(pc.evaluate(mede)[1:3], [True, True], f"{aba}: cada par terminando junto")
            if os.environ.get("ODISSEIA_SHOTS"):
                pc.screenshot(path=os.path.join(os.environ["ODISSEIA_SHOTS"], f"cfg-{aba}.png"), full_page=True)
        pc.fill("#bq-config", "tema")
        pc.wait_for_function("() => !!document.querySelector('#app .cfg-grade.mos-um')")
        larg = pc.evaluate("[document.querySelector('#app .cfg-grade > section.card:not([hidden])').getBoundingClientRect().width, document.querySelector('#app .cfg-grade').getBoundingClientRect().width]")
        self.assertAlmostEqual(larg[0], larg[1], delta=1, msg="um cartão só, na largura toda")
        pc.click("[data-a=bq-limpar][data-v=config]")
        apoio.tamanho(pc, 390, 800)
        pc.wait_for_timeout(500)
        self.assertEqual(pc.evaluate(mede)[0], 1, "no celular, uma coluna")
        self.assertEqual(self.erros, [])
