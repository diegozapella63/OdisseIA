"""OdisseIA 0.74.0 (a revisão da primeira versão; o dono: "Tudo que é big [bug] e padrão pode ajustar, somente novos recursos
deixa de lado"): o que mudou na tela, no navegador de verdade. No celular, o alto das listas começa fechado; os dados que o
app não abriu, ou que voltou de uma versão, aparecem num cartão; a nota não se perde; o Desfazer em tudo o que muda a
situação; a Ordem dos cartões também no Agora; o que não veio tem o Tentar de novo e volta sozinho com a conexão. O
servidor e o TMDB de mentira do tests/test_tela.py; a casa inventada (Ana e Beto)."""
import datetime
import unittest

from tests import test_tela as T, test_tela_mais as M
from tests.apoio import S

ANA, BETO = "person.ana", "person.beto"


def dia(n):
    return (datetime.date.today() + datetime.timedelta(days=n)).isoformat()


FILME = {"id": "t0000e001", "tipo": "filme", "nome": "Rio Lua", "notas": "Com pipoca"}
SERIE = {"id": "t0000e002", "tipo": "serie", "nome": "Casa no Morro", "temp": 1, "ep": 1, "quem": [ANA],
         "temporadas": [{"n": 1, "episodios": 6}], "ultimo": {"data": dia(-3), "temp": 1, "ep": 4, "nome": ""}}
