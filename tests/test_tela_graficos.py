"""0.49.0, na tela: os Gráficos e o Relatório da jornada (o dono: "No odisseia tem que ter daí aba de gráficos e de
relatório") e o Guardar o que foi concluído desligado (o dono: "Criar parâmetro para desligar o recurso de histórico…
o concluir simplesmente some com ele"). O mesmo servidor, o TMDB e o IGDB de mentira (títulos inventados) do
tests/test_tela.py."""
import json
import os
import re
import unittest

from tests import apoio
from tests import test_tela as T
from tests.apoio import S, pedir
from tests.test_relatorio import texto_pdf

# os cartões em que a folga do fim (embaixo das letras, das barras ou dos quadros) não é a do começo (em cima do título): {id: [em cima, embaixo]}
FOLGAS = """q => { const cx = e => e.getBoundingClientRect(), fora = {};
  for (const c of document.querySelectorAll(`#app .card:is(${q})`)) { const k = cx(c), cima = cx(c.querySelector('.rot-ic')).top - k.top;
    const fim = Math.max(...[...c.querySelectorAll('.g-num, .rel-track, .rel-m, .rel-r, .g-parado-t, .rank-row, .rank-um, p')].filter(e => e.getClientRects().length).map(e => cx(e).bottom)), baixo = k.bottom - fim;
    if (Math.abs(cima - baixo) > 1) fora[c.id] = [Math.round(cima), Math.round(baixo)]; }
  return fora; }"""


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

    # 0.78.0 (o dono: "nada de dentro dos gráficos opção de clicar, gráfico é gráfico"): o que dá para tocar num cartão, fora o título, que fecha
    SOLTOS = """[...document.querySelectorAll('#app .card[id^=g-]')].flatMap(c => [...c.querySelectorAll('a, button, input, [data-a], [role=button]')]
        .filter(e => !e.closest('.rot')).map(e => c.id + ': ' + e.outerHTML.slice(0, 80)))"""

    def filtro(self, pg, k, v):
        """0.75.0: o Período e o Tipo são botões, nos Gráficos e no Relatório."""
        pg.click(f'[data-a="filtro-set"][data-k="{k}"][data-v="{v}"]')

    def casa(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "person.beto")
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")

    def test_o_nome_inteiro_nas_listas_dos_graficos(self):
        """0.77.2 (o dono: "os nomes principais de algo nunca podem ser retraidos… revisar em todos os APPS"): a pessoa, a categoria e
        o título de nome comprido passam para a linha de baixo, a 390 e a 320 px, também com a letra um pouco mais larga."""
        self.casa()
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-quem_filme .rank-nome")
        nome = "Maria Aparecida dos Santos Oliveira"
        for larga in (False, True):
            if larga:
                pg.add_style_tag(content="* { letter-spacing: .3px !important }")
            for w in (390, 320):
                pg.set_viewport_size({"width": w, "height": 800})
                fora = pg.evaluate("""nome => { const s = '.rank-nome, .rank-um > b, .rel-bar-top b, .g-parado-t b';
                  document.querySelectorAll('.rank-nome, .rank-um > b').forEach(e => { e.textContent = nome; });
                  return [...document.querySelectorAll(s)].filter(e => e.getClientRects().length).flatMap(e => { const r = e.getBoundingClientRect(), c = e.closest('.card').getBoundingClientRect();
                    return e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 2 || r.right > c.right - 8 ? [e.className + ': ' + e.textContent] : []; }); }""", nome)
                self.assertEqual(fora, [], f"{w} px, letra larga: {larga}")
                self.assertFalse(pg.evaluate("document.documentElement.scrollWidth > innerWidth"), f"{w}: nada sai da tela")

    def test_graficos_no_celular(self):
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-resumo .lead >> text=Os números aparecem com o primeiro título na lista.")
        pg.close()
        self.casa()
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"),
                         ["categorias", "graficos", "relatorio", "config", "sobre"], "no celular, os dois no Mais")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector(".g-nums")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.g-num-n')].map(x => x.textContent)"), ["Na lista", "Quero", "Concluídos", "Em andamento"], "0.74.0: com todos os tipos, os nomes que servem a todos")
        self.assertEqual(pg.inner_text(".g-num.com-anel .anel b"), "33%", "o Quantos de quantos: 1 de 3")
        # 0.50.0: os gêneros, onde a casa assiste e quem vê, um cartão de cada tipo, com o ícone do tipo
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#app .card h2')].map(x => x.textContent)"),
                         ["Resumo", "Entraram e concluídos", "Há quanto tempo esperam", "Episódios por mês", "Por tipo", "Gêneros dos filmes", "Gêneros das séries",
                          "Quem vê mais filmes", "Quem vê as séries"], "onde a casa assiste, só no Relatório; 0.78.0: os gêneros também aqui")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#g-quem_filme .rank-row')].map(r => [r.querySelector('.rank-nome').textContent, r.querySelector('.pav').textContent, r.classList.contains('frente')])"),
                         [["Ana", "A", False], ["Beto", "B", False]], "o placar: empatados, ninguém na frente")
        self.assertEqual(pg.inner_text("#g-quem_serie .rank-um b"), "Ana", "uma pessoa só: sem o placar")
        self.assertEqual(pg.get_attribute(".rel-bar.cor, .rel-bar", "class"), "rel-bar")
        self.assertIn("Mais", pg.inner_text(".cab-tela .voltar"), "o ‹ Mais no alto")
        self.assertEqual(pg.get_attribute("#nav .on", "data-v"), "mais", "na barra de baixo, o Mais aceso")
        self.padrao(pg, "Gráficos")
        # trocar o filtro não pisca: o de antes fica (sem o esqueleto) até o novo chegar
        pg.evaluate("""window.__pisca = false; new MutationObserver(() => { if (document.querySelector('#app .skeleton')) window.__pisca = true; })
            .observe(document.querySelector('#app'), { childList: true, subtree: true });""")
        self.filtro(pg, "g-tipo", "serie")
        pg.wait_for_function("() => document.querySelector('.g-num b').textContent === '1' && !document.querySelector('#app .lendo')")
        self.assertFalse(pg.evaluate("window.__pisca"), "sem o esqueleto ao trocar o filtro")
        self.assertNotIn("Por tipo", pg.inner_text("#app"), "com um tipo, sem o Por tipo")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#app .card h2')].filter(x => /Gêneros|Quem/.test(x.textContent)).map(x => x.textContent)"),
                         ["Gêneros das séries", "Quem vê as séries"], "com o tipo escolhido, só os cartões dele")
        self.filtro(pg, "g-periodo", "ano")
        pg.wait_for_function("() => !document.querySelector('#app .lendo')")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-g-periodo')"), "ano", "o aparelho lembra o período")
        # o Voltar do celular volta para o Mais
        pg.go_back()
        pg.wait_for_selector(".linha-card")

    def arrastar(self, pg, alca, ate):
        """Segura a alça e solta na borda de cima da linha `ate`, pelo mouse (o ponteiro, como o dedo)."""
        # a janela parada (a linha do pé anda com a rolagem, não com o tempo: não conta)
        pg.wait_for_function("() => !document.querySelector('#janela .folha').getAnimations({ subtree: true }).filter(a => a.animationName !== 'pe-linha').length")
        a, b = pg.locator(alca).bounding_box(), pg.locator(ate).bounding_box()
        x, y = a["x"] + a["width"] / 2, a["y"] + a["height"] / 2
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.mouse.move(x, b["y"] + 2, steps=8)
        pg.mouse.up()

    def test_0_87_1_perto_da_borda_a_janela_rola(self):
        """A última linha vai ao alto num gesto só: com o dedo parado perto do título, a janela rola; e a linha que já está na borda não rola nada."""
        self.casa()
        pg = self.abrir()
        pg.set_viewport_size({"width": 390, "height": 560})
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.click("#app .ordem-fim")
        pg.wait_for_selector("#janela .ord-lista")
        pg.wait_for_function("() => !document.querySelector('#janela .folha').getAnimations({ subtree: true }).filter(a => a.animationName !== 'pe-linha').length")
        ids = lambda: pg.evaluate("[...document.querySelectorAll('#janela .ord-linha')].map(l => l.dataset.cartao)")  # noqa: E731
        topo = lambda: pg.evaluate("Math.round(document.querySelector('#janela .folha-corpo').scrollTop)")  # noqa: E731
        fundo = pg.evaluate("(() => { const c = document.querySelector('#janela .folha-corpo'); c.scrollTop = 9999; return Math.round(c.scrollTop); })()")
        self.assertGreater(fundo, 60, "a lista é maior que a janela")
        sempre, titulo = ids(), pg.locator("#janela .folha-cab").bounding_box()
        g = pg.locator("#janela .ord-linha .grip").last.bounding_box()
        x, y = g["x"] + g["width"] / 2, g["y"] + g["height"] / 2
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.wait_for_timeout(200)
        self.assertEqual(topo(), fundo, "pegar a de baixo não rola")
        pg.mouse.move(x, titulo["y"] + titulo["height"] + 4, steps=6)
        pg.wait_for_function("() => document.querySelector('#janela .folha-corpo').scrollTop === 0")
        # e até o fim de novo, sem a janela crescer
        pg.mouse.move(x, 540, steps=6)
        pg.wait_for_function("f => Math.round(document.querySelector('#janela .folha-corpo').scrollTop) >= f", arg=fundo)
        pg.wait_for_timeout(200)
        self.assertEqual(topo(), fundo)
        pg.mouse.move(x, titulo["y"] + titulo["height"] + 4, steps=6)
        pg.wait_for_function("() => document.querySelector('#janela .folha-corpo').scrollTop === 0")
        pg.mouse.up()
        pg.wait_for_function("u => document.querySelector('#janela .ord-linha').dataset.cartao === u", arg=sempre[-1])
        self.assertEqual(ids(), [sempre[-1], *sempre[:-1]])

    def test_0_61_a_ordem_dos_cartoes(self):
        """0.61.0 (o dono: «falei para você fazer a ordem dos cards igual do resolvia que fica direto na aba lá embaixo num
        botão ordem dos cards»; «No resolvia também opção de inativar um card»; «E em todos os apps onde fizemos a ordem dos
        cards também deve ter o botão voltar ao original, o mesmo do resolvia»): no fim dos Gráficos, o botão Ordem dos
        cartões; a janela com a alça e a chave de cada cartão; o Voltar sempre no fim, apagado na ordem de sempre."""
        self.casa()
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector(".g-nums")
        cards = lambda: pg.evaluate("[...document.querySelectorAll('#app .card[id^=g-]')].map(c => c.id)")  # noqa: E731
        sempre = ["g-resumo", "g-fila", "g-idade", "g-episodios", "g-tipos", "g-generos_filme", "g-generos_serie", "g-quem_filme", "g-quem_serie"]
        self.assertEqual(cards(), sempre)
        self.assertEqual(pg.evaluate("(() => { const b = document.querySelector('#app .ordem-fim'); return b && !b.nextElementSibling && b.textContent.trim(); })()"),
                         "Ordem dos cartões", "o botão é o último da aba")
        pg.click("#app .ordem-fim")
        pg.wait_for_selector("#janela .ord-lista")
        self.assertEqual(pg.inner_text("#janela .folha-tt"), "Ordem dos cartões")
        self.assertIn("A ordem dos Gráficos e quais cartões aparecem, para todos da casa.", pg.inner_text("#janela"))
        ids = lambda: pg.evaluate("[...document.querySelectorAll('#janela .ord-linha')].map(l => l.dataset.cartao)")  # noqa: E731
        self.assertEqual(ids(), [c[2:] for c in sempre])
        self.assertEqual(pg.locator("#janela .ord-linha .grip[data-arrasta=gr]").count(), len(sempre), "uma alça por cartão")
        self.assertTrue(pg.is_disabled("#janela .ord-voltar"), "na ordem de sempre, o Voltar à vista e apagado")
        # arrastar o Quem vê mais filmes para o alto: vale para a casa toda e a aba muda
        self.arrastar(pg, "#janela .ord-linha[data-cartao=quem_filme] .grip", "#janela .ord-linha[data-cartao=resumo]")
        pg.wait_for_function("() => document.querySelector('#janela .ord-linha').dataset.cartao === 'quem_filme'")
        self.assertEqual(S.ler()["ajustes"]["graficos_ordem"][:2], ["quem_filme", "resumo"])
        pg.wait_for_function("() => document.querySelector('#app .card[id^=g-]').id === 'g-quem_filme'")
        self.assertTrue(pg.is_enabled("#janela .ord-voltar"))
        # a chave esconde o cartão só nos Gráficos; ele fica na janela, apagado
        pg.click("#janela .ord-linha[data-cartao=idade] .sw")
        pg.wait_for_selector("#janela .ord-linha[data-cartao=idade].off")
        self.assertEqual(S.ler()["ajustes"]["graficos_ocultos"], ["idade"])
        self.assertEqual(pg.get_attribute("#janela .ord-linha[data-cartao=idade] .sw", "aria-checked"), "false")
        self.assertEqual(pg.locator("#app #g-idade").count(), 0)
        pg.screenshot(path=os.path.join(os.environ.get("ODISSEIA_PRINTS", os.environ.get("TEMP", "/tmp")), "odisseia-ordem-cartoes.png"))
        # Voltar à ordem de sempre: só a ordem; o escondido segue escondido
        pg.click("#janela .ord-voltar")
        pg.wait_for_function("() => document.querySelector('#janela .ord-linha').dataset.cartao === 'resumo'")
        self.assertEqual(S.ler()["ajustes"]["graficos_ordem"], [])
        pg.wait_for_selector("#janela .ord-voltar[disabled]")
        self.assertEqual(cards(), [c for c in sempre if c != "g-idade"])
        # fechar e mostrar de novo; o Relatório tem a ordem dele (test_a_ordem_do_relatorio)
        pg.click("#janela .ord-linha[data-cartao=idade] .sw")
        pg.wait_for_selector("#app #g-idade")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#janela .folha", state="detached")
        self.assertEqual(S.ler()["ajustes"]["graficos_ocultos"], [])
        for larg in (390, 320):
            apoio.tamanho(pg, larg, 800)
            self.assertFalse(pg.evaluate("document.documentElement.scrollWidth > innerWidth"), f"{larg} px: nada sai da tela")

    def test_a_ordem_do_relatorio(self):
        """0.87.0 (o dono: "RELATORIOS DEIXAR TER ORDEM DOS CARTÕES EM TODOS OS APPS"): o mesmo botão no fim do Relatório, com a ordem e os
        escondidos dele (os dos Gráficos são outros), que valem também no PDF; as listas do Mostrar itens entram na janela quando aparecem."""
        pg = self.abrir(1280)
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector(".rel-cab")
        self.assertEqual(pg.locator("#app .ordem-fim").count(), 0, "sem nenhum título, nada para ordenar")
        self.casa()
        pg.reload()
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector("#g-fila")
        cards = lambda: pg.evaluate("[...document.querySelectorAll('#app .card:is([id^=g-], [id^=r-])')].map(c => c.id)")  # noqa: E731
        ids = lambda: pg.evaluate("[...document.querySelectorAll('#janela .ord-linha')].map(l => l.dataset.cartao)")  # noqa: E731
        sempre = cards()
        self.assertEqual(sempre[:3], ["g-resumo", "g-fila", "g-idade"])
        self.assertEqual(pg.evaluate("(() => { const b = document.querySelector('#app .ordem-fim'); return b && !b.nextElementSibling && b.textContent.trim(); })()"),
                         "Ordem dos cartões", "o botão é o último da aba, depois da marca")
        pg.click("#app .ordem-fim")
        pg.wait_for_selector("#janela .ord-lista")
        self.assertEqual(pg.inner_text("#janela .ord-nota"), "A ordem do Relatório e do PDF e quais cartões aparecem, para todos da casa.")
        self.assertEqual(ids(), [c[2:] for c in sempre], "sem o Mostrar itens, sem as listas")
        self.assertTrue(pg.is_disabled("#janela .folha-pe .ord-voltar"))
        self.arrastar(pg, "#janela .ord-linha[data-cartao=idade] .grip", "#janela .ord-linha[data-cartao=resumo]")
        pg.wait_for_function("() => document.querySelector('#app .card[id^=g-]').id === 'g-idade'")
        pg.click("#janela .ord-linha[data-cartao=fila] .sw")
        pg.wait_for_selector("#app #g-fila", state="detached")
        a = S.ler()["ajustes"]
        self.assertEqual((a["relatorio_ordem"][:2], a["relatorio_ocultos"], a["graficos_ordem"], a["graficos_ocultos"]), (["idade", "resumo"], ["fila"], [], []))
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#janela .folha", state="detached")
        # com o Mostrar itens, a lista de cada tipo é mais um cartão: os Filmes para o alto, e o PDF igual à tela
        pg.click("[data-a=rel-itens]")
        pg.wait_for_selector("#r-serie")
        pg.click("#app .ordem-fim")
        pg.wait_for_selector("#janela .ord-linha[data-cartao=itens_filme]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#janela .ord-linha')].slice(-2).map(l => l.textContent.trim())"), ["Filmes", "Séries"])
        pg.locator("#janela .ord-linha[data-cartao=itens_filme] .grip").scroll_into_view_if_needed()
        self.arrastar(pg, "#janela .ord-linha[data-cartao=itens_filme] .grip", "#janela .ord-linha[data-cartao=generos_filme]")
        pg.wait_for_function("() => { const f = document.querySelector('#r-filme'), s = document.querySelector('#g-generos_filme'); return f.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING; }")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#janela .folha", state="detached")
        tela = cards()
        t = texto_pdf(pg.request.get(self.base + "/" + pg.get_attribute(".rep-tools a.btn", "href")).body())
        nomes = {"g-idade": "H\xe1 quanto tempo esperam", "g-resumo": "(Na lista)", "r-filme": "(Farol Distante)", "g-generos_filme": "G\xeaneros dos filmes", "r-serie": "(Mar de Estrelas)"}
        self.assertEqual(sorted(nomes, key=lambda k: t.index(nomes[k])), [c for c in tela if c in nomes], "o PDF na ordem da tela")
        self.assertNotIn("Entraram e conclu\xeddos", t, "o escondido não sai no PDF")
        # guardado na casa: abre de novo igual; os Gráficos, na ordem de sempre e com todos
        pg.reload()
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector("#r-filme")
        self.assertEqual(cards(), tela)
        pg.click("#lado [data-v=graficos]")
        pg.wait_for_selector("#g-fila")
        self.assertEqual(cards()[:3], ["g-resumo", "g-fila", "g-idade"])
        # 0.87.1: com o Mostrar itens desligado, arrastar outro cartão não leva os Filmes para o fim: continuam depois do mesmo cartão
        antes = S.ler()["ajustes"]["relatorio_ordem"]
        i = antes.index("itens_filme")
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector("#r-filme")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_selector("#r-filme", state="detached")
        pg.click("#app .ordem-fim")
        pg.wait_for_selector("#janela .ord-lista")
        self.arrastar(pg, "#janela .ord-linha[data-cartao=resumo] .grip", "#janela .ord-linha[data-cartao=idade]")
        pg.wait_for_function("() => document.querySelector('#app .card[id^=g-]').id === 'g-resumo'")
        depois = S.ler()["ajustes"]["relatorio_ordem"]
        self.assertEqual((depois[:2], depois[depois.index("itens_filme") - 1], sorted(depois)), (["resumo", "idade"], antes[i - 1], sorted(antes)))
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#janela .folha", state="detached")
        # todos escondidos: a frase, o Baixar PDF apagado e o botão para mostrar de novo
        S.mudar_ajustes({"relatorio_ocultos": [c[2:] if c[0] == "g" else "itens_" + c[2:] for c in [*tela, "g-fila"]]})
        pg.reload()
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector("#app .gr-todos-off")
        self.assertEqual((pg.inner_text("#app .gr-todos-off"), cards()), ("Todos os cartões estão escondidos. Mostre algum em Ordem dos cartões.", []))
        self.assertTrue(pg.is_disabled(".rep-tools .rep-pdf"), "nada para baixar")
        pg.click("#app .ordem-fim")
        pg.click("#janela .ord-linha[data-cartao=resumo] .sw")
        pg.wait_for_selector("#app #g-resumo")
        self.assertEqual(pg.locator(".rep-tools a.rep-pdf").count(), 1)
        # o Voltar, só a ordem
        pg.click("#janela .ord-voltar")
        pg.wait_for_selector("#janela .ord-voltar[disabled]")
        a = S.ler()["ajustes"]
        self.assertEqual((a["relatorio_ordem"], "fila" in a["relatorio_ocultos"]), ([], True))
        S.mudar_ajustes({"relatorio_ocultos": []})
        pg.close()
        for larg in (390, 320):
            pg = self.abrir(larg, "light")
            pg.click("#nav [data-v=mais]")
            pg.click("[data-a=ir-relatorio]")
            pg.wait_for_selector("#app .ordem-fim")
            self.padrao(pg, f"Relatório com a Ordem dos cartões, {larg} px")
            # o botão termina antes da barra de baixo, com o mesmo espaço das outras telas
            pg.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)")
            b = pg.evaluate("() => { const r = document.querySelector('#app .ordem-fim').getBoundingClientRect(), n = document.querySelector('#nav').getBoundingClientRect(), m = document.querySelector('.rel-marca').getBoundingClientRect(); return [r.top - m.bottom, n.top - r.bottom]; }")
            self.assertTrue(b[0] >= 18 and b[1] >= 0, b)
            pg.close()

    def test_os_graficos_tambem_no_relatorio(self):
        """0.58.0: todo cartão dos Gráficos está no Relatório; o gráfico ainda sem dados diz «Ainda juntando dados»."""
        self.casa()
        pg = self.abrir(1280, "dark")
        pg.click("#lado [data-v=graficos]")
        pg.wait_for_selector("#g-episodios")
        self.assertEqual(pg.inner_text("#g-episodios .g-ainda"), "Ainda juntando dados: o gráfico aparece quando um episódio for marcado como visto.")
        self.assertEqual(pg.locator("#g-episodios .g-cols").count(), 0, "sem as colunas vazias")
        graficos = pg.evaluate("[...document.querySelectorAll('#app .card[id^=g-]')].map(c => c.id)")
        # 0.62.0: um cartão fechado nos Gráficos
        pg.click("#g-episodios > .rot")
        self.assertIn("fechada", pg.get_attribute("#g-episodios", "class"))
        # 0.71.0 (o dono: "os cards devem ter uma altura padrão em TODOS os APPS"): fechado, 78 px por dentro mais a borda
        alt = pg.evaluate("document.querySelector('#g-episodios').getBoundingClientRect().height")
        self.assertTrue(78 <= alt <= 80.5, alt)
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector(".rel-cab")
        pg.wait_for_selector("#g-episodios")
        relatorio = pg.evaluate("[...document.querySelectorAll('#app .card[id^=g-]')].map(c => c.id)")
        self.assertEqual([k for k in graficos if k not in relatorio], [], (graficos, relatorio))
        # 0.62.0 (o dono: "Tirar opção de retrair, relatório não deve ter essa opção"): no Relatório, os cartões ficam
        # abertos, sem a seta, sem o Abrir tudo, e o toque no título não fecha
        sem = pg.evaluate("({ seta: document.querySelectorAll('#app .dobra-ic, #app [data-dobra], #app .rot[aria-expanded]').length, "
                          "fechados: document.querySelectorAll('#app .card.fechada').length, tudo: document.querySelectorAll('#app .dobrar-tudo').length })")
        self.assertEqual(sem, {"seta": 0, "fechados": 0, "tudo": 0}, "o Relatório não fecha")
        pg.click("#g-episodios > .rot")
        self.assertNotIn("fechada", pg.get_attribute("#g-episodios", "class"), "o toque no título não fecha")
        self.assertIn("Ainda juntando dados", pg.inner_text("#g-episodios"))
        # um episódio marcado: as colunas e a frase
        S._gravar(S.PROG_ARQ, json.dumps({"dias": {"2026-10-03": {"ep": {"t1": 3}}, "2026-11-02": {"ep": {"t1": 1}}}}))
        pg.reload()
        pg.click("#lado [data-v=relatorio]")
        pg.wait_for_selector("#g-episodios .g-cols")
        self.assertIn("episódio", pg.inner_text("#g-episodios .g-frase"))
        self.padrao(pg, "Relatório com o Episódios por mês")

    def datas(self, *quando):
        """As datas dos títulos da casa: quando cada um entrou (e, no que foi concluído, quando foi)."""
        d = S.ler()
        for t, x in zip(sorted(d["titulos"], key=lambda t: t["tmdb"]), quando):
            t.update(criado=x + "T10:00:00", visto_em=x if t["situacao"] == "visto" else None)
        S.salvar(d)

    def pronto(self, pg, n):
        pg.wait_for_function("n => { const b = document.querySelector('.g-num b'); return b && b.textContent === String(n) && !document.querySelector('#app .lendo'); }", arg=n)

    def test_0_75_o_outro_do_periodo(self):
        """0.75.0 (o dono: "filtros por data também precisam de um Outro"; "o filtro dos gráficos… está diferente dos filtros do
        relatório"): o Período em botões, com o Outro no fim: ele abre o De e o Até com as datas do que está na tela, cada um
        com o mês logo embaixo; o Filtros fechado, o Relatório e o PDF dizem as datas, nunca «Outro»; o aparelho lembra."""
        self.casa()
        self.datas("2026-11-20", "2026-10-15", "2026-09-10")
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        self.pronto(pg, 3)
        nomes = ["Este mês", "Mês passado", "Últimos 3 meses", "Este ano", "Último ano", "Tudo", "Outro"]
        ver = """() => { const g = document.querySelector('.fg-ops[aria-label="Período"]'), bs = [...g.children];
            return [bs.map(b => b.textContent), bs.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.textContent), bs.every(b => b.querySelector('svg'))]; }"""
        self.assertEqual(pg.evaluate(ver), [nomes, ["Tudo"], True])
        self.assertEqual(pg.locator(".fg-datas").count(), 0, "o De e o Até só com o Outro")
        self.filtro(pg, "g-periodo", "mes-passado")
        self.pronto(pg, 1)
        self.assertEqual(pg.inner_text(".g-num small"), "mês passado")
        # o Outro abre com as datas do que está na tela, e o que ela mostra não muda
        self.filtro(pg, "g-periodo", "outro")
        self.assertEqual((pg.inner_text("#g-de").strip(), pg.inner_text("#g-ate").strip()), ("De 1 de out", "Até 31 de out"))
        self.pronto(pg, 1)
        self.assertEqual(pg.inner_text(".g-num small"), "1 a 31 de out", "o número diz as datas, nunca «Outro»")
        self.filtro(pg, "g-periodo", "tudo")
        self.assertEqual(pg.locator(".fg-datas").count(), 0, "uma das prontas fecha o De e o Até")
        self.pronto(pg, 3)
        self.filtro(pg, "g-periodo", "outro")
        self.assertEqual((pg.inner_text("#g-de").strip(), pg.inner_text("#g-ate").strip()), ("De 10 de set", "Até 24 de nov"), "no Tudo, do título mais antigo até hoje")
        # o De: o mês logo embaixo dele, com o dia marcado; no outro mês, a data escolhida fecha o mês
        pg.click("#g-de")
        self.assertEqual((pg.inner_text(".cal-tit"), pg.inner_text(".cal-d.on"), pg.get_attribute("#g-de", "aria-expanded")), ("Setembro de 2026", "10", "true"))
        self.assertTrue(pg.evaluate("() => { const b = document.querySelector('#g-de').getBoundingClientRect(), c = document.querySelector('.cal').getBoundingClientRect(), a = document.querySelector('#g-ate').getBoundingClientRect(); return c.top >= b.bottom && c.bottom <= a.top; }"))
        self.assertTrue(pg.evaluate("() => document.querySelector('.cal').getBoundingClientRect().bottom <= document.querySelector('#nav').getBoundingClientRect().top"), "o mês inteiro à vista, em cima da barra de baixo")
        self.assertEqual(pg.get_attribute('.cal-d[data-v="2026-09-10"]', "aria-label"), "quinta, 10 de setembro de 2026")
        pg.click("#cal-depois")
        self.assertEqual((pg.inner_text(".cal-tit"), pg.evaluate("document.activeElement.id")), ("Outubro de 2026", "cal-depois"), "o foco fica na seta")
        pg.click('.cal-d[data-v="2026-10-01"]')
        self.pronto(pg, 2)
        self.assertEqual((pg.inner_text("#g-de").strip(), pg.locator(".cal").count(), pg.evaluate("document.activeElement.id")), ("De 1 de out", 0, "g-de"))
        # o Até: nada depois de hoje nem antes do De
        pg.click("#g-ate")
        self.assertEqual((pg.inner_text(".cal-tit"), pg.inner_text(".cal-d.on.hoje"), pg.is_disabled("#cal-depois")), ("Novembro de 2026", "24", True))
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.cal-d:disabled')].map(b => b.textContent)"), ["25", "26", "27", "28", "29", "30"])
        pg.click("#cal-antes")
        self.assertTrue(pg.is_disabled("#cal-antes"), "o De é de outubro")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "cal-tit", "a seta apagou: o foco vai para o nome do mês")
        pg.click('.cal-d[data-v="2026-10-31"]')
        self.pronto(pg, 1)
        # o De depois do Até: o Até acompanha; pelos meses do ano, com os que não valem apagados
        pg.click("#g-de")
        pg.click(".cal-tit")
        self.assertEqual((pg.inner_text(".cal-tit"), pg.inner_text(".cal-m.on"), pg.evaluate("[...document.querySelectorAll('.cal-m:disabled')].map(b => b.textContent)")), ("2026", "out", ["dez"]))
        self.assertTrue(pg.is_disabled("#cal-depois"), "nada de um ano que não chegou")
        pg.click('.cal-m[data-v="2026-11"]')
        pg.click('.cal-d[data-v="2026-11-05"]')
        pg.wait_for_selector("#g-resumo .vazio >> text=Nenhum título nesse período.")
        self.assertEqual((pg.inner_text("#g-de").strip(), pg.inner_text("#g-ate").strip()), ("De 5 de nov", "Até 5 de nov"))
        pg.click("#g-ate")
        pg.click('.cal-d[data-v="2026-11-22"]')
        self.pronto(pg, 1)
        # tocar de novo no botão fecha o mês sem mudar nada
        pg.click("#g-ate")
        pg.click("#g-ate")
        self.assertEqual((pg.locator(".cal").count(), pg.inner_text("#g-ate").strip()), (0, "Até 22 de nov"))
        # fechado, o Filtros diz as datas e o tipo; o aparelho lembra
        self.filtro(pg, "g-tipo", "filme")
        pg.click(".g-filtros .filtros-h")
        self.assertEqual(pg.inner_text(".g-filtros .filtros-h").strip(), "Filtros · 5 a 22 de nov, Filmes")
        self.assertEqual(pg.evaluate("[localStorage.getItem('odisseia-g-periodo'), JSON.parse(localStorage.getItem('odisseia-g-datas'))]"), ["outro", {"de": "2026-11-05", "ate": "2026-11-22"}])
        pg.reload()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-relatorio]")
        pg.wait_for_selector(".rel-cab")
        self.assertIn("1 título · 5 a 22 de nov", pg.inner_text(".rel-meta"))
        self.assertEqual(pg.evaluate(ver), [nomes, ["Outro"], True], "o mesmo Período no Relatório")
        self.padrao(pg, "Relatório com o Outro")
        pg.click(".g-filtros .filtros-h")  # 0.78.0: o Filtros dos Gráficos, fechado lá, vale aqui
        pg.click("#g-de")
        self.padrao(pg, "Relatório com o mês aberto")
        href = pg.get_attribute(".rep-tools a.btn", "href")
        self.assertIn("periodo=outro&de=2026-11-05&ate=2026-11-22", href)
        r = pg.request.get(self.base + "/" + href)
        self.assertEqual((r.status, "5 a 22 de nov" in texto_pdf(r.body())), (200, True), "o PDF com as mesmas datas")
        pg.click(".g-filtros .filtros-h")
        # de um ano para o outro, a tela e o servidor escrevem igual; uma data torta no aparelho volta para o Tudo
        for datas, nome in (({"de": "2025-12-23", "ate": "2026-01-05"}, "23 dez 2025 a 5 jan"), ({"de": "2025-03-01", "ate": "2025-03-09"}, "1 a 9 de mar de 2025"), ({"de": "ontem"}, "Tudo")):
            pg.evaluate("d => localStorage.setItem('odisseia-g-datas', JSON.stringify(d))", datas)
            pg.reload()
            pg.click("#nav [data-v=mais]")
            pg.click("[data-a=ir-graficos]")
            pg.wait_for_selector("#g-resumo")
            self.assertEqual(pg.inner_text(".g-filtros .filtros-h").strip(), "Filtros · " + nome)
            if nome != "Tudo":
                self.assertIn(nome, pedir(self.base, "GET", f"/api/graficos?periodo=outro&de={datas['de']}&ate={datas['ate']}")[1]["contagem"])

    def test_0_75_o_periodo_no_computador(self):
        """0.75.0: no computador, quatro e três por linha, o De e o Até lado a lado, tudo até a borda; pelo teclado, o foco fica no
        botão escolhido quando os números chegam; e nem os Gráficos nem o Relatório filtram por pessoa."""
        self.casa()
        pg = self.abrir(1280, "light")
        for tela in ("graficos", "relatorio"):
            pg.click(f"#lado [data-v={tela}]")
            self.pronto(pg, 3)
            pg.focus("#fs-g-periodo-mes")
            pg.keyboard.press("Enter")
            self.pronto(pg, 3)
            self.assertEqual(pg.evaluate("document.activeElement.id"), "fs-g-periodo-mes", tela)
            self.filtro(pg, "g-periodo", "outro")
            linhas = pg.evaluate("""() => [...document.querySelectorAll('.fg-ops, .fg-datas')].map(g => { const c = g.getBoundingClientRect(), l = {};
                [...g.children].forEach(b => { const r = b.getBoundingClientRect(); (l[Math.round(r.top)] = l[Math.round(r.top)] || []).push(r); });
                return Object.values(l).map(q => [q.length, Math.round(q[0].left - c.left), Math.round(c.right - q[q.length - 1].right)]); })""")
            self.assertEqual(linhas, [[[4, 0, 0], [3, 0, 0]], [[2, 0, 0]], [[4, 0, 0]]], tela)
            self.assertEqual(pg.evaluate("[...new Set([...document.querySelectorAll('[data-a=filtro-set]')].map(b => b.dataset.k))]"), ["g-periodo", "g-tipo"], "sem o filtro por pessoa")
            self.assertEqual(pg.locator("text=De quem").count(), 0)
        self.assertNotIn("quem", pg.get_attribute(".rep-tools a.btn", "href"))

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
        # 0.62.2 (o dono: «nesses titulos chamar só de Relatório, vale para todos os apps»)
        self.assertEqual(pg.inner_text(".rel-cab .rel-tit").strip(), "Relatório")
        self.assertEqual(pg.inner_text("#app h1").strip(), "Relatório")
        self.assertEqual(pg.inner_text("#lado [data-v=relatorio]").strip(), "Relatório")
        self.assertTrue(pg.get_attribute(".rep-tools a.btn", "download").startswith("relatorio-da-jornada-"), "o nome do arquivo")
        self.assertIn("3 títulos", pg.inner_text(".rel-cab .rel-meta"))
        self.assertIn("Code", pg.inner_text(".rel-marca"))
        self.assertEqual(pg.locator(".rel-list").count(), 0, "o Mostrar itens começa desligado")
        self.assertEqual(pg.get_attribute("[data-a=rel-itens]", "aria-checked"), "false")
        href = pg.get_attribute(".rep-tools a.btn", "href")
        self.assertNotIn("itens=1", href)
        self.assertIn("cor=%23", href, "o PDF na cor do app")
        # os gráficos em duas colunas, em mosaico
        pg.wait_for_selector(".g-mosaico.mos-on")
        self.assertEqual(pg.evaluate("new Set([...document.querySelectorAll('.g-mosaico > .card')].map(c => Math.round(c.getBoundingClientRect().left))).size"), 2)
        self.padrao(pg, "Relatório")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_selector(".rel-list li")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-rel-itens')"), "1", "o aparelho lembra o Mostrar itens")
        self.assertIn("itens=1", pg.get_attribute(".rep-tools a.btn", "href"))
        self.assertIn("Farol Distante", pg.inner_text("#r-filme"))
        # 0.87.0: a folga embaixo da última coisa de um cartão igual à de cima do título (a última linha de uma lista somava a dela)
        self.assertEqual(pg.evaluate(FOLGAS, "[id^=r-]"), {}, "as listas, no computador")
        apoio.tamanho(pg, 390, 800)
        pg.wait_for_function("() => !document.querySelector('.g-mosaico.mos-on')")
        self.assertEqual(pg.evaluate(FOLGAS, "[id^=g-], [id^=r-]"), {}, "todos os cartões do Relatório, no celular")
        apoio.tamanho(pg, 1280, 800)
        r = pg.request.get(self.base + "/" + pg.get_attribute(".rep-tools a.btn", "href"))
        self.assertEqual((r.status, r.headers["content-type"], r.body()[:5]), (200, "application/pdf", b"%PDF-"))
        self.assertIn("attachment", r.headers["content-disposition"])
        self.assertIn("relatorio-da-jornada-", r.headers["content-disposition"])
        # o Agora em duas colunas também
        pg.click("#lado [data-v=agora]")
        pg.wait_for_selector(".g-mosaico.mos-on")

    def medidas(self, pg):
        return pg.evaluate("""(() => { const r = s => document.querySelector(s).getBoundingClientRect();
          const ns = [...document.querySelectorAll('.g-num')].map(n => Math.round(n.getBoundingClientRect().height));
          const cards = [...document.querySelectorAll('#app > .g-mosaico > .card, #app > .card, #app > section.card')];
          return { ns, filtros: r('.g-filtros .alto-card').height, sbar: r('.g-filtros').bottom, resumo: r('#g-resumo').top,
                   resumoFim: r('#g-resumo').bottom, prox: document.querySelector('#g-resumo').nextElementSibling.getBoundingClientRect().top, linha: r('#app > .dobrar-linha').bottom }; })()""")

    def test_tamanhos_e_espacos(self):
        """0.50.0 (o dono, com o print dos Gráficos: "Padronizar tamanho dos cards e espaçamentos, filtros está fora do
        padrão"): os quatro números do mesmo tamanho (o do mais alto, o do anel); o Filtros fechado com 50 px (a linha de
        40 px, como o .alto-lista do ResolvIA e do CronologIA), aberto com o mesmo vão em cima e embaixo; 18 px entre os
        blocos. No Relatório, o cartão das opções sem título e sem fechar."""
        self.casa()
        for largura, tema in ((390, "dark"), (1280, "light")):
            pg = self.abrir(largura, tema)
            if largura < 1000:
                pg.click("#nav [data-v=mais]")
                pg.click("[data-a=ir-graficos]")
            else:
                pg.click("#lado [data-v=graficos]")
            pg.wait_for_selector(".g-nums")
            m = self.medidas(pg)
            self.assertEqual(len(set(m["ns"])), 1, f"{largura}: os números do mesmo tamanho ({m['ns']})")
            self.assertEqual(pg.evaluate("[...document.querySelectorAll('.g-num > small')].length"), 4, "a linha cinza, ou o mesmo espaço vazio")
            self.assertEqual(round(m["resumo"] - m["sbar"]), 18, f"{largura}: do Filtros ao Resumo")
            self.assertEqual(round(m["prox"] - m["resumoFim"]), 18, f"{largura}: do Resumo ao cartão seguinte")
            # o Filtros aberto: o mesmo vão em cima (até o ícone) e embaixo (das caixas até a borda)
            vaos = pg.evaluate("""(() => { const c = document.querySelector('.g-filtros .alto-card').getBoundingClientRect();
              const ic = document.querySelector('.g-filtros .filtros-h > svg').getBoundingClientRect();
              const sf = document.querySelector('.g-filtros .sfiltros-chips').getBoundingClientRect();
              return [ic.top - c.top, c.bottom - sf.bottom]; })()""")
            self.assertLess(abs(vaos[0] - vaos[1]), 2.5, f"{largura}: aberto, o vão de cima igual ao de baixo ({vaos})")
            pg.click(".g-filtros .filtros-h")
            pg.wait_for_selector(".g-filtros .sfiltros-chips[hidden]", state="attached")
            m = self.medidas(pg)
            self.assertTrue(50 <= m["filtros"] <= 68, f"{largura}: o Filtros fechado com {m['filtros']} px")
            self.assertEqual(round(m["resumo"] - m["sbar"]), 18, f"{largura}: fechado, do Filtros ao Resumo")
            # o Relatório (0.78.0, o dono: "cade opção de retrair? só dos filtros no caso dos relatórios"; "e o baixar pdf deve
            # estar fora do retrair"): o Filtros dos Gráficos (aqui, fechado, como ficou lá), com o Período, o Tipo e o Mostrar
            # itens; embaixo do cartão, sempre à vista, o Baixar PDF: a largura toda no celular, 280 px à direita no computador
            if largura < 1000:
                pg.go_back()
                pg.click("[data-a=ir-relatorio]")
            else:
                pg.click("#lado [data-v=relatorio]")
            pg.wait_for_selector(".rep-tools")
            caixas = lambda s: pg.evaluate("s => [...document.querySelectorAll(s)].map(c => { const r = c.getBoundingClientRect(); return [c.className.split(' ').pop(), Math.round(r.top), Math.round(r.width), Math.round(r.right), Math.round(r.bottom)]; })", s)  # noqa: E731
            self.assertEqual((pg.get_attribute(".rep-tools .filtros-h", "aria-expanded"), pg.is_visible("[data-a=rel-itens]"), pg.is_visible(".rep-pdf")), ("false", False, True))
            self.padrao(pg, f"Relatório em {largura}, com o Filtros fechado")
            for aberto in (False, True):
                if aberto:
                    pg.click(".rep-tools .filtros-h")
                    pg.wait_for_selector("[data-a=rel-itens]")
                cartao, pdf = caixas(".rep-tools > *")
                self.assertEqual((cartao[0], pdf[0], pdf[1] - cartao[4], pdf[3]), ("g-filtros", "rep-pdf", 18, cartao[3]), largura)
                self.assertEqual(pdf[2], cartao[2] if largura < 1000 else 280, largura)
            dentro = caixas(".rep-tools .sfiltros-chips > *")
            self.assertEqual(([c[0] for c in dentro], len({c[1] for c in dentro})), (["fg", "fg", "rel-sw"], 3), "um por linha")
            self.assertEqual(dentro[0][2], dentro[1][2])
            self.assertEqual(dentro[2][2], dentro[0][2] if largura < 1000 else 280)
            if largura >= 1000:
                # o Mostrar mais (das listas do TMDB) como os botões de ação: à direita, com 280 px
                mp = pg.evaluate("""(() => { document.querySelector('#app').insertAdjacentHTML('beforeend', '<div class="acoes mais-pe" id="mp"><button class="btn out">Mostrar mais</button></div>');
                  const d = document.querySelector('#mp').getBoundingClientRect(), b = document.querySelector('#mp .btn').getBoundingClientRect();
                  document.querySelector('#mp').remove(); return [Math.round(b.width), Math.round(d.right - b.right)]; })()""")
                self.assertEqual(mp, [280, 0])
            sem_corte = pg.evaluate("[...document.querySelectorAll('.rep-tools button')].every(s => s.scrollWidth <= s.clientWidth + 1)")
            self.assertTrue(sem_corte, "os botões sem o texto cortado")
            self.assertEqual(len(set(self.medidas_rel(pg))), 1, f"{largura}: no Relatório, os números do mesmo tamanho")
            self.padrao(pg, f"Relatório em {largura}")
            pg.close()

    def medidas_rel(self, pg):
        pg.wait_for_selector(".g-nums")
        return pg.evaluate("[...document.querySelectorAll('.g-num')].map(n => Math.round(n.getBoundingClientRect().height))")

    def test_ver_como_onde_joga_e_as_pessoas(self):
        """0.50.0: o Capas e o Lista numa linha do cartão do alto, embaixo do Agrupar por (o dono: "A parte de modo card e
        modo lista deixa lá abaixo do agrupar por"); onde a casa joga, na janela do jogo (tocar de novo tira); a bolinha de
        cada pessoa na cor dela."""
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["titulos"] = [{"id": "t0000c001", "tipo": "jogo", "igdb": 9101, "nome": "Torre Azul", "situacao": "quero", "quem": ["person.ana", "person.beto"],
                         "generos": ["Adventure"], "plataformas": ["PC (Microsoft Windows)", "Nintendo Switch"]}]
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.evaluate("[...document.querySelector('.sbar > .alto-card').children].map(c => c.className)").count("agrupar vercomo"), 1)
        self.assertEqual(pg.locator("#resultado .ssum .modo").count(), 0, "fora da linha do Selecionar")
        pg.click(".vercomo [data-a=modo][data-v=lista]")
        pg.wait_for_selector("#resultado .titulos.curtas")
        pg.click("#vercomo-l")
        self.assertEqual(" ".join(pg.inner_text("#vercomo-l").split()), "Ver como · Lista", "fechado, o escolhido ao lado")
        self.assertTrue(pg.is_hidden(".vercomo .agrupar-seg"))
        pg.click("#vercomo-l")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#resultado .av')].map(a => a.getAttribute('style'))"),
                         ["--c:#62B5FF;--ci:#0B67A8", "--c:#FF77A9;--ci:#BE185D"], "Ana azul e Beto rosa, como no placar")
        self.padrao(pg, "Buscar com o Ver como")
        pg.click("#resultado .tit:has-text('Torre Azul')")
        pg.wait_for_selector(".folha [data-a=plataforma]")
        self.assertEqual(pg.locator(".folha [data-a=plataforma]").all_inner_texts(), ["PC", "Switch"])
        pg.click(".folha [data-a=plataforma][data-v=Switch]")
        pg.wait_for_selector(".folha [data-a=plataforma][data-v=Switch].on")
        self.assertEqual(S.ler()["titulos"][0]["plataforma"], "Switch")
        pg.click(".folha [data-a=plataforma][data-v=Switch]")
        pg.wait_for_selector(".folha [data-a=plataforma].on", state="detached")
        self.assertEqual(S.ler()["titulos"][0]["plataforma"], "")

    def test_placar_onde_assiste_e_a_aba_desligada(self):
        """0.50.0: o placar com quem está na frente (Ana com 2 filmes, Beto com 1 filme, no singular); num filme com dois
        serviços, onde a casa assiste; o jogo com uma plataforma só, sem escolher; a categoria do Concluídos com a aba
        guardada de um tipo desligado (vale a primeira aba ligada)."""
        A, B = "person.ana", "person.beto"
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": False, "jogo": True, "livro": False}
        d["categorias"]["filme"] = [{"id": "c0000d1", "nome": "Favoritos", "cor": "azul"}]
        semonde = {"assinatura": [], "gratis": [], "alugar": [], "comprar": [], "link": ""}
        d["titulos"] = [
            {"id": "t0000d001", "tipo": "filme", "tmdb": 9201, "nome": "Rio Lua", "situacao": "visto", "visto_em": "2026-12-01T10:00:00", "quem": [A, B],
             "categoria": "c0000d1", "onde": dict(semonde, assinatura=["Netflix", "HBO Max"])},
            {"id": "t0000d002", "tipo": "filme", "tmdb": 9202, "nome": "Cidade Sol", "situacao": "visto", "visto_em": "2026-12-02T10:00:00", "quem": [A], "onde": semonde},
            {"id": "t0000d003", "tipo": "jogo", "igdb": 9203, "nome": "Jogo Coral", "situacao": "quero", "quem": [A], "plataformas": ["Nintendo Switch"]},
        ]
        S.salvar(d)
        pg = self.abrir()
        pg.evaluate("localStorage.setItem('odisseia-vistos', 'livro')")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-quem_filme .ranking")
        linhas = pg.evaluate("[...document.querySelectorAll('#g-quem_filme .rank-row')].map(r => [r.querySelector('.rank-nome').textContent, r.classList.contains('frente'), r.querySelector('.rank-pts').textContent])")
        self.assertEqual(linhas, [["Ana", True, "2filmes"], ["Beto", False, "1filme"]])
        self.assertIn("Na frente", pg.inner_text("#g-quem_filme .rank-row.frente"))
        self.assertEqual(pg.locator("#g-plataformas_filme").count(), 0, "nenhum filme com o serviço marcado: sem o cartão")
        self.padrao(pg, "Gráficos com o placar")
        # onde a casa assiste: dois serviços, um toque
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('Rio Lua')")
        pg.wait_for_selector(".folha .onde-dica >> text=Onde a casa assiste")
        self.assertEqual(pg.locator(".folha [data-a=plataforma]").all_inner_texts(), ["Netflix", "Max"], "o HBO Max é o Max")
        pg.click(".folha [data-a=plataforma][data-v=Max]")
        pg.wait_for_selector(".folha [data-a=plataforma][data-v=Max].on")
        self.assertEqual(S.ler()["titulos"][0]["plataforma"], "Max")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # o jogo com uma plataforma só: nada para escolher, ela vale
        pg.click("#resultado .tit:has-text('Jogo Coral')")
        pg.wait_for_selector(".folha dl.onde")
        self.assertEqual((pg.locator(".folha [data-a=plataforma]").count(), pg.inner_text(".folha dl.onde dd")), (0, "Switch"))
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # o Concluídos com a aba guardada dos livros (desligados): vale a dos filmes, e a categoria fica nela
        pg.click("#nav [data-v=vistos]")
        pg.wait_for_selector('[data-k="vcat"]')
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="c0000d1"]')
        pg.wait_for_function("() => document.querySelectorAll('#vistos .linha-tit').length === 1")
        self.assertEqual(json.loads(pg.evaluate("localStorage.getItem('odisseia-vistos-cat')"))["filme"], "c0000d1")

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
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#nav .in > button')].map(b => b.dataset.v || 'add')"), ["agora", "buscar", "add", "graficos", "mais"], "0.51.1: os Gráficos no lugar do Concluídos")
        self.assertEqual(pg.get_attribute("#nav .in", "class"), "in n5")
        # 0.51.2 (o dono: «Não faz sentido mostrar a situação [se] eu desliguei o recurso de concluídos»): a ficha sem a
        # Situação; terminar é a lixeira, que tira da lista
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator('[data-k="situacao"][data-v="visto"]').count(), 0, "sem o Visto na Situação dos filtros")
        self.assertEqual(pg.locator("#resultado .tit").count(), 2, "o Farol Distante (visto) não aparece")
        pg.click("#resultado .tit:has-text('A Grande Viagem')")
        pg.wait_for_selector(".folha .topo-tit")
        self.assertEqual(pg.locator(".folha [data-a=sit]").count(), 0, "sem a Situação (só sobraria o Quero ver)")
        for txt in ("Situação", "Andamento", "Visto", "Quero ver"):
            self.assertNotIn(txt, pg.inner_text(".folha"))
        pg.click(".folha [data-a=conf]")
        self.assertEqual(pg.inner_text(".folha .conf"), "Terminou «A Grande Viagem»? Sai da lista.")
        self.padrao(pg, "A ficha sem guardar o que foi concluído")
        pg.click(".folha [data-a=apagar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Saiu da lista.')")
        self.assertEqual(pg.locator(".folha").count(), 0, "a janela fecha")
        self.assertEqual(pg.locator("#resultado .tit").count(), 1)
        self.assertNotIn("A Grande Viagem", [t["nome"] for t in S.ler()["titulos"]])
        # os Gráficos sem o que foi concluído (0.51.1: pela barra de baixo)
        pg.click("#nav [data-v=graficos]")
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

    def test_sinais_nos_graficos(self):
        """0.53.0 (o estudo dos gráficos; o dono: «gráficos que realmente importam, que tragam coisas boas ou ruins»): nos
        Gráficos, a fila × concluídos, o que está parado (o Continuar abre a ficha; o Largar, depois do Sim, tira da lista) e
        a idade da lista Quero, cada um com a frase do bom ou do ruim, e o aviso dos jogos sem plataforma; os gêneros, as
        plataformas e as categorias só no Relatório (que não tem o Continuar e o Largar). No celular e no computador."""
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        self.casa()
        S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "")
        d = S.ler()
        serie = next(t for t in d["titulos"] if t["tipo"] == "serie")
        serie.update(temp=1, ep=2, atualizado="2026-09-01T10:00:00")
        S.salvar(d)
        if os.path.exists(S.PROG_ARQ):
            os.remove(S.PROG_ARQ)  # o log diria que andou hoje
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        self.assertIn("O que está parado, o que espera há muito tempo e quem vê mais.", pg.inner_text("[data-a=ir-graficos]"))
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-fila .g-frase")
        cards = pg.evaluate("[...document.querySelectorAll('#app .card')].map(c => c.id)")
        self.assertEqual(cards[:5], ["g-resumo", "g-sem_plataforma", "g-fila", "g-parado", "g-idade"])
        self.assertFalse([c for c in cards if c.startswith(("g-plataformas", "g-categorias"))], "só no Relatório")
        self.assertIn("a fila", pg.inner_text("#g-fila .g-frase"))
        self.assertEqual(pg.get_attribute("#g-parado .g-frase", "class"), "g-frase s-ruim")
        self.assertIn("Mar de Estrelas", pg.inner_text("#g-parado"))
        self.assertIn("T1 E2 · parado há 2 meses", pg.inner_text("#g-parado"))
        self.assertIn("1 jogo sem plataforma", pg.inner_text("#g-sem_plataforma"))
        self.padrao(pg, "Gráficos com os sinais")
        self.assertEqual(pg.evaluate(self.SOLTOS), [], "nada para clicar dentro dos gráficos")
        # o Relatório: tudo, e os do Relatório; o O que está parado sem os botões
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-relatorio]")
        pg.wait_for_selector("#g-plataformas_filme")
        self.assertEqual(pg.evaluate(self.SOLTOS), [], "nem no Relatório")
        for k in ("g-fila", "g-parado", "g-idade", "g-sem_plataforma", "g-generos_filme", "g-plataformas_filme"):
            self.assertEqual(pg.locator(f"#{k}").count(), 1, k)
        pg.close()
        # no computador
        pc = self.abrir(1280, "light")
        pc.click("#lado [data-v=graficos]")
        pc.wait_for_selector("#g-parado .g-parado")
        self.padrao(pc, "Gráficos com os sinais no computador")
        self.assertEqual(pc.evaluate(self.SOLTOS), [], "nada para clicar no computador também")
        pc.close()

    def test_paginas_e_muitos_parados(self):
        """As páginas lidas por mês (colunas simples) e, com mais de 8, o «e mais» do O que está parado e dos jogos sem plataforma, só escrito."""
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        d = S.ler()
        d["ajustes"]["tipos"]["livro"] = True
        S.salvar(d)
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "")
        S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "")
        S.adicionar({"tipo": "livro", "isbn": "9786500000078"}, "")
        d = S.ler()
        serie, jogo, livro = (next(t for t in d["titulos"] if t["tipo"] == k) for k in ("serie", "jogo", "livro"))
        serie.update(temp=1, ep=2, atualizado="2026-09-01T10:00:00")
        livro.update(pagina=60, paginas_mes={"2026-10": 20, "2026-11": 40})
        d["titulos"] += [dict(serie, id=f"t{0xb0 + k:08x}", nome=f"Série Parada {k}") for k in range(9)]
        d["titulos"] += [dict(jogo, id=f"t{0xc0 + k:08x}", nome=f"Jogo Inventado {k}") for k in range(9)]
        S.salvar(d)
        if os.path.exists(S.PROG_ARQ):
            os.remove(S.PROG_ARQ)
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector("#g-paginas .g-cols")
        self.assertIn("40", pg.inner_text("#g-paginas"))
        self.assertEqual(pg.locator("#g-parado .g-parado").count(), 8)
        self.assertEqual(pg.inner_text("#g-parado .g-mais"), "e mais 2")
        self.assertIn("e mais 2", pg.inner_text("#g-sem_plataforma .lead"))
        self.assertEqual(pg.evaluate(self.SOLTOS), [])
        self.padrao(pg, "Gráficos com muitos parados")

    def test_ficha_sem_situacao(self):
        """0.51.2 (o dono, com o print da ficha de um jogo: «Não faz sentido mostrar a situação [se] eu desliguei o recurso de
        concluídos»): sem guardar o que foi concluído, a ficha não tem a Situação em nenhum tipo (a série anda pelo Parou em;
        o livro, pelo Andamento: Quero ler ou Lendo, sem o Lido) e o Alterar do Selecionar também não oferece Visto, Jogado
        ou Lido; a lixeira diz que tira da lista. No celular e no computador. Ligado, tudo como antes."""
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        d = S.ler()
        d["ajustes"]["tipos"]["livro"] = True
        S.salvar(d)
        ts = [S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")["titulo"],
              S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "")["titulo"],
              S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "")["titulo"],
              S.adicionar({"tipo": "livro", "isbn": "9786500000078"}, "")["titulo"]]
        sits = "[...document.querySelectorAll('.folha [data-a=sit]')].map(b => b.dataset.v)"

        def ficha(pg, t):
            pg.click(f"#resultado [data-a=abrir][data-id={t['id']}]")
            pg.wait_for_selector(".folha .topo-tit")
            return pg.inner_text(".folha")

        def buscar(pg, largura):
            pg.click("#nav [data-v=buscar]" if largura < 900 else "#lado [data-v=buscar]")
            pg.wait_for_selector("#resultado [data-a=abrir]")
        for historico in (False, True):
            d = S.ler()
            d["ajustes"]["historico"] = historico
            S.salvar(d)
            for largura in (390, 1280):
                pg = self.abrir(largura, "dark" if largura < 900 else "light")
                buscar(pg, largura)
                for t in ts:
                    txt = ficha(pg, t)
                    if historico:
                        self.assertEqual(pg.evaluate(sits), {"livro": ["quero", "lendo", "visto"], "jogo": ["quero", "jogando", "acompanhando", "visto"]}.get(t["tipo"], ["quero", "visto"]), t["tipo"])
                        self.assertIn("Situação", txt)
                    else:
                        # 0.54.0: o jogo, como o livro, fica com o Andamento (Quero jogar e Jogando); 0.67.0: e o Acompanhando
                        self.assertEqual(pg.evaluate(sits), {"livro": ["quero", "lendo"], "jogo": ["quero", "jogando", "acompanhando"]}.get(t["tipo"], []), t["tipo"])
                        for palavra in ("Situação", "Visto", "Jogado", "Lido", "Já vi"):
                            self.assertNotIn(palavra, txt, (t["tipo"], palavra))
                        self.assertEqual("Andamento" in txt, t["tipo"] in ("livro", "jogo"))
                        if t["tipo"] == "serie":
                            self.assertIn("Parou em", txt, "a série anda pelo episódio")
                    if t["tipo"] == "jogo":
                        pg.click(".folha [data-a=conf]")
                        self.assertEqual(pg.inner_text(".folha .conf"), "Apagar «Ilha dos Ventos» da lista?" if historico else "Terminou «Ilha dos Ventos»? Sai da lista.")
                        self.padrao(pg, f"A ficha do jogo, {largura} px, guardando: {historico}")
                        pg.click(".folha [data-a=conf-nao]")
                    pg.keyboard.press("Escape")
                    pg.wait_for_selector(".folha", state="detached")
                if not historico and largura == 390:  # o Alterar do Selecionar (o segurar numa linha)
                    pg.dispatch_event(f"#resultado .tit[data-a=abrir][data-id={ts[2]['id']}]", "contextmenu")
                    pg.click("[data-a=sel-alterar]")
                    pg.wait_for_selector(".folha [data-a=lote-aplicar]")
                    for palavra in ("Situação", "Visto", "Jogado", "Lido"):
                        self.assertNotIn(palavra, pg.inner_text(".folha"))
                pg.close()

    def test_graficos_na_barra_sem_guardar(self):
        """0.51.1 (o dono: "Se eu desativo o concluídos, mostrar ali no menu de baixo a parte de gráficos"): desligado, os
        Gráficos ficam na barra de baixo no lugar do Concluídos, acesos na tela deles e sem o Voltar; o Mais fica sem a linha
        deles (o Relatório continua). No computador, a lateral tem os Gráficos uma vez só, logo depois do Buscar. Ligado de
        novo, tudo como antes."""
        self.casa()
        d = S.ler()
        d["ajustes"]["historico"] = False
        S.salvar(d)
        barra = "[...document.querySelectorAll('#nav .in > button')].map(b => b.dataset.v || 'add')"
        pg = self.abrir()
        self.assertEqual(pg.evaluate(barra), ["agora", "buscar", "add", "graficos", "mais"])
        b = "#nav [data-v=graficos]"
        self.assertEqual(pg.inner_text(b).strip(), "Gráficos")
        self.assertEqual(pg.inner_html(b).count("<svg"), 1, "o ícone do gráfico, o mesmo do Mais")
        self.assertEqual(pg.evaluate("document.querySelector('#nav [data-v=graficos]').className"), "", "apagado fora dos Gráficos")
        caixa = pg.evaluate("[...document.querySelectorAll('#nav .in > button')].map(b => Math.round(b.getBoundingClientRect().width))")
        self.assertEqual(len(set(caixa)), 1, "as cinco do mesmo tamanho")
        pg.click(b)
        pg.wait_for_selector(".g-nums")
        self.assertEqual(pg.get_attribute(b, "class"), "on")
        self.assertEqual(pg.get_attribute(b, "aria-current"), "page")
        self.assertIsNone(pg.get_attribute("#nav [data-v=mais]", "aria-current"), "o Mais apagado")
        self.assertEqual(pg.locator("#app .voltar").count(), 0, "na barra, sem o Voltar para o Mais")
        self.assertEqual(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), True)
        self.padrao(pg, "Gráficos na barra")
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"),
                         ["categorias", "relatorio", "config", "sobre"], "o Mais sem os Gráficos; o Relatório fica")
        pg.click("[data-a=ir-relatorio]")
        pg.wait_for_selector(".rel-cab")
        self.assertEqual(pg.get_attribute("#nav [data-v=mais]", "aria-current"), "page", "o Relatório é do Mais")
        self.assertEqual(pg.locator("#app .voltar").count(), 1)
        pg.close()
        # no computador: a lateral com os Gráficos uma vez só, no lugar do Concluídos
        pc = self.abrir(1280, "light")
        lado = "[...document.querySelectorAll('#lado .side-nav')[0].querySelectorAll('.side-link')].map(b => b.dataset.v)"
        self.assertEqual(pc.evaluate(lado), ["agora", "buscar", "graficos", "relatorio", "mais"])
        pc.click("#lado [data-v=graficos]")
        pc.wait_for_selector(".g-nums")
        self.assertEqual(pc.get_attribute("#lado [data-v=graficos]", "aria-current"), "page")
        self.assertEqual(pc.locator("#lado [aria-current=page]").count(), 1)
        pc.click("#lado [data-v=mais]")
        self.assertEqual(pc.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"), ["categorias", "config", "sobre"])
        pc.close()
        # ligado de novo: o Concluídos volta e os Gráficos voltam ao Mais
        d = S.ler()
        d["ajustes"]["historico"] = True
        S.salvar(d)
        pg = self.abrir()
        self.assertEqual(pg.evaluate(barra), ["agora", "buscar", "add", "vistos", "mais"])
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"),
                         ["categorias", "graficos", "relatorio", "config", "sobre"])
        pg.click("[data-a=ir-graficos]")
        pg.wait_for_selector(".g-nums")
        self.assertEqual(pg.get_attribute("#nav [data-v=mais]", "aria-current"), "page", "ligado, os Gráficos são do Mais")
        self.assertEqual(pg.locator("#app .voltar").count(), 1)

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
        pg.click("#toast .toast-a")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Desfeito.')")
        self.assertEqual([(t["nome"], t["temp"], t["ep"]) for t in S.ler()["titulos"]], [("Casa no Morro", 1, 1)], "o Desfazer põe de volta como estava")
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
        self.assertEqual(pg.locator("#g-categorias .rel-bar.cor").count(), 1, "a categoria na cor dela")
        self.assertEqual(pg.locator("#g-categorias .rel-bar.sem").count(), 1, "o Sem categoria em cinza")
        self.padrao(pg, "Relatório no celular")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_function("() => !document.querySelector('.rel-list')")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-rel-itens')"), "0")
        # 0.78.0 (o dono: "O mostrar deve estar dentro do retrivel de filtros"): as opções no Filtros dos Gráficos; fechado, ele
        # diz o que está escolhido, também o Mostrar itens
        self.assertEqual((pg.locator(".rep-tools > .g-filtros").count(), pg.locator(".rep-tools .fg-ops[aria-label=Período]").count()), (1, 1))
        pg.click("[data-a=rel-itens]")
        pg.wait_for_selector(".rel-list")
        pg.click(".rep-tools .filtros-h")
        pg.wait_for_selector(".rep-tools .sfiltros-chips[hidden]", state="attached")
        self.assertIn("com os itens", pg.inner_text(".rep-tools .filtros-h"))
        pg.click(".rep-tools .filtros-h")
        pg.click("[data-a=rel-itens]")
        pg.wait_for_function("() => !document.querySelector('.rel-list')")
        # nada no período: os títulos são de antes
        d = S.ler()
        for t in d["titulos"]:
            t.update(criado="2020-01-01T10:00:00", visto_em="2020-01-01" if t["situacao"] == "visto" else None)
        S.salvar(d)
        self.filtro(pg, "g-periodo", "mes")
        pg.wait_for_selector("#g-resumo .vazio >> text=Nenhum título nesse período.")
        # os Gráficos no computador, com um tipo só e o período lembrado; a resposta que falha
        S.mudar_ajustes({"tipos": {"serie": False, "jogo": False}})
        pc = self.abrir(1280, "light")
        pc.evaluate("localStorage.setItem('odisseia-g-periodo', 'mes')")  # cada página tem o seu aparelho
        pc.reload()
        pc.wait_for_selector("#app .card")
        pc.route(re.compile(r"/api/graficos\?"), lambda rota: rota.fulfill(status=500, body='{"erro": "Sem os números agora."}', content_type="application/json"))
        pc.click("#lado [data-v=graficos]")
        pc.wait_for_selector("#g-resumo .lead >> text=Sem os números agora.")
        self.assertEqual(pc.inner_text("#g-resumo [data-a=gr-de-novo]").strip(), "Tentar de novo")
        self.assertEqual(pc.locator('[data-k="g-tipo"]').count(), 0, "um tipo só: sem o filtro do tipo")
        self.assertEqual(pc.inner_text('[data-k="g-periodo"].on').strip(), "Este mês", "o período que o aparelho lembra")
        self.assertEqual(pc.locator(".cab-tela .voltar").count(), 0, "no computador, sem o ‹ Mais")
        pc.unroute(re.compile(r"/api/graficos\?"))
        self.filtro(pc, "g-periodo", "tudo")
        pc.wait_for_selector(".g-num.com-anel .anel")
        self.assertEqual(pc.locator(".anel .a-fg").count(), 1)
