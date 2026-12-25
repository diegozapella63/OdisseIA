"""OdisseIA 0.78.0, os pedidos do dono na noite de 24/12, com os prints, no navegador de verdade: a situação na linha e no Filtros
de Mídias, o Escrever à mão, a ficha com a Categoria e o Quem cada um na sua linha, e os cartões fechados do Agora na mesma
altura. A casa é inventada (Ana e Beto) e o hoje é 24/11/2026."""
import unittest

from tests import apoio, test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Midias(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def midias(self, largura):
        pg = self.abrir(largura)
        pg.click("#nav [data-v=buscar]" if largura < 1000 else "#lado [data-v=buscar]")
        pg.wait_for_selector("#resultado :is(.linha-tit, .cz)")
        return pg

    def test_a_situacao_na_linha_e_no_filtro(self):
        """"na aba midias as opções de Jogando, Quero Jogar, concluido e Acompanhar"."""
        livro = {"id": "t0000c001", "tipo": "livro", "nome": "Farol Azul", "pagina": 20, "paginas": 200}
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                self.casa(I.jogo(1, "Ilha Azul"), I.jogo(2, "Torre Verde", jogando=True), I.jogo(3, "Vale Cinza", acompanhando=True), livro, I.filme(1),
                          I.serie(1, "Mar Alto", temp=1, ep=2))
                pg = self.midias(largura)
                # 0.84.0: no computador, a parede de capas: o episódio ou a situação num botão em cima da capa
                item, toque = ("#resultado .linha-tit", ".sit-toque") if largura < 1000 else ("#resultado .cz", ".cz-bt")
                bt = f"() => Object.fromEntries([...document.querySelectorAll('{item}')].map(l => [l.querySelector('.t-g b, .cz-nome').textContent, (b => b && (b.title || b.innerText.trim()))(l.querySelector('.mais1, .cz-bt'))]))"
                self.assertEqual(pg.evaluate(bt), {"Ilha Azul": "Quero jogar", "Torre Verde": "Jogando", "Vale Cinza": "Acompanhando", "Farol Azul": "Lendo", "Rio Lua": "Quero ver", "Mar Alto": "T1 E3"})
                b = pg.locator(f"{item}:has-text('Ilha Azul') {toque}")
                self.assertEqual((b.locator("span:visible").count(), b.get_attribute("aria-label")), (0, "Quero jogar: Ilha Azul. Mudar"), "só o ícone")
                self.assertGreaterEqual(b.bounding_box()["width"], 44 if largura < 1000 else 36)
                self.padrao(pg, "Mídias com a situação")
                b.click()
                pg.wait_for_selector(".folha [data-a=sit]")
                self.assertEqual([x.strip() for x in pg.locator(".folha [data-a=sit]").all_inner_texts()], ["Quero jogar", "Jogando", "Acompanhando", "Jogado"])
                pg.click(".folha [data-a=sit][data-v=jogando]")
                pg.wait_for_selector(".folha", state="detached")
                pg.wait_for_function("() => document.querySelector(\"#resultado :is(.sit-toque, .cz-bt)[aria-label^='Jogando: Ilha Azul']\")")
                self.assertTrue(next(t for t in S.ler()["titulos"] if t["nome"] == "Ilha Azul")["jogando"])
                pg.click("#toast button")  # o Desfazer
                pg.wait_for_function("() => document.querySelector(\"#resultado :is(.sit-toque, .cz-bt)[aria-label^='Quero jogar: Ilha Azul']\")")
                # o Filtros
                nomes = "() => [...document.querySelectorAll('#resultado :is(.t-g b, .cz-nome)')].map(b => b.textContent).sort()"
                ops = "() => [...document.querySelectorAll('[data-a=filtro-set][data-k=situacao]')].map(b => b.textContent.trim())"
                self.assertEqual(pg.evaluate(ops), ["Todas", "Quero", "Em andamento", "Acompanhando", "Concluídos"])
                for k, quais in (("andamento", ["Farol Azul", "Mar Alto", "Torre Verde"]), ("acompanhando", ["Vale Cinza"]), ("quero", ["Ilha Azul", "Rio Lua"])):
                    pg.click(f"[data-a=filtro-set][data-k=situacao][data-v={k}]")
                    self.assertEqual(pg.evaluate(nomes), quais, k)
                pg.click("[data-a=filtro-set][data-k=situacao][data-v='']")
                pg.click("[data-a=filtro-set][data-k=tipo][data-v=jogo]")
                self.assertEqual(pg.evaluate(ops)[1:], ["Quero jogar", "Jogando", "Acompanhando", "Jogados"])
                pg.close()

    def test_escrever_a_mao(self):
        """"e se eu quiser adicionar simplesmente escrevendo as infos ao invés de improtar de apis?"."""
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                self.casa(I.filme(1))
                pg = self.abrir(largura)
                pg.keyboard.press("F2")
                pg.click(".folha [data-a=add-mao]")
                pg.wait_for_selector(".folha #mao-nome")
                self.padrao(pg, "Escrever à mão")
                pg.click(".folha [data-a=mao-salvar]")
                pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Escreva o nome.')")
                pg.click(".folha [data-a=mao-tipo][data-v=livro]")
                for k, v in (("nome", "Vento Norte"), ("ano", "2004"), ("autores", "Ana Autora"), ("generos", "Aventura, Drama"), ("sinopse", "Uma vila no fim da estrada."), ("paginas", "180")):
                    pg.fill(f"#mao-{k}", v)
                pg.press("#mao-paginas", "Enter")
                pg.wait_for_selector(".folha [data-a=mao-editar]")
                t = S.ler()["titulos"][0]
                self.assertEqual((t["nome"], t["tipo"], t["ano"], t["autores"], t["paginas"], t["generos"], t["sinopse"]),
                                 ("Vento Norte", "livro", 2004, ["Ana Autora"], 180, ["Aventura", "Drama"], "Uma vila no fim da estrada."))
                self.assertEqual(pg.locator(".folha [data-a=atualizar], .folha .credito").count(), 0, "sem o Atualizar nem a fonte")
                self.padrao(pg, "A ficha do escrito à mão")
                # o Editar: fechar com mudança pergunta, e o Salvar da pergunta guarda
                pg.click(".folha [data-a=mao-editar]")
                self.assertEqual(pg.locator(".folha [data-a=mao-tipo]").count(), 0, "o tipo não muda")
                pg.fill("#mao-nome", "Vento Norte e Sul")
                pg.keyboard.press("Escape")
                pg.click("#janela [data-a=sair-salvar]")
                pg.wait_for_function("() => (document.querySelector('.folha .topo-tit') || {}).textContent && document.querySelector('.folha').textContent.includes('Vento Norte e Sul')")
                self.assertEqual(S.ler()["titulos"][0]["nome"], "Vento Norte e Sul")
                pg.close()

    def test_a_ficha_em_linhas(self):
        """"catregoria e quenm em linhas separadas"; "atirar esse botão da categoria daqui"."""
        self.casa(I.jogo(1, "Ilha Azul", plataformas=["PC", "Switch"]))
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "jogo", "nome": "Para dois"})
        pg = self.midias(1280)
        pg.click("#resultado .cz-capa")
        pg.wait_for_selector(".folha [data-a=quem]")
        self.assertEqual(pg.locator(".folha [data-a=cat-nova-t]").count(), 0)
        # os dois medidos juntos: a janela ainda sobe enquanto abre
        cat, quem = pg.evaluate("""() => ['[data-a=cat]', '[data-a=quem]'].map((s) => { const r = document.querySelector('.folha ' + s).closest('.campo').getBoundingClientRect();
          return [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]; })""")
        self.assertEqual(cat[:2], quem[:2], "os dois na largura toda")
        self.assertGreaterEqual(quem[2], cat[3], "o Quem embaixo da Categoria")

    def test_cartoes_fechados_na_mesma_altura(self):
        """"card desalinahdos, n~so pode acontecer nunca"."""
        for nome in ("Mar Alto", "A Longa Viagem do Barco Azul pelas Ilhas do Sul e do Norte"):
            self.casa(I.serie(1, nome, I.HOJE, temp=1, ep=4), I.jogo(1, "Ilha Azul", I.HOJE), I.jogo(2, "Torre Verde", jogando=True), {"id": "t0000c001", "tipo": "livro", "nome": "Farol Azul", "pagina": 20, "paginas": 200},
                      {"id": "t0000c002", "tipo": "livro", "nome": "Farol Verde", "paginas": 200}, I.jogo(3, "Vale Cinza"), *[I.filme(i, f"Filme {i}") for i in range(6)])
            for largura in (1000, 1280, 1920):
                with self.subTest(nome=nome, largura=largura):
                    pg = self.abrir(largura)
                    pg.click("#app .agora-dobrar button")
                    pg.wait_for_function("() => document.querySelectorAll('#app .g-mosaico > .card').length > 3 && !document.querySelector('#app .g-mosaico > .card:not(.fechada)')")
                    cs = pg.evaluate("[...document.querySelectorAll('#app .g-mosaico > .card')].map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })")
                    lados = sorted({x for x, _y in cs})
                    self.assertEqual(len(lados), 2, cs)
                    esq, dirt = (sorted(y for x, y in cs if x == lado) for lado in lados)
                    self.assertEqual([y for y in esq if y <= max(dirt) and y not in dirt], [], f"cada cartão da esquerda na altura de um da direita ({esq}, {dirt})")
                    pg.close()
