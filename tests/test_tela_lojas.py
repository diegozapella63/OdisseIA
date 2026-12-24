"""0.54.0, na tela: as lojas em Integrações, a Biblioteca de jogos, o Menor preço e o Grátis na Epic (o dono: «puxar os jogos
das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»; «o menor preço e o aviso de promoção dos jogos, e os
jogos grátis da Epic»). As lojas de mentira (tests/lojas_falsas.py), com jogos e pessoas inventados."""
import json
import threading
import time
import unittest
from unittest import mock

from tests import lojas_falsas as F
from tests import test_tela as T
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Lojas(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    padrao = T.TestTela.padrao

    def setUp(self):
        T.TestTela.setUp(self)
        S.guardar_igdb(T.apoio.IGDB_ID, T.apoio.IGDB_SEGREDO)
        S.LOJAS_JOB.clear()
        S.PRECOS_JOB["ativo"] = False
        S.AVISOS.enviados.clear()
        self.f = F.Falsas().ligar(self)
        self.addCleanup(self.sem_threads, threading.active_count())
        self.torre3 = S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "person.ana")["titulo"]["id"]

    def sem_threads(self, antes):
        for _ in range(500):
            if threading.active_count() <= antes and not S.LOJAS_JOB and not S.PRECOS_JOB["ativo"]:
                return
            time.sleep(0.01)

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

    def ver(self, pg, sel, texto):
        """Espera o texto aparecer (sem o wait_for_function: a página não deixa avaliar texto como código)."""
        self.esperar(lambda: pg.locator(sel).count() and texto in pg.inner_text(sel).replace("\xa0", " "), f"{texto} em {sel}")

    def semear(self, precos=True, gratis=True):
        S.mudar_ajustes({"loja_steam": True})
        S.loja_conectar({"loja": "steam", "campos": {"chave": F.CHAVE_STEAM, "perfil": F.VANITY}})
        self.esperar(lambda: not S.LOJAS_JOB, "a Steam lida")
        if precos:
            S.mudar_ajustes({"precos": True})
            S.precos_conferir()
        if gratis:
            S.mudar_ajustes({"gratis": True})
            self.esperar(lambda: S.precos_ler()["gratis"].get("em"), "o Grátis na Epic lido")

    def mais(self, pg):
        pg.click("#nav [data-v=mais]" if pg.viewport_size["width"] < 1000 else "#lado [data-v=mais]")

    def integracoes(self, pg):
        self.mais(pg)
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#loja-steam")

    def biblioteca(self, pg):
        self.mais(pg)
        pg.click("[data-a=ir-biblioteca]")
        pg.wait_for_selector("#bib-jogos .bib-lista, #bib-vazia")

    def test_a_biblioteca_sem_conexao(self):
        """0.74.0: a Biblioteca que não veio diz o que houve, com o Tentar de novo; antes, a tela pedia de novo sem parar."""
        self.semear(precos=False, gratis=False)
        pg = self.abrir()
        pedidos = []
        pg.route("**/api/biblioteca", lambda r: (pedidos.append(1), r.abort()))
        self.mais(pg)
        pg.click("[data-a=ir-biblioteca]")
        pg.wait_for_selector("#bib-jogos [data-a=bib-de-novo]")
        pg.wait_for_timeout(400)
        self.assertEqual(len(pedidos), 1, "um pedido, e espera a pessoa ou a conexão")
        self.assertIn("Sem conexão com o Home Assistant.", pg.inner_text("#bib-jogos"))
        pg.unroute("**/api/biblioteca")
        pg.click("#bib-jogos [data-a=bib-de-novo]")
        pg.wait_for_selector("#bib-jogos .bib-lista")

    def test_desligado_nada_aparece(self):
        pg = self.abrir()
        self.mais(pg)
        self.assertEqual(pg.locator("[data-a=ir-biblioteca]").count(), 0, "sem a Biblioteca no Mais")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        for sw in (*("loja_" + k for k in S.R.LOJAS), "precos", "gratis"):
            self.assertEqual(pg.get_attribute(f"[data-a=aj][data-k={sw}]", "aria-checked"), "false", sw)
        self.assertEqual(pg.locator("#loja-steam .sub-box, #precos .sub-box, #gratis .sub-box").count(), 0)
        self.assertIn("A biblioteca, as horas, as conquistas", pg.inner_text("#loja-steam"))
        self.padrao(pg, "Integrações com as lojas")
        pg.click("#nav [data-v=agora]")
        self.assertEqual(pg.locator("#gratis-epic, #promocao, #jogando").count(), 0)
        self.assertEqual(self.f.chamadas, [], "nada chamou as lojas")
        # sem os jogos (Opções), as lojas somem de Integrações
        d = S.ler()
        d["ajustes"]["tipos"]["jogo"] = False
        d["ajustes"]["loja_steam"] = True
        S.salvar(d)
        pg = self.abrir()
        self.integracoes_sem_lojas(pg)

    def integracoes_sem_lojas(self, pg):
        self.mais(pg)
        self.assertEqual(pg.locator("[data-a=ir-biblioteca]").count(), 0)
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#app .card")
        self.assertEqual(pg.locator("#loja-steam, #precos, #gratis").count(), 0)

    def test_conectar_a_steam_no_celular(self):
        pg = self.abrir()
        self.integracoes(pg)
        pg.click("[data-a=aj][data-k=loja_steam]")
        pg.wait_for_selector("#f-steam-chave")
        self.assertEqual(pg.get_attribute("#f-steam-chave", "type"), "password")
        self.assertIn("steamcommunity.com/dev/apikey", pg.inner_html("#loja-steam"))
        self.padrao(pg, "Steam sem conectar")
        pg.fill("#f-steam-chave", "curta")
        pg.fill("#f-steam-perfil", F.VANITY)
        pg.click("[data-a=loja-conectar][data-v=steam]")
        self.ver(pg, "#toast", "32 letras")
        pg.fill("#f-steam-chave", F.CHAVE_STEAM)
        pg.press("#f-steam-perfil", "Enter")
        pg.wait_for_selector("#loja-steam [data-a=loja-sair]")
        self.assertIn("Conectada como Ana · ••••0F0F", pg.inner_text("#loja-steam"))
        self.ver(pg, "#loja-steam", "4 jogos e 2 na lista de desejos")
        self.assertNotIn(F.CHAVE_STEAM, pg.content(), "a chave não volta para a tela")
        self.padrao(pg, "Steam conectada")
        # ler de novo, e a sessão que acabou
        self.f.falha["steam"] = 403
        pg.click("[data-a=loja-atualizar][data-v=steam]")
        pg.wait_for_selector("#loja-steam #f-steam-chave", timeout=8000)
        self.assertIn("A chave da Steam não vale mais", pg.inner_text("#loja-steam"))
        del self.f.falha["steam"]
        pg.fill("#f-steam-chave", F.CHAVE_STEAM)
        pg.fill("#f-steam-perfil", F.STEAMID)
        pg.click("[data-a=loja-conectar][data-v=steam]")
        pg.wait_for_selector("#loja-steam [data-a=loja-sair]")
        self.sem_threads(10 ** 6)
        pg.click("[data-a=loja-sair][data-v=steam]")
        pg.wait_for_selector("#loja-steam #f-steam-chave")
        self.assertFalse(S.lojas_sessoes().get("steam"))

    def test_a_biblioteca_e_por_na_lista(self):
        self.semear()
        for largura, tema in ((390, "light"), (1280, "dark")):
            pg = self.abrir(largura, tema)
            self.biblioteca(pg)
            linhas = pg.locator("#bib-jogos .bib-lista > li")
            self.assertEqual(linhas.count(), 4)
            self.assertIn("Steam · 13 h · jogou", linhas.nth(1).inner_text())
            self.assertIn("10 de 40 conquistas", pg.inner_text("#bib-jogos"))
            self.assertIn("Ventos de Sal", pg.inner_text("#bib-jogos"))
            self.assertNotIn("™", pg.inner_text("#bib-jogos"))
            self.assertIn("Lista de desejos da Steam", pg.inner_text("#bib-desejos"))
            self.assertEqual(pg.locator(".bib-lojas").count(), 0, "uma loja: sem os botões das lojas")
            self.padrao(pg, f"Biblioteca {largura} {tema}")
        # a busca
        pg.fill("#bq-bib", "coral")
        self.esperar(lambda: pg.locator("#bib-jogos .bib-lista > li:visible").count() == 1, "só o Coral Runner")
        pg.fill("#bq-bib", "")
        # a janela de um jogo: as lojas e o Pôr na lista
        pg.click("[data-a=bib-abrir][data-v='rio de pedra']")
        pg.wait_for_selector(".folha [data-a=bib-mover]")
        self.assertIn("Steam", pg.inner_text(".folha"))
        self.assertNotIn("Nada entra sozinho", pg.inner_text(".folha"), "0.60.0: o Pôr na lista já diz (a revisão de textos)")
        self.assertEqual(pg.locator(".folha [data-a=bib-mover]").count(), 3, "Quero jogar, Jogando e Jogado")
        self.padrao(pg, "A janela da Biblioteca")
        pg.click(".folha [data-a=bib-mover][data-v=jogando]")
        pg.wait_for_selector(".folha [data-a=abrir]")
        self.assertIn("Jogando", pg.inner_text(".folha"))
        t = next(t for t in S.ler()["titulos"] if t["nome"] == "Rio de Pedra")
        self.assertEqual((t["situacao"], t["jogando"]), ("quero", True))
        pg.click(".folha [data-a=abrir]")
        pg.wait_for_selector(f".folha [data-a=sit][data-v=jogando]")
        self.assertIn("on", pg.get_attribute(".folha [data-a=sit][data-v=jogando]", "class"))
        pg.click(".folha [data-a=sit][data-v=quero]")
        self.esperar(lambda: not next(t for t in S.ler()["titulos"] if t["nome"] == "Rio de Pedra")["jogando"], "de volta ao Quero jogar")
        pg.click(".folha [data-a=sit][data-v=jogando]")
        self.esperar(lambda: next(t for t in S.ler()["titulos"] if t["nome"] == "Rio de Pedra")["jogando"], "Jogando de novo")
        # a lista de desejos: o preço
        pg.keyboard.press("Escape")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=bib-abrir][data-v='d:ilha dos ventos']")
        pg.wait_for_selector(".folha .pre-promo")
        self.ver(pg, ".folha", "US$ 3,99")
        self.assertIn("CheapShark", pg.inner_text(".folha"))
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=bib-abrir][data-v='d:farol distante']")
        pg.wait_for_selector(".folha [data-a=bib-mover]")
        self.ver(pg, ".folha", "US$ 14,99")

    def test_o_agora_e_a_ficha(self):
        self.semear()
        S.bib_mover({"k": "coral runner", "para": "jogando"}, "u-ana")
        pg = self.abrir()
        pg.wait_for_selector("#gratis-epic")
        self.assertIn("Coral Runner", pg.inner_text("#jogando"))
        g = pg.inner_text("#gratis-epic")
        self.assertIn("Jogo Misterioso", g)
        self.assertIn("até 28/11", g)
        self.assertEqual(pg.get_attribute("#gratis-epic a.tit >> nth=0", "href"), "https://store.epicgames.com/pt-BR/p/coral-runner")
        self.assertIn("Ilha dos Ventos", pg.inner_text("#promocao"))
        self.padrao(pg, "O Agora com as lojas")
        # a ficha de um jogo em Quero jogar: o Menor preço
        pg.click(f"[data-a=abrir][data-id={self.torre3}]")
        pg.wait_for_selector(".folha .topo-tit")
        self.assertIn("Menor preço", pg.inner_text(".folha"))
        self.assertIn("Sem oferta", pg.inner_text(".folha"))
        self.ver(pg, ".folha", "US$ 29,99")
        # um jogo da lista em promoção: no Em promoção, a linha do título
        F.CS_JOGOS["Torre do Relógio 3"][0]["gameID"] = "5002"
        self.addCleanup(F.CS_JOGOS["Torre do Relógio 3"][0].__setitem__, "gameID", "5003")
        p = S.precos_ler()
        p["cs"] = {}
        S._gravar_json(S.PRECOS_ARQ, p)
        S.precos_conferir()
        pg = self.abrir(1280, "light")
        pg.wait_for_selector("#promocao")
        self.assertEqual(pg.locator(f"#promocao [data-a=abrir][data-id={self.torre3}]").count(), 1)
        self.padrao(pg, "O Agora no computador")

    def test_precos_e_gratis_em_integracoes(self):
        self.semear(precos=False, gratis=False)
        for largura, tema in ((390, "dark"), (1280, "light")):
            pg = self.abrir(largura, tema)
            self.integracoes(pg)
            if largura == 390:
                pg.click("[data-a=aj][data-k=precos]")
                pg.wait_for_selector("#f-itad")
                pg.click("[data-a=itad-salvar]")
                self.ver(pg, "#toast", "Cole a chave")
                pg.fill("#f-itad", "curta!")
                pg.press("#f-itad", "Enter")
                self.ver(pg, "#toast", "letras e números")
                pg.fill("#f-itad", F.CHAVE_ITAD)
                pg.click("[data-a=itad-salvar]")
                pg.wait_for_selector("[data-a=itad-trocar]")
                self.assertIn("••••0000", pg.inner_text("#precos"))
                self.assertNotIn(F.CHAVE_ITAD, pg.content())
                pg.click("[data-a=itad-trocar]")
                pg.wait_for_selector("#f-itad")
                pg.click("[data-a=itad-cancelar]")
                pg.wait_for_selector("[data-a=itad-apagar]")
                pg.click("[data-a=itad-apagar]")
                pg.wait_for_selector("#f-itad")
                self.assertFalse(S.itad_chave())
                pg.click("#precos [data-a=cada][data-v='3']")
                self.esperar(lambda: S.ler()["ajustes"]["pre_cada"] == 3, "o Conferir a cada")
                pg.wait_for_selector("#precos [data-a=cada][data-v='3'].on")
                # 0.75.0 (o dono: "tem lugares que não tem esse 'Outro'"): o Outro, com o número de dias
                self.assertEqual(pg.eval_on_selector_all("#precos [data-a=cada]", "l => l.map(b => b.innerText.trim())"),
                                 ["Só quando eu pedir", "Todo dia", "A cada 3 dias", "Toda semana", "Outro"])
                pg.click("#precos [data-a=cada][data-v=outro]")
                pg.fill("#cada-pre_cada", "20")
                pg.keyboard.press("Enter")
                self.esperar(lambda: S.ler()["ajustes"]["pre_cada"] == 20, "os dias que a pessoa escreveu")
                self.ver(pg, "#toast", "Conferir a cada 20 dias.")
                self.assertEqual((pg.locator("#precos [data-a=cada].on").inner_text().strip(), pg.input_value("#cada-pre_cada")), ("Outro", "20"))
                pg.wait_for_selector("#pre-hora")
                pg.select_option("#pre-hora", "08:30")
                self.esperar(lambda: S.ler()["ajustes"]["pre_hora"] == "08:30", "o Horário")
                pg.click("[data-a=pre-conferir]")
                self.ver(pg, "#precos", "1 em promoção")
                pg.click("[data-a=aj][data-k=pre_aviso]")
                pg.wait_for_selector("#precos [data-a=nov-pessoa][data-p=pre]")
                pg.click("#precos [data-a=nov-pessoa][data-p=pre][data-v='person.ana']")
                self.esperar(lambda: S.ler()["ajustes"]["pre_para"] == ["person.ana"], "Quem recebe o aviso de promoção")
                self.assertEqual(pg.locator("#precos [data-a=nov-grandes]").count(), 0, "o Avisar de é só das Novidades")
                pg.click("#precos [data-a=nov-testar][data-p=pre]")
                self.esperar(lambda: S.AVISOS.enviados, "o aviso de teste")
                self.assertEqual(S.AVISOS.enviados[-1][3]["channel"], "Promoções dos jogos")
                pg.click("[data-a=aj][data-k=gratis]")
                pg.wait_for_selector("[data-a=aj][data-k=gra_aviso]")
                pg.click("[data-a=aj][data-k=gra_aviso]")
                pg.wait_for_selector("#gratis [data-a=nov-testar][data-p=gra]")
                pg.click("#gratis [data-a=nov-pessoa][data-p=gra][data-v='person.ana']")
                self.esperar(lambda: S.ler()["ajustes"]["gra_para"] == ["person.ana"], "Quem recebe o Grátis na Epic")
                pg.click("#gratis [data-a=nov-testar][data-p=gra]")
                self.esperar(lambda: S.AVISOS.enviados[-1][3]["channel"] == "Grátis na Epic", "o teste do Grátis na Epic")
                pg.click("#precos [data-a=cada][data-v='0']")
                pg.wait_for_selector("#pre-hora", state="detached")
            self.padrao(pg, f"Preços {largura} {tema}")
            self.assertEqual(pg.locator("#precos [data-a=cada].on").inner_text().strip(), "Só quando eu pedir")

    def test_estados_da_biblioteca(self):
        # ligada sem conectar: o vazio leva às Integrações
        S.mudar_ajustes({"loja_steam": True})
        pg = self.abrir()
        self.biblioteca(pg)
        self.assertIn("Os jogos das lojas conectadas aparecem aqui.", pg.inner_text("#bib-vazia"))
        self.assertIn("Conectar uma loja", pg.inner_text("#bib-vazia [data-a=ir-config]"))
        self.padrao(pg, "Biblioteca vazia")
        pg.click("#bib-vazia [data-a=ir-config]")
        pg.wait_for_selector("#loja-steam #f-steam-chave")
        # a Biblioteca que não carrega, e duas lojas (os botões de cada loja)
        self.semear(precos=False, gratis=False)
        pg = self.abrir()
        falhou = []

        def uma_falha(rota):
            if not falhou:
                falhou.append(1)
                return rota.fulfill(status=502, content_type="application/json", body=json.dumps({"erro": "Sem resposta agora."}))
            return rota.continue_()
        pg.route("**/api/biblioteca", uma_falha)
        self.mais(pg)
        pg.click("[data-a=ir-biblioteca]")
        self.ver(pg, "#bib-jogos", "Sem resposta agora")
        self.erros.clear()
        real = S.biblioteca_estado

        def duas(d=None):
            b = real(d)
            b["jogos"][0]["lojas"] = ["steam", "epic"]
            b["jogos"][0]["por"]["epic"] = {"min": None, "ult": "", "conq": None}
            return b
        with mock.patch.object(S, "biblioteca_estado", side_effect=duas):
            self.mais(pg)
            pg.click("[data-a=ir-biblioteca]")
            pg.wait_for_selector(".bib-lojas")
            self.assertEqual(pg.locator(".bib-lojas .escolha").count(), 3, "Todas, Steam e Epic")
            # 0.62.2 (o dono: «nao temos algum padrão que todos os botões tem que ter icones?»): cada uma com o ícone
            sv = pg.locator(".bib-lojas .escolha").evaluate_all("(bs) => bs.map(b => (b.querySelector('svg') || {}).innerHTML || '')")
            self.assertTrue(all(sv), "o ícone em cada uma")
            self.assertEqual((sv[0] != sv[1], sv[1] == sv[2]), (True, True), "o Todas com o da biblioteca; as lojas com o do jogo")
            pg.click(".bib-lojas [data-v=epic]")
            pg.wait_for_selector(".bib-lojas [data-v=epic].on")
            self.assertEqual(pg.locator("#bib-jogos .bib-lista > li").count(), 1)
            pg.click("#bib-jogos [data-a=bib-abrir]")
            pg.wait_for_selector(".folha [data-a=bib-mover]")
            self.assertIn("Sem as horas", pg.inner_text(".folha"))
        # a Steam que mudou o acesso aparece na Biblioteca
        self.f.mudou.add("steam")
        S.loja_sinc("steam")
        pg = self.abrir(1280, "dark")
        self.biblioteca(pg)
        self.assertIn("A Steam mudou o acesso", pg.inner_text("#app"))
        # o Jogado sem guardar o que foi concluído
        S.mudar_ajustes({"historico": False})
        pg = self.abrir()
        self.biblioteca(pg)
        pg.click("[data-a=bib-abrir][data-v='coral runner']")
        pg.wait_for_selector(".folha [data-a=bib-mover]")
        self.assertEqual(pg.locator(".folha [data-a=bib-mover]").count(), 2, "sem o Jogado")

    def test_lendo_conferindo_e_os_erros(self):
        """A loja lendo e os preços conferindo (a tela pergunta de 2 em 2 s até acabar), os erros de cada pedido e o
        IsThereAnyDeal na ficha."""
        self.semear()
        S.LOJAS_JOB["steam"] = True
        S.PRECOS_JOB["ativo"] = True
        pg = self.abrir()
        self.biblioteca(pg)
        self.assertIn("Lendo a Steam", pg.inner_text("#app"))
        self.integracoes(pg)
        self.assertIn("Lendo a biblioteca da Steam", pg.inner_text("#loja-steam"))
        self.assertIn("Conferindo os preços", pg.inner_text("#precos"))
        self.assertTrue(pg.locator("[data-a=pre-conferir][disabled]").count())
        falhas = []

        def uma_falha(rota):  # a primeira pergunta da volta falha: a próxima volta tenta de novo
            if not falhas:
                falhas.append(1)
                return rota.fulfill(status=502, content_type="application/json", body=json.dumps({"erro": "Sem resposta agora."}))
            return rota.continue_()
        pg.route("**/api/lojas", uma_falha)
        time.sleep(2.5)
        S.LOJAS_JOB.clear()
        S.PRECOS_JOB["ativo"] = False
        self.ver(pg, "#loja-steam", "4 jogos e 2 na lista de desejos")
        self.ver(pg, "#precos", "Última conferência")
        self.assertTrue(falhas)
        pg.unroute("**/api/lojas")
        # os pedidos que falham dizem no aviso
        def falha(rota):
            if rota.request.method == "POST":
                return rota.fulfill(status=502, content_type="application/json", body=json.dumps({"erro": "Falhou agora."}))
            return rota.continue_()
        S.salvar_itad({"chave": F.CHAVE_ITAD})
        pg = self.abrir()
        for r in ("**/api/lojas", "**/api/precos", "**/api/biblioteca"):
            pg.route(r, falha)
        self.integracoes(pg)
        for sel in ("[data-a=loja-atualizar]", "[data-a=loja-sair]", "[data-a=itad-apagar]", "[data-a=pre-conferir]"):
            pg.evaluate("document.querySelector('#toast').textContent = ''")
            pg.click(sel)
            self.ver(pg, "#toast", "Falhou agora.")
        self.biblioteca(pg)
        pg.click("[data-a=bib-abrir][data-v='coral runner']")
        pg.evaluate("document.querySelector('#toast').textContent = ''")  # 0.57.1: sem o aviso do passo de antes
        pg.click(".folha [data-a=bib-mover][data-v=quero]")
        self.ver(pg, "#toast", "Falhou agora.")
        pg.wait_for_selector(".folha [data-a=bib-mover][disabled]", state="detached", timeout=8000)  # os botões voltam
        self.erros.clear()

    def test_o_isthereanydeal_e_cada_parte_sozinha(self):
        self.semear(gratis=False)
        S.salvar_itad({"chave": F.CHAVE_ITAD})
        p = S.precos_ler()
        p["jogos"] = {}
        S._gravar_json(S.PRECOS_ARQ, p)
        pg = self.abrir()
        pg.click(f"[data-a=abrir][data-id={self.torre3}]")
        self.ver(pg, ".folha", "Sem preço. Vem na próxima conferência.")
        self.assertIn("IsThereAnyDeal", pg.inner_text(".folha"))
        S.precos_conferir()
        pg = self.abrir(1280, "light")
        pg.click(f"#app [data-a=abrir][data-id={self.torre3}]")
        self.ver(pg, ".folha", "Sem oferta")
        self.assertNotIn("Menor de todos", pg.inner_text(".folha"))
        self.assertEqual(pg.locator("#gratis-epic").count(), 0, "só o Menor preço ligado")
        self.ver(pg, "#promocao", "R$ 18,00 na Loja Sol (−77%)")
        # a CheapShark que mudou: o erro no cartão
        S.salvar_itad({"chave": ""})
        self.f.mudou.add("cheapshark")
        S.precos_conferir()
        pg = self.abrir()
        self.integracoes(pg)
        self.ver(pg, "#precos", "A CheapShark mudou o acesso")
        # só o Grátis na Epic: sem o Em promoção; a lista de desejos com o preço da Steam
        S.mudar_ajustes({"precos": False, "gratis": True})
        self.esperar(lambda: S.precos_ler()["gratis"].get("em"), "o Grátis na Epic lido")
        pg = self.abrir()
        pg.wait_for_selector("#gratis-epic")
        self.assertEqual(pg.locator("#promocao").count(), 0)
        real = S.biblioteca_estado

        def outra(d=None):
            b = real(d)
            b["jogos"][0].update(min=30)
            b["desejos"] += [{"k": "d:dado", "nome": "Dado de Graça", "appid": 1, "preco": None, "gratis": True, "tid": "", "sit": ""},
                             {"k": "d:sem", "nome": "Sem Preço Nenhum", "appid": 2, "preco": None, "gratis": False, "tid": "", "sit": ""}]
            return b
        with mock.patch.object(S, "biblioteca_estado", side_effect=outra):
            self.biblioteca(pg)
            txt = pg.inner_text("#app").replace("\xa0", " ")
            for x in ("30 min", "R$ 19,99 na Steam (−75%)", "R$ 59,90 na Steam", "Grátis", "Sem preço"):
                self.assertIn(x, txt)
            pg.click("[data-a=bib-abrir][data-v='d:ilha dos ventos']")
            self.ver(pg, ".folha", "R$ 19,99 na Steam")
        with mock.patch.object(S, "biblioteca_estado", side_effect=lambda d=None: dict(real(d), jogos=[], desejos=[])):
            pg = self.abrir()
            self.mais(pg)
            pg.click("[data-a=ir-biblioteca]")
            self.ver(pg, "#bib-jogos", "Nenhum jogo nas lojas conectadas.")
            self.assertEqual(pg.locator("#bib-desejos").count(), 0)

    def test_os_precos_que_nao_carregam(self):
        self.semear()
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, color_scheme="dark")
        self.addCleanup(pg.close)
        pg.route("**/api/precos", lambda r: r.fulfill(status=502, content_type="application/json", body=json.dumps({"erro": "Sem resposta."})))
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        time.sleep(0.5)
        self.assertEqual(pg.locator("#gratis-epic, #promocao").count(), 0, "sem os preços, o Agora segue")

    def test_epic_e_gog_pelo_site_da_loja(self):
        """0.55.0: o Entrar na X abre a página da loja numa aba nova (a senha fica lá); colar o que ela mostrou conecta."""
        pg = self.abrir(1280, "light")
        pg.context.route("https://www.epicgames.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>Epic</p>"))
        pg.context.route("https://auth.gog.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>GOG</p>"))
        self.integracoes(pg)
        pg.click("[data-a=aj][data-k=loja_epic]")
        pg.wait_for_selector("#f-epic-codigo")
        self.assertIn("copie tudo o que aparecer na página e cole aqui", pg.inner_text("#loja-epic"), "0.74.0: sem o nome do código, que ninguém procura")
        with pg.context.expect_page() as nova:
            pg.click("[data-a=loja-entrar][data-v=epic]")
        aba = nova.value
        aba.wait_for_url("https://www.epicgames.com/id/login**", timeout=8000)
        aba.close()
        self.padrao(pg, "Epic sem conectar")
        pg.fill("#f-epic-codigo", "nada")
        pg.click("[data-a=loja-conectar][data-v=epic]")
        self.ver(pg, "#toast", "authorizationCode")
        pg.fill("#f-epic-codigo", '{"redirectUrl":"https://localhost/","authorizationCode":"%s","sid":null}' % F.EPIC_CODIGO)
        pg.press("#f-epic-codigo", "Enter")
        pg.wait_for_selector("#loja-epic [data-a=loja-sair]")
        self.ver(pg, "#loja-epic", "Conectada como AnaJoga")
        self.ver(pg, "#loja-epic", "2 jogos")
        self.assertNotIn(F.EPIC_CODIGO, pg.content())
        # a GOG: o endereço do fim
        pg.click("[data-a=aj][data-k=loja_gog]")
        pg.wait_for_selector("#f-gog-codigo")
        pg.route("**/api/lojas", lambda r: r.fulfill(status=502, content_type="application/json", body=json.dumps({"erro": "Sem resposta agora."}))
                 if r.request.method == "POST" and "entrar" in (r.request.post_data or "") else r.continue_())
        with pg.context.expect_page() as nova:
            pg.click("[data-a=loja-entrar][data-v=gog]")
        self.ver(pg, "#toast", "Sem resposta agora.")
        for _ in range(100):  # o wait_for_timeout deixa o Playwright receber o fechamento
            if nova.value.is_closed():
                break
            pg.wait_for_timeout(50)
        self.assertTrue(nova.value.is_closed(), "a aba fechada no erro")
        pg.unroute("**/api/lojas")
        pg.fill("#f-gog-codigo", f"https://embed.gog.com/on_login_success?origin=client&code={F.GOG_CODIGO}")
        pg.click("[data-a=loja-conectar][data-v=gog]")
        pg.wait_for_selector("#loja-gog [data-a=loja-sair]")
        self.ver(pg, "#loja-gog", "Conectada como ana_gog")
        self.padrao(pg, "Epic e GOG conectadas")
        self.sem_threads(10 ** 6)
        self.biblioteca(pg)
        self.ver(pg, "#bib-jogos", "Ventos de Sal")
        self.assertIn("Epic", pg.inner_text("#bib-jogos"))
        self.erros.clear()

    def test_xbox_e_amazon_pelo_endereco_do_fim(self):
        """0.56.0: o Xbox e a Amazon, como a GOG: entrar no site e colar o endereço do fim."""
        pg = self.abrir()
        pg.context.route("https://login.live.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>Microsoft</p>"))
        pg.context.route("https://www.amazon.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>Amazon</p>"))
        self.integracoes(pg)
        pg.click("[data-a=aj][data-k=loja_xbox]")
        pg.wait_for_selector("#f-xbox-codigo")
        self.assertIn("oauth20_desktop.srf", pg.inner_text("#loja-xbox"))
        pg.fill("#f-xbox-codigo", f"https://login.live.com/oauth20_desktop.srf?code={F.XBOX_CODIGO}&lc=1046")
        pg.click("[data-a=loja-conectar][data-v=xbox]")
        pg.wait_for_selector("#loja-xbox [data-a=loja-sair]")
        self.ver(pg, "#loja-xbox", "Conectada como AnaJogaXbox")
        self.ver(pg, "#loja-xbox", "2 jogos")
        pg.click("[data-a=aj][data-k=loja_amazon]")
        pg.wait_for_selector("#f-amazon-codigo")
        with pg.context.expect_page() as nova:
            pg.click("[data-a=loja-entrar][data-v=amazon]")
        nova.value.wait_for_url("https://www.amazon.com/ap/signin**", timeout=8000)
        nova.value.close()
        self.padrao(pg, "Amazon sem conectar")
        pg.fill("#f-amazon-codigo", f"https://www.amazon.com/?openid.oa2.authorization_code={F.AMAZON_CODIGO}")
        pg.press("#f-amazon-codigo", "Enter")
        pg.wait_for_selector("#loja-amazon [data-a=loja-sair]")
        self.ver(pg, "#loja-amazon", "Conectada como Ana")
        self.padrao(pg, "Xbox e Amazon conectados")
        self.sem_threads(10 ** 6)
        self.biblioteca(pg)
        self.ver(pg, "#bib-jogos", "Lago Sereno")
        self.assertIn("Torre do Relógio 3", pg.inner_text("#bib-jogos"))
        self.erros.clear()

    def test_ea_e_ubisoft(self):
        """0.57.0: a EA pelo texto do acesso; a Ubisoft pelo e-mail e a senha (o campo de senha, que some depois) e o código
        de 2 etapas, no segundo Conectar."""
        self.f.ubi_2fa = True
        pg = self.abrir(1280, "dark")
        pg.context.route("https://accounts.ea.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body="{}"))
        self.integracoes(pg)
        pg.click("[data-a=aj][data-k=loja_ea]")
        pg.wait_for_selector("#f-ea-codigo")
        self.assertIn("Pegar o acesso da EA", pg.inner_text("#loja-ea"))
        pg.fill("#f-ea-codigo", '{"access_token":"%s","token_type":"Bearer"}' % F.EA_TOKEN)
        pg.click("[data-a=loja-conectar][data-v=ea]")
        pg.wait_for_selector("#loja-ea [data-a=loja-sair]")
        self.ver(pg, "#loja-ea", "Conectada como AnaEA")
        pg.click("[data-a=aj][data-k=loja_ubisoft]")
        pg.wait_for_selector("#f-ubisoft-senha")
        self.assertEqual(pg.get_attribute("#f-ubisoft-senha", "type"), "password")
        self.assertEqual(pg.locator("#loja-ubisoft [data-a=loja-entrar]").count(), 0, "a Ubisoft não tem página para entrar")
        self.padrao(pg, "Ubisoft sem conectar")
        pg.fill("#f-ubisoft-email", F.UBI_EMAIL)
        pg.fill("#f-ubisoft-senha", F.UBI_SENHA)
        pg.click("[data-a=loja-conectar][data-v=ubisoft]")
        self.ver(pg, "#toast", "código de 2 etapas")
        pg.fill("#f-ubisoft-codigo2", F.UBI_CODIGO)
        pg.click("[data-a=loja-conectar][data-v=ubisoft]")
        pg.wait_for_selector("#loja-ubisoft [data-a=loja-sair]")
        self.ver(pg, "#loja-ubisoft", "Conectada como AnaUbi")
        self.assertEqual(pg.locator("#f-ubisoft-senha").count(), 0, "conectada, o campo da senha some")
        self.assertNotIn(F.UBI_SENHA, pg.content())
        self.padrao(pg, "EA e Ubisoft conectadas")
        self.sem_threads(10 ** 6)
        self.erros.clear()


if __name__ == "__main__":
    unittest.main()
