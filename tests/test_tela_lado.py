"""OdisseIA 0.76.0 (o dossiê, OD-K06, aprovado pelo dono em 24/12): no computador, as Categorias na barra do lado, embaixo do
Quero ver e do Visto, no navegador de verdade: a cor, o nome inteiro, quantos títulos e o Procurar em cima, como as Listas no
ResolvIA e os Cômodos no InventarIA. O toque abre o Buscar já naquela categoria, com tantos títulos quantos a linha diz, e a
linha fica marcada. No celular, nada muda. A casa é inventada (Ana e Beto)."""
import unittest

from tests import apoio, test_tela as T, test_tela_mais as M
from tests.apoio import S

ANA = "person.ana"
LETRA_LINUX = "* { letter-spacing: 0.3px !important }"
MEDE = """(lado) => { const c = lado.getBoundingClientRect(), b = lado.querySelector('.side-dobra'), t = b.getBoundingClientRect();
  const ve = (e) => !!e && e.getClientRects().length > 0 && e.getBoundingClientRect().width > 2;
  const links = [...lado.querySelectorAll('.side-link')].map((a) => { const m = a.getBoundingClientRect(), i = a.querySelector('svg').getBoundingClientRect(), s = a.querySelector('.side-badge'), q = s && s.getBoundingClientRect(), n = a.querySelector('span:not(.side-badge)');
    return { nome: n.textContent.trim(), ve: ve(n), dica: a.getAttribute('title') || '', reto: Math.abs(i.left + i.width / 2 - m.left - m.width / 2) <= 1, selo: !q || !q.width || (q.width >= 18 && q.right <= c.right) }; });
  return { larg: Math.round(c.width), nome: b.getAttribute('aria-label'), dica: b.title, tab: b.tabIndex, dentro: t.left >= c.left && t.right <= c.right, links,
    resto: [...lado.children].filter((e) => !e.matches('.side-alto, .side-nav') && ve(e)).length, rola: lado.scrollWidth > lado.clientWidth }; }"""
