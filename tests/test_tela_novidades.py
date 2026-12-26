"""0.52.0, na tela: as Novidades dos jogos (o dono, com o print da ficha de um jogo: «Criar opção para novidades para que a
IA veja as novidades do jogo, ter uma aba de pesquisas com ia e lá vai aparecer lá os jogos com novidades e opção de buscar
as novidades, igual o pesquisar por ia do inventaria»; «E na tela de config poder definir a cada x tempo receber alerta as
novidades e quem recebe»). A IA simulada (novidades inventadas) e jogos inventados do IGDB de mentira."""
import time
import unittest

from tests import apoio, test_tela as T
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

    def celular(self):
        """Um celular de verdade: o toque, sem o mouse (o app não abre o teclado sozinho)."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        return pg

    def marcadas(self, pg, cartao="#novidades"):
        return pg.eval_on_selector_all(cartao + " [data-a=cada].on", "l => l.map(b => b.innerText.trim())")

    def tocar(self, pg, campo):
        """O toque no número, que já o marca (o que se escreve entra no lugar dele)."""
        pg.click(campo)
        pg.wait_for_function("c => { const i = document.querySelector(c); return i === document.activeElement && i.selectionStart === 0 && i.selectionEnd === i.value.length; }", arg=campo)

    def test_o_outro_do_conferir_a_cada(self):
        """0.75.0 (o dono: "todos esses casos deve ter uma opção 'Outros' para que a pessoa tenha a libverdade total de indicar a
        cada quantos dias ela quer fazer"; "os padrões estão legais, mas tem lugares que não tem esse 'Outro'"): os botões, com o
        Outro no fim, e o número de dias logo abaixo dele."""
        S.mudar_ajustes({"novidades": True})
        bt, campo, erro = "#novidades [data-a=cada][data-v='{}']".format, "#cada-nov_cada", "#cada-nov_cada-erro"
        for largura in (390, 1280):
            with self.subTest(largura=largura):
                S.mudar_ajustes({"nov_cada": 7})
                pg = self.celular() if largura == 390 else self.abrir(largura)
                self.opcoes(pg)
                pg.wait_for_selector(bt("outro"))
                self.assertEqual(pg.eval_on_selector_all("#novidades [data-a=cada]", "l => l.map(b => b.innerText.trim())"),
                                 ["Só quando eu pedir", "Todo dia", "A cada 3 dias", "Toda semana", "A cada 15 dias", "Todo mês", "Outro"])
                self.assertEqual((self.marcadas(pg), pg.locator(campo).count()), (["Toda semana"], 0))
                # o toque no Outro abre o número com o que está guardado, e nada muda
                pg.click(bt("outro"))
                pg.wait_for_selector(campo)
                self.assertEqual((self.marcadas(pg), pg.input_value(campo)), (["Outro"], "7"))
                self.assertEqual(pg.evaluate("document.activeElement.id"), "cada-nov_cada" if largura > 1000 else "", "no celular, nada abre o teclado sozinho")
                self.assertTrue(pg.is_hidden(erro))
                # o toque no campo já marca o número: escrever troca
                self.tocar(pg, campo)
                pg.keyboard.type("400")
                self.assertEqual((pg.input_value(campo), pg.inner_text(erro), pg.get_attribute(campo, "aria-invalid")), ("400", "De 1 a 365 dias.", "true"))
                pg.wait_for_timeout(1000)
                self.assertEqual(S.ler()["ajustes"]["nov_cada"], 7, "fora da faixa: nada gravado")
                # só os números entram; um instante depois da última tecla, grava, com a pessoa ainda no campo
                for _ in range(3):
                    pg.keyboard.press("Backspace")
                pg.keyboard.type("1a0")
                self.assertEqual((pg.input_value(campo), pg.is_hidden(erro), pg.get_attribute(campo, "aria-invalid")), ("10", True, None))
                self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 10, "o número da pessoa guardado")
                pg.wait_for_function("() => document.querySelector('#toast').textContent.includes('Conferir a cada 10 dias.')")
                self.assertEqual((self.marcadas(pg), pg.evaluate("document.activeElement.id")), (["Outro"], "cada-nov_cada"))
                self.padrao(pg, f"o Outro {largura}")
                # de volta: o que não é uma das prontas abre com o Outro marcado e o número no campo
                pg.close()
                pg = self.abrir(largura)
                self.opcoes(pg)
                pg.wait_for_selector(campo)
                self.assertEqual((self.marcadas(pg), pg.input_value(campo)), (["Outro"], "10"))
                # uma das prontas fecha o Outro
                pg.click(bt(3))
                pg.wait_for_selector(bt(3) + ".on")
                self.assertEqual((self.marcadas(pg), pg.locator(campo).count(), S.ler()["ajustes"]["nov_cada"]), (["A cada 3 dias"], 0, 3))
                # um número que é uma das prontas: ao sair do campo (o Enter), ela fica marcada e o Outro fecha
                pg.click(bt("outro"))
                self.tocar(pg, campo)
                pg.keyboard.type("15")
                pg.keyboard.press("Enter")
                pg.wait_for_selector(bt(15) + ".on")
                self.assertEqual((self.marcadas(pg), pg.locator(campo).count(), S.ler()["ajustes"]["nov_cada"]), (["A cada 15 dias"], 0, 15))
                # o número pela metade e, logo em seguida, uma pronta: vale a pronta
                pg.click(bt("outro"))
                self.tocar(pg, campo)
                pg.keyboard.type("20")
                pg.click(bt(1))
                pg.wait_for_selector(bt(1) + ".on")
                pg.wait_for_timeout(1100)
                self.assertEqual((self.marcadas(pg), S.ler()["ajustes"]["nov_cada"]), (["Todo dia"], 1))
                # apagou o número e saiu: a frase diz o que vale, e o guardado fica
                pg.click(bt("outro"))
                self.tocar(pg, campo)
                pg.keyboard.press("Backspace")
                pg.click("#novidades .card-cab, #novidades h2")
                pg.wait_for_function("() => { const e = document.querySelector('#cada-nov_cada-erro'); return e && !e.hidden; }")
                self.assertEqual(S.ler()["ajustes"]["nov_cada"], 1)
                pg.close()

    def test_o_outro_grava_ao_sair_da_tela(self):
        """0.75.0: escrever o número e já tocar noutra tela não perde o que foi escrito; sem escrever, o Outro fecha na volta."""
        S.mudar_ajustes({"novidades": True, "nov_cada": 0})
        pg = self.abrir()
        self.opcoes(pg)
        pg.click("#novidades [data-a=cada][data-v=outro]")
        self.assertEqual(pg.input_value("#cada-nov_cada"), "", "só quando pedir: sem número")
        self.assertEqual(pg.locator("#nov-hora").count(), 0)
        pg.click("#cada-nov_cada")
        pg.keyboard.type("90")
        pg.click("#nav [data-v=agora]")
        self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 90, "o número da pessoa guardado")
        S.mudar_ajustes({"nov_cada": 7})
        pg.reload()
        pg.wait_for_selector("#app .card")
        self.opcoes(pg)
        pg.click("#novidades [data-a=cada][data-v=outro]")
        pg.click("#cada-nov_cada")
        pg.click("[data-a=aba][data-v=dados]")
        pg.wait_for_timeout(400)
        pg.click("[data-a=aba][data-v=opcoes]")
        self.assertEqual(self.marcadas(pg), ["Toda semana"])

    def guardar(self, **jogos):
        """As novidades de cada jogo, inventadas: 1 é a que ninguém leu ainda."""
        S.nov_gravar({"acompanhar": {}, "jogos": {i: {"at": S.agora_iso(), "novidades": [
            dict({"tipo": "evento", "titulo": f"Evento inventado {k + 1}", "fonte_url": "https://exemplo.com/n", "site": "exemplo.com"}, **({"nova": True} if nova else {}))
            for k, nova in enumerate(novas)]} for i, novas in jogos.items()}})

    # o cartão (cada linha com o que está embaixo do nome), o número e o nome lido da barra que aparece
    AGORA = """() => { const b = document.querySelector(innerWidth < 1000 ? '#nav [data-v=agora]' : '#lado .side-link[data-v=agora]'), s = b.querySelector('.side-badge');
        return { linhas: [...document.querySelectorAll('#para-ler .linha-tit')].map(l => [l.querySelector('b').textContent, l.querySelector('small').textContent]),
                 numero: s ? s.textContent : '', dito: b.getAttribute('aria-label') }; }"""

    def agora(self, pg, linhas, numero, dito):
        esperado = {"linhas": linhas, "numero": numero, "dito": dito}
        for _ in range(120):
            achou = pg.evaluate(self.AGORA)
            if achou == esperado:
                return
            pg.wait_for_timeout(50)
        self.assertEqual(achou, esperado)

    def test_0_75_novidades_para_ler_e_o_numero_do_agora(self):
        """0.75.0 (o dono, do número vermelho do Agora: "tudo que eu preciso tomar alguma ação"; "tem que mostrar no agora também
        as novidades pendentes de leitura lá das pesquisas por IA"): o cartão Novidades para ler, uma linha por jogo com
        novidade nova; o número ao lado do Agora é quantas linhas ele tem; a ficha marca como lidas e a linha sai na hora."""
        ilha = S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "quero"}, "person.beto")["titulo"]["id"]
        rio = S.adicionar({"tipo": "jogo", "igdb": 709, "situacao": "quero"}, "")["titulo"]["id"]
        S.mudar_ajustes({"novidades": True})
        nome = {t["id"]: t["nome"] for t in S.ler()["titulos"]}
        for largura, tema in ((390, "dark"), (1280, "light")):
            with self.subTest(largura=largura):
                self.guardar(**{self.torre: (1, 1, 0), ilha: (1,), rio: (0,), self.jogado: (1,)})
                pg = self.abrir(largura, tema)
                # só os acompanhados com novidade nova; o jogado e o já lido, não
                self.agora(pg, [[nome[ilha], "1 nova"], [nome[self.torre], "2 novas"]], "2", "Agora: 2 itens precisam de atenção")
                self.assertEqual(pg.inner_text("#para-ler h2").strip(), "Novidades para ler 2")
                self.padrao(pg, "Agora com as Novidades para ler")
                # o desenho do ResolvIA, legível nos dois temas
                m = pg.evaluate("""() => { const s = [...document.querySelectorAll('.side-badge')].find(x => x.offsetWidth), c = getComputedStyle(s), r = s.getBoundingClientRect();
                    const lum = t => { const v = t.match(/[\\d.]+/g).slice(0, 3).map(x => x / 255).map(x => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
                    const a = lum(c.color), b = lum(c.backgroundColor);
                    return [r.width, r.height, c.borderRadius, c.fontWeight, c.fontSize, s.getAttribute('aria-hidden'), (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)]; }""")
                self.assertEqual(m[:6], [22, 20, "11px", "600", "13px", "true"])
                self.assertGreater(m[6], 4.5, "o número se lê")
                # em qualquer tela o número continua; a ficha mostra o que é novo, e a linha e o número já caem
                pg.click("#nav [data-v=buscar]" if largura < 1000 else "#lado [data-v=buscar]")
                self.agora(pg, [], "2", "Agora: 2 itens precisam de atenção")
                pg.click("#nav [data-v=agora]" if largura < 1000 else "#lado .side-link[data-v=agora]")
                pg.click(f"#para-ler [data-a=abrir][data-id={self.torre}]")
                pg.wait_for_selector(".folha .nov-lista li")
                self.assertEqual(pg.locator(".folha .nov-lista .tag.novo").count(), 2, "o Novo, desta vez")
                self.agora(pg, [[nome[ilha], "1 nova"]], "1", "Agora: 1 item precisa de atenção")
                self.esperar(lambda: not S.NV.novas(S.nov_ler()["jogos"][self.torre]), "lidas no servidor")
                pg.keyboard.press("Escape")
                pg.wait_for_selector(".folha", state="detached")
                self.agora(pg, [[nome[ilha], "1 nova"]], "1", "Agora: 1 item precisa de atenção")
                # a última: o cartão e o número somem
                pg.click("#para-ler .tit")
                pg.wait_for_selector(".folha .nov-lista .tag.novo")
                self.agora(pg, [], "", None)
                # antes de o guardar() da outra largura escrever por cima: a marcação que estava a caminho apagava as dele
                self.esperar(lambda: not S.NV.novas(S.nov_ler()["jogos"][ilha]), "a última lida no servidor")
                pg.keyboard.press("Escape")
                self.agora(pg, [], "", None)
                self.assertEqual(pg.locator("#para-ler").count(), 0)
                pg.close()

    def test_0_78_so_conta_como_lida_quando_aparece(self):
        """0.78.0 (o dono: "no agora do odisseia tem que mostrar as novidades de jogos pendentes de leitura"): com a seção
        Novidades fechada neste aparelho, ou lá embaixo, abrir a ficha não dá as novidades como lidas; aberta e à vista, dá. Pelo
        Agora, a ficha abre direto na seção, e o aparelho continua lembrando dela fechada."""
        S.mudar_ajustes({"novidades": True})
        nome = next(t["nome"] for t in S.ler()["titulos"] if t["id"] == self.torre)
        porler = lambda: S.NV.novas(S.nov_ler()["jogos"][self.torre])  # noqa: E731
        uma = ([[nome, "2 novas"]], "1", "Agora: 1 item precisa de atenção")
        pg = self.abrir(390)

        def ficha(fechada):
            """A ficha pela aba Mídias, não pelo Agora."""
            pg.click("#nav [data-v=buscar]")
            pg.click(f"#resultado [data-a=abrir][data-id={self.torre}]")
            pg.wait_for_selector(".folha .nov-campo" + (".fechado" if fechada else ":not(.fechado)"))
            pg.wait_for_selector(".folha .nov-lista li", state="attached")

        def recomeca(fechadas, altura=800):
            self.guardar(**{self.torre: (1, 1)})
            pg.evaluate("f => localStorage.setItem('odisseia-campos', JSON.stringify(f))", fechadas)
            apoio.tamanho(pg, 390, altura)
            pg.goto(self.base + "/")
            pg.wait_for_selector("#nav [data-v=agora]")
            self.agora(pg, *uma)
        # fechada neste aparelho: a ficha aberta não lê; abrir a seção, sim
        recomeca(["Novidades"])
        ficha(True)
        pg.wait_for_timeout(500)
        self.assertEqual((porler(), pg.inner_text("#nav .side-badge")), (2, "1"), "ninguém viu: continua por ler")
        pg.click(".folha .nov-campo [data-campo]")
        self.esperar(lambda: porler() == 0, "aberta e à vista: lidas")
        # lá embaixo, numa tela baixa: só depois de rolar até ela
        recomeca([], 420)
        ficha(False)
        pg.evaluate("document.querySelector('.folha-corpo').scrollTop = 0")
        self.assertTrue(pg.evaluate("document.querySelector('.folha .nov-lista li').getBoundingClientRect().top > innerHeight"), "a lista fora da tela")
        pg.wait_for_timeout(500)
        self.assertEqual(porler(), 2)
        pg.evaluate("document.querySelector('.folha .nov-lista li').scrollIntoView({ block: 'center' })")
        self.esperar(lambda: porler() == 0, "rolou até ela: lidas")
        # pelo Agora: direto na seção, aberta, também no aparelho que a tinha fechado (e continua lembrando)
        recomeca(["Novidades"], 420)
        pg.click("#para-ler .tit")
        pg.wait_for_selector(".folha .nov-campo:not(.fechado) .nov-lista .tag.novo")
        self.esperar(lambda: porler() == 0, "lidas")
        self.assertTrue(pg.evaluate("(() => { const r = document.querySelector('.folha .nov-lista li').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()"), "a primeira novidade à vista")
        self.padrao(pg, "a ficha direto nas Novidades")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-campos')"), '["Novidades"]')
        # o toque no título fecha, como em qualquer seção
        pg.click(".folha .nov-campo [data-campo]")
        pg.wait_for_selector(".folha .nov-campo.fechado")
        self.assertEqual(pg.evaluate("localStorage.getItem('odisseia-campos')"), '["Novidades"]')

    def test_0_75_o_numero_em_outro_aparelho_e_sem_gravar(self):
        """0.75.0: o que o Beto lê no celular dele (ou o que a conferência sozinha acha) muda o cartão e o número na tela aberta
        da Ana, na conferida de 20 em 20 s; e a leitura que não gravou volta."""
        S.mudar_ajustes({"novidades": True})
        self.guardar(**{self.torre: (0,)})
        nome = next(t["nome"] for t in S.ler()["titulos"] if t["id"] == self.torre)
        pg = self.nav.new_page(viewport={"width": 390, "height": 800})
        self.addCleanup(pg.close)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        pg.clock.install()
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.agora(pg, [], "", None)
        self.guardar(**{self.torre: (1, 1)})
        pg.clock.fast_forward("00:21")
        self.agora(pg, [[nome, "2 novas"]], "1", "Agora: 1 item precisa de atenção")
        # a ficha lê as novidades de agora antes de marcar: mostra as que chegaram depois de a tela abrir. Sem gravar, volta
        pg.route("**/api/novidades", lambda r: r.abort() if r.request.method == "POST" else r.continue_())
        pg.click("#para-ler .tit")
        pg.wait_for_selector(".folha .nov-lista .tag.novo")
        self.agora(pg, [], "", None)
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.clock.fast_forward("00:21")
        self.agora(pg, [[nome, "2 novas"]], "1", "Agora: 1 item precisa de atenção")
        pg.unroute("**/api/novidades")
        # lida em outro aparelho
        S.nov_mudar({"acao": "visto", "id": self.torre})
        pg.clock.fast_forward("00:21")
        self.agora(pg, [], "", None)
        # mais de 99
        d = S.ler()
        t = next(t for t in d["titulos"] if t["id"] == self.torre)
        d["titulos"] += [dict(t, id=f"t{k:08d}", igdb=9000 + k, nome=f"Jogo inventado {k}") for k in range(120)]
        S.salvar(d)
        self.guardar(**{f"t{k:08d}": (1,) for k in range(120)})
        pg.clock.fast_forward("00:21")
        pg.wait_for_function("() => (document.querySelector('#nav .side-badge') || {}).textContent === '99+'")
        self.assertEqual(pg.get_attribute("#nav [data-v=agora]", "aria-label"), "Agora: 120 itens precisam de atenção")

    def test_0_75_as_achadas_na_ficha_o_escondido_e_o_desligado(self):
        """0.75.0: o Buscar novidades com a ficha aberta já mostra o que achou: não vira linha do Agora; se a pessoa fechou antes
        da resposta, vira. O cartão escondido na Ordem dos cartões não conta, e com as Novidades desligadas ele nem existe."""
        S.mudar_ajustes({"novidades": True})
        nome = next(t["nome"] for t in S.ler()["titulos"] if t["id"] == self.torre)
        pg = self.abrir()
        ficha = f"#quero-jogar [data-a=abrir][data-id={self.torre}]"
        pg.click(ficha)
        pg.click(".folha [data-a=nov-buscar]:not([disabled])")
        pg.wait_for_function("() => document.querySelectorAll('.folha .nov-lista .tag.novo').length === 3")
        self.esperar(lambda: not S.NV.novas(S.nov_ler()["jogos"][self.torre]), "a ficha aberta: já lidas")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.agora(pg, [], "", None)
        # fechou antes da resposta
        S.nov_mudar({"acao": "apagar", "id": self.torre})
        presas = []
        pg.route("**/api/novidades", lambda r: presas.append(r) if r.request.method == "POST" else r.continue_())
        pg.click(ficha)
        pg.click(".folha [data-a=nov-buscar]:not([disabled])")
        self.esperar(lambda: pg.wait_for_timeout(20) or presas, "o pedido à IA")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        presas[0].continue_()
        pg.unroute("**/api/novidades")
        self.agora(pg, [[nome, "3 novas"]], "1", "Agora: 1 item precisa de atenção")
        # o cartão entra na Ordem dos cartões, depois do que a casa está vendo ou jogando; escondido, o número some
        cartoes = "[...document.querySelectorAll('.ord-linha .ord-nome')].map(b => b.textContent)"
        pg.click("[data-a=gr-ordem-abrir]")
        pg.wait_for_selector(".ord-lista")
        ordem = pg.evaluate(cartoes)
        i = ordem.index("Novidades para ler")
        self.assertEqual(ordem[i - 1:i + 2], ["Acompanhando", "Novidades para ler", "Novos episódios"])
        pg.click("[data-cartao=novidades] [data-a=gr-mostrar]")
        self.agora(pg, [], "", None)
        self.assertEqual(S.ler()["ajustes"]["agora_ocultos"], ["novidades"])
        pg.click("[data-cartao=novidades] [data-a=gr-mostrar]")
        self.agora(pg, [[nome, "3 novas"]], "1", "Agora: 1 item precisa de atenção")
        pg.keyboard.press("Escape")
        # desligadas: nem o cartão, nem o número, nem a linha na Ordem dos cartões
        self.opcoes(pg)
        pg.click("[data-a=aj][data-k=novidades]")
        self.agora(pg, [], "", None)
        pg.click("#nav [data-v=agora]")
        pg.click("[data-a=gr-ordem-abrir]")
        pg.wait_for_selector(".ord-lista")
        self.assertNotIn("Novidades para ler", pg.evaluate(cartoes))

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
        pg.wait_for_selector("#novidades .sub-box [data-a=cada]")
        self.assertEqual(self.marcadas(pg), ["Toda semana"], "de início")
        self.assertEqual(pg.input_value("#nov-hora"), "10:00")
        pg.click("#novidades [data-a=cada][data-v='3']")
        self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 3, "o Conferir a cada guardado")
        pg.wait_for_selector("#novidades [data-a=cada][data-v='3'].on")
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
            apoio.tamanho(pg, w, 900)
            larg = pg.evaluate("""() => { const b = document.querySelector('[data-a=nov-testar]'), c = b.closest('.sub-box');
                const s = getComputedStyle(c); return [b.getBoundingClientRect().width, c.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight)]; }""")
            self.assertLess(abs(larg[0] - larg[1]), 2, f"a largura toda a {w} px")
            # 0.71.0 (achado na revisão dos padrões: o «Avisar de» com 52 px e as pessoas com 50): todos da mesma altura; o
            # «Só as grandes» quebrava em duas linhas dentro dos dois quadros recuados e virou «Grandes»
            alt = pg.evaluate("""() => [...document.querySelectorAll('#novidades [data-a=nov-grandes], #novidades [data-a=nov-pessoa]')]
                .map(b => [b.dataset.a, Math.round(b.getBoundingClientRect().height * 10) / 10, b.textContent.trim()])""")
            self.assertEqual(len({x[1] for x in alt}), 1, f"a {w} px, os botões do Avisar de e de Quem recebe da mesma altura: {alt}")
        apoio.tamanho(pg, 390, 900)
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
        for _ in range(60):  # a rota só anda com a página: o visto sai quando a novidade aparece na tela
            if falhas:
                break
            pg.wait_for_timeout(50)
        self.assertTrue(falhas, "o visto pedido")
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
        # o Quem recebe: a leitura que falhou diz por quê (0.75.2: antes, «Nenhuma pessoa da casa»), a casa sem pessoas e a pessoa
        # da tela sem o celular
        d = S.ler()
        d["ajustes"].update(nov_aviso=True)
        S.salvar(d)
        pg = self.abrir()
        pg.route("**/api/novidades/pessoas", lambda r: r.fulfill(status=500, content_type="application/json", body='{"erro": "Fora do ar."}'))
        self.opcoes(pg)
        pg.wait_for_selector("#novidades:has-text('Fora do ar.') [data-a=falta-de-novo][data-v=pessoas]")
        self.assertNotIn("Sua conta não está ligada", pg.inner_text("#novidades"))
        self.assertTrue(pg.is_disabled("[data-a=nov-testar]"))
        pg.route("**/api/novidades/pessoas", lambda r: r.fulfill(status=200, content_type="application/json", body='{"pessoas": []}'))
        pg.click("#novidades [data-a=falta-de-novo]")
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
        pg.click("#novidades [data-a=cada][data-v='0']")
        pg.wait_for_selector("#nov-hora", state="detached")
        self.assertEqual(pg.locator("[data-a=aj][data-k=nov_aviso]").count(), 0)
        self.esperar(lambda: S.ler()["ajustes"]["nov_cada"] == 0, "o Só quando eu pedir guardado")
        self.padrao(pg, "Só quando eu pedir")
