"""0.52.0, na tela: as Novidades dos jogos (o dono, com o print da ficha de um jogo: «Criar opção para novidades para que a
IA veja as novidades do jogo, ter uma aba de pesquisas com ia e lá vai aparecer lá os jogos com novidades e opção de buscar
as novidades, igual o pesquisar por ia do inventaria»; «E na tela de config poder definir a cada x tempo receber alerta as
novidades e quem recebe»). A IA simulada (novidades inventadas) e jogos inventados do IGDB de mentira."""
import time
import unittest

from tests import test_tela as T
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Novidades(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    padrao = T.TestTela.padrao

    def setUp(self):
        T.TestTela.setUp(self)
        S.guardar_igdb(T.apoio.IGDB_ID, T.apoio.IGDB_SEGREDO)
        S.NOV_JOB.update(ativo=False, feitos=0, total=0, com=0, erro="", fim="")
        S.AVISOS.enviados.clear()
        self.torre = S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "person.ana")["titulo"]["id"]
        self.jogado = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "visto"}, "person.beto")["titulo"]["id"]

    def abrir(self, largura=390, tema="dark"):
        pg = T.TestTela.abrir(self, largura, tema)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        return pg

    def esperar(self, cond, oque):
        for _ in range(100):
            if cond():
                return
            time.sleep(0.05)
        self.fail(oque)

    def opcoes(self, pg):
        pg.click("#nav [data-v=mais]" if pg.viewport_size["width"] < 1000 else "#lado [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")

    def test_desligado_nada_aparece(self):
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.locator("[data-a=ir-pesquisas]").count(), 0, "sem a linha das Pesquisas da IA")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        sw = "[data-a=aj][data-k=novidades]"
        self.assertEqual(pg.get_attribute(sw, "aria-checked"), "false", "desligada de início")
        self.assertEqual(pg.locator("#novidades .sub-box").count(), 0)
        self.assertIn("A IA acha as atualizações, temporadas, expansões, eventos e o fim dos servidores", pg.inner_text("#novidades"))
        # a ficha do jogo sem a seção
        pg.click("#nav [data-v=buscar]")
        pg.click(f"[data-a=abrir][data-id={self.torre}]")
        pg.wait_for_selector(".folha .topo-tit")
        self.assertEqual(pg.locator(".folha .nov-campo").count(), 0)
        # sem o Usar IA, o cartão some
        d = S.ler()
        d["ajustes"].update(ia=False, novidades=True)
        S.salvar(d)
        pg = self.abrir()
        self.opcoes(pg)
        self.assertEqual(pg.locator("#novidades").count(), 0, "sem a IA, sem o cartão")
        pg.click("#nav [data-v=mais]")
        self.assertEqual(pg.locator("[data-a=ir-pesquisas]").count(), 0)

    def test_novidades_no_celular(self):
        pg = self.abrir()
        self.opcoes(pg)
        pg.click("[data-a=aj][data-k=novidades]")
        pg.wait_for_selector("#novidades .sub-box #nov-cada")
        self.assertEqual(pg.input_value("#nov-cada"), "7", "Toda semana de início")
        self.assertEqual(pg.input_value("#nov-hora"), "10:00")
        self.assertEqual(pg.locator("#novidades .nov-quando .campo").count(), 2, "o Conferir a cada e o Horário lado a lado")
        pg.select_option("#nov-cada", "3")
        self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 3, "o Conferir a cada guardado")
        pg.select_option("#nov-hora", "08:30")
        self.esperar(lambda: S.ler()["ajustes"]["nov_hora"] == "08:30", "o Horário guardado")
        pg.click("[data-a=aj][data-k=nov_aviso]")
        pg.wait_for_selector("[data-a=nov-pessoa]")
        self.assertEqual(pg.locator("[data-a=nov-pessoa].on").count(), 0, "ninguém escolhido de início")
        self.assertIn("Ninguém escolhido", pg.inner_text("#novidades"))
        self.assertIn("sem celular", pg.inner_text("[data-a=nov-pessoa][data-v='person.beto']"))
        pg.click("[data-a=nov-pessoa][data-v='person.ana']")
        pg.wait_for_selector("[data-a=nov-pessoa][data-v='person.ana'].on")
        self.assertEqual(S.ler()["ajustes"]["nov_para"], ["person.ana"])
        pg.click("[data-a=nov-pessoa][data-v='person.beto']")
        pg.wait_for_function("() => document.querySelector('#novidades').textContent.includes('Sem celular para Beto')")
        pg.click("[data-a=nov-pessoa][data-v='person.beto']")
        pg.wait_for_selector("[data-a=nov-pessoa][data-v='person.beto']:not(.on)")
        pg.click("[data-a=nov-grandes][data-v='0']")
        pg.wait_for_selector("[data-a=nov-grandes][data-v='0'].on")
        self.assertFalse(S.ler()["ajustes"]["nov_grandes"])
        # 0.60.1 (o dono: «Cards fora do padrão»): o quadro recuado do PADROES.md, com a borda toda, os cantos e um tom
        # diferente do cartão (não a linha só na esquerda); o de dentro, no tom do cartão; a frase do Avisar de em cima
        caixa = pg.evaluate("""() => [...document.querySelectorAll('#novidades .sub-box')].map(x => {
            const c = getComputedStyle(x); return [c.borderTopWidth, c.borderLeftWidth, c.borderRadius, c.backgroundColor]; })""")
        fundo = pg.evaluate("getComputedStyle(document.querySelector('#novidades')).backgroundColor")
        self.assertEqual(len(caixa), 2, "o das Novidades e, dentro, o do Avisar no celular")
        for topo, esq, canto, _ in caixa:
            self.assertEqual((topo, esq, canto), ("1px", "1px", "14px"))
        self.assertNotEqual(caixa[0][3], fundo, "o quadro recuado um tom acima do cartão")
        self.assertEqual(caixa[1][3], fundo, "o de dentro, no tom do cartão")
        campo = pg.locator("#novidades .campo", has=pg.locator("[data-a=nov-grandes]"))
        self.assertEqual(campo.evaluate("c => [...c.children].map(x => x.className).join(' | ')").split(" | ")[-1], "escolhas",
                         "nada embaixo dos botões")
        self.assertEqual(campo.locator(".nota").inner_text(), "As grandes são temporada nova, expansão e fim dos servidores.")
        # 0.63.1 (o dono: "botão testar no meu celular deixar na largura completa"): no celular e no computador
        for w in (390, 1280):
            pg.set_viewport_size({"width": w, "height": 900})
            larg = pg.evaluate("""() => { const b = document.querySelector('[data-a=nov-testar]'), c = b.closest('.sub-box');
                const s = getComputedStyle(c); return [b.getBoundingClientRect().width, c.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight)]; }""")
            self.assertLess(abs(larg[0] - larg[1]), 2, f"a largura toda a {w} px")
            # 0.71.0 (achado na revisão dos padrões: o «Avisar de» com 52 px e as pessoas com 50): todos da mesma altura; o
            # «Só as grandes» quebrava em duas linhas dentro dos dois quadros recuados e virou «Grandes»
            alt = pg.evaluate("""() => [...document.querySelectorAll('#novidades [data-a=nov-grandes], #novidades [data-a=nov-pessoa]')]
                .map(b => [b.dataset.a, Math.round(b.getBoundingClientRect().height * 10) / 10, b.textContent.trim()])""")
            self.assertEqual(len({x[1] for x in alt}), 1, f"a {w} px, os botões do Avisar de e de Quem recebe da mesma altura: {alt}")
        pg.set_viewport_size({"width": 390, "height": 900})
        pg.click("[data-a=nov-testar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('celular')")
        self.assertEqual(S.AVISOS.enviados[-1][0], "mobile_app_celular_da_ana")
        self.padrao(pg, "Opções com as Novidades dos jogos")
        # Mais › Pesquisas da IA
        pg.click("#nav [data-v=mais]")
        linha = pg.locator("[data-a=ir-pesquisas]")
        self.assertIn("Novidades dos jogos, pela internet.", linha.inner_text())
        linha.click()
        pg.wait_for_selector("#nov-jogos .linha-tit")
        self.assertEqual(pg.inner_text("#app h1").strip(), "Pesquisas da IA")
        self.assertEqual(pg.get_attribute("#nav [data-v=mais]", "aria-current"), "page")
        self.assertEqual(pg.locator("#nov-jogos .linha-tit").count(), 1, "só o jogo em Quero jogar; o jogado, só pedindo")
        self.assertIn("Ainda não conferido", pg.inner_text("#nov-jogos"))
        pg.click("[data-a=nov-conferir]:not([data-todos])")  # 0.68.0: o Os que faltam
        pg.wait_for_function("() => document.querySelector('#nov-jogos').textContent.includes('3 novas de 3')", timeout=15000)
        pg.wait_for_selector("#nov-conferir .status:has-text('Última conferência')")
        self.padrao(pg, "Pesquisas da IA")
        # a ficha do jogo: as novidades, com o Novo, a data e a fonte
        pg.click(f"#nov-jogos [data-a=abrir][data-id={self.torre}]")
        pg.wait_for_selector(".folha .nov-campo .nov-lista li")
        self.assertEqual(pg.locator(".folha .nov-lista li").count(), 3)
        self.assertEqual(pg.locator(".folha .nov-lista .tag.novo").count(), 3, "novas: ainda não abertas")
        self.assertEqual(pg.get_attribute(".folha .nov-lista a", "href"), "https://exemplo.com/jogos/evento")
        self.assertIn("Buscar de novo", pg.inner_text(".folha .nov-campo"))
        self.padrao(pg, "A ficha do jogo com as novidades")
        self.esperar(lambda: not any(n.get("nova") for n in S.nov_ler()["jogos"][self.torre]["novidades"]), "abriu: deixam de ser novas")
        # 0.67.0: na ficha, o Apagar no lugar do Deixar de fora; o deixado de fora, de antes, continua na lista dele
        self.assertEqual(pg.locator(".folha [data-a=nov-acomp]").count(), 0)
        self.assertEqual(pg.locator(".folha [data-a=nov-apagar]").count(), 1)
        dados = S.nov_ler()
        dados["acompanhar"][self.torre] = False
        S.nov_gravar(dados)
        pg.click(".folha [data-a=nov-buscar]")
        pg.wait_for_selector(".folha [data-a=nov-buscar]:not([disabled])")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#nov-jogos details.nov-fora")
        self.assertIn("Deixados de fora (1)", pg.inner_text("#nov-jogos"))
        # 0.60.0 (o dono: "quem usou deve estar no mesmo padrão de como criar outra chave … revisar em todos os apps"): o
        # resumo dos Últimos pedidos: a seta (que gira ao abrir) e o ícone, fechado de início; aberto continua aberto
        RESUMO = """s => { const c = getComputedStyle(s), i = s.querySelectorAll('svg');
          return [c.display, c.listStyleType, c.fontWeight, c.gap, c.paddingTop, i.length, s.parentElement.open]; }"""
        # a tela pode se desenhar de novo logo depois do Buscar: espera o resumo novo, já com o estilo, e lê tudo de uma vez
        # (0.68.2: ler depois, numa segunda chamada, pegava às vezes o resumo de antes, já fora da tela, com o estilo vazio)
        got = pg.wait_for_function("() => { const s = document.querySelector('#nov-jogos details.nov-fora summary');"
                                   " if (!s || !s.isConnected || getComputedStyle(s).display !== 'inline-flex') return null;"
                                   " return (" + RESUMO + ")(s); }").json_value()
        self.assertEqual(got, ["inline-flex", "none", "600", "6px", "6px", 2, False])
        pg.click("#nov-jogos details.nov-fora summary")
        pg.wait_for_function("() => { const m = getComputedStyle(document.querySelector('#nov-jogos .nov-fora summary svg')).transform.match(/matrix\\(([^,]+), ([^,]+)/); return !!m && Math.abs(+m[1]) < 1e-6 && Math.abs(+m[2] - 1) < 1e-6; }")
        pg.click(f"#nov-jogos .nov-fora [data-a=abrir][data-id={self.torre}]")
        pg.wait_for_selector(".folha")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.assertTrue(pg.eval_on_selector("#nov-jogos details.nov-fora", "d => d.open"), "a tela se desenha de novo: aberto continua aberto")
        self.assertIn("Nenhum jogo acompanhado", pg.inner_text("#nov-jogos"))

    def test_jogado_acompanhado_e_computador(self):
        d = S.ler()
        d["ajustes"].update(novidades=True)
        S.salvar(d)
        pc = self.abrir(1280, "light")
        pc.click("#lado [data-v=mais]")
        self.assertIn("pesquisas", pc.evaluate("[...document.querySelectorAll('.linha-card .linha')].map(b => b.dataset.tela)"), "no Mais, também no computador")
        pc.click("[data-a=ir-pesquisas]")
        pc.wait_for_selector("#nov-jogos .linha-tit")
        pc.click("#nov-jogos [data-a=abrir]")
        pc.wait_for_selector(".folha .nov-campo")
        self.assertIn("Ainda não conferido", pc.inner_text(".folha .nov-campo"))
        pc.click(".folha [data-a=nov-buscar]")
        pc.wait_for_selector(".folha .nov-lista li")
        self.padrao(pc, "A ficha do jogo no computador")
        pc.keyboard.press("Escape")
        # o jogado: 0.67.0, sem o Acompanhar na ficha (a fase Acompanhando, no Andamento, é que segue o jogo zerado)
        pc.click("#lado [data-v=buscar]")
        pc.click(f"[data-a=abrir][data-id={self.jogado}]")
        pc.wait_for_selector(".folha .topo-tit")
        self.assertEqual(pc.locator(".folha [data-a=nov-acomp]").count(), 0)

    def test_068_procurar_todos_os_que_faltam_e_limpar(self):
        """0.68.0 (o dono, com o print do Conferir novidades: "igual pesquisas da IA, ter a opção só os que faltam a opção de
        deletar as novidades, campo de pesquisar, campo de fechar tudo e abrir tudo, tirar o conferir tudo de verde")."""
        d = S.ler()
        d["ajustes"].update(novidades=True)
        S.salvar(d)
        ilha = S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "")["titulo"]["id"]
        agora = S.agora_iso()
        S.nov_gravar({"acompanhar": {self.jogado: False}, "jogos": {
            self.torre: {"at": agora, "novidades": [dict(tipo="evento", titulo="Evento inventado", fonte_url="https://exemplo.com/e", site="exemplo.com")]},
            ilha: {"at": agora, "novidades": []}}})
        for w in (390, 1280):
            pg = self.abrir(w)
            pg.click("#nav [data-v=mais]" if w < 1000 else "#lado [data-v=mais]")
            pg.click("[data-a=ir-pesquisas]")
            pg.wait_for_selector("#nov-jogos .linha-tit")
            # o Procurar no alto, com o Abrir tudo e o Fechar tudo à direita
            pg.wait_for_selector(".busca-linha #bq-pesq")
            pg.wait_for_selector(".busca-linha .dobrar-tudo:not([hidden])")
            # o Todos e o Os que faltam: de contorno (nenhum verde), do mesmo tamanho, lado a lado
            bts = pg.locator("#nov-conferir [data-a=nov-conferir]")
            self.assertEqual([t.strip() for t in bts.all_inner_texts()], ["Todos", "Os que faltam"])
            self.assertEqual(pg.locator("#nov-conferir .btn.pri").count(), 0, "nada de verde")
            self.assertEqual(pg.locator("#nov-conferir .btn.out[data-a=nov-conferir]").count(), 2)
            b0, b1 = bts.nth(0).bounding_box(), bts.nth(1).bounding_box()
            self.assertLess(abs(b0["width"] - b1["width"]), 2)
            self.assertLess(abs(b0["y"] - b1["y"]), 1)
            self.padrao(pg, f"Pesquisas da IA 0.68.0 a {w} px")
            # procurando: só as linhas que casam; sem o Conferir e o Limpar; nada casa, a frase
            pg.fill("#bq-pesq", "ilha")
            vis = [x.strip() for x in pg.locator("#nov-jogos .linha-tit:visible b").all_inner_texts()]
            self.assertEqual(vis, ["Ilha dos Ventos"])
            self.assertTrue(pg.locator("#nov-conferir").is_hidden() and pg.locator("#nov-limpar").is_hidden())
            pg.fill("#bq-pesq", "nada assim")
            self.assertTrue(pg.locator("[data-bq-vazio=pesq]").is_visible())
            pg.click("[data-a=bq-limpar][data-v=pesq]")
            pg.wait_for_selector("#nov-conferir:visible")
            self.assertEqual(pg.locator("#nov-jogos .linha-tit:visible").count(), 2)
            pg.close()
        # o Os que faltam: os dois de há pouco ficam; o Todos confere os dois de novo
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-pesquisas]")
        pg.wait_for_selector("#nov-conferir [data-a=nov-conferir]:not([disabled])")
        pg.click("#nov-conferir [data-a=nov-conferir]:not([data-todos])")
        self.esperar(lambda: S.NOV_JOB["fim"] and not S.NOV_JOB["ativo"], "o Os que faltam acabou")
        self.assertEqual(S.NOV_JOB["total"], 0)
        S.NOV_JOB["fim"] = ""
        pg.wait_for_selector("#nov-conferir [data-a=nov-conferir][data-todos]:not([disabled])")
        pg.click("#nov-conferir [data-a=nov-conferir][data-todos]")
        self.esperar(lambda: S.NOV_JOB["fim"] and not S.NOV_JOB["ativo"], "o Todos acabou")
        self.assertEqual(S.NOV_JOB["total"], 2)
        # o Limpar: pergunta antes; apagadas, os jogos voltam a Ainda não conferido e o Limpar fica sem o que apagar
        pg.wait_for_selector("#nov-limpar [data-a=conf][data-v=nov-limpar]:not([disabled])")
        pg.click("#nov-limpar [data-a=conf][data-v=nov-limpar]")
        self.assertIn("Apagar as novidades achadas de todos os jogos?", pg.inner_text("#nov-limpar .conf-box"))
        pg.click("#nov-limpar .conf-box [data-a=nov-limpar]")
        pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Novidades apagadas.')")
        self.assertEqual(S.nov_ler()["jogos"], {})
        self.assertFalse(S.nov_ler()["acompanhar"][self.jogado], "o Deixar de fora fica")
        self.assertEqual(pg.inner_text("#nov-jogos").count("Ainda não conferido"), 2)
        self.assertTrue(pg.locator("#nov-limpar [data-a=conf][data-v=nov-limpar]").is_disabled())
        pg.close()

    def test_estados_da_lista_e_os_erros(self):
        """A ordem das Pesquisas da IA (as novas primeiro, depois as com novidade, as não conferidas e as sem nada novo),
        as novidades sem data, só com o mês ou o ano e sem resumo, a conferência que deu erro e a que não achou nada, a
        leitura que falha (sem pedir de novo a cada desenho), o Quem recebe sem pessoas e sem celular, e o Só quando eu pedir."""
        d = S.ler()
        d["ajustes"].update(novidades=True)
        torre = next(t for t in d["titulos"] if t["id"] == self.torre)
        d["titulos"].append(dict(torre, id="t000000a5", nome="Vale Inventado"))
        S.salvar(d)
        dois = S.adicionar({"tipo": "jogo", "igdb": 702, "situacao": "quero"}, "")["titulo"]["id"]
        ilha = S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "")["titulo"]["id"]
        S.adicionar({"tipo": "jogo", "igdb": 704, "situacao": "quero"}, "")
        at = "2026-11-23T10:00:00"
        n = lambda tipo, titulo, **x: dict(tipo=tipo, titulo=titulo, fonte_url="https://exemplo.com/jogos/" + tipo, site="exemplo.com", **x)  # noqa: E731
        S.nov_gravar({"acompanhar": {self.jogado: False}, "jogos": {
            dois: {"at": at, "novidades": [n("temporada", "Temporada inventada", data="2026-11-20", resumo="Um mapa novo.", nova=True)]},
            self.torre: {"at": at, "novidades": [n("expansao", "Expansão inventada", data="2026-10"), n("misterio", "Coisa inventada", data="2027"),
                                                 n("evento", "Evento sem data")]},
            ilha: {"at": at, "novidades": [n("atualizacao", "Atualização inventada", data="2026-11-02", resumo="Corrige quedas.")]},
            "t000000a5": {"at": at, "novidades": []}}})
        S.NOV_JOB.update(erro="A IA não respondeu.")
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-pesquisas]")
        pg.wait_for_selector("#nov-jogos .linha-tit")
        txt = pg.inner_text("#nov-jogos")
        ordem = [txt.index(x) for x in ("Torre do Relógio 2", "Ilha dos Ventos", "Torre do Relógio 3", "Torre do Relógio Remasterizado", "Vale Inventado")]
        self.assertEqual(ordem, sorted(ordem), txt)
        for s in ("1 nova de 1", "1 novidade", "3 novidades", "Ainda não conferido", "Nada novo", "Deixados de fora (1)"):
            self.assertIn(s, txt)
        self.assertEqual(pg.inner_text("#nov-conferir .status.erro").strip(), "A IA não respondeu.")
        self.padrao(pg, "Pesquisas da IA com os estados")
        # a ficha: o mês, o ano, sem data e sem resumo; o tipo que a tela não conhece é Novidade
        pg.click(f"#nov-jogos [data-a=abrir][data-id={self.torre}]")
        pg.wait_for_selector(".folha .nov-lista li")
        lis = pg.locator(".folha .nov-lista li").all_inner_texts()
        self.assertIn("out. 2026", lis[0])
        self.assertIn("Expansão", lis[0])
        self.assertEqual(pg.locator(".folha .nov-lista li >> nth=0").locator(".tag.grande").count(), 1, "a expansão é grande")
        self.assertIn("Novidade", lis[1])
        self.assertIn("2027", lis[1])
        self.assertEqual(pg.locator(".folha .nov-lista li >> nth=2").locator(".nov-data").count(), 0, "sem data")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # abrir o com novidade nova, com a gravação do visto falhando: nada quebra, e ela continua nova
        falhas = []

        def so_o_visto(rota):
            if rota.request.method == "POST":
                falhas.append(1)
                return rota.fulfill(status=500, content_type="application/json", body='{"erro": "Sem gravar agora."}')
            return rota.continue_()
        pg.route(lambda u: u.endswith("/api/novidades"), so_o_visto)
        pg.click(f"#nov-jogos [data-a=abrir][data-id={dois}]")
        pg.wait_for_selector(".folha .nov-lista .tag.novo")
        self.esperar(lambda: falhas, "o visto pedido")
        self.assertTrue(S.nov_ler()["jogos"][dois]["novidades"][0]["nova"])
        # o Buscar de novo e o Apagar (0.67.0) que falham: o erro no aviso de baixo, e a ficha continua
        for bt in (".folha [data-a=nov-buscar]", ".folha [data-a=nov-apagar]"):
            antes = len(falhas)
            pg.click(bt)
            pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Sem gravar agora.')")
            self.esperar(lambda: len(falhas) > antes, bt)
            pg.wait_for_selector(".folha [data-a=nov-buscar]:not([disabled])")
        self.assertIsNone(S.nov_ler()["acompanhar"].get(dois))
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.close()
        # a conferência que não achou nada nova; a leitura que falha: o erro, sem pedir de novo a cada desenho
        S.NOV_JOB.update(erro="")
        dados = S.nov_ler()
        dados["ultima"] = {"at": at, "jogos": 5, "com": 0, "auto": True}
        S.nov_gravar(dados)
        pg = self.abrir()
        pedidos = []

        def ler_falha(rota):
            pedidos.append(1)
            return rota.fulfill(status=500, content_type="application/json", body='{"erro": "Sem as novidades agora."}')
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-pesquisas]")
        pg.wait_for_selector("#nov-conferir .status")
        self.assertIn("5 jogos, nada novo", pg.inner_text("#nov-conferir .status"))
        pg.route(lambda u: u.endswith("/api/novidades"), ler_falha)
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-pesquisas]")
        pg.wait_for_function("() => document.querySelector('#nov-jogos').textContent.includes('Sem as novidades agora.')")
        pg.wait_for_timeout(300)
        self.assertEqual(len(pedidos), 1, "um pedido só")
        pg.click("#nav [data-v=buscar]")
        pg.click(f"[data-a=abrir][data-id={self.torre}]")
        pg.wait_for_selector(".folha .nov-campo")
        self.assertIn("Sem as novidades agora.", pg.inner_text(".folha .nov-campo"))
        self.assertEqual(len(pedidos), 1)
        pg.close()
        # o Quem recebe: sem as pessoas (a leitura falhou) e sem o celular de quem está na tela
        d = S.ler()
        d["ajustes"].update(nov_aviso=True)
        S.salvar(d)
        pg = self.abrir()
        pg.route("**/api/novidades/pessoas", lambda r: r.fulfill(status=500, content_type="application/json", body='{"erro": "Fora do ar."}'))
        self.opcoes(pg)
        pg.wait_for_function("() => document.querySelector('#novidades').textContent.includes('Nenhuma pessoa da casa')")
        self.assertIn("Sua conta não está ligada a uma pessoa no Home Assistant", pg.inner_text("#novidades"))
        self.assertTrue(pg.is_disabled("[data-a=nov-testar]"))
        pg.close()
        pg = self.abrir()
        pessoas = '{"pessoas": [{"id": "person.ana", "nome": "Ana Lima", "celular": false, "eu": true}]}'
        pg.route("**/api/novidades/pessoas", lambda r: r.fulfill(status=200, content_type="application/json", body=pessoas))
        self.opcoes(pg)
        pg.wait_for_function("() => document.querySelector('#novidades').textContent.includes('Nenhum celular ligado a você')")
        self.assertTrue(pg.is_disabled("[data-a=nov-testar]"))
        self.assertIn("Ana", pg.inner_text("[data-a=nov-pessoa]"))
        # Só quando eu pedir: sem o Horário e sem o Avisar no celular
        pg.select_option("#nov-cada", "0")
        pg.wait_for_selector("#nov-hora", state="detached")
        self.assertEqual(pg.locator("[data-a=aj][data-k=nov_aviso]").count(), 0)
        self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 0, "o Só quando eu pedir guardado")
        self.padrao(pg, "Só quando eu pedir")