LINHAS = """() => [...document.querySelectorAll('#lado .side-list')].filter(b => b.offsetWidth).map(b => [b.querySelector('.sl-name').textContent, b.querySelector('.side-num').textContent])"""


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Lado(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    abrir = M.Mais.abrir

    def casa(self, categorias, unicas=False):
        """categorias: {tipo: [(nome, cor, quantos títulos)]}; mais um filme sem categoria. Devolve {nome: id}."""
        d, ids, n = S.ler(), {}, 0
        d["titulos"] = [{"id": "t0000f000", "tipo": "filme", "nome": "Sem Nenhuma", "quem": [ANA], "situacao": "quero"}]
        d["ajustes"].update(tipos={"filme": True, "serie": True, "jogo": True, "livro": True}, cat_unicas=unicas)
        d["categorias"] = {k: [] for k in ("filme", "serie", "jogo", "livro")}
        for tipo, cats in categorias.items():
            for nome, cor, quantos in cats:
                i = f"c{len(ids) + 1:06x}"
                ids[nome] = i
                for k in (d["categorias"] if unicas else (tipo,)):
                    d["categorias"][k].append({"id": i, "nome": nome, "cor": cor})
                for q in range(quantos):
                    n += 1
                    d["titulos"].append({"id": f"t{n:08x}", "tipo": ("filme", "serie", "jogo")[q % 3] if unicas else tipo, "nome": f"Título {n}", "categoria": i, "quem": [ANA],
                                         "situacao": "visto" if q == 1 else "quero", **({"visto_em": "2026-11-02"} if q == 1 else {})})
        S.salvar(d)
        return ids

    def marcadas(self, pg):
        return pg.evaluate("() => [...document.querySelectorAll('#lado [aria-current=page]')].map(b => (b.querySelector('.sl-name') || b.childNodes[1]).textContent)")

    def test_a_barra_recolhe(self):
        """0.79.0 (o dono: "os menus dos 8 apps com opção de retrair o menu da direita quando aberto em tela grande"): o botão ao
        lado do nome recolhe a barra para só os ícones das telas, a tela ganha a largura e o aparelho lembra."""
        self.casa({"filme": [("Domingo", "ouro", 1)]})
        pg = self.abrir(largura=1280)
        a = pg.locator("#lado").evaluate(MEDE)
        antes = pg.locator("#app").evaluate("e => e.getBoundingClientRect().width")
        self.assertEqual((a["larg"], a["nome"], a["dica"], a["tab"], a["dentro"]), (272, "Recolher o menu", "Recolher o menu", -1, True))
        self.assertTrue(all(x["ve"] and not x["dica"] for x in a["links"]), a["links"])
        self.assertGreater(a["resto"], 0)
        pg.click("#lado .side-dobra")
        f = pg.locator("#lado").evaluate(MEDE)
        self.assertEqual((f["larg"], f["nome"], f["tab"], f["dentro"], f["resto"], f["rola"]), (72, "Abrir o menu", -1, True, 0, False))
        self.assertEqual([x["nome"] for x in f["links"]][:len(a["links"])], [x["nome"] for x in a["links"]])
        for x in f["links"]:  # só o ícone, no meio, com o nome na dica
            self.assertEqual((x["ve"], x["dica"], x["reto"], x["selo"]), (False, x["nome"], True, True))
        self.assertEqual(pg.locator("#app").evaluate("e => e.getBoundingClientRect().width") - antes, 200)
        self.assertTrue(pg.evaluate("document.activeElement.matches('.side-dobra')"))
        pg.reload()
        pg.wait_for_selector("#app .card")
        self.assertEqual(pg.locator("#lado").evaluate(MEDE)["larg"], 72)
        pg.click("#lado .side-link[title=Mídias]")
        self.assertEqual(pg.locator("#lado [aria-current=page]").get_attribute("title"), "Mídias")
        pg.click("#lado .side-dobra")
        self.assertEqual(pg.locator("#lado").evaluate(MEDE)["larg"], 272)
        self.assertEqual(pg.locator("#lado .side-list").count(), 1)
        pg.set_viewport_size({"width": 390, "height": 800})
        self.assertFalse(pg.locator("#lado").is_visible())
        self.assertEqual(self.erros, [])

    def test_a_tecla_barra(self):
        """0.80.0 (o dono, com a lista de ideias: "Os 8 juntos / Pode fazer essa sessão inteira"): a tecla «/» leva ao Procurar da
        tela; sem ele, ao das Mídias. Com a dica no campo vazio, só no computador."""
        self.casa({"filme": [("Domingo", "ouro", 1)]})
        pg = self.abrir(largura=1280)
        foco = "() => [document.activeElement.id, document.activeElement.value]"
        pg.keyboard.press("/")  # do Agora
        pg.wait_for_selector("#b-texto")
        self.assertEqual(pg.evaluate(foco), ["b-texto", ""])
        self.assertFalse(pg.is_visible("#b-texto ~ kbd"))  # com o cursor, sem a dica
        pg.keyboard.type("a/b")  # escrevendo, a barra é uma letra
        self.assertEqual(pg.evaluate(foco), ["b-texto", "a/b"])
        pg.fill("#b-texto", "")
        pg.evaluate("document.activeElement.blur()")
        self.assertTrue(pg.is_visible("#b-texto ~ kbd"))
        pg.click("#lado .side-link:has-text('Mais')")
        pg.click("#app >> text=Configurações")
        pg.wait_for_selector("#bq-config:focus")  # a tela abre com o cursor no Procurar
        pg.evaluate("document.activeElement.blur()")
        pg.keyboard.press("/")
        self.assertEqual(pg.evaluate(foco), ["bq-config", ""])
        pg.set_viewport_size({"width": 390, "height": 800})
        pg.evaluate("document.activeElement.blur()")
        self.assertFalse(pg.is_visible("#bq-config ~ kbd"))

    def test_a_lista_por_tipo_e_o_toque(self):
        """Um grupo por tipo que tem categoria, na ordem da tela Categorias; o número é o da lista que o toque abre."""
        ids = self.casa({"filme": [("Para ver a dois", "rosa", 3), ("Domingo", "ouro", 0)], "jogo": [("No sofá", "verde", 1)]})
        pg = self.abrir(largura=1280)
        self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('#lado > .side-h')].map(h => h.innerText.replace(/\\s+/g, ' '))"), ["Categorias 3"], "0.78.0: sem o Na lista (o dono: «pode tirar fora esse na lista aqui»)")
        self.assertEqual(pg.locator("#lado .side-sub").all_inner_texts(), ["Filmes", "Jogos"], "as Séries e os Livros não têm categoria")
        self.assertEqual(pg.evaluate(LINHAS), [["Para ver a dois", "3"], ["Domingo", "0"], ["No sofá", "1"]])
        self.assertEqual(pg.locator("#lado .side-list").evaluate_all("bs => bs.map(b => b.dataset.caminho)"), [f"/categoria/{ids[n]}" for n in ("Para ver a dois", "Domingo", "No sofá")], "o endereço da aba nova")
        cores = pg.locator("#lado .side-list .dot").evaluate_all("ds => ds.map(d => getComputedStyle(d).backgroundColor)")
        self.assertEqual(cores, ["rgb(255, 119, 169)", "rgb(242, 193, 78)", "rgb(139, 212, 95)"])
        # o que estava filtrado sai; fica só a categoria, e a linha dela acesa
        pg.click("#lado .side-link[data-v=buscar]")
        pg.click('[data-a="filtro-set"][data-k="situacao"][data-v="visto"]')
        self.assertEqual(self.marcadas(pg), ["Mídias"], "com uma situação, a aba")
        for nome, tipo, quantos in (("Para ver a dois", "filme", 3), ("No sofá", "jogo", 1)):
            pg.click(f"#lado .side-list:has-text('{nome}')")
            pg.wait_for_function("n => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === n", arg=quantos)
            self.assertEqual(self.marcadas(pg), [nome], "não também a aba Mídias")
            self.assertEqual(pg.get_attribute("[data-k=tipo].on", "data-v"), tipo)
            self.assertEqual(pg.get_attribute("[data-k=categoria].on", "data-v"), ids[nome])
            self.assertEqual(pg.get_attribute("[data-k=situacao].on", "data-v"), "")
        pg.click("#lado .side-list:has-text('Domingo')")
        pg.wait_for_function("() => !document.querySelector('#resultado :is(.tit, .cz-capa)')")
        # com mais um filtro, a lista já não é a da linha: quem acende é a aba Mídias
        pg.fill("#b-texto", "x")
        pg.wait_for_function("() => !document.querySelector('#lado .side-list[aria-current]')")
        self.assertEqual(self.marcadas(pg), ["Mídias"])
        pg.click("#lado [data-v=agora].side-link")
        self.assertEqual(self.marcadas(pg), ["Agora"])

    def test_a_lista_nova_comeca_do_alto(self):
        """Com o Buscar rolado, o toque noutra categoria mostra a lista dela pelo começo."""
        self.casa({"filme": [("Para ver a dois", "rosa", 40), ("Domingo", "ouro", 38)]})
        pg = self.abrir(largura=1280)
        for alvo in (".side-list:has-text('Domingo')", ".side-list:has-text('Para ver a dois')"):
            pg.click("#lado " + alvo)
            pg.wait_for_selector("#resultado :is(.tit, .cz-capa)")
            self.assertEqual(pg.evaluate("window.scrollY"), 0, alvo)
            pg.evaluate("window.scrollTo(0, 900)")
            pg.wait_for_function("() => window.scrollY > 300")

    def test_as_categorias_unicas(self):
        """Uma lista só, sem os nomes dos tipos; o número e o Buscar com os títulos de todos os tipos."""
        self.casa({"filme": [("Para ver a dois", "rosa", 5), ("Domingo", "ouro", 2)]}, unicas=True)
        pg = self.abrir(largura=1280)
        self.assertEqual(pg.locator("#lado .side-sub").count(), 0)
        self.assertEqual(pg.evaluate(LINHAS), [["Para ver a dois", "5"], ["Domingo", "2"]])
        pg.click("#lado .side-list:has-text('Para ver a dois')")
        pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === 5")
        self.assertEqual(pg.get_attribute("[data-k=tipo].on", "data-v"), "")
        self.assertEqual(self.marcadas(pg), ["Para ver a dois"])
        pg.click("[data-k=tipo][data-v=filme]")
        pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === 2")
        self.assertEqual(self.marcadas(pg), ["Mídias"], "só os filmes dela não são os 5 da linha")

    def test_sem_categoria_e_no_celular(self):
        self.casa({})
        pg = self.abrir(largura=1280)
        self.assertEqual(pg.locator("#lado .side-h").all_inner_texts(), [], "sem nenhuma, a lista não aparece")
        self.assertEqual(pg.locator("#lado-q").count(), 0)
        self.casa({"filme": [("Domingo", "ouro", 1)]})
        pg = self.abrir(largura=390)
        self.assertEqual(pg.locator("#lado-q, .side-list").count(), 0, "no celular, nada muda")
        apoio.tamanho(pg, 1000, 800)
        pg.wait_for_selector("#lado .side-list")
        self.assertEqual(pg.locator("#lado .side-sub").count(), 0, "um tipo só com categoria: sem o nome dele")
        self.assertTrue(pg.is_visible("#lado-q"), "o Procurar à vista também com uma só")
        # num tipo desligado, as categorias dele saem
        S.mudar_ajustes({"tipos": {"filme": False}})
        pg = self.abrir(largura=1280)
        self.assertEqual(pg.locator("#lado-q").count(), 0)

    def test_o_procurar_as_setas_e_o_tab(self):
        self.casa({"filme": [("Ficção científica", "azul", 2), ("Domingo", "ouro", 1)], "serie": [("Só ficção leve", "rosa", 1), ("Noite", "lilas", 0)], "livro": [("Férias", "verde", 0)]})
        # a conferida de 20 em 20 segundos (o que mudou em outro aparelho), na mão do teste
        pg = self.abrir(largura=1280, antes=lambda p: p.add_init_script("const si = window.setInterval; window.setInterval = (f, t, ...r) => { if (t === 20000) window.__conferir = f; return si(f, t, ...r); };"))
        self.assertEqual((pg.get_attribute("#lado-q", "placeholder"), pg.get_attribute("#lado-q", "aria-label")), ("Procurar", "Procurar categoria"))
        pg.fill("#lado-q", "leve ficcao")
        self.assertEqual([n for n, _ in pg.evaluate(LINHAS)], ["Só ficção leve"], "0.77.1: as palavras em qualquer ordem")
        pg.fill("#lado-q", "FICCAO")
        self.assertEqual([n for n, _ in pg.evaluate(LINHAS)], ["Ficção científica", "Só ficção leve"])
        self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('#lado .side-sub')].filter(x => x.offsetWidth).map(x => x.textContent)"), ["Filmes", "Séries"], "o tipo sem nenhuma sai")
        self.assertFalse(pg.is_visible("#lado .side-vazio"))
        # as setas andam na lista e o Enter abre; o foco fica na linha, com a tela nova
        nome = "() => { const n = document.activeElement.querySelector('.sl-name'); return n ? n.textContent : document.activeElement.id; }"
        pg.keyboard.press("ArrowDown")
        self.assertEqual(pg.evaluate(nome), "Ficção científica")
        pg.keyboard.press("ArrowDown")
        self.assertEqual(pg.evaluate(nome), "Só ficção leve")
        pg.keyboard.press("ArrowUp")
        self.assertEqual(pg.evaluate(nome), "Ficção científica")
        pg.keyboard.press("Enter")
        pg.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === 2")
        self.assertEqual((pg.evaluate(nome), self.marcadas(pg)), ("Ficção científica", ["Ficção científica"]))
        self.assertEqual((pg.input_value("#lado-q"), len(pg.evaluate(LINHAS))), ("FICCAO", 2), "o que a pessoa procurou continua")
        # o Tab sai da lista para o próximo bloco, e o Shift+Tab volta para o Procurar
        pg.keyboard.press("Tab")
        self.assertFalse(pg.evaluate("() => !!document.activeElement.closest('#lado')"), "o Tab passa para a tela")
        pg.focus("#lado-q")
        pg.keyboard.press("Tab")
        self.assertFalse(pg.evaluate("() => !!document.activeElement.closest('#lado')"))
        # um dado novo de outro aparelho redesenha a barra: o foco e o cursor continuam no Procurar
        pg.focus("#lado-q")
        pg.evaluate("() => document.querySelector('#lado-q').setSelectionRange(2, 2)")
        d = S.ler()
        d["categorias"]["filme"].append({"id": "c0000ff", "nome": "Ficção nova", "cor": "menta"})
        S.salvar(d)
        pg.evaluate("() => window.__conferir()")
        pg.wait_for_function("() => document.querySelectorAll('#lado .side-list').length === 6")
        self.assertEqual(pg.evaluate("() => { const a = document.activeElement; return [a.id, a.value, a.selectionStart]; }"), ["lado-q", "FICCAO", 2])
        self.assertEqual([n for n, _ in pg.evaluate(LINHAS)], ["Ficção científica", "Ficção nova", "Só ficção leve"])
        # nada com esse nome: só a frase; vazio, todas
        pg.fill("#lado-q", "zzz")
        self.assertEqual((pg.evaluate(LINHAS), pg.inner_text("#lado .side-lists").strip()), ([], "Nada com esse nome. Tente outra palavra."))
        pg.fill("#lado-q", "")
        self.assertEqual(len(pg.evaluate(LINHAS)), 6)
        self.assertFalse(pg.is_visible("#lado .side-vazio"))

    LETRA = """() => { const o = []; for (const b of document.querySelectorAll('#lado .side-list')) { const n = b.querySelector('.sl-name'), g = document.createRange(); g.selectNodeContents(n);
        const t = g.getBoundingClientRect(), r = n.getBoundingClientRect(), l = b.getBoundingClientRect(), q = b.querySelector('.side-num').getBoundingClientRect();
        o.push({ nome: n.textContent, letra: getComputedStyle(n).fontSize, linhas: Math.round(t.height / parseFloat(getComputedStyle(n).lineHeight)), alta: Math.round(l.height),
                 fora: t.right > q.left - 6 || t.right > r.right + .5 || q.right > l.right || t.top < l.top || t.bottom > l.bottom }); } return o; }"""

    def test_o_nome_inteiro_numa_linha(self):
        """O nome nunca corta nem dobra: a letra da lista toda, igual em todas, desce até 13 px, com a linha acesa em negrito e
        também na letra mais larga do Linux. O nome que nem com 13 px cabe vai para a linha de baixo, sem encolher os outros."""
        curtos = [("Para ver a dois", "rosa", 2), ("Domingo", "ouro", 1)]
        for extra, letras, dobra in (([], ("16px",), False), ([("Para ver com as crianças", "azul", 12)], ("16px", "15px", "14px"), False), ([("Clássicos do cinema antigo", "azul", 3)], ("15px", "14px", "13px"), False),
                                     ([("Documentários de natureza e de história", "azul", 3)], ("16px",), True), ([("Supercalifragilisticoespialidoso e tudo!", "azul", 3)], ("16px",), True)):
            self.casa({"filme": curtos + extra})
            for largura in (1000, 1920):
                pg = self.abrir(largura=largura)
                pg.wait_for_selector("#lado .side-list")
                for css in ("", LETRA_LINUX):
                    if css:
                        pg.add_style_tag(content=css)
                        pg.evaluate("() => { delete document.querySelector('#lado .side-lists').dataset.letra; dispatchEvent(new Event('resize')); }")
                        pg.wait_for_selector("#lado .side-lists[data-letra]")
                    pg.click("#lado .side-list >> nth=-1")
                    pg.wait_for_selector("#lado .side-list[aria-current]")
                    m = pg.evaluate(self.LETRA)
                    self.assertEqual([x["nome"] for x in m if x["fora"]], [], f"{largura} {css}: {m}")
                    self.assertEqual(len({x["letra"] for x in m}), 1, "a mesma letra em toda a lista")
                    self.assertIn(m[0]["letra"], letras, f"{largura} {css}: {m}")
                    self.assertEqual([x["linhas"] for x in m], [1] * (len(m) - 1) + [2 if dobra else 1], f"{largura} {css}: {m}")
                    self.assertTrue(all(x["alta"] == 38 for x in m[:2]), m)

    def test_muitas_categorias(self):
        """Com muitas, a lista vai inteira e a barra rola; o toque lá embaixo não volta a barra para o começo."""
        self.casa({k: [(f"{n} {i}", "azul", 1 if i < 3 else 0) for i in range(20)] for k, n in (("filme", "Cinema"), ("serie", "Sofá"))})
        pg = self.abrir(largura=1280)
        self.assertEqual(len(pg.evaluate(LINHAS)), 40)
        self.assertTrue(pg.evaluate("() => { const l = document.querySelector('#lado'); return l.scrollHeight > l.clientHeight && l.scrollWidth <= l.clientWidth; }"))
        ultima = pg.locator("#lado .side-list:has-text('Sofá 19')")
        ultima.scroll_into_view_if_needed()
        antes = pg.evaluate("document.querySelector('#lado').scrollTop")
        self.assertGreater(antes, 500)
        ultima.click()
        pg.wait_for_selector("#lado .side-list[aria-current]")
        self.assertEqual(self.marcadas(pg), ["Sofá 19"])
        self.assertEqual(pg.evaluate("document.querySelector('#lado').scrollTop"), antes)

    def test_o_caminho_da_aba_nova(self):
        """No painel do Home Assistant, /categoria/<id> abre o Buscar naquela categoria; a que não existe mais, o Buscar inteiro."""
        ids = self.casa({"serie": [("Noite", "lilas", 2)]})
        casa = """<!doctype html><html><body style="margin:0"><home-assistant></home-assistant><iframe id="app" src="/" style="width:1200px;height:800px;border:0"></iframe>
<script>document.querySelector('home-assistant').hass = { themes: { darkMode: false } };</script></body></html>"""
        pg = self.nav.new_page(viewport={"width": 1240, "height": 820})
        pg.set_default_timeout(8000)
        self.addCleanup(pg.close)
        pg.route("**/casa-falsa.html", lambda r: r.fulfill(body=casa, content_type="text/html"))
        pg.goto(self.base + "/casa-falsa.html")
        pg.frame_locator("#app").locator("#app .card").first.wait_for()
        app = next(f for f in pg.frames if f != pg.main_frame)
        mandar = lambda p: pg.evaluate("p => document.querySelector('#app').contentWindow.postMessage({type: 'home-assistant/properties', route: {path: p}}, '*')", p)
        mandar("/categoria/" + ids["Noite"])
        app.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === 2")
        self.assertEqual(self.marcadas(app), ["Noite"])
        mandar("/categoria/c0000aa")
        app.wait_for_function("() => document.querySelectorAll('#resultado :is(.tit, .cz-capa)').length === 3")
        self.assertEqual(self.marcadas(app), ["Mídias"])


if __name__ == "__main__":
    unittest.main()
