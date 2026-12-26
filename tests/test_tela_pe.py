"""0.87.0, na tela (o dono, com o Salvar sempre à vista do MemorIA: "Levar aos 7"): o pé de cada janela com botões embaixo, medido pelo
tests/pe.py (igual nos 8 apps) em 390, 320 e 1280 px, e o que é só deste app: um respiro só no fim, o fundo nos dois temas, o aviso que nunca
cobre os botões, a tela baixa e a janela do + aberta pelo CorrerIA. Títulos e pessoas inventados."""
import re
import unittest

from tests import apoio
from tests import test_tela as T
from tests.apoio import S, pedir
from tests.pe import Pe

MIC = """() => { navigator.mediaDevices.getUserMedia = async () => { const ac = new AudioContext(), o = ac.createOscillator(), d = ac.createMediaStreamDestination(); o.connect(d); o.start(); return d.stream; }; }"""
TOCA = "s => { const L = [...document.querySelectorAll(s)], b = L.find(x => x.getClientRects().length); if (b) b.click(); return !!b; }"
SINOPSE = "Uma família atravessa o mar num barco pequeno e aprende o nome de cada vento. " * 6


def montar(base):
    """Um título de cada tipo, com as categorias e as pessoas, e um escrito pela casa."""
    apoio.limpar()
    S.guardar_chave(apoio.CHAVE)
    S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
    S.mudar_ajustes({"tipos": {"livro": True}})
    ids = {}
    for nome, t in (("filme", {"tipo": "filme", "tmdb": 101, "situacao": "quero"}), ("outro", {"tipo": "filme", "tmdb": 103, "situacao": "quero"}),
                    ("serie", {"tipo": "serie", "tmdb": 202, "situacao": "quero"}), ("jogo", {"tipo": "jogo", "igdb": 701, "situacao": "quero"}),
                    ("livro", {"tipo": "livro", "gb": "gbRioLua01"})):
        ids[nome] = S.adicionar(t, "person.ana")["titulo"]["id"]
    for tipo in ("filme", "serie", "jogo", "livro"):
        for nome, cor in (("Para ver em família", "azul"), ("De novo um dia", "verde")):
            pedir(base, "POST", "/api/categorias", {"acao": "nova", "tipo": tipo, "nome": nome, "cor": cor})
    ids["mao"] = pedir(base, "POST", "/api/titulo", {"acao": "escrever", "tipo": "filme", "nome": "Barco de Papel", "ano": "1998", "sinopse": SINOPSE[:1100]})[1]["titulo"]["id"]
    return ids


def abrir_janela(base, *toques):
    """A janela no fim dos toques (cada um, um seletor), a partir da tela nova."""
    def ir(pg):
        pg.goto(base + "/")
        pg.wait_for_selector("#app .card")
        pg.evaluate(MIC)
        for s in toques:
            pg.wait_for_function(TOCA, arg=s)
            pg.wait_for_timeout(60)
        pg.wait_for_selector("#janela .folha-pe")
    return ir


NAV = "#nav [data-v={0}], #lado [data-v={0}]"
MIDIAS, MAIS, MAIS1 = NAV.format("buscar"), NAV.format("mais"), "#nav .add, #app .add-top"
FIM = ".folha-corpo"  # quem rola é a janela por dentro do cabeçalho: o fim dela é o da janela (o teste confere)


