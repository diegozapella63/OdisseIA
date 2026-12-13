"""0.49.0, na tela: os Gráficos e o Relatório do OdisseIA (o dono: "No odisseia tem que ter daí aba de gráficos e de
relatório") e o Guardar o que foi concluído desligado (o dono: "Criar parâmetro para desligar o recurso de histórico…
o concluir simplesmente some com ele"). O mesmo servidor, o TMDB e o IGDB de mentira (títulos inventados) do
tests/test_tela.py."""
import re
import unittest

from tests import test_tela as T
from tests.apoio import S, pedir


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Graficos(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    padrao = T.TestTela.padrao

    def abrir(self, largura=390, tema="dark"):
        pg = T.TestTela.abrir(self, largura, tema)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        return pg

    def casa(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "person.beto")
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")

    def test_graficos_no_celular(self):
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-resumo .vazio >> text=Os números aparecem com o primeiro título na lista.")
        pg.close()
        self.casa()
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"),
                         ["graficos", "relatorio", "categorias", "config", "sobre"], "no celular, os dois no Mais")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector(".g-nums")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.g-num-n')].map(x => x.textContent)"), ["Na lista", "Quero ver", "Concluídos", "Em andamento"])
        self.assertEqual(pg.inner_text(".g-num.com-anel .anel b"), "33%", "o Quantos de quantos: 1 de 3")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#app .card h2')].map(x => x.textContent)"),
                         ["Resumo", "Por tipo", "Concluídos por mês", "Gêneros", "Plataformas", "Quem vê"])
        self.assertEqual(pg.get_attribute(".rel-bar.cor, .rel-bar", "class"), "rel-bar")
        self.assertIn("Mais", pg.inner_text(".cab-tela .voltar"), "o ‹ Mais no alto")
        self.assertEqual(pg.get_attribute("#nav .on", "data-v"), "mais", "na barra de baixo, o Mais aceso")
        self.padrao(pg, "Gráficos")
        # trocar o filtro não pisca: o de antes fica (sem o esqueleto) até o novo chegar
        pg.evaluate("""window.__pisca = false; new MutationObserver(() => { if (document.querySelector('#app .skeleton')) window.__pisca = true; })
            .observe(document.querySelector('#app'), { childList: true, subtree: true });""")
        pg.select_option("#g-tipo", "serie")
        pg.wait_for_function("() => document.querySelector('.g-num b').textContent === '1' && !document.querySelector('#app .lendo')")
        self.assertFalse(pg.evaluate("window.__pisca"), "sem o esqueleto ao trocar o filtro")
        self.assertNotIn("Por tipo", pg.inner_text("#app"), "com um tipo, sem o Por tipo")
        pg.select_option("#g-periodo", "ano")
        pg.wait_for_function("() => !document.querySelector('#app .lendo')")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-g-periodo')"), "ano", "o aparelho lembra o período")
        # o Voltar do celular volta para o Mais
        pg.go_back()
        pg.wait_for_selector(".linha-card")

    def test_relatorio_no_computador(self):
        self.casa()
        pg = self.abrir(1280, "light")
        lado = pg.evaluate("[...document.querySelectorAll('#lado .side-nav')[0].querySelectorAll('.side-link')].map(b => b.dataset.v)")
        self.assertEqual(lado, ["agora", "buscar", "vistos", "graficos", "relatorio", "mais"], "no computador, os dois na barra lateral")
        pg.click("#lado [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"), ["categorias", "config", "sobre"], "o Mais não repete")
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector(".rel-cab")
        self.assertEqual(pg.get_attribute("#lado [data-v=relatorio]", "aria-current"), "page")
        self.assertIn("Relatório do OdisseIA", pg.inner_text(".rel-cab .rel-tit"))
        self.assertIn("3 títulos", pg.inner_text(".rel-cab .rel-meta"))
        self.assertIn("Code", pg.inner_text(".rel-marca"))
        self.assertEqual(pg.locator(".rel-list").count(), 0, "o Mostrar itens começa desligado")
        self.assertEqual(pg.get_attribute("[data-a=rel-itens]", "aria-checked"), "false")
        href = pg.get_attribute(".rel-tools a.btn", "href")
        self.assertNotIn("itens=1", href)
        self.assertIn("cor=%23", href, "o PDF na cor do app")
        # os gráficos em duas colunas, em mosaico
        pg.wait_for_selector(".g-mosaico.mos-on")
        self.assertEqual(pg.evaluate("new Set([...document.querySelectorAll('.g-mosaico > .card')].map(c => Math.round(c.getBoundingClientRect().left))).size"), 2)
        self.padrao(pg, "Relatório")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_selector(".rel-list li")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-rel-itens')"), "1", "o aparelho lembra o Mostrar itens")
        self.assertIn("itens=1", pg.get_attribute(".rel-tools a.btn", "href"))
        self.assertIn("Farol Distante", pg.inner_text("#r-filme"))
        r = pg.request.get(self.base + "/" + pg.get_attribute(".rel-tools a.btn", "href"))
        self.assertEqual((r.status, r.headers["content-type"], r.body()[:5]), (200, "application/pdf", b"%PDF-"))
        self.assertIn("attachment", r.headers["content-disposition"])
        # o Agora em duas colunas também
        pg.click("#lado [data-v=agora]")
        pg.wait_for_selector(".g-mosaico.mos-on")

    def test_sem_guardar_o_que_foi_concluido(self):
        self.casa()
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        sw = "[data-a=aj][data-k=historico]"
        self.assertEqual(pg.get_attribute(sw, "aria-checked"), "true", "ligado de início")
        self.assertIn("fica no Concluídos", pg.inner_text("#historico"), "a frase do que o recurso faz")
        pg.click(sw)
        pg.wait_for_selector(sw + "[aria-checked=false]")
        self.assertFalse(S.ler()["ajustes"]["historico"])
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#nav .in > button')].map(b => b.dataset.v || 'add')"), ["agora", "buscar", "add", "mais"], "sem o Concluídos na barra")
        self.assertEqual(pg.get_attribute("#nav .in", "class"), "in n4")
        self.assertEqual(pg.locator("#lado [data-a=lado-sit]").count(), 1, "na lateral, só o Quero ver")
        # concluir tira da lista, com o Desfazer
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator("#f-sit").count(), 0, "sem a Situação nos filtros")
        self.assertEqual(pg.locator("#resultado .tit").count(), 2, "o Farol Distante (visto) não aparece")
        pg.click("#resultado .tit:has-text('A Grande Viagem')")
        pg.wait_for_selector(".folha .topo-tit")
        pg.click(".folha [data-a=sit][data-v=visto]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('concluído e fora da lista')")
        self.assertEqual(pg.locator(".folha").count(), 0, "a janela fecha")
        self.assertEqual(pg.locator("#resultado .tit").count(), 1)
        pg.click("#toast .toast-a")
        pg.wait_for_function("() => document.querySelectorAll('#resultado .tit').length === 2")
        self.assertEqual(next(t for t in S.ler()["titulos"] if t["nome"] == "A Grande Viagem")["situacao"], "quero", "o Desfazer põe de volta")
        # os Gráficos sem o que foi concluído
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector(".g-nums")
        self.assertNotIn("Concluídos", pg.inner_text("#app"))
        self.padrao(pg, "Gráficos sem o que foi concluído")
        # o caminho do Concluídos leva ao Agora; ligado de novo, o que foi concluído volta
        pg.evaluate("history.pushState({ t: 'vistos' }, ''); dispatchEvent(new PopStateEvent('popstate', { state: { t: 'vistos' } }))")
        pg.wait_for_function("() => document.body.dataset.tela === 'agora'")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click(sw)
        pg.wait_for_selector(sw + "[aria-checked=true]")
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=filme]")
        self.assertIn("Farol Distante", pg.inner_text("#app"), "o que foi concluído antes volta")

    def test_sem_guardar_no_mais_lugares(self):
        """Desligado: o + sem o Já vi (a coleção só com o Quero ver todos), o último episódio de uma série que acabou tira ela
        da lista pelo Continuar vendo, e os sensores sem o dos concluídos."""
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "quero"}, "person.ana")
        d = S.ler()
        d["titulos"][0].update(temp=1, ep=1)
        d["ajustes"].update(historico=False, sensores=True)
        S.salvar(d)
        pg = self.abrir()
        self.assertEqual(pg.locator("#app .tela-vistos, #nav [data-v=vistos]").count(), 0)
        pg.click("#app [data-a=proximo]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Casa no Morro: concluído e fora da lista')")
        self.assertNotIn("Continuar vendo", pg.inner_text("#app"))
        self.assertEqual(S.ler()["titulos"], [], "concluído, sai da lista (o Desfazer traz de volta)")
        pg.click("#nav .add")
        pg.wait_for_selector(".cartazes .cz")
        self.assertEqual(pg.locator(".cz [data-a=cz-visto], .cz [data-a=cz-col-todos][data-v=visto]").count(), 0, "sem o Já vi")
        pg.fill("#add-q", "grande viagem")
        pg.wait_for_selector(".cz-nome >> text=Coleção A Grande Viagem")
        pg.click(".cz:has-text('Coleção A Grande Viagem') .cz-capa")
        pg.wait_for_selector(".folha [data-a=col-todos][data-v=quero].pri")
        self.assertEqual(pg.locator(".folha [data-a=col-todos][data-v=visto]").count(), 0, "a coleção só com o Quero ver todos")
        pg.keyboard.press("Escape")
        pg.keyboard.press("Escape")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#sensores .sensor-row")
        self.assertNotIn("concluidos_no_mes", pg.inner_text("#sensores"))

    def test_relatorio_no_celular_e_os_estados(self):
        """O Relatório no celular com os itens (o ano, a categoria e o episódio), o filtro fechado, os Gráficos no computador
        com um tipo só, o período lembrado, nada no período e a resposta que falha."""
        self.casa()
        st, r = pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "Para ver a dois", "cor": "rosa"})
        d = S.ler()
        for t in d["titulos"]:
            if t["tipo"] == "serie":
                t.update(temp=1, ep=2, categoria=r["categorias"]["serie"][0]["id"])
        S.salvar(d)
        pg = self.abrir()
        pg.evaluate("localStorage.setItem('odisseia-rel-itens', '1')")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-relatorio]")
        pg.wait_for_selector("#r-serie .rel-list li")
        self.assertIn("Para ver a dois", pg.inner_text("#r-serie"))
        self.assertIn("T1 E2", pg.inner_text("#r-serie"))
        self.assertEqual(pg.locator(".rel-bar.cor").count(), 1, "a categoria na cor dela")
        self.assertEqual(pg.locator(".rel-bar.sem").count(), 1, "o Sem categoria em cinza")
        self.padrao(pg, "Relatório no celular")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_function("() => !document.querySelector('.rel-list')")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-rel-itens')"), "0")
        pg.click(".g-filtros .filtros-h")
        pg.wait_for_selector(".g-filtros .sfiltros[hidden]", state="attached")
        self.assertIn("Tudo", pg.inner_text(".g-filtros .filtros-h"), "fechado, o filtro escolhido ao lado")
        pg.click(".g-filtros .filtros-h")
        # nada no período: os títulos são de antes
        d = S.ler()
        for t in d["titulos"]:
            t.update(criado="2020-01-01T10:00:00", visto_em="2020-01-01" if t["situacao"] == "visto" else None)
        S.salvar(d)
        pg.select_option("#g-periodo", "mes")
        pg.wait_for_selector("#g-resumo .vazio >> text=Nenhum título nesse período.")
        # os Gráficos no computador, com um tipo só e o período lembrado; a resposta que falha
        S.mudar_ajustes({"tipos": {"serie": False, "jogo": False}})
        pc = self.abrir(1280, "light")
        pc.evaluate("localStorage.setItem('odisseia-g-periodo', 'mes')")  # cada página tem o seu aparelho
        pc.reload()
        pc.wait_for_selector("#app .card")
        pc.route(re.compile(r"/api/graficos\?"), lambda rota: rota.fulfill(status=500, body='{"erro": "Sem os números agora."}', content_type="application/json"))
        pc.click("#lado [data-v=graficos]")
        pc.wait_for_selector("#g-resumo .vazio >> text=Sem os números agora.")
        self.assertEqual(pc.locator("#g-tipo").count(), 0, "um tipo só: sem a caixa do tipo")
        self.assertEqual(pc.input_value("#g-periodo"), "mes", "o período que o aparelho lembra")
        self.assertEqual(pc.locator(".cab-tela .voltar").count(), 0, "no computador, sem o ‹ Mais")
        pc.unroute(re.compile(r"/api/graficos\?"))
        pc.select_option("#g-periodo", "tudo")
        pc.wait_for_selector(".g-num.com-anel .anel")
        self.assertEqual(pc.locator(".anel .a-fg").count(), 1)