JOGO = {"id": "t0000e003", "tipo": "jogo", "nome": "Ilha Azul", "jogando": True}
LIVRO = {"id": "t0000e004", "tipo": "livro", "nome": "O Farol", "pagina": 10, "paginas": 320}


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Revisao(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    abrir, viu, config = M.Mais.abrir, M.Mais.viu, M.Mais.config

    def casa(self, *titulos, **mais):
        d = S.ler()
        d["titulos"] = [dict({"quem": [], "situacao": "quero"}, **t) for t in titulos]
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["ajustes"].update(mais.pop("ajustes", {}))
        d.update(mais)
        S.salvar(d)

    def titulo(self, i=0):
        return S.ler()["titulos"][i]

    def ficha(self, pg, nome):
        pg.click(f"#resultado .tit:has-text('{nome}')")
        pg.wait_for_selector(".folha")

    # ---------------------------------------------------------------- as listas
    def test_no_celular_o_alto_da_lista_comeca_fechado(self):
        """O Filtros, o Agrupar por e o Ver como começam fechados no celular, para a lista aparecer, e abertos no computador;
        o que a pessoa abre fica aberto."""
        self.casa(FILME, SERIE)
        zerar = lambda p: p.add_init_script("""if (!sessionStorage.z) { sessionStorage.z = 1;
            for (const k of ['odisseia-filtros', 'odisseia-vistos-filtros', 'odisseia-agrupar-fechado', 'odisseia-ver-fechado']) localStorage.removeItem(k); }""")
        ALTO = "() => [...document.querySelectorAll('#app .filtros-h, #app .agrupar-l')].map(b => b.getAttribute('aria-expanded'))"
        pg = self.abrir(antes=zerar)
        pg.click("#nav [data-v=buscar]")
        pg.wait_for_selector("#resultado .tit")
        self.assertEqual(pg.evaluate(ALTO), ["false"] * 3)
        self.assertLess(pg.evaluate("() => document.querySelector('#resultado .tit').getBoundingClientRect().top"), 520, "o primeiro título sem rolar")
        pg.click("#app .filtros-h")
        self.assertEqual(pg.evaluate(ALTO), ["true", "false", "false"])
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.get_attribute("#app .filtros-h", "aria-expanded"), "true", "o aparelho lembra")
        pg = self.abrir(largura=1280, antes=zerar)
        pg.click("#lado [data-v=buscar]")
        pg.wait_for_selector("#resultado .tit")
        self.assertEqual(pg.evaluate(ALTO), ["true"] * 3)
        pg = self.abrir(largura=1000, antes=zerar)
        pg.click("#lado [data-v=buscar]")
        pg.wait_for_selector("#resultado .tit")
        self.assertEqual(pg.evaluate(ALTO), ["false", "true", "true"], "no notebook estreito, os filtros abertos tomariam a tela")
        self.assertLess(pg.evaluate("() => document.querySelector('#resultado .tit').getBoundingClientRect().top"), 620)

    def test_o_meio_da_linha_abre_o_titulo(self):
        """A etiqueta da categoria tem mais lugar para o dedo, mas o meio da linha continua abrindo o título."""
        self.casa(dict(FILME, categoria="c0000e1"), categorias={"filme": [{"id": "c0000e1", "nome": "Favoritos", "cor": "azul"}]})
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.assertGreaterEqual(pg.locator("#resultado .cat-toque").bounding_box()["height"], 30)
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha #f-notas")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#resultado .cat-toque")
        pg.wait_for_selector(".folha [data-a=cat]")
        self.assertEqual(pg.locator(".folha #f-notas").count(), 0, "na etiqueta, só a categoria")

    def test_a_etiqueta_comprida_nao_entra_embaixo_do_botao(self):
        """0.76.0: a categoria de nome comprido quebra entre as palavras. Antes, na coluna estreita (o celular de 320 px, as duas
        colunas do computador), ela e a linha do episódio entravam embaixo do botão do próximo episódio."""
        self.casa(dict(SERIE, categoria="c0000e1"), FILME, categorias={"serie": [{"id": "c0000e1", "nome": "Para ver com os avós no fim de semana", "cor": "azul"}]})
        for larg in (320, 390, 1000, 1280):
            with self.subTest(larg=larg):
                pg = self.abrir(largura=larg)
                li = "#app .linha-tit:has(.mais1):has-text('Casa no Morro')"
                pg.wait_for_selector(li)
                sobra, cortada = pg.eval_on_selector(li, """l => {
                    const b = l.querySelector('.mais1').getBoundingClientRect().left, t = l.querySelector('.cat-tag');
                    return [Math.max(...[...l.querySelectorAll('.t-g b, .t-g small, .cat-tag, .pessoas-mini')].map(e => e.getBoundingClientRect().right)) - b, t.scrollWidth > t.clientWidth + 1];
                }""")
                self.assertLessEqual(sobra, 0, "nada da linha embaixo do botão")
                self.assertFalse(cortada, "o nome inteiro")

    def test_procurar_no_concluidos_e_limpar(self):
        """O Concluídos também tem o Procurar; sem nada achado, o que fazer e o botão que limpa."""
        self.casa(*[dict(FILME, id=f"t0000e01{i}", nome=n, situacao="visto", visto_em=dia(-i) + "T20:00:00") for i, n in enumerate(("Rio Lua", "Mar Aberto"))])
        pg = self.abrir()
        pg.click("#nav [data-v=vistos]")
        pg.fill("#v-texto", "mar")
        pg.wait_for_function("() => document.querySelectorAll('#vistos .tit').length === 1")
        self.assertIn("Mar Aberto", pg.inner_text("#vistos"))
        pg.fill("#v-texto", "zzz")
        pg.wait_for_selector("[data-a=v-limpar]")
        self.assertIn("Nada com esse nome. Tente outra palavra.", pg.inner_text("#app"))
        pg.click("[data-a=v-limpar]")
        pg.wait_for_function("() => document.querySelectorAll('#vistos .tit').length === 2")

    def test_a_barra_do_lado_diz_a_situacao(self):
        """No computador, as situações da barra do lado: o toque deixa só a situação, e a linha dela fica marcada."""
        self.casa(FILME, dict(SERIE, situacao="visto"))
        pg = self.abrir(largura=1280)
        pg.click("#lado [data-a=lado-sit][data-v=quero]")
        pg.wait_for_selector("#resultado .tit")
        self.assertEqual(pg.locator("#lado [aria-current=page]").all_inner_texts()[0].split("\n")[0].strip(), "Quero")
        self.assertEqual(pg.locator("#lado [aria-current=page]").count(), 1, "só a situação, não também o Buscar")
        self.assertEqual(pg.locator("#resultado .tit").count(), 1)
        self.assertIn("Rio Lua", pg.inner_text("#resultado"))
        self.assertEqual(pg.locator("#lado [data-a=lado-sit]").evaluate_all("bs => bs.map(b => b.dataset.caminho)"), ["/buscar/quero", "/buscar/visto"], "o endereço da aba nova")

    # ---------------------------------------------------------------- os dados que não abriram
    def test_o_arquivo_que_voltou_e_o_que_nao_abriu(self):
        """O app voltou sozinho a uma versão: o cartão diz de quando ela é, até o Entendi. Nada abriu: o cartão no lugar da
        lista, em vez de uma casa vazia."""
        self.casa(FILME)

        def estado(**k):
            def f(rota):
                j = rota.fetch().json()
                rota.fulfill(json=dict(j, **k))
            return f
        volta = estado(voltou="2026-12-20T21:15:00")
        pg = self.abrir(antes=lambda p: p.route("**/api/estado", volta))
        self.assertIn("O arquivo dos dados estragou. Voltei à versão de 20/12/2026, 21:15. O que mudou depois dela se perdeu.", pg.inner_text("#voltou"))
        pg.unroute("**/api/estado")
        with pg.expect_response("**/api/dados/entendi"):
            pg.click("#voltou [data-a=entendi]")
        pg.wait_for_selector("#voltou", state="detached")
        pg = self.abrir(antes=lambda p: p.route("**/api/estado", estado(nao_abriu=True, titulos=[])))
        for v in ("agora", "buscar", "vistos", "graficos", "relatorio"):  # 0.75.2: os dois últimos mostravam os zeros de uma casa vazia
            if v in ("graficos", "relatorio"):
                pg.click("#nav [data-v=mais]")
                pg.click(f"[data-a=ir-{v}]")
            else:
                pg.click(f"#nav [data-v={v}]")
            self.assertIn("Não consegui abrir os dados guardados. Nada foi apagado. Restaure um backup ou importe um arquivo.", pg.inner_text("#nao-abriu"), v)
            self.assertEqual(pg.locator("#app .card").count(), 1, f"{v}: só o cartão que explica")
            self.assertEqual(pg.locator("#app .rep-pdf, #app .g-num").count(), 0, f"{v}: nem os zeros nem o PDF")
        pg.click("#nao-abriu [data-a=ver-zips]")
        pg.wait_for_selector(".folha:has-text('Backups')")

    # ---------------------------------------------------------------- a ficha
    def test_a_nota_nao_se_perde(self):
        """A nota que não chegou ao servidor fica no campo e no aparelho, com o Tentar de novo; duas pessoas na mesma nota
        ficam com os dois textos; perto do limite, quantas letras cabem."""
        self.casa(FILME)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.ficha(pg, "Rio Lua")
        pg.route("**/api/titulo", lambda r: r.abort())
        pg.fill("#f-notas", "Rever no domingo")
        pg.locator("#f-notas").blur()
        pg.wait_for_selector(".folha .nota-falta")
        self.assertEqual(pg.inner_text(".folha .nota-falta p"), "A nota não foi salva. Sem conexão com o Home Assistant.")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.ficha(pg, "Rio Lua")
        self.assertEqual(pg.input_value("#f-notas"), "Rever no domingo", "o que se escreveu continua ali")
        self.assertEqual(self.titulo()["notas"], "Com pipoca", "e o servidor não recebeu")
        pg.unroute("**/api/titulo")
        pg.click(".folha [data-a=nota-salvar]")
        pg.wait_for_selector(".folha .nota-falta", state="detached")
        self.assertEqual(self.titulo()["notas"], "Rever no domingo")
        # outra pessoa escreve na mesma nota
        pg.fill("#f-notas", "Rever no domingo com a Carla")
        d = S.ler()
        d["titulos"][0]["notas"] = "Rever no domingo. Levar pipoca"
        S.salvar(d)
        pg.locator("#f-notas").blur()
        self.viu(pg, "Outra pessoa também escreveu nesta nota. Ficaram os dois textos.")
        for parte in ("com a Carla", "Levar pipoca"):
            self.assertIn(parte, self.titulo()["notas"])
        pg.fill("#f-notas", "a" * 1950)
        self.assertEqual(pg.inner_text("#f-notas-conta"), "Cabem mais 50 letras.")
        pg.fill("#f-notas", "a" * 1999)
        self.assertEqual(pg.inner_text("#f-notas-conta"), "Cabe mais 1 letra.")

    def test_a_nota_espera_a_conexao(self):
        """Escreveu sem conexão e fechou a ficha: quando a conexão volta, a nota vai sozinha."""
        self.casa(FILME)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.ficha(pg, "Rio Lua")
        pg.route("**/api/titulo", lambda r: r.abort())
        pg.fill("#f-notas", "Da próxima, com legenda")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.wait_for_function("() => (JSON.parse(localStorage.getItem('odisseia-notas') || '{}').t0000e001 || {}).erro")
        pg.unroute("**/api/titulo")
        with pg.expect_response("**/api/titulo"):
            pg.evaluate("() => dispatchEvent(new Event('online'))")
        pg.wait_for_function("() => localStorage.getItem('odisseia-notas') === '{}'")
        self.assertEqual(self.titulo()["notas"], "Da próxima, com legenda")

    def test_desfazer_o_episodio_a_situacao_e_o_apagar(self):
        """O «Vi o episódio», a situação e o Apagar dizem o que mudou, com o Desfazer; um toque duplo conta um episódio só."""
        self.casa(SERIE, FILME)
        pg = self.abrir()
        pedidos = []
        pg.on("request", lambda r: pedidos.append(r.post_data_json) if r.url.endswith("/api/titulo") else None)
        pg.evaluate("() => { const b = document.querySelector('#app [data-a=proximo]'); b.click(); b.click(); }")
        self.viu(pg, "Casa no Morro: T1 E2 visto.")
        self.assertEqual([p["ep"] for p in pedidos if p["acao"] == "proximo"], [[1, 2]], "o segundo toque não conta")
        pg.click("#toast .toast-a")
        self.viu(pg, "Desfeito.")
        self.assertEqual([self.titulo()["temp"], self.titulo()["ep"]], [1, 1])
        pg.click("#nav [data-v=buscar]")
        self.ficha(pg, "Rio Lua")
        pg.click(".folha [data-a=sit][data-v=visto]")
        self.viu(pg, "Rio Lua: Visto.")
        self.assertEqual(self.titulo(1)["situacao"], "visto")
        pg.click("#toast .toast-a")
        pg.wait_for_function("() => document.querySelector('.folha [data-a=sit][data-v=quero]').classList.contains('on')")
        self.assertEqual([self.titulo(1)["situacao"], self.titulo(1).get("visto_em") or ""], ["quero", ""])
        pg.click(".folha [data-a=conf]")
        self.assertIn("Apagar «Rio Lua» da lista?", pg.inner_text(".folha"))
        pg.click(".folha [data-a=apagar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(len(S.ler()["titulos"]), 1)
        pg.click("#toast .toast-a")
        pg.wait_for_selector("#resultado .tit:has-text('Rio Lua')")
        self.assertEqual([t["notas"] for t in S.ler()["titulos"] if t["nome"] == "Rio Lua"], ["Com pipoca"], "volta com as notas")

    def test_a_pagina_e_o_total_do_livro(self):
        """A edição da casa tem outro número de páginas: o total se muda ao lado da página."""
        self.casa(LIVRO)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.ficha(pg, "O Farol")
        self.assertEqual([pg.input_value("#f-pagina"), pg.input_value("#f-paginas")], ["10", "320"])
        pg.fill("#f-pagina", "40")
        pg.fill("#f-paginas", "280")
        pg.press("#f-paginas", "Enter")
        pg.wait_for_function("() => document.querySelector('.folha .pag-txt').textContent.includes('280')")
        self.assertEqual([self.titulo()["pagina"], self.titulo()["paginas"]], [40, 280])

    # ---------------------------------------------------------------- o Adicionar, os cartões e as abas
    def test_uma_fonte_que_nao_respondeu(self):
        """Uma das fontes não respondeu: o que as outras acharam aparece, com a frase da que faltou e o Tentar de novo."""
        self.casa()
        achado = {"tipo": "filme", "tmdb": 9301, "nome": "Rio Lua", "ano": 2020}
        pg = self.abrir(antes=lambda p: p.route("**/api/busca?*", lambda r: r.fulfill(json={"resultados": [achado], "falhas": ["O IGDB não respondeu."]})))
        pg.click("#nav .add")
        pg.fill("#add-q", "rio")
        pg.wait_for_selector(".folha [data-a=add-de-novo]")
        self.assertIn("Rio Lua", pg.inner_text(".folha"))
        self.assertIn("O IGDB não respondeu.", pg.inner_text(".folha"))
        with pg.expect_request("**/api/busca?*"):
            pg.click(".folha [data-a=add-de-novo]")

    def test_a_ordem_dos_cartoes_do_agora(self):
        """A Ordem dos cartões, que só os Gráficos tinham, também no Agora: esconder um cartão tira só dele."""
        self.casa(SERIE, JOGO, LIVRO)
        pg = self.abrir()
        self.assertEqual(pg.locator("#app .card h2").all_inner_texts()[1:], ["Continuar vendo 1", "Continuar lendo 1", "Continuar jogando 1"], "depois do Comece aqui")
        pg.click("[data-a=gr-ordem-abrir]")
        pg.wait_for_selector(".folha .ord-lista")
        self.assertIn("A ordem do Agora e quais cartões aparecem, para todos da casa.", pg.inner_text(".folha"))
        with pg.expect_response("**/api/ajustes"):
            pg.click(".folha .ord-linha:has-text('Continuar jogando') [data-a=gr-mostrar]")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.assertNotIn("Ilha Azul", pg.inner_text("#app"))
        self.assertIn("Casa no Morro", pg.inner_text("#app"))
        self.assertEqual([len(S.ler()["ajustes"]["agora_ocultos"]), S.ler()["ajustes"]["graficos_ocultos"]], [1, []])

    def test_as_abas_que_nao_cabem(self):
        """Numa tela estreita, a barra das abas mostra a seta do lado em que há mais, e a aba escolhida aparece inteira."""
        self.casa(FILME)
        pg = self.abrir(largura=320)
        pg.click("#nav .add")
        pg.wait_for_selector(".folha .abas-wrap")
        LADOS = "() => { const w = document.querySelector('.folha .abas-wrap').classList; return [w.contains('tem-esq'), w.contains('tem-dir')]; }"
        self.assertEqual(pg.evaluate(LADOS), [False, True])
        pg.evaluate("() => document.querySelector('.folha [data-a=add-tipo][data-v=livro]').click()")
        pg.wait_for_function("() => document.querySelector('.folha .abas-wrap').classList.contains('tem-esq')")
        self.assertEqual(pg.evaluate(LADOS), [True, False])
        self.assertTrue(pg.evaluate("() => { const a = document.querySelector('.folha .abas').getBoundingClientRect(), b = document.querySelector('.folha .abas .on').getBoundingClientRect(); return b.left >= a.left - 1 && b.right <= a.right + 1; }"))
        pg.evaluate("() => { document.querySelector('.folha .abas').scrollLeft = 0; }")
        pg.wait_for_function("() => !document.querySelector('.folha .abas-wrap').classList.contains('tem-esq')")

    def test_o_sobre_nao_fecha_e_as_lojas_num_cartao(self):
        """O Sobre como nos outros apps, sem a seta de fechar; as lojas de jogos juntas num cartão só, cada uma com a chave."""
        self.casa(FILME)
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=sobre]")
        pg.wait_for_selector("#porque")
        self.assertEqual(pg.locator("#app .card > .rot[data-dobra], #app .card .dobra-ic").count(), 0)
        self.config(pg)
        self.assertEqual(pg.locator("#lojas .loja").count(), 7)
        self.assertEqual(pg.locator("#lojas .loja > .linha-sw .sw").count(), 7)

    def test_o_relatorio_no_notebook_estreito(self):
        """Com 1000 px e a barra do lado, a caixa dos tipos sumia embaixo do Mostrar itens. 0.75.0: o período, o tipo e os dois
        botões, em três linhas."""
        self.casa(FILME, SERIE)
        for largura in (1000, 1280):
            pg = self.abrir(largura=largura)
            pg.click("#lado [data-v=relatorio]")
            pg.wait_for_selector('.rep-tools [data-k="g-tipo"]')
            cx = pg.evaluate("() => [...document.querySelectorAll('.rep-tools > *')].map(e => e.getBoundingClientRect()).map(r => [r.left, r.right, r.top, r.width])")
            self.assertEqual(len({round(c[2]) for c in cx}), 3, largura)
            self.assertGreaterEqual(round(min(c[3] for c in cx)), 280, largura)
            for i, a in enumerate(cx):
                for b in cx[i + 1:]:
                    self.assertTrue(a[2] != b[2] or a[1] <= b[0] + 0.5, f"{largura}: um embaixo do outro")

    # ---------------------------------------------------------------- sem conexão e a seta do começo
    def test_o_que_nao_veio_vem_quando_a_conexao_volta(self):
        """Os Gráficos sem conexão dizem o que houve, com o Tentar de novo; quando a conexão volta, vêm sozinhos."""
        self.casa(FILME, SERIE)
        pg = self.abrir(antes=lambda p: p.route("**/api/graficos*", lambda r: r.abort()))
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#app [data-a=gr-de-novo]")
        self.assertIn("Sem conexão com o Home Assistant.", pg.inner_text("#app"))
        with pg.expect_request("**/api/graficos*"):
            pg.click("#app [data-a=gr-de-novo]")
        pg.wait_for_selector("#app [data-a=gr-de-novo]")
        pg.unroute("**/api/graficos*")
        pg.evaluate("() => dispatchEvent(new Event('online'))")
        pg.wait_for_selector("#g-resumo .g-num")
        self.assertEqual(pg.locator("#app [data-a=gr-de-novo]").count(), 0)

    # 0.75.2: por que o pedido não voltou: (como o Home Assistant responde, a frase inteira, a do lado do Tentar de novo)
    FORA = {"rede": (lambda r: r.abort(), "Sem conexão com o Home Assistant. Tente de novo.", "Sem conexão com o Home Assistant."),
            "app": (lambda r: r.fulfill(status=502, content_type="text/plain", body="502: Bad Gateway"),
                    "O OdisseIA não respondeu. Espere um pouco e tente de novo.", "O OdisseIA não respondeu."),
            "pagina": (lambda r: r.fulfill(status=200, content_type="text/html", body="<!doctype html><title>Home Assistant</title>"),
                       "O OdisseIA não respondeu. Espere um pouco e tente de novo.", "O OdisseIA não respondeu."),
            "sessao": (lambda r: r.fulfill(status=401, content_type="text/plain", body="401: Unauthorized"),
                       "A sessão do Home Assistant expirou. Recarregue a página.", "A sessão do Home Assistant expirou. Recarregue a página.")}

    def test_cada_cartao_diz_por_que_nao_veio(self):
        """A Memória da IA, o Uso da IA, os Preços e o Quem recebe, sem a resposta: a frase certa, com o Tentar de novo (antes,
        vazios, ou «sua conta não está ligada a uma pessoa»); a conexão volta, e cada um se completa sozinho."""
        self.casa(JOGO)
        S.mudar_ajustes({"ia": True, "novidades": True, "nov_cada": 1, "nov_aviso": True, "precos": True, "pre_cada": 1, "pre_aviso": True})
        rotas = ("memoria-ia", "uso", "precos", "novidades/pessoas", "ia")
        for modo, (responde, _, frase) in self.FORA.items():
            with self.subTest(modo=modo):
                pg = self.abrir(largura=390 if modo != "app" else 1280, antes=lambda p: [p.route(f"**/api/{r}", responde) for r in rotas])
                if modo == "app":  # no computador, pela barra lateral
                    pg.click("#lado [data-v=mais]")
                    pg.click("[data-a=ir-config]")
                    pg.wait_for_selector("#app .abas")
                else:
                    self.config(pg)
                pg.click("[data-a=aba][data-v=integracoes]")
                for cartao in ("#memoria-ia", "#uso-ia", "#precos"):
                    pg.wait_for_selector(cartao + " [data-a=falta-de-novo]")
                    self.assertIn(frase, pg.inner_text(cartao), cartao)
                self.assertNotIn("Sem dados de uso", pg.inner_text("#uso-ia"))
                self.assertNotIn("Carregando…", pg.inner_text("#app"))
                self.assertNotIn("Sua conta não está ligada", pg.inner_text("#app"))
                self.assertGreaterEqual(pg.locator("[data-a=falta-de-novo][data-v=pessoas]").count(), 1, "o Quem recebe")
                self.assertIn(frase, pg.inner_text("#ia"))
                self.assertIn(frase, pg.inner_text("#falar"))
                self.assertEqual(pg.locator("#falar .passos-box").count(), 0, "não se sabe se falta a fala para texto: nada de passos para instalar")
                self.assertGreaterEqual(pg.evaluate("""() => { const c = document.querySelector('#memoria-ia'), r = e => e.getBoundingClientRect();
                  return r(c.querySelector('[data-a=falta-de-novo]').closest('.acoes').previousElementSibling).top - r(c.querySelector('[data-a=mem-add]')).bottom; }"""), 16, "a frase não encosta no botão")
                self.assertLessEqual(pg.evaluate("() => document.documentElement.scrollWidth - innerWidth"), 0)
                # não pede de novo a cada desenho
                pedidos = []
                pg.on("request", lambda r: pedidos.append(r.url))
                for _ in range(3):
                    pg.click("#precos > .rot[data-dobra]")
                pg.wait_for_timeout(200)
                self.assertEqual([u for u in pedidos if u.rsplit("/api/", 1)[-1] in rotas], [])
                for r in rotas:
                    pg.unroute(f"**/api/{r}")
                pg.evaluate("() => dispatchEvent(new Event('online'))")
                pg.wait_for_function("f => !document.querySelector('#app [data-a=falta-de-novo]') && !document.querySelector('#app').innerText.includes(f)", arg=frase)

    def test_a_conversa_de_antes_que_nao_veio(self):
        """A Conversa sem as mensagens de antes diz por quê, com o Tentar de novo (parecia uma conversa nova); a que também não
        foi volta para a caixa, e a frase continua ali."""
        self.casa(FILME)
        S.mudar_ajustes({"ia": True})
        _, _, frase = self.FORA["app"]
        pg = self.abrir(antes=lambda p: p.route("**/api/conversa", self.FORA["app"][0]))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha [data-a=falta-de-novo]")
        self.assertIn(frase, pg.inner_text(".folha"))
        self.assertNotIn("Pergunte sobre a lista da casa", pg.inner_text(".folha"))
        pg.fill("#conv-texto", "o que vimos este mês?")
        pg.click(".folha [data-a=conv-enviar]")
        self.viu(pg, self.FORA["app"][1])
        self.assertEqual(pg.input_value("#conv-texto"), "o que vimos este mês?")
        self.assertIn(frase, pg.inner_text(".folha"))
        pg.unroute("**/api/conversa")
        pg.click(".folha [data-a=falta-de-novo]")
        pg.wait_for_selector(".folha .conv-vazia")

    def test_a_resposta_da_conversa_que_se_perde_no_caminho(self):
        """0.77.2: o celular bloqueou com a IA pensando: a mensagem voltava para a caixa como se não tivesse ido, e mandar de novo a
        punha em dobro. A tela manda de novo sozinha, com o mesmo número, e o servidor responde uma vez só; o Sim também."""
        self.casa()
        S.mudar_ajustes({"ia": True})
        self.addCleanup(lambda: S.nova_conversa())
        foram, perde = [], [1]

        def caminho(r):
            if r.request.method != "POST":
                return r.continue_()
            foram.append(r.request.post_data_json["pedido"])
            if perde[0] > 0:  # o servidor fez, e a resposta não chegou
                perde[0] -= 1
                r.fetch()
                return r.abort()
            r.continue_()
        pg = self.abrir(antes=lambda p: (p.route("**/api/conversa", caminho), p.route("**/api/conversa/sim", caminho)))
        pg.click("#app .chat-top")
        pg.fill("#conv-texto", "quero ver Farol Distante")
        pg.click(".folha [data-a=conv-enviar]")
        pg.wait_for_selector(".folha [data-a=conv-sim][data-v='1']")
        self.assertEqual((len(foram), len(set(foram))), (2, 1), "o mesmo número nas duas")
        self.assertEqual((pg.input_value("#conv-texto"), len(S.ler_conversa()["mensagens"])), ("", 2))
        foram.clear()
        perde[0] = 1
        pg.click(".folha [data-a=conv-sim][data-v='1']")
        pg.wait_for_selector(".folha >> text=Adicionado: Farol Distante")
        self.assertEqual((len(foram), len(set(foram)), [t["nome"] for t in S.ler()["titulos"]]), (2, 1, ["Farol Distante"]))
        self.assertNotIn("Nada esperando", pg.inner_text("body"))

    def test_abrir_com_o_app_reiniciando(self):
        """O Home Assistant responde uma página no lugar do OdisseIA: a frase, e o app abre sozinho quando ele volta."""
        self.casa(FILME)
        for modo, (responde, frase, curta) in self.FORA.items():
            with self.subTest(modo=modo):
                pg = self.nav.new_page(viewport={"width": 390, "height": 800})
                self.addCleanup(pg.close)
                pg.on("pageerror", lambda e: self.erros.append(str(e)))
                pg.route("**/api/estado", responde)
                pg.goto(self.base + "/")
                pg.wait_for_selector(".boot [data-a=abrir-de-novo]")
                self.assertEqual(pg.inner_text(".boot p"), curta)
                pg.unroute("**/api/estado")
                pg.wait_for_selector("#app .card", timeout=9000)
        self.assertEqual(self.erros, [])

    def test_as_janelas_voltam_com_a_conexao(self):
        """Os Backups e a coleção que não vieram sem conexão vêm sozinhos na volta, com a janela aberta."""
        self.casa(FILME)
        pg = self.abrir(antes=lambda p: p.route("**/api/dados", self.FORA["app"][0]))
        self.config(pg, "dados")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha [data-a=dados-de-novo]")
        self.assertIn("O OdisseIA não respondeu.", pg.inner_text(".folha"))
        pg.unroute("**/api/dados")
        pg.evaluate("() => dispatchEvent(new Event('online'))")
        pg.wait_for_selector(".folha:has-text('Nenhum backup. Toque em Criar backup.')")

    def test_o_tentar_de_novo_das_pesquisas(self):
        """As Pesquisas da IA sem conexão: a frase, o Tentar de novo, e a tela que vem depois dele (a Biblioteca de jogos, no
        test_tela_lojas.py)."""
        self.casa(JOGO)
        S.mudar_ajustes({"novidades": True})
        pg = self.abrir(antes=lambda p: p.route("**/api/novidades", lambda r: r.abort()))
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-pesquisas]")
        pg.wait_for_selector("#app [data-a=nov-de-novo]")
        self.assertIn("Sem conexão com o Home Assistant.", pg.inner_text("#app"))
        pg.unroute("**/api/novidades")
        pg.click("#app [data-a=nov-de-novo]")
        pg.wait_for_selector("#nov-conferir")
        self.assertEqual(pg.locator("#app [data-a=nov-de-novo]").count(), 0)

    def test_limpar_os_filtros_que_nao_acham_nada(self):
        """Nada com os filtros escolhidos: a frase e o Limpar os filtros, no Buscar e no Concluídos."""
        self.casa(FILME, dict(SERIE, situacao="visto", visto_em=dia(-2) + "T20:00:00"), categorias={"serie": [{"id": "c0000e2", "nome": "Favoritas", "cor": "azul"}]})
        pg = self.abrir(largura=1280)
        pg.click("#lado [data-v=buscar]")
        pg.click("[data-k=tipo][data-v=jogo]")
        pg.click("[data-a=b-limpar-filtros]")
        pg.wait_for_selector("#resultado .tit:has-text('Rio Lua')")
        pg.click("#lado [data-v=vistos]")
        pg.click("[data-a=hist][data-v=serie]")
        pg.wait_for_selector("#vistos .tit:has-text('Casa no Morro')")
        pg.click("#app .sfiltros-chips button:has-text('Favoritas')")
        pg.click("[data-a=v-limpar-filtros]")
        pg.wait_for_selector("#vistos .tit:has-text('Casa no Morro')")

    def test_a_seta_do_comeco_acima_do_selecionar(self):
        """A seta de ir para o começo fica acima da barra do Selecionar, sem cobrir os botões, e some com uma janela aberta."""
        self.casa(*[dict(FILME, id=f"t0000f{i:03d}", nome=f"Filme {i}") for i in range(30)])
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("[data-a=sel-comecar]")
        pg.click("#resultado .linha-tit >> nth=0")
        pg.wait_for_selector(".selbar")
        pg.mouse.wheel(0, 1500)
        pg.wait_for_function("() => { const b = document.querySelector('.mwg-topo'); return b && getComputedStyle(b).visibility === 'visible' && getComputedStyle(b).opacity === '1'; }")
        pg.wait_for_timeout(350)
        seta, barra = pg.locator(".mwg-topo").bounding_box(), pg.locator(".selbar").bounding_box()
        self.assertLessEqual(seta["y"] + seta["height"], barra["y"] + 0.5, "acima da barra")
        pg.click("[data-a=sel-alterar]")
        pg.wait_for_selector(".folha")
        pg.wait_for_function("() => getComputedStyle(document.querySelector('.mwg-topo')).visibility === 'hidden'")


if __name__ == "__main__":
    unittest.main()