def janelas(base, ids):
    ficha = lambda k: (MIDIAS, f"#app [data-a=abrir][data-id={ids[k]}]")  # noqa: E731
    ordem = lambda *ir: (*ir, "#app .ordem-fim")  # noqa: E731
    mais = lambda v: (MAIS, f"#app [data-a=ir-{v}], #lado [data-v={v}]")  # noqa: E731
    cats = (MAIS, "#app [data-tela=categorias]")
    dados = (MAIS, "#app [data-a=ir-config]", "#app [data-a=aba][data-v=dados]")
    return [(nome, abrir_janela(base, *toques)) for nome, toques in (
        ("Ficha do filme", ficha("filme")), ("Ficha da série", ficha("serie")), ("Ficha do jogo", ficha("jogo")), ("Ficha do livro", ficha("livro")),
        ("Ficha escrita à mão", ficha("mao")), ("Ficha, Apagar", (*ficha("filme"), ".folha-pe [data-a=conf]")),
        ("Escrever à mão", (MAIS1, ".folha [data-a=add-mao]")), ("Escrever à mão, um livro", (MAIS1, ".folha [data-a=add-mao]", ".folha [data-a=mao-tipo][data-v=livro]")),
        ("Editar", (*ficha("mao"), ".folha-pe [data-a=mao-editar]")),
        ("Nova categoria", (*cats, MAIS1)), ("Categoria", (*cats, "#app .cat-linha")), ("Categoria, Apagar", (*cats, "#app .cat-linha", ".folha-pe [data-a=conf]")),
        ("Alterar", (MIDIAS, "#app [data-a=sel-comecar]", f"#app [data-a=sel-marcar][data-id={ids['filme']}]", "#app [data-a=sel-alterar]")),
        ("Alterar, com a data", (MIDIAS, "#app [data-a=sel-comecar]", f"#app [data-a=sel-marcar][data-id={ids['filme']}]", "#app [data-a=sel-alterar]", ".folha [data-a=lote-sit][data-v=visto]", ".folha #visto-data")),
        ("O que ver hoje", ("#app [data-a=sorteio]",)), ("Coleção de filmes", (*ficha("filme"), ".folha [data-a=abrir-colecao]")), ("Coleção de jogos", (*ficha("jogo"), ".folha [data-a=abrir-colecao]")),
        ("Colar mensagem", (MAIS1, ".folha [data-a=add-colar]")), ("Falar", ("#app .mic-top",)),
        ("Importar da Netflix", (*dados, "#assistidos [data-v=netflix]")), ("Importar do Prime Video", (*dados, "#assistidos [data-v=prime]")),
        ("Ordem do Agora", ordem()), ("Ordem dos Gráficos", ordem(*mais("graficos"))), ("Ordem do Relatório", ordem(*mais("relatorio"))))]


class OPe(unittest.TestCase):
    """O tests/pe.py, que abre o Chromium dele."""

    @unittest.skipIf(T.sync_playwright is None, "sem o playwright")
    def test_o_salvar_sempre_a_vista(self):
        apoio.fixar_hoje(self)
        base = apoio.Servidor.subir()
        js = janelas(base, montar(base))
        # a pergunta do Apagar fica entre os campos e os botões, dentro do pé
        regua = Pe(base + "/", js, janela=FIM, pe=".folha-pe", pronto="#app .card", espera=300, soltos=[(r"Apagar .*vão", "a pergunta fica entre os campos e os botões")])
        erros = regua.medir()
        self.assertEqual(erros, [], "\n" + "\n".join(erros))
        # 18 px em todas; a altura em vh dá uma janela com meio pixel (17,2 px), e o pe.py não rola os 2 px que faltam numa delas
        vaos = {k: (r["vao"], r["alto"]) for k, r in regua.vistos.items() if "Apagar" not in k[0]}
        self.assertEqual({k: v for k, v in vaos.items() if not 17 - (v[1] if v[1] <= 2 else 0) <= v[0] <= 18}, {}, "18 px em todas")
        rolam = {n for (n, w), r in regua.vistos.items() if r.get("alto", 0) > 60}
        self.assertGreaterEqual(len(rolam), 8, f"janelas compridas para medir ({sorted(rolam)})")


# o fim da janela, por dentro: o último que se vê, os botões, o fundo e o aviso
MEDIR = r"""() => { const f = document.querySelector('.folha'), c = f.querySelector('.folha-corpo'), m = c.querySelector('.folha-meio'), p = c.querySelector('.folha-pe'); c.scrollTop = c.scrollHeight;
  const cx = e => e.getBoundingClientRect(), bt = [...p.querySelectorAll('button')], chao = e => { let y = -1e9; const w = document.createTreeWalker(e, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) { if (n.nodeType === 3) { if (!n.data.trim() || !n.parentElement.getClientRects().length) continue; const r = document.createRange(); r.selectNodeContents(n); y = Math.max(y, r.getBoundingClientRect().bottom); }
      else if (/^(BUTTON|INPUT|TEXTAREA|SELECT|IMG)$/.test(n.tagName) && n.getClientRects().length && n.offsetHeight > 1) y = Math.max(y, cx(n).bottom); } return y; };
  return { vao: Math.round(cx(bt[0]).top - chao(m)), fim: Math.round(cx(f).bottom - cx(c).bottom), baixo: Math.round(cx(f).bottom - Math.max(...bt.map(b => cx(b).bottom))),
    fundos: [getComputedStyle(p).backgroundColor, getComputedStyle(f).backgroundColor], pos: getComputedStyle(p).position, altos: [...new Set(bt.map(b => Math.round(cx(b).height)))], linhas: new Set(bt.map(b => Math.round(cx(b).top))).size }; }"""
# o aviso na tela, com o texto dado, e o quanto ele entra em cada botão do pé
AVISO = """([t, acao]) => { const e = document.querySelector('#toast'); e.innerHTML = '<span class="toast-t"></span>' + (acao ? '<button type="button" class="toast-a">Desfazer</button>' : ''); e.firstChild.textContent = t; e.classList.toggle('com-acao', acao); e.classList.add('on');
  e.getAnimations().forEach(a => a.finish()); const r = e.getBoundingClientRect(), cobre = [...document.querySelectorAll('.folha-pe button')].filter(b => { const q = b.getBoundingClientRect(); return q.left < r.right && r.left < q.right && q.top < r.bottom && r.top < q.bottom; }).length;
  return { cobre, alto: Math.round(r.height), topo: Math.round(r.top), fim: Math.round(innerHeight - r.bottom), lado: Math.round(Math.min(r.left, innerWidth - r.right)) }; }"""
AVISOS = (("Salvo.", False), ("Não deu para ler o código na foto: chegue mais perto, com luz, ou escreva o número que fica embaixo dele.", False), ("A Grande Viagem de Ana e Beto até o Farol Distante: fora da lista.", True))


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class OPeDaqui(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)

    def setUp(self):
        T.TestTela.setUp(self)
        self.js = dict(janelas(self.base, montar(self.base)))

    def abrir(self, nome, largura, altura=800, tema="light", **contexto):
        pg = self.nav.new_page(viewport={"width": largura, "height": altura}, color_scheme=tema, **contexto)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(pg.close)
        self.js[nome](pg)
        pg.wait_for_function("() => !document.querySelector('#janela .folha').getAnimations().length")
        return pg

    def test_um_respiro_so_e_o_fundo_da_janela(self):
        """Do último campo aos botões, 18 px do que se vê (e não de uma caixa com um respiro dentro); dos botões ao fim da janela, 22."""
        for nome in self.js:
            if "Apagar" in nome:
                continue
            for largura, tema in ((390, "light"), (1280, "dark")):
                with self.subTest(nome=nome, largura=largura):
                    pg = self.abrir(nome, largura, tema=tema)
                    m = pg.evaluate(MEDIR)
                    # a coleção tem sempre a altura toda: com poucos filmes, o pé fica no fim e sobra lugar no meio
                    self.assertTrue(16 <= m["vao"] <= (28 if not nome.startswith("Coleção") else 800), m)
                    self.assertEqual((m["fim"], m["pos"]), (0, "sticky"), m)
                    self.assertAlmostEqual(m["baixo"], 22, delta=1)
                    self.assertEqual(m["fundos"][0], m["fundos"][1], m)
                    self.assertEqual((m["altos"], m["linhas"]), ([50], 1), "os botões numa linha só, da mesma altura")
                    pg.close()
        self.assertEqual(self.erros, [])

    def test_o_aviso_nunca_cobre_os_botoes(self):
        for nome in ("Ficha da série", "Escrever à mão", "Colar mensagem"):
            for largura, altura in ((390, 844), (320, 568), (1280, 720), (1280, 600), (1000, 620)):
                pg = self.abrir(nome, largura, altura)
                for texto, acao in AVISOS:
                    with self.subTest(nome=nome, tela=f"{largura}x{altura}", texto=texto[:20]):
                        m = pg.evaluate(AVISO, [texto, acao])
                        self.assertEqual(m["cobre"], 0, m)
                        self.assertGreaterEqual(m["lado"], 16, m)
                        self.assertEqual(m["topo"], 16, "no alto")
                        self.assertLess(m["alto"], 100, "um texto comprido usa a largura da tela, não a metade dela")
                pg.close()
        # sem a janela, embaixo, como sempre
        pg = self.abrir("Colar mensagem", 390)
        for _ in range(2):
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(200)
        pg.wait_for_selector("#janela .folha", state="detached")
        self.assertLess(pg.evaluate(AVISO, ["Salvo.", False])["fim"], 120)

    def test_a_tela_baixa_e_o_campo_atras_do_pe(self):
        """Com o teclado aberto numa tela baixa, o pé rola com o resto. O Nome que falta, atrás dos botões, aparece (no celular, sem o foco)."""
        pg = self.abrir("Escrever à mão", 390, 400)
        self.assertEqual(pg.evaluate("getComputedStyle(document.querySelector('.folha-pe')).position"), "static")
        pg.close()
        pg = self.abrir("Escrever à mão", 390, 560, has_touch=True, is_mobile=True)
        # o Nome atrás do pé, dentro da tela
        atras = """() => { const c = document.querySelector('.folha-corpo'), n = document.querySelector('#mao-nome'), p = document.querySelector('.folha-pe').getBoundingClientRect(), r = n.getBoundingClientRect();
          document.querySelector('.folha-meio').style.paddingTop = (18 + p.bottom - r.bottom - 4) + 'px'; c.scrollTop = 0; const x = n.getBoundingClientRect(); return x.bottom > p.top && x.bottom <= innerHeight; }"""
        self.assertTrue(pg.evaluate(atras), "o Nome atrás do pé, dentro da tela")
        pg.click(".folha-pe [data-a=mao-salvar]")
        pg.wait_for_selector("#mao-nome[aria-invalid=true]")
        self.assertTrue(pg.evaluate("document.querySelector('#mao-nome').getBoundingClientRect().bottom < document.querySelector('.folha-pe').getBoundingClientRect().top"), "à vista")
        self.assertNotEqual(pg.evaluate("document.activeElement.id"), "mao-nome", "no celular, sem abrir o teclado")

    def test_o_tab_nunca_para_atras_do_pe(self):
        """O teclado no computador: cada campo com o foco fica acima dos botões."""
        pg = self.abrir("Editar", 1280, 600)
        pg.focus("#mao-nome")
        for _ in range(14):
            pg.keyboard.press("Tab")
            m = pg.evaluate("""() => { const a = document.activeElement, p = document.querySelector('.folha-pe'); if (!a.closest('.folha-meio')) return null; const r = a.getBoundingClientRect(); return [a.id || a.textContent.trim(), Math.round(p.getBoundingClientRect().top - r.bottom)]; }""")
            if m:
                self.assertGreaterEqual(m[1], 0, f"{m[0]} atrás dos botões")

    def test_pelo_correria(self):
        """O + aberto pelo CorrerIA (?novo=…&janela=1): a janela é a página inteira, com o pé no fim dela e o aviso no alto."""
        for largura, altura in ((390, 700), (1100, 760)):
            with self.subTest(largura=largura):
                pg = self.nav.new_page(viewport={"width": largura, "height": altura}, color_scheme="light")
                pg.set_default_timeout(8000)
                self.addCleanup(pg.close)
                pg.goto(self.base + "/?novo=filme&janela=1")
                pg.click(".folha [data-a=add-mao]")
                pg.wait_for_selector("#mao-nome")
                m = pg.evaluate(MEDIR)
                self.assertEqual((m["fim"], m["baixo"]), (0, 22), m)
                self.assertEqual(pg.evaluate("Math.round(document.querySelector('.folha-pe').getBoundingClientRect().bottom)"), altura)
                for texto, acao in AVISOS:
                    a = pg.evaluate(AVISO, [texto, acao])
                    self.assertEqual((a["cobre"], a["topo"]), (0, 16), a)

    def test_a_conversa_continua_com_o_campo_dela(self):
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, color_scheme="light")
        self.addCleanup(pg.close)
        pg.goto(self.base + "/")
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha.conversa #conv-texto")
        self.assertEqual(pg.evaluate("[document.querySelectorAll('.folha-corpo .folha-pe').length, getComputedStyle(document.querySelector('.folha.conversa > .folha-pe')).borderTopWidth]"), [0, "1px"])

    def test_o_mesmo_nome_em_todo_pe(self):
        """O texto do código: nenhum botão de fechar a janela no meio dela (o pe do folhaX) nem outro pé escrito à mão."""
        app = open(apoio.os.path.join(apoio.RAIZ, "odisseia/app/www/app.js"), encoding="utf-8").read()
        self.assertEqual(len(re.findall(r'class="folha-pe"', app)), 1)


if __name__ == "__main__":
    unittest.main()
