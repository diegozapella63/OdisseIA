"""A tela do OdisseIA no que o tests/test_tela.py não passa: as chaves do TMDB e do IGDB (trocar, cancelar, apagar), os
Dados (criar backup, restaurar, importar, começar do zero), a janela de um título (a situação, quem vê, apagar e o
Cancelar), as perguntas prontas da Conversa (fechar os grupos, a nova, o Padrão), a Memória da IA, o tema e as respostas
que falham. O mesmo servidor, o TMDB e o IGDB de mentira (títulos inventados) do tests/test_tela.py."""
import io
import json
import os
import tempfile
import unittest
import zipfile
from unittest import mock

from tests import apoio, test_tela as T
from tests.apoio import S


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Mais(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp

    def abrir(self, largura=390, tema="dark", antes=None):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme=tema)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        # todos os avisos (o #toast), em ordem: dois que chegam juntos não se perdem
        pg.add_init_script("""addEventListener('DOMContentLoaded', () => { const t = document.querySelector('#toast'); window.__avisos = [];
            if (t) new MutationObserver(() => { const x = t.querySelector('.toast-t'); if (x) window.__avisos.push(x.textContent); }).observe(t, { childList: true, subtree: true }); });""")
        apoio.filtros_abertos(pg)
        if antes:
            antes(pg)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        return pg

    def viu(self, pg, texto):
        pg.wait_for_function("t => (window.__avisos || []).includes(t)", arg=texto)

    def config(self, pg, aba=None):
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.wait_for_selector("#app .abas")
        if aba:
            pg.click(f"[data-a=aba][data-v={aba}]")
            pg.wait_for_selector(f"[data-a=aba][data-v={aba}].on")

    def test_cantos_e_chave_iguais_nos_8(self):
        """"Igualar nos 8": o cartão com 20 px de canto; o botão, a escolha e o campo com 12; a chave de ligar 50×30, com a
        bolinha branca de 24."""
        medir = """() => { const um = (s) => [...document.querySelectorAll(s)].filter(e => e.offsetParent);
            const r = (s) => um(s).map(e => getComputedStyle(e).borderTopLeftRadius);
            return [r('#app .card'), r('#app .btn'), r('#app .escolha, #app .seg button, #app .temas button'), r('#app input.inp, #app select.inp'),
              um('#app .sw').map(sw => { const b = getComputedStyle(sw, '::after');
                return [sw.offsetWidth, sw.offsetHeight, b.width, b.height, b.top, b.left, b.backgroundColor].join(' '); })]; }"""
        for tema in ("light", "dark"):
            pg = self.abrir(tema=tema)
            self.config(pg)
            vistos = [set(), set(), set(), set(), set()]
            for aba in ("integracoes", "dados", "aparencia", "opcoes"):
                pg.click(f"[data-a=aba][data-v={aba}]")
                pg.wait_for_selector(f"[data-a=aba][data-v={aba}].on")
                for i, v in enumerate(pg.evaluate(medir)):
                    vistos[i].update(v)
            self.assertEqual(vistos, [{"20px"}, {"12px"}, {"12px"}, {"12px"}, {"50 30 24px 24px 3px 3px rgb(255, 255, 255)"}],
                             f"{tema}: cartão, botão, escolha, campo e chave")

    def test_abrir_e_fechar_cartao_sem_pular(self):
        """0.68.1 (o dono: "se eu clico em expandir, o scroll sobe e some o uso da ia, tendo que ir no scroll de novo, pq? parece
        um bug geral nos apps"): fechar e abrir um cartão perto do fim da tela não mexe na rolagem (o semPular)."""
        pg = self.abrir()
        self.config(pg)
        pg.wait_for_selector("#uso-ia > .rot[data-dobra]")
        topo = "() => Math.round(document.querySelector('#uso-ia > .rot').getBoundingClientRect().top)"
        pg.evaluate("() => document.querySelector('#uso-ia > .rot').scrollIntoView({block: 'end'})")
        pg.wait_for_timeout(150)
        y0 = pg.evaluate(topo)
        self.assertGreater(y0, 300, "o título do cartão perto do fim da tela")
        # o toque pelo próprio título: o clique do Playwright rolaria o título para o meio (a barra de baixo cobre o fim)
        tocar = "() => document.querySelector('#uso-ia > .rot').click()"
        pg.evaluate(tocar)
        pg.wait_for_selector("#uso-ia.fechada")
        y1 = pg.evaluate(topo)
        pg.evaluate(tocar)
        pg.wait_for_selector("#uso-ia:not(.fechada)")
        y2 = pg.evaluate(topo)
        self.assertTrue(abs(y1 - y0) < 2 and abs(y2 - y0) < 2, f"o título fica no lugar ao fechar e ao abrir ({y0}, {y1}, {y2})")

    def test_chaves_do_tmdb_e_do_igdb(self):
        """O TMDB com a chave: Trocar abre o campo com o Cancelar; Salvar vazio pede a chave; Apagar tira. O IGDB: sem os dois
        campos, o aviso; com a conta, Trocar e Cancelar; Apagar tira."""
        pg = self.abrir()
        self.config(pg)
        pg.click("#tmdb [data-a=chave-trocar]")
        pg.click("#tmdb [data-a=chave-salvar]")
        self.viu(pg, "Cole a chave do TMDB.")
        pg.click("#tmdb [data-a=chave-cancelar]")
        pg.wait_for_selector("#tmdb [data-a=chave-trocar]")
        pg.click("#tmdb [data-a=chave-apagar]")
        pg.wait_for_selector("#tmdb #f-chave")
        self.assertEqual(pg.locator("#tmdb [data-a=chave-cancelar]").count(), 0, "sem chave, sem o Cancelar")
        pg.fill("#f-chave", apoio.CHAVE)
        pg.click("#tmdb [data-a=chave-salvar]")
        self.viu(pg, "Chave do TMDB funcionando.")
        pg.click("#igdb [data-a=igdb-salvar]")
        self.viu(pg, "Cole o Client ID e o Client Secret.")
        pg.fill("#f-igdb-id", apoio.IGDB_ID)
        pg.fill("#f-igdb-segredo", apoio.IGDB_SEGREDO)
        pg.click("#igdb [data-a=igdb-salvar]")
        self.viu(pg, "Conta do IGDB funcionando.")
        pg.click("#igdb [data-a=igdb-trocar]")
        pg.wait_for_selector("#igdb #f-igdb-id")
        pg.click("#igdb [data-a=igdb-cancelar]")
        pg.wait_for_selector("#igdb [data-a=igdb-trocar]")
        pg.click("#igdb [data-a=igdb-apagar]")
        pg.wait_for_selector("#igdb #f-igdb-id")
        self.assertIn("Client ID", pg.inner_text("#igdb"))

    def test_dados_backup_restaurar_importar_e_zerar(self):
        """Dados: Criar backup e restaurar ele pela janela Backups (Cancelar e Restaurar), importar um arquivo do Exportar (a
        confirmação, Cancelar e Importar), Começar do zero (Cancelar e Apagar tudo) e a versão que ficou antes."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        pg = self.abrir()
        self.config(pg, "dados")
        pg.click("#backup [data-a=backup]")
        self.viu(pg, "Backup criado")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha .zips li")
        pg.click(".folha .zips [data-a=conf]")
        pg.click(".folha [data-a=conf-nao]")
        pg.click(".folha .zips [data-a=conf]")
        pg.click(".folha [data-a=restaurar]")
        self.viu(pg, "Backup restaurado")
        # importar o próprio Exportar
        zipado = pg.evaluate("fetch('api/dados/exportar').then(r => r.arrayBuffer()).then(b => Array.from(new Uint8Array(b)))")
        self.assertTrue(zipfile.is_zipfile(io.BytesIO(bytes(zipado))))
        pg.click("#importar [data-a=escolher]")
        pg.set_input_files("#dados-arquivo", files=[{"name": "odisseia-backup.zip", "mimeType": "application/zip", "buffer": bytes(zipado)}])
        pg.wait_for_selector("#importar .conf-box")
        self.assertIn("odisseia-backup.zip", pg.inner_text("#importar"))
        pg.click("#importar [data-a=conf-nao]")
        pg.wait_for_selector("#importar [data-a=escolher]")
        pg.set_input_files("#dados-arquivo", files=[{"name": "odisseia-backup.zip", "mimeType": "application/zip", "buffer": bytes(zipado)}])
        pg.click("#importar [data-a=importar]")
        self.viu(pg, "Importado.")
        pg.click("#zerar [data-a=conf]")
        pg.click("#zerar [data-a=zerar]")
        self.viu(pg, "Tudo apagado. Uma cópia ficou em Versões anteriores.")
        self.assertEqual(S.ler()["titulos"], [])
        pg.click("[data-a=ver-zips][data-v=versoes]")
        pg.wait_for_selector(".folha .zips li")
        self.assertIn("antes de começar do zero", pg.inner_text(".folha .zips"))
        pg.click(".folha .zips li:first-child [data-a=conf]")
        pg.click(".folha [data-a=restaurar]")
        self.viu(pg, "Versão restaurada")
        self.assertEqual(len(S.ler()["titulos"]), 1, "a versão traz o título de volta")

    def test_titulo_situacao_quem_e_apagar(self):
        """A janela de um título: a situação (Visto), quem vê (um e depois todos), o Apagar pede a confirmação; o Cancelar
        fica; o Apagar tira da lista."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha .topo-tit")
        pg.click(".folha [data-a=sit][data-v=visto]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=visto].on")
        pg.click(".folha [data-a=quem][data-v='person.beto']")
        pg.wait_for_selector(".folha [data-a=quem][data-v='person.beto'].on")
        t = S.ler()["titulos"][0]
        self.assertEqual((t["situacao"], sorted(t["quem"])), ("visto", ["person.ana", "person.beto"]))
        pg.click(".folha [data-a=conf]")
        self.assertIn("da lista?", pg.inner_text(".folha .conf"))
        pg.click(".folha [data-a=conf-nao]")
        pg.wait_for_selector(".folha [data-a=conf]")
        pg.click(".folha [data-a=conf]")
        pg.click(".folha [data-a=apagar]")
        self.viu(pg, "Apagado.")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(S.ler()["titulos"], [])

    def test_perguntas_prontas_e_memoria(self):
        """Editar perguntas: os dois grupos fecham pelo título (o aparelho lembra), o Adicionar vazio não põe nada, uma nova
        entra; a Memória da IA: uma frase entra e sai pela lixeira; Verificar de novo a IA."""
        pg = self.abrir()
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha .conv-ideias")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        pg.click(".folha [data-a=perg-dobra][data-v=mais]")
        self.assertEqual(pg.locator(".folha .perg-modelo").count(), 0, "Mais perguntas fechado")
        pg.click(".folha [data-a=perg-dobra][data-v=prontas]")
        self.assertEqual(pg.locator(".folha .perg-txt").count(), 0, "Perguntas prontas fechado")
        pg.click(".folha [data-a=perg-dobra][data-v=prontas]")
        pg.click(".folha [data-a=perg-dobra][data-v=mais]")
        n = pg.locator(".folha .perg-txt").count()
        pg.click(".folha [data-a=perg-add]")
        self.assertEqual(pg.locator(".folha .perg-txt").count(), n, "vazia, nada entra")
        pg.fill("#perg-nova", "O que tem de bom hoje?")
        pg.click(".folha [data-a=perg-add]")
        pg.wait_for_function(f"() => document.querySelectorAll('.folha .perg-txt').length === {n + 1}")
        pg.click(".folha [data-a=perg-pronto]")
        pg.wait_for_selector(".folha [data-a=conv-ideia]:has-text('O que tem de bom hoje?')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.config(pg)
        pg.fill("#mem-texto", "Ana não gosta de terror")
        pg.click("[data-a=mem-add]")
        self.viu(pg, "Guardado na Memória da IA")
        pg.wait_for_selector("[data-a=mem-del]")
        pg.click("[data-a=mem-del]")
        pg.wait_for_selector("[data-a=mem-del]", state="detached")
        pg.click("[data-a=ia-verificar]")
        pg.wait_for_selector("#app .card")

    def test_tema_e_falhas(self):
        """O tema do aparelho (Claro e Escuro); e a resposta que falha: a Conversa que não abre, a Memória da IA que não grava."""
        pg = self.abrir(antes=lambda p: (p.route("**/api/conversa", lambda r: r.fulfill(status=500, json={"erro": "A conversa caiu."})),
                                         p.route("**/api/memoria-ia", lambda r: r.fulfill(status=500, json={"erro": "A memória caiu."}) if r.request.method == "POST" else r.continue_())))
        self.config(pg, "aparencia")
        pg.click("[data-a=tema][data-v=claro]")
        self.assertEqual(pg.get_attribute("html", "data-theme"), "light")
        pg.click("[data-a=tema][data-v=escuro]")
        self.assertEqual(pg.get_attribute("html", "data-theme"), "dark")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.fill("#mem-texto", "Uma frase")
        pg.click("[data-a=mem-add]")
        self.viu(pg, "A memória caiu.")
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha:has-text('A conversa caiu.') [data-a=falta-de-novo]")


    def test_agora_jogos_que_vao_sair_e_ver_todos(self):
        """O Agora com um jogo que ainda vai sair (Vão sair, «sai …») e mais de 6 em Quero ver: o Ver todos leva ao
        Buscar só com o Quero ver."""
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "person.ana")
        for tipo, n in (("filme", 101), ("filme", 105), ("filme", 106), ("filme", 103), ("serie", 204), ("serie", 202)):
            S.adicionar({"tipo": tipo, "tmdb": n, "situacao": "quero"}, "person.ana")
        d = S.ler()
        for i in range(3):  # mais títulos em Quero ver (cópias com outro id, inventadas)
            t = dict(next(x for x in d["titulos"] if x.get("tmdb") == 103), id=f"t0000000{i}", nome=f"Filme inventado {i}")
            d["titulos"].append(t)
        S.salvar(d)
        pg = self.abrir()
        self.assertIn("sai ", pg.inner_text("#saem"))
        self.assertIn("Torre do Relógio 3", pg.inner_text("#saem"))
        pg.click("#quero [data-a=ver-quero]")
        pg.wait_for_selector("#b-texto")
        self.assertEqual(pg.get_attribute('[data-k="situacao"].on', "data-v"), "quero")
        # o Buscar: o X limpa o que foi escrito
        pg.fill("#b-texto", "viagem")
        nomes = "() => [...document.querySelectorAll('#resultado .tit')].map(t => t.textContent.replace(/\\s+/g, ' ').trim())"
        achados = pg.evaluate(nomes)
        self.assertTrue(achados and all("Viagem" in n for n in achados), achados)
        pg.fill("#b-texto", "viagem GRANDE")
        pg.wait_for_function("() => document.querySelector('#b-texto').value === 'viagem GRANDE'")
        self.assertEqual(pg.evaluate(nomes), [n for n in achados if "Grande" in n], "0.77.1: as palavras em qualquer ordem")
        self.assertTrue(pg.evaluate(nomes))
        pg.click("[data-a=b-limpar]")
        pg.wait_for_function("() => document.querySelector('#b-texto').value === ''")

    def test_computador_midias_e_voltar(self):
        """0.78.0 (o dono: "pode tirar fora esse na lista aqui"; "BUscar renomear para Midias"): no computador, a barra do lado sem
        as situações; a aba Mídias, com o ícone dela, fica acesa também com uma situação escolhida; o ‹ do alto volta."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.ana")
        pg = self.abrir(1280)
        self.assertNotIn("Na lista", pg.inner_text("#lado"))
        aba = "#lado .side-link[data-v=buscar]"
        pg.click(aba)
        pg.wait_for_selector("#b-texto")
        self.assertEqual((pg.inner_text(aba).strip(), pg.inner_text("#app h1").strip()), ("Mídias", "Mídias"))
        self.assertEqual(pg.evaluate("a => { const d = s => document.querySelector(s).innerHTML; return d(a + ' svg') === d('.cab-tela h1 svg, .cab-tela .cab-ic svg'); }", aba), True, "o mesmo ícone na barra e no alto")
        # (o dono: "agrupar e ver como em linhas separadas"): também no computador, cada um na largura toda do cartão
        cx = pg.evaluate("[...document.querySelectorAll('.sbar .agrupar')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.width), Math.round(r.top), Math.round(r.bottom)]; })")
        self.assertEqual((len(cx), cx[0][:2] == cx[1][:2] == cx[2][:2], cx[1][2] - cx[0][3], cx[2][2] - cx[1][3], cx[0][1] > 700), (3, True, 8, 8, True), cx)
        pg.click('[data-a="filtro-set"][data-k="situacao"][data-v="visto"]')
        pg.wait_for_function("() => (document.querySelector('[data-k=situacao].on') || {dataset: {}}).dataset.v === 'visto'")
        self.assertEqual(pg.locator("#lado [aria-current=page]").evaluate_all("bs => bs.map(b => b.dataset.v)"), ["buscar"])
        pg.click("#lado [data-a=ir][data-v=mais]") if pg.locator("#lado [data-a=ir][data-v=mais]").count() else pg.click("#lado [data-v=mais]")
        pg.click("[data-a=sobre]")
        pg.wait_for_function("() => document.querySelector('#app h1').textContent.includes('Sobre')")
        pg.click("[data-a=voltar]")
        pg.wait_for_function("() => !document.querySelector('#app h1').textContent.includes('Sobre')")

    def test_conversa_com_foto_e_uso_da_ia(self):
        """A Conversa: Escolher fotos põe a foto (encolhida) embaixo, o X tira. O Uso da IA com pedidos recusados pelo limite
        e com erro e o site de cada provedor. 0.60.0 (o dono: "esse ultimas chamadas está fora do padrão do correria, alem
        disso deixa ele lá no final, abaixo do ultimo texto informativo"): os Últimos pedidos por último no cartão, depois
        das notas, como no CorrerIA: a seta que gira ao abrir e o relógio, na cor do app. 0.60.0 (o dono, com o print do Uso da
        IA do CorrerIA: "organizar isso aqui, olha a zona"; "gostei, pode seguir assim no uso da ia para todos os apps"):
        cada parte na ordem do CorrerIA, com o título dela e o seu vão; o custo em quadros e a lista do mês em linhas."""
        uso = {"hoje": {"chamadas": 3, "cota": 1, "custo_usd": 0.004}, "semana": {"chamadas": 7, "erros": 2, "custo_usd": 0.09, "tipos": {"conversa": 4, "foto": 1, "novidades": 1, "pesquisa": 1}},
               "mes": {"chamadas": 40, "tokens": 12500, "custo_usd": 0.25,
                       "custo_tipos": {"foto": {"usd": 0.004, "tokens": 1900}, "conversa": {"usd": 0.246, "tokens": 27300}}, "precos_de": "2026-11"},
               "dias": [{"dia": f"2026-11-{d}", "chamadas": d % 4} for d in range(18, 25)],
               "ultimas": [{"tipo": "foto", "ia": "ai_task.gemini", "resultado": "cota", "segundos": 2.5, "tokens": 1200, "quando": "2026-11-24T09:30:00", "erro": "Sem cota agora"},
                           {"tipo": "novidades", "ia": "ai_task.openai", "resultado": "ok", "segundos": 1, "tokens": 300}]}
        pg = self.abrir(antes=lambda p: p.route("**/api/uso", lambda r: r.fulfill(json=uso)))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha .conv-ideias")
        with pg.expect_file_chooser() as fc:
            pg.click(".folha [data-a=conv-foto]")
        fc.value.set_files(files=[{"name": "poster.jpg", "mimeType": "image/jpeg", "buffer": apoio.CAPAS["/viagem.jpg"]}])
        pg.wait_for_selector(".folha .conv-anexo img")
        self.assertIn("poster.jpg", pg.inner_text(".folha .conv-anexo"))
        pg.click(".folha [data-a=conv-tirar-foto]")
        pg.wait_for_selector(".folha .conv-anexo", state="detached")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.config(pg)
        pg.wait_for_selector("#uso-ia .uso-tiles")
        # 0.68.1 (o dono: "coloca isso dentro de uma sessão de informação retrátil para não aparecer sempre sem necessidade"):
        # as notas de onde ver numa dobra fechada de início, com a seta e o ícone; aberta, os links
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-onde", "d => [d.open, d.querySelector('summary').textContent.trim(), d.querySelectorAll('summary svg').length]"),
                         [False, "Onde ver o consumo e o saldo", 2])
        self.assertNotIn("Google AI Studio", pg.inner_text("#uso-ia"))
        pg.click("#uso-ia details.uso-onde summary")
        pg.wait_for_function("() => document.querySelector('#uso-ia details.uso-onde').open")
        for href in ("https://aistudio.google.com/", "https://platform.openai.com/usage"):
            self.assertTrue(pg.locator(f"#uso-ia details.uso-onde a[href='{href}']").is_visible(), href)
        t = pg.inner_text("#uso-ia")
        for x in ("1 recusado pelo limite", "2 com erro", "13 mil", "Quantas vezes o app usou a IA, dia a dia.",
                  "Gemini: veja o consumo e o limite no Google AI Studio, em Dashboard › Usage. O saldo fica em Billing.",
                  "OpenAI: veja o consumo e o custo em platform.openai.com/usage."):
            self.assertIn(x, t)
        # 0.75.1: o número de hoje está no quadro; a frase do dia só aparece com outro dia escolhido
        self.assertNotIn("Hoje: ", t)
        self.assertNotIn("o site é em inglês", t)
        # 0.68.1 (o dono: «A lista é deste mês. Estimado com os preços de novembro de 2026. pode tirar fora esse comentário»):
        # sem a nota embaixo do custo, mesmo com o mês dos preços
        self.assertEqual(pg.locator("#uso-ia .custo-nota").count(), 0)
        for x in ("estima o custo", "deste mês.", "preços de novembro"):
            self.assertNotIn(x, t)
        # 0.68.1 (o dono: "agora que tem o agrupar que mostra token e número de pedidos, isso aqui me pareceu desnecessário,
        # não acha? tirar fora esse em 7 dias de todos os apps"): sem o Em 7 dias com os tipos
        self.assertEqual(pg.locator("#uso-ia .uso-tipos").count(), 0)
        self.assertNotIn("Em 7 dias", t)
        # 0.68.1 (o dono: "tudo que chama a IA precisa ter um nome claro do que é"): as Novidades dos jogos tinham só a chave
        # crua («novidades»)
        self.assertIn("Novidades dos jogos", pg.text_content("#uso-ia details.uso-ult:not(.uso-onde)"))
        self.assertNotIn("novidades", pg.text_content("#uso-ia details.uso-ult:not(.uso-onde)"))
        self.assertIn("Sem cota agora", pg.text_content("#uso-ia details.uso-ult:not(.uso-onde)"))
        # os Últimos pedidos: o último do cartão, logo depois da dobra das notas
        # 0.73.0: o histórico numa coluna (.uso-hist) e os Últimos pedidos na outra (.uso-cons); no celular, um embaixo do outro
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-ult:not(.uso-onde)", "d => [d.parentElement.className, d.parentElement.previousElementSibling.lastElementChild.className, d.nextElementSibling]"), ["uso-cons", "uso-ult uso-onde", None])
        # 0.73.0 (o dono: "Uso da IA nas configurações deixar em uma linha só ela inteira separando histórico e consultas em 2
        # colunas"): no computador, o cartão na largura toda, o histórico à esquerda e os Últimos pedidos à direita, abertos
        LAY = """() => { const c = document.querySelector('#uso-ia'), g = c.parentElement.getBoundingClientRect(), b = c.getBoundingClientRect();
          const h = c.querySelector('.uso-hist').getBoundingClientRect(), u = c.querySelector('.uso-cons').getBoundingClientRect();
          return [Math.round(b.width - g.width), Math.round(u.left - h.right), Math.round(h.top - u.top), Math.abs(h.width - u.width) <= 1, c.querySelector('.uso-ult:not(.uso-onde)').open]; }"""
        self.assertLess(pg.evaluate(LAY)[2], 0, "no celular, os Últimos pedidos embaixo do histórico")
        apoio.tamanho(pg, 1280, 800)
        pg.click("#lado [data-v=mais]")  # no computador, a barra lateral; a tela se desenha de novo
        pg.click("[data-a=ir-config]")
        pg.wait_for_selector("#uso-ia .uso-cons")
        self.assertEqual(pg.evaluate(LAY), [0, 18, 0, True, True], "no computador, o Uso da IA na largura toda, em duas colunas, os Últimos pedidos abertos")
        pg.click("#uso-ia details.uso-ult:not(.uso-onde) summary")  # fecha, para o resto do teste começar como no celular
        apoio.tamanho(pg, 390, 800)
        # a ordem das partes, como no CorrerIA
        PARTES = """() => [...document.querySelectorAll('#uso-ia :is(.lead, .uso-tiles, .uso-chart, .uso-dias, .uso-cap, .uso-sec, .uso-tipos, .uso-custo, .uso-nota, .uso-ult)')]
          .map(e => e.classList[0] === 'uso-sec' || e.classList.contains('uso-nota') ? e.textContent.trim().slice(0, 12) : e.className)"""
        self.assertEqual(pg.evaluate(PARTES), ["lead", "uso-tiles", "uso-chart", "uso-dias", "Custo pelo C",
                                               "uso-tiles", "uso-custo", "uso-ult uso-onde", "Gemini: veja", "OpenAI: veja", "uso-ult"])
        self.assertEqual(pg.eval_on_selector_all("#uso-ia .uso-tiles .din", "ts => ts.map(t => t.innerText.replace(/\\s+/g, ' '))"),
                         ["Hoje US$ 0 menos de 1 centavo", "7 dias US$ 0,09", "Este mês US$ 0,25"])
        self.assertEqual(pg.eval_on_selector_all("#uso-ia .uso-custo li", "ls => ls.map(l => l.innerText.replace(/\\s+/g, ' '))"),
                         ["OdisseIA: Conversa por chat US$ 0,25 27 mil tokens", "OdisseIA: Conversa por chat com foto menos de US$ 0,01 1,9 mil tokens"],
                         "0.68.1 (o dono: «tem que aparecer App: XXX»): cada linha do custo começa pelo nome do app")
        VAOS = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), cs = s => getComputedStyle(document.querySelector(s));
          return [cs('#uso-ia .uso-sec').marginTop, cs('#uso-ia .uso-sec').marginBottom, cs('#uso-ia .uso-sec').fontWeight,
                  !!document.querySelector('#uso-ia .uso-sec svg'), Math.round(document.querySelector('#uso-ia .uso-sec').getBoundingClientRect().top - r('#uso-ia .uso-dias').bottom),
                  cs('#uso-ia .uso-tiles .din .v').fontSize, cs('#uso-ia .uso-tiles .din .v').whiteSpace, cs('#uso-ia .uso-onde').marginTop, cs('#uso-ia .uso-ult:not(.uso-onde)').marginTop,
                  Math.round(r('#uso-ia .uso-ult:not(.uso-onde)').top - r('#uso-ia .uso-nota:last-of-type').bottom) >= 4]; }"""
        self.assertEqual(pg.evaluate(VAOS), ["16px", "8px", "600", True, 16, "20px", "nowrap", "10px", "0px", True])
        self.assertEqual(pg.eval_on_selector("#uso-ia .uso-custo li", "l => [getComputedStyle(l).display, getComputedStyle(l).paddingTop, getComputedStyle(l).borderTopStyle, getComputedStyle(l.querySelector('.v')).whiteSpace]"),
                         ["grid", "8px", "solid", "nowrap"])
        # um toque na barra mostra o dia embaixo; 0.75.1: a de hoje, não (os números de hoje já estão no quadro)
        self.assertEqual(pg.locator("#uso-ia .uso-cap").count(), 0)
        pg.click("#uso-ia .uso-bar >> nth=5")
        pg.wait_for_function("() => document.querySelector('#uso-ia .uso-cap').textContent.includes('3 pedidos')")
        self.assertEqual(pg.eval_on_selector_all("#uso-ia .uso-bar", "bs => bs.map(b => b.getAttribute('aria-pressed'))"), ["false"] * 5 + ["true", "false"])
        # 0.63.1 (o Uso da IA no visual do InventarIA): os quadros com a borda, no tom do cartão; as barras cinza e a do dia
        # escolhido na cor do app, sem transparência
        vis = pg.evaluate("""() => { const t = getComputedStyle(document.querySelector('#uso-ia .uso-tile')), c = getComputedStyle(document.querySelector('#uso-ia'));
            const b = [...document.querySelectorAll('#uso-ia .uso-bar i')].map(i => [getComputedStyle(i).backgroundColor, getComputedStyle(i).opacity]);
            const ac = document.createElement('i'); ac.style.color = 'var(--accent)'; document.querySelector('#uso-ia').append(ac); const cor = getComputedStyle(ac).color; ac.remove();
            return [t.borderTopWidth, t.backgroundColor === c.backgroundColor, b, cor]; }""")
        self.assertEqual(vis[:2], ["1px", True])
        self.assertEqual(vis[2][5], [vis[3], "1"], "a escolhida na cor do app")
        self.assertEqual(len({x[0] for i, x in enumerate(vis[2]) if i != 5}), 1, "as outras, do mesmo cinza")
        self.assertNotEqual(vis[2][0][0], vis[3])
        apoio.tamanho(pg, 390, 1400)
        pg.locator("#uso-ia").screenshot(path=os.path.join(os.environ.get("ODISSEIA_SHOTS") or tempfile.gettempdir(), "uso-ia-390.png"))
        self.assertEqual(pg.inner_text("#uso-ia details.uso-ult:not(.uso-onde) summary").strip(), "Últimos pedidos (2)")
        RESUMO = """s => { const c = getComputedStyle(s), i = s.querySelectorAll('svg');
          return [c.display, c.listStyleType, c.fontWeight, i.length, i[0].innerHTML.includes('m9 18 6-6-6-6'), i[1].innerHTML.includes('M12 7v5l3 2'),
                  getComputedStyle(i[0]).transform]; }"""
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-ult:not(.uso-onde) summary", RESUMO), ["inline-flex", "none", "600", 2, True, True, "none"])
        pg.click("#uso-ia details.uso-ult:not(.uso-onde) summary")
        # aberto, a seta gira 90°: matrix(0, 1, -1, 0, …) (ou 6.1e-17 no lugar do 0, conforme o Chromium)
        pg.wait_for_function("() => { const m = getComputedStyle(document.querySelector('#uso-ia .uso-ult:not(.uso-onde) summary svg')).transform.match(/matrix\\(([^,]+), ([^,]+), ([^,]+)/); return !!m && Math.abs(+m[1]) < 1e-6 && Math.abs(+m[2] - 1) < 1e-6 && Math.abs(+m[3] + 1) < 1e-6; }")
        self.assertIn("Recusado pelo limite", pg.inner_text("#uso-ia details.uso-ult:not(.uso-onde) li"))
        self.assertEqual(pg.eval_on_selector("#uso-ia details.uso-ult:not(.uso-onde) li", "l => [getComputedStyle(l).display, getComputedStyle(l).flexWrap, getComputedStyle(l.querySelector('.t')).flexBasis]"),
                         ["flex", "wrap", "100%"])

    def test_categoria_mudou_e_fechou(self):
        """A janela de uma categoria nova com o nome escrito: fechar pergunta «Salvar as mudanças?»; tocar fora continua; o
        Descartar fecha sem criar; e o Salvar da pergunta cria."""
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click("#nav .add")
        pg.wait_for_selector("#cat-nome")
        pg.fill("#cat-nome", "Favoritos")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".sair-caixa")
        pg.click(".sair-fundo", position={"x": 5, "y": 5})
        pg.wait_for_selector(".sair-caixa", state="detached")
        self.assertEqual(pg.input_value("#cat-nome"), "Favoritos", "continua editando")
        pg.keyboard.press("Escape")
        pg.click("[data-a=sair-descartar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertFalse(any(c["nome"] == "Favoritos" for cs in S.ler()["categorias"].values() for c in cs))
        pg.click("#nav .add")
        pg.fill("#cat-nome", "Favoritos")
        pg.keyboard.press("Escape")
        pg.click("[data-a=sair-salvar]")
        self.viu(pg, "Categoria criada.")
        self.assertTrue(any(c["nome"] == "Favoritos" for cs in S.ler()["categorias"].values() for c in cs))


    # o microfone de mentira: um tom (o oscilador do próprio Chromium) ou o erro que window.__mic disser
    MIC = """window.__mic = 'ok';
      if (navigator.mediaDevices) navigator.mediaDevices.getUserMedia = async () => {
        if (window.__mic === 'sem') throw Object.assign(new Error('sem'), { name: 'NoApi' });
        if (window.__mic !== 'ok') throw new DOMException('não deu', window.__mic);
        const ac = new AudioContext(), o = ac.createOscillator(), d = ac.createMediaStreamDestination(); o.connect(d); o.start(); return d.stream; };"""

    def test_0_43_colar_a_foto(self):
        """0.43.0 (o dono: "nas conversas não tem como o CTRL V anexar a foto que está no clipboard?"): o Ctrl+V com uma foto
        na área de transferência anexa como o Escolher fotos; o texto colado continua indo para a caixa."""
        pg = self.abrir()
        pg.click("#app .chat-top")
        pg.wait_for_selector("#conv-texto")
        colar = """async tipos => {
          const c = document.createElement('canvas'); c.width = c.height = 8; c.getContext('2d').fillRect(0, 0, 8, 8);
          const png = await new Promise(r => c.toBlob(r, 'image/png'));
          const dt = new DataTransfer();
          for (const t of tipos) {
            if (t === 'texto') dt.setData('text/plain', 'oi');
            else if (t === 'pdf') dt.items.add(new File(['%PDF-1.4 x'], 'a.pdf', {type: 'application/pdf'}));
            else dt.items.add(new File([png], 'image.png', {type: 'image/png'}));
          }
          const ev = new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true});
          document.querySelector('#conv-texto').dispatchEvent(ev);
          return ev.defaultPrevented;
        }"""
        self.assertFalse(pg.evaluate(colar, ["texto"]), "só texto: a caixa recebe")
        self.assertFalse(pg.evaluate(colar, ["pdf"]), "aqui a Conversa lê só fotos")
        self.assertEqual(pg.locator(".folha .conv-anexo").count(), 0)
        self.assertTrue(pg.evaluate(colar, ["foto", "foto"]))
        pg.wait_for_function("() => document.querySelectorAll('.folha .conv-anexo').length === 2")
        self.assertEqual(pg.locator(".folha .conv-mais").count(), 1, "o Adicionar mais continua")
        with pg.expect_request(lambda q: q.url.endswith("/api/conversa") and q.method == "POST") as pedido:
            pg.fill("#conv-texto", "o que é isto?")
            pg.click(".folha [data-a=conv-enviar]")
        corpo = pedido.value.post_data_json
        self.assertEqual(len(corpo["anexos"]), 2)
        self.assertEqual(corpo["anexos"][0]["tipo"], "image/jpeg", "a foto colada vai em JPEG")

    def test_varias_fotos_e_falar_junto(self):
        """0.41.0 (o dono: "Não tem como no chat mandar várias fotos de uma vez? E tem como no chat se eu coloco uma foto
        mesmo assim puder mandar um áudio junto?"): Escolher fotos pede várias; o Adicionar mais põe outras, até 6; com foto
        e a caixa vazia, o Falar ao lado do Enviar, e o que se fala vai junto com as fotos."""
        pg = self.abrir(antes=lambda p: p.add_init_script(self.MIC))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha [data-a=conv-falar]")
        foto = lambda n: {"name": n, "mimeType": "image/jpeg", "buffer": apoio.CAPAS["/viagem.jpg"]}
        with pg.expect_file_chooser() as fc:
            pg.click(".folha [data-a=conv-foto]")
        self.assertTrue(fc.value.is_multiple(), "Escolher fotos: várias de uma vez")
        fc.value.set_files(files=[foto("a.jpg"), foto("b.jpg")])
        pg.wait_for_function("() => document.querySelectorAll('.folha .conv-anexo').length === 2")
        self.assertEqual(pg.locator(".folha .conv-falar2").count(), 1, "com foto e a caixa vazia: o Falar ao lado do Enviar")
        self.assertEqual(pg.locator(".folha [data-a=conv-enviar]").count(), 1)
        self.assertEqual(pg.get_attribute(".folha .conv-falar2", "aria-label"), "Falar: junto com as fotos")
        self.assertEqual(pg.get_attribute(".folha [data-a=conv-tirar-foto] >> nth=0", "tabindex"), "-1")
        # o Adicionar mais escolhe outras; passando de 6, o aviso
        with pg.expect_file_chooser() as fc:
            pg.click(".folha .conv-mais")
        fc.value.set_files(files=[foto(f"{c}.jpg") for c in "cdefg"])
        pg.wait_for_function("() => document.querySelectorAll('.folha .conv-anexo').length === 6")
        self.viu(pg, "Até 6 fotos por mensagem.")
        self.assertEqual(pg.locator(".folha .conv-mais").count(), 0, "com 6, sem o Adicionar mais")
        for _ in range(4):
            pg.click(".folha [data-a=conv-tirar-foto] >> nth=1")
        pg.wait_for_function("() => document.querySelectorAll('.folha .conv-anexo').length === 2")
        self.assertEqual(pg.inner_text(".folha .conv-anexo >> nth=1"), "f.jpg", "a g não coube")
        # escrevendo, só o Enviar
        pg.fill("#conv-texto", "o que é isto?")
        pg.wait_for_selector(".folha .conv-falar2", state="detached")
        pg.fill("#conv-texto", "")
        pg.wait_for_selector(".folha .conv-falar2")
        # o Falar junto: o que se fala vai com as fotos
        pg.click(".folha .conv-falar2")
        pg.wait_for_selector(".folha .conv-bt.gravando:not([disabled])")
        # o som já chegando (o nível no botão): com o Windows carregado ele demora
        pg.wait_for_function("() => (document.querySelector('#conv-pri') || {style: {getPropertyValue: () => ''}}).style.getPropertyValue('--nivel') !== ''")
        pg.wait_for_timeout(700)
        with pg.expect_request(lambda q: q.url.endswith("/api/conversa") and q.method == "POST") as pedido:
            pg.click(".folha .conv-bt.gravando")
        corpo = pedido.value.post_data_json
        self.assertEqual((corpo["texto"], len(corpo["anexos"])), ("Quais séries estão em andamento?", 2))
        pg.wait_for_selector(".folha .msg.ia.pensando", state="detached")
        self.assertEqual(pg.locator(".folha .msg.eu .msg-minis .msg-mini").count(), 2, "as duas miniaturas na pergunta")
        self.assertEqual(pg.locator(".folha .conv-anexo").count(), 0)

    def test_microfone_cada_erro_e_o_cancelar(self):
        """O Falar da Conversa e o do alto: cada erro do microfone vira o aviso dele (bloqueado, sem microfone, em uso por outro
        app, outro erro); ouvindo, o Cancelar e o Voltar do celular param sem sair; o Pronto manda o que ouviu (ou avisa que
        não ouviu nada)."""
        pg = self.abrir(antes=lambda p: p.add_init_script(self.MIC))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha [data-a=conv-falar]")
        for nome, aviso in (("NotAllowedError", "O microfone está bloqueado para o Home Assistant."), ("NotFoundError", "Não achei um microfone neste aparelho."),
                            ("NotReadableError", "O microfone está sendo usado por outro app."), ("OutroErro", "Não consegui abrir o microfone. Tente de novo."),
                            ("sem", "Este navegador não deixa usar o microfone aqui.")):
            pg.evaluate("n => { window.__mic = n; window.__avisos = []; }", nome)
            pg.click(".folha [data-a=conv-falar]")
            pg.wait_for_function("t => (window.__avisos || []).some(a => a.startsWith(t))", arg=aviso)
        # 0.60.0 (os textos da família, «sim, pode seguir»): sem https, o microfone diz onde funciona
        pg.evaluate("() => { window.__mic = 'sem'; window.__avisos = []; Object.defineProperty(window, 'isSecureContext', { get: () => false, configurable: true }); }")
        pg.click(".folha [data-a=conv-falar]")
        pg.wait_for_function("t => (window.__avisos || []).includes(t)", arg="O microfone só funciona com o Home Assistant num endereço seguro (https), como o do Home Assistant Cloud.")
        pg.evaluate("() => Object.defineProperty(window, 'isSecureContext', { get: () => true, configurable: true })")
        pg.evaluate("window.__mic = 'ok'")
        pg.click(".folha [data-a=conv-falar]")
        pg.wait_for_selector(".folha [data-a=conv-falar-x]")
        pg.click(".folha [data-a=conv-falar-x]")
        pg.wait_for_selector(".folha [data-a=conv-falar-x]", state="detached")
        pg.click(".folha [data-a=conv-falar]")
        pg.wait_for_selector(".folha [data-a=conv-falar-x]")
        pg.go_back()  # gravando, o Voltar só para de gravar
        pg.wait_for_selector(".folha [data-a=conv-falar-x]", state="detached")
        self.assertEqual(pg.locator(".folha.conversa").count(), 1, "a Conversa fica")
        pg.click(".folha [data-a=conv-falar]")
        pg.wait_for_selector(".folha .conv-bt.gravando:not([disabled])")
        pg.wait_for_timeout(700)
        pg.click(".folha .conv-bt.gravando")
        # o Pronto: sem som que preste, «Não ouvi nada»; com som, entende e manda (espera acabar de entender e de enviar)
        pg.wait_for_function("() => !document.querySelector('.folha .conv-bt.gravando, .folha .conv-bt.pri[disabled], .folha .pensando')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # o Falar do alto: o Adicionar ouvindo; o X para
        pg.evaluate("window.__mic = 'NotAllowedError'; window.__avisos = []")
        pg.wait_for_selector("#app .mic-top")
        pg.click("#app .mic-top")
        self.viu(pg, "O microfone está bloqueado para o Home Assistant. Libere no cadeado ao lado do endereço ou, no celular, nas permissões do app.")
        pg.evaluate("window.__mic = 'ok'")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # 0.50.0: a janela Falar; o X fecha e o microfone para
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha #voz-pronto:not([disabled])")
        pg.click(".folha [data-a=fechar]")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha #voz-pronto:not([disabled])")
        pg.go_back()  # gravando, o Voltar só para de gravar
        pg.wait_for_selector(".folha #voz-pronto[disabled]")
        self.assertEqual(pg.inner_text(".folha .folha-tt"), "Falar", "a janela fica")
        pg.click(".folha #voz-mic")  # o microfone começa de novo
        pg.wait_for_selector(".folha #voz-pronto:not([disabled])")
        # o som já chegando (o nível no microfone): no Windows carregado ele demorava
        pg.wait_for_function("() => (document.querySelector('#voz-mic') || {style: {getPropertyValue: () => ''}}).style.getPropertyValue('--nivel') !== ''")
        pg.wait_for_timeout(700)
        pg.click(".folha #voz-mic")  # tocar no microfone ouvindo é o Pronto
        pg.wait_for_function("() => !/Ouvindo|Entendendo|Abrindo/.test((document.querySelector('.folha .voz-estado') || {}).textContent || '')")

    def test_episodio_notas_e_secoes(self):
        """A série: a temporada Nenhum ainda zera, outra temporada pede o episódio, o episódio grava; as notas gravam ao sair
        do campo; um cartão do Agora fecha e abre pelo título."""
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")
        pg = self.abrir()
        pg.click("#app .card > .rot[data-dobra]")
        pg.wait_for_selector("#app .card.fechada")
        pg.click("#app .card.fechada > .rot[data-dobra]")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha #f-temp")
        pg.select_option("#f-temp", "2")
        pg.wait_for_selector("#f-ep option[value='']", state="attached")
        # cada mudança é um pedido ao servidor: o arquivo só é lido depois da resposta (no Windows, ler enquanto ele grava
        # tranca o arquivo)
        with pg.expect_response("**/api/titulo"):
            pg.select_option("#f-ep", "2")
        t = S.ler()["titulos"][0]
        self.assertEqual((t["temp"], t["ep"]), (2, 2))
        with pg.expect_response("**/api/titulo"):
            pg.select_option("#f-temp", "0")
        pg.wait_for_function("() => document.querySelector('#f-ep').disabled")
        self.assertEqual((S.ler()["titulos"][0]["temp"], S.ler()["titulos"][0]["ep"]), (0, 0))
        pg.fill("#f-notas", "A Ana indicou")
        with pg.expect_response("**/api/titulo"):
            pg.click(".folha .topo-tit")
        self.assertEqual(S.ler()["titulos"][0]["notas"], "A Ana indicou")

    def test_respostas_que_falham(self):
        """A busca do Adicionar que falha diz o porquê; a pergunta da Conversa que não vai volta para a caixa; o código de barras
        sem a câmera pede o número."""
        def antes(p):
            p.route("**/api/busca?*", lambda r: r.fulfill(status=500, json={"erro": "O TMDB não respondeu."}))
            p.route("**/api/conversa", lambda r: r.fulfill(status=500, json={"erro": "A IA não respondeu."}) if r.request.method == "POST" else r.continue_())
            p.add_init_script("""window.BarcodeDetector = class { async detect() { return []; } };
              if (navigator.mediaDevices) navigator.mediaDevices.getUserMedia = async () => { throw new DOMException('não', 'NotAllowedError'); };""")
        pg = self.abrir(antes=antes)
        pg.click("#nav .add")
        pg.fill("#add-q", "estrelas")
        # 0.74.0: o erro com o Tentar de novo, que busca outra vez
        pg.wait_for_selector(".folha [data-a=add-de-novo]")
        self.assertIn("O TMDB não respondeu.", pg.inner_text(".folha"))
        with pg.expect_request("**/api/busca?*"):
            pg.click(".folha [data-a=add-de-novo]")
        pg.wait_for_selector(".folha [data-a=add-de-novo]")
        pg.keyboard.press("Escape")
        pg.click("#app .chat-top")
        pg.fill("#conv-texto", "o que ver hoje?")
        pg.click(".folha [data-a=conv-enviar]")
        self.viu(pg, "A IA não respondeu.")
        self.assertEqual(pg.input_value("#conv-texto"), "o que ver hoje?")
        pg.keyboard.press("Escape")
        S.salvar(dict(S.ler(), ajustes=dict(S.ler()["ajustes"], tipos={"filme": True, "serie": True, "jogo": True, "livro": True})))
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav .add")
        pg.click("[data-a=add-tipo][data-v=livro]")
        pg.click("[data-a=add-codigo]")
        self.viu(pg, "Não consegui abrir a câmera. Você pode escolher uma foto ou escrever o número do código.")

    def test_no_painel_do_home_assistant(self):
        """Dentro do painel do Home Assistant (um quadro na mesma origem): o tema de lá e os caminhos que ele passa
        (home-assistant/properties): /buscar/visto abre o Buscar no Visto, /sobre o Sobre."""
        casa = """<!doctype html><html><body style="margin:0"><home-assistant></home-assistant>
<iframe id="app" src="/" style="width:390px;height:800px;border:0"></iframe>
<script>document.querySelector('home-assistant').hass = { themes: { darkMode: false } };</script></body></html>"""
        pg = self.nav.new_page(viewport={"width": 420, "height": 820})
        pg.set_default_timeout(8000)
        self.addCleanup(pg.close)
        pg.route("**/casa-falsa.html", lambda r: r.fulfill(body=casa, content_type="text/html"))
        pg.goto(self.base + "/casa-falsa.html")
        fr = pg.frame_locator("#app")
        fr.locator("#app .card").first.wait_for()
        app = next(f for f in pg.frames if f != pg.main_frame)
        self.assertEqual(app.evaluate("document.documentElement.dataset.theme"), "light")
        mandar = lambda p: pg.evaluate("p => document.querySelector('#app').contentWindow.postMessage({type: 'home-assistant/properties', route: {path: p}}, '*')", p)
        mandar("/buscar/visto/")
        app.wait_for_function("() => (document.querySelector('[data-k=situacao].on') || {dataset: {}}).dataset.v === 'visto'")
        mandar("/sobre")
        app.wait_for_function("() => document.querySelector('#app h1').textContent.includes('Sobre')")


    def test_alterar_varios_quem_e_desfazer(self):
        """Buscar › Selecionar › Alterar: o Quem com Todos (de novo, ninguém), Ninguém, uma pessoa e Manter; aplicado, o
        Desfazer do aviso volta como estava."""
        for n in (101, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "quero"}, "person.ana")
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.wait_for_selector(".folha [data-a=lote-quem]")
        todos = ".folha [data-a=lote-quem][data-v='__todos__']"
        pg.click(todos)
        pg.wait_for_selector(todos + ".on")
        pg.click(todos)
        pg.wait_for_selector(".folha [data-a=lote-quem][data-v='__ninguem__'].on")
        pg.click(".folha [data-a=lote-quem][data-v='__manter__']")
        pg.wait_for_selector(".folha [data-a=lote-aplicar][disabled]", state="attached")
        pg.click(".folha [data-a=lote-quem][data-v='person.beto']")
        pg.click(".folha [data-a=lote-aplicar]")
        self.viu(pg, "2 títulos alterados")
        self.assertTrue(all(t["quem"] == ["person.beto"] for t in S.ler()["titulos"]))
        pg.click("#toast .toast-a")
        self.viu(pg, "Desfeito.")
        self.assertTrue(all(t["quem"] == ["person.ana"] for t in S.ler()["titulos"]))

    def test_colecao_pela_janela_do_filme(self):
        """A janela de um filme de uma coleção: o botão da coleção abre a coleção por cima, com a categoria para todos
        (Manter ou uma) e o Quero ver todos."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Família"})
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.click(".folha [data-a=abrir-colecao]")
        pg.wait_for_selector(".folha [data-a=col-todos]")
        cat = next(c for c in S.ler()["categorias"]["filme"] if c["nome"] == "Família")
        pg.click(f".folha [data-a=col-cat][data-v='{cat['id']}']")
        pg.click(".folha [data-a=col-todos][data-v=quero]")
        pg.wait_for_function("() => (window.__avisos || []).length > 0")
        filmes = {t["tmdb"]: t for t in S.ler()["titulos"]}
        self.assertIn(105, filmes, "a coleção entrou")
        self.assertEqual(filmes[105]["categoria"], cat["id"], "com a categoria escolhida")

    def test_concluidos_pela_categoria(self):
        """Concluídos: o filtro da categoria (a escolhida e Todas)."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "person.ana")
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Família"})
        d = S.ler()
        cat = d["categorias"]["filme"][0]["id"]
        d["titulos"][0]["categoria"] = cat
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=filme]")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="%s"]' % (cat,))
        pg.wait_for_function("() => document.querySelectorAll('#app .tit').length === 1")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v=""]')
        pg.wait_for_function("() => document.querySelectorAll('#app .tit').length === 2")

    def test_no_celular_nada_abre_o_teclado_sozinho(self):
        """No celular: o toque no campo põe o foco; passado o tempo, o foco que o app põe sozinho (o Adicionar da Nova
        pergunta vazia) não vale."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(pg.close)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        pg.tap("#app .chat-top")
        pg.wait_for_selector(".folha #conv-texto")
        pg.tap("#conv-texto")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "conv-texto")
        pg.evaluate("document.activeElement.blur()")
        pg.wait_for_timeout(1700)
        pg.tap(".folha [data-a=perg-editar]")
        pg.tap(".folha [data-a=perg-add]")  # vazio: o app tenta pôr o foco no campo
        self.assertNotEqual(pg.evaluate("document.activeElement.id"), "perg-nova", "o teclado não abre sozinho")
        self.assertEqual(self.erros, [])


    def test_leituras_que_falham(self):
        """Cada leitura que falha não trava a tela: a IA (a linha de que não deu para ver), a Memória da IA e o Uso da IA (0.75.2:
        o porquê, com o Tentar de novo; antes, vazios), os Dados (o aviso), a lista pronta do Adicionar (o erro em vermelho), a coleção (o erro na
        janela) e a IA de cada uso que não grava (o aviso)."""
        def falha(rota):
            return lambda r: r.fulfill(status=500, json={"erro": f"Sem {rota} agora."}) if r.request.method == "GET" else r.continue_()

        def antes(p):
            for rota in ("ia", "memoria-ia", "uso", "dados", "lista", "colecao"):
                p.route(f"**/api/{rota}*", falha(rota))
            p.route("**/api/ajustes", lambda r: r.fulfill(status=500, json={"erro": "Não gravou."}))
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, "person.ana")
        pg = self.abrir(antes=antes)
        self.config(pg)
        pg.wait_for_selector("#app .card")
        self.assertIn("Não consegui ver a IA do Home Assistant.", pg.inner_text("#app"))
        for cartao, frase in (("#memoria-ia", "Sem memoria-ia agora."), ("#uso-ia", "Sem uso agora.")):
            self.assertIn(frase, pg.inner_text(cartao))
            with pg.expect_request("**/api/" + ("uso" if cartao == "#uso-ia" else "memoria-ia")):
                pg.click(cartao + " [data-a=falta-de-novo]")
        pg.click("[data-a=aba][data-v=dados]")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha [data-a=dados-de-novo]")  # 0.74.0: na janela, com o Tentar de novo (era só um aviso que sumia)
        self.assertIn("Sem dados agora.", pg.inner_text(".folha"))
        with pg.expect_request("**/api/dados"):
            pg.click(".folha [data-a=dados-de-novo]")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav .add")
        pg.wait_for_selector(".folha [data-a=add-de-novo]")
        self.assertIn("Sem lista agora.", pg.inner_text(".folha"))
        with pg.expect_request("**/api/lista?*"):
            pg.click(".folha [data-a=add-de-novo]")
        pg.keyboard.press("Escape")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.click(".folha [data-a=abrir-colecao]")
        pg.wait_for_selector(".folha [data-a=col-de-novo]")
        self.assertIn("Sem colecao agora.", pg.inner_text(".folha"))
        with pg.expect_request("**/api/colecao*"):
            pg.click(".folha [data-a=col-de-novo]")

    def test_o_app_que_nao_abre(self):
        """Sem o estado do servidor ao abrir, a tela diz que não conseguiu abrir e o porquê; o Tentar de novo abre."""
        pg = self.nav.new_page(viewport={"width": 390, "height": 800})
        self.addCleanup(pg.close)
        pg.route("**/api/estado", lambda r: r.fulfill(status=500, json={"erro": "O servidor caiu."}))
        pg.goto(self.base + "/")
        pg.wait_for_selector(".boot [data-a=abrir-de-novo]")
        self.assertIn("Não consegui abrir o OdisseIA. O servidor caiu.", pg.inner_text(".boot"))
        pg.unroute("**/api/estado")
        pg.click(".boot [data-a=abrir-de-novo]")
        pg.wait_for_selector("#app .card")
        self.assertEqual(pg.locator(".boot").count(), 0)

    def test_categoria_sem_nome_e_a_caixa_da_temporada(self):
        """A Nova categoria sem nome: o aviso e a borda vermelha (no computador, com o foco nela). A temporada de uma série
        abre na caixa do app (com o ícone de cada opção)."""
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")
        pg = self.abrir(1280)
        pg.click("#lado [data-v=mais]")  # no computador, a barra lateral e o + no alto (.add-top)
        pg.click(".linha[data-tela=categorias]")
        pg.click(".add-top")
        pg.wait_for_selector("#cat-nome")
        pg.click(".folha [data-a=cat-salvar]")
        self.viu(pg, "Escreva o nome da categoria.")
        self.assertEqual(pg.get_attribute("#cat-nome", "aria-invalid"), "true")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "cat-nome", "no computador, o foco vai para o campo")
        pg.fill("#cat-nome", "X")
        self.assertIsNone(pg.get_attribute("#cat-nome", "aria-invalid"), "escrever tira o vermelho")
        pg.keyboard.press("Escape")
        pg.click(".sair-caixa p") if pg.locator(".sair-caixa p").count() else None  # um toque dentro da pergunta: nada
        pg.click("[data-a=sair-descartar]")
        pg.wait_for_selector(".folha", state="detached")
        pg.goto(self.base + "/")  # a série, no celular
        apoio.tamanho(pg, 390, 800)
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha #f-temp", state="attached")
        pg.focus("#f-temp")
        pg.keyboard.press("Enter")  # a caixa do app (o selectsheet.js), com o ícone que o app dá
        pg.wait_for_selector(".ss-wrap .ss-opt", state="attached")
        self.assertTrue(pg.evaluate("window.__selectSheet.isOpen()"))
        pg.keyboard.press("Escape")

    def test_ja_vi_de_um_que_ja_esta_na_lista(self):
        """No Adicionar, o Quero ver põe na lista; o Já vi do mesmo cartão muda para Visto (sem pôr de novo)."""
        pg = self.abrir()
        pg.click("#nav .add")
        pg.fill("#add-q", "viagem")
        pg.wait_for_selector(".cz:has-text('A Grande Viagem 2') [data-a=cz-quero]")
        pg.click(".cz:has-text('A Grande Viagem 2') [data-a=cz-quero]")
        pg.wait_for_function("() => (window.__avisos || []).length > 0")
        pg.click(".cz:has-text('A Grande Viagem 2') [data-a=cz-visto]")
        pg.wait_for_function("() => (window.__avisos || []).length > 1")
        ts = [t for t in S.ler()["titulos"] if t.get("tmdb") == 105]
        self.assertEqual([t["situacao"] for t in ts], ["visto"], "um título só, agora Visto")

    def test_fechar_tudo_vale_para_todas_as_abas(self):
        """Configurações: o Fechar tudo ao lado da busca fecha os cartões de todas as abas, e o Abrir tudo abre de novo."""
        pg = self.abrir()
        self.config(pg)
        pg.click(".busca-linha .dobrar-tudo")
        pg.click("[data-a=aba][data-v=aparencia]")
        pg.wait_for_selector("#tema.fechada")
        pg.click(".busca-linha .dobrar-tudo")
        pg.wait_for_selector("#tema:not(.fechada)")
        # 0.37.0 (o PADROES.md, «Toda busca igual»): só «Procurar» dentro; o nome diz onde; o Abrir tudo fora do Tab
        self.assertEqual(pg.get_attribute("#bq-config", "placeholder"), "Procurar")
        self.assertEqual(pg.get_attribute("#bq-config", "aria-label"), "Procurar nas configurações")
        self.assertEqual(pg.get_attribute(".busca-linha .dobrar-tudo", "tabindex"), "-1")

    def test_0_46_2_abrir_tudo_no_cabecalho_da_janela(self):
        """0.46.2 (o dono, com as duas linhas no alto de uma janela: "gostei da ideia 1, pode seguir"): o Fechar tudo e o
        Abrir tudo da janela ficam no cabeçalho, logo antes do X, sem a linha fina embaixo do título."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha .campo > .dobra-campo", state="attached")
        b = ".folha-cab > .dobrar-tudo.dt-cab"
        pg.wait_for_selector(b + ":not([hidden])")
        self.assertEqual(pg.evaluate(f"document.querySelector({b!r}).nextElementSibling.dataset.a"), "fechar", "antes do X")
        self.assertEqual(pg.locator(".folha .dt-janela").count(), 0, "sem a linha fina embaixo do cabeçalho")
        self.assertEqual(pg.get_attribute(b, "tabindex"), "-1")
        self.assertEqual(pg.get_attribute(b, "aria-label"), "Fechar tudo")
        dl = f"getComputedStyle(document.querySelector({(b + ' .dt-l')!r})).display"
        self.assertEqual(pg.evaluate(dl), "none", "no celular, só o ícone")
        pg.click(b)
        pg.wait_for_function("() => !document.querySelector('.folha .campo > .dobra-campo[aria-expanded=\"true\"]')")
        self.assertEqual(pg.get_attribute(b, "aria-label"), "Abrir tudo")
        pg.click(b)
        pg.wait_for_function("() => !document.querySelector('.folha .campo > .dobra-campo[aria-expanded=\"false\"]')")
        apoio.tamanho(pg, 1280, 800)
        pg.wait_for_function(f"() => {dl} !== 'none'")

    def test_0_75_o_nome_em_primeiro_e_sempre_aberto(self):
        """0.75.0 (o dono: "os nomes principais de algo nunca podem ser retraidos, pois eles são o minimo básico, revisar em todos
        os APPS"; "deixar o nome por primeiro"): na janela da categoria, o Nome é o primeiro campo, sem a seta; não fecha pelo
        título nem pelo Fechar tudo, nem no aparelho que o tinha fechado; o Tab segue a ordem da tela."""
        d = S.ler()
        S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Comédias"})
        S.salvar(d)
        pg = self.abrir()
        pg.evaluate("localStorage.setItem('odisseia-campos', JSON.stringify(['Nome', 'Cor']))")
        pg.reload()
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        campos = """() => [...document.querySelectorAll('.folha-corpo .campo')].map(c => { const r = c.querySelector(':scope > .lbl, :scope > label');
            return [r.dataset.campo || r.textContent.trim(), !!r.querySelector('.seta'), c.classList.contains('fechado')]; })"""
        nome = ["Nome", False, False]
        # a que já existe: o Nome e a Cor (fechada no aparelho; o Nome, não)
        pg.click("#cat-filme .cat-linha:has-text('Comédias')")
        pg.wait_for_selector(".folha #cat-nome")
        self.assertEqual(pg.evaluate(campos), [nome, ["Cor", True, True]])
        self.assertTrue(pg.is_visible("#cat-nome"))
        risco = "() => { const e = getComputedStyle(document.querySelector('.folha-meio > .campo')); return [e.borderBottomWidth, e.borderBottomStyle, e.paddingBottom]; }"
        self.assertEqual(pg.evaluate(risco), ["1px", "solid", "16px"], "a linha fina entre o Nome e os que fecham")
        pg.keyboard.press("Escape")
        # a nova, pelo +: o Nome vem antes do Tipo
        pg.click("#nav .add")
        pg.wait_for_selector(".folha #cat-nome")
        self.assertEqual(pg.evaluate(campos), [nome, ["Tipo", True, False], ["Cor", True, True]])
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.folha-corpo :is(textarea, .escolha)')][0].id"), "cat-nome", "o Tab começa no Nome")
        pg.click(".folha label[for=cat-nome]")
        pg.click(".folha-cab > .dobrar-tudo.dt-cab")  # um fechado e um aberto: o Fechar tudo
        pg.wait_for_function("() => !document.querySelector('.folha .dobra-campo[aria-expanded=\"true\"]')")
        self.assertEqual(pg.evaluate(campos), [nome, ["Tipo", True, True], ["Cor", True, True]])
        self.assertTrue(pg.is_visible("#cat-nome"), "o Nome continua aberto")
        pg.fill("#cat-nome", "Suspense")
        pg.click(".folha [data-a=cat-salvar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertIn("Suspense", [c["nome"] for cs in S.ler()["categorias"].values() for c in cs])

    def test_categorias_procurar_e_abrir_tudo(self):
        """0.37.0 (o dono: "dentro da tela de config, opção de procurar e de abrir tudo e fechar tudo, dentro da tela
        categorias tbm"): em Mais › Categorias, o Procurar no alto (sem acento nem maiúscula; o tipo que casa fica inteiro;
        nada, o aviso; o X limpa) e, à direita do campo, o Fechar tudo e o Abrir tudo dos cartões de cada tipo."""
        d = S.ler()
        for tipo, nome in (("filme", "Sessão da tarde"), ("filme", "Comédias"), ("serie", "Para ver a dois")):
            S.R.mudar_categorias(d, {"acao": "nova", "tipo": tipo, "nome": nome})
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.wait_for_selector(".busca-linha #bq-cat")
        self.assertEqual(pg.get_attribute("#bq-cat", "placeholder"), "Procurar")
        self.assertEqual(pg.get_attribute("#bq-cat", "aria-label"), "Procurar nas categorias")
        b = ".busca-linha > .dobrar-tudo"
        pg.wait_for_selector(b + ":not([hidden])")
        self.assertEqual(pg.get_attribute(b, "tabindex"), "-1", "o Tab não para nele")
        self.assertEqual(pg.inner_text(b).strip(), "Fechar tudo")
        T.TestTela.padrao(self, pg, "Categorias com o Procurar")
        vis = """[...document.querySelectorAll('#app > section.card')].filter(c => !c.hidden)
            .map(c => [c.id, [...c.querySelectorAll('.cat-linha')].filter(l => !l.hidden).map(l => l.querySelector('b').textContent)])"""
        pg.fill("#bq-cat", "COMEDIA")
        self.assertEqual(pg.evaluate(vis), [["cat-filme", ["Comédias"]]], "sem acento nem maiúscula; o resto sai")
        pg.fill("#bq-cat", "tarde SESSAO")
        self.assertEqual(pg.evaluate(vis), [["cat-filme", ["Sessão da tarde"]]], "0.77.1: as palavras em qualquer ordem")
        self.assertTrue(pg.is_visible("[data-a=bq-limpar][data-v=cat]"), "o X no fim, com algo escrito")
        self.assertEqual(pg.evaluate("getComputedStyle(document.querySelector('#cat-filme .cat-linha:not([hidden])')).borderTopStyle"),
                         "none", "a linha fina só entre as que ficam")
        pg.fill("#bq-cat", "series")
        self.assertEqual(pg.evaluate(vis), [["cat-serie", ["Para ver a dois"]]], "o tipo que casa fica inteiro")
        pg.fill("#bq-cat", "zzzz")
        pg.wait_for_selector("[data-bq-vazio=cat]:not([hidden])")
        self.assertEqual(pg.inner_text("[data-bq-vazio=cat]").split("\n")[0], "Nada com esse nome. Tente outra palavra.")
        self.assertEqual(pg.inner_text("[data-bq-vazio=cat] .btn").strip(), "Limpar", "0.74.0: o próximo passo embaixo da frase, em toda busca")
        pg.click("[data-a=bq-limpar][data-v=cat]")
        self.assertEqual(pg.input_value("#bq-cat"), "")
        self.assertEqual(len(pg.evaluate(vis)), pg.locator("#app > section.card").count(), "a lista volta inteira")
        self.assertTrue(pg.is_hidden("[data-a=bq-limpar][data-v=cat]"))
        pg.click(b)
        pg.wait_for_function("() => ![...document.querySelectorAll('#app > section.card')].some(c => !c.classList.contains('fechada'))")
        self.assertEqual(pg.inner_text(b).strip(), "Abrir tudo")
        pg.click(b)
        pg.wait_for_function("() => ![...document.querySelectorAll('#app > section.card')].some(c => c.classList.contains('fechada'))")
        self.assertEqual(pg.inner_text(b).strip(), "Fechar tudo")

    def test_apagar_do_pe_so_a_lixeira(self):
        """0.37.0 (o dono: "odisseia, botão de apagar no mesmo padrão dos outros"): no pé da janela da categoria e da do título,
        o Apagar é só a lixeira vermelha (o nome no aria-label), pequeno, e o outro botão fica com o resto da largura; a
        confirmação continua com o «Apagar» escrito."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"})
        d = S.ler()
        S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Favoritos"})
        S.salvar(d)
        pg = self.abrir()

        def confere(outro):
            a = pg.locator(".folha-pe [data-a=conf]")
            self.assertEqual(a.inner_text().strip(), "", "só o ícone")
            self.assertEqual(a.get_attribute("aria-label"), "Apagar")
            self.assertIn("perigo", a.get_attribute("class"), "vermelho")
            self.assertEqual(a.locator("svg").count(), 1, "a lixeira")
            la, lo = a.bounding_box()["width"], pg.locator(f".folha-pe [data-a={outro}]").bounding_box()["width"]
            self.assertLess(la, 70, "pequeno")
            self.assertGreater(lo, 3 * la, outro + " com o resto da largura")
            self.assertEqual(pg.evaluate("getComputedStyle(document.querySelector('.folha-pe [data-a=conf]')).color"),
                             pg.evaluate("getComputedStyle(document.querySelector('.folha-pe [data-a=conf] svg')).color"))
            a.click()
            self.assertEqual(pg.inner_text(".folha-pe .btn.perigo").strip(), "Apagar", "a confirmação diz o que faz")
            pg.click(".folha-pe [data-a=conf-nao]")
            pg.wait_for_selector(".folha-pe [data-a=conf]")
            pg.keyboard.press("Escape")
            pg.wait_for_selector(".folha", state="detached")

        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click("[data-a=cat-abrir][data-id]")
        confere("cat-salvar")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('A Grande Viagem')")
        confere("atualizar")

    def test_a_lista_confere_a_revisao(self):
        """A cada 20 s a tela confere a revisão: o que mudou em outro aparelho (ou pelo CorrerIA) aparece sozinho."""
        pg = self.abrir(antes=lambda p: p.clock.install())
        self.assertIn("Vamos começar", pg.inner_text("#app"))
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.beto")
        pg.clock.fast_forward("00:21")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('Farol Distante')")

    def test_a_propria_gravacao_nao_esconde_a_dos_outros(self):
        """A revisão: o Beto põe um filme pelo CorrerIA e a Ana, com a tela aberta, muda outro título. A revisão que volta
        da gravação dela já conta a do Beto: antes, a tela ficava com ela e a conferida a cada 20 s nunca lia de novo."""
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        pg = self.abrir(antes=lambda p: p.clock.install())
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.beto")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit")
        pg.wait_for_selector(".folha .topo-tit")
        pg.click(".folha [data-a=sit][data-v=visto]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=visto].on")
        self.assertNotIn("Farol Distante", pg.inner_text("#app"))
        pg.clock.fast_forward("00:21")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('Farol Distante')")

    def test_o_dia_vira_com_a_tela_aberta(self):
        """A revisão: a tela aberta de um dia para o outro lia o «hoje» só ao abrir; o episódio de hoje aparecia como «amanhã»
        até alguém gravar. O /api/rev leva o hoje do servidor, e a tela lê de novo quando ele muda. No dia em que o
        próximo episódio sai, o «Vi o T2 E3» já aparece (antes, só depois de o laço ler o TMDB de novo)."""
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")
        d = S.ler()
        t = d["titulos"][0]
        t.update(temp=2, ep=2, proximo=dict(t["proximo"], data="2026-11-25"))  # o próximo sai amanhã (hoje é 24/11/2026)
        S.salvar(d)
        pg = self.abrir(antes=lambda p: p.clock.install())
        self.assertIn("T2 E3 · amanhã", pg.inner_text("#episodios"))
        self.assertEqual(pg.locator("#vendo [data-a=proximo]").count(), 0, "ainda não saiu")
        with mock.patch.object(S, "agora_iso", return_value="2026-11-25T00:00:05"):
            pg.clock.fast_forward("00:21")
            pg.wait_for_function("() => document.querySelector('#episodios').innerText.includes('T2 E3 · hoje')")
            pg.click("#vendo [data-a=proximo]")
            self.viu(pg, "Mar de Estrelas: T2 E3 visto.")
        self.assertEqual((S.ler()["titulos"][0]["temp"], S.ler()["titulos"][0]["ep"]), (2, 3))
        self.assertEqual(pg.locator("#vendo [data-a=proximo]").count(), 0, "o T2 E4 ainda não tem data")

    @staticmethod
    def recusa(r, so=None):
        """O servidor recusa o POST (o 400 com o erro, que diz a rota e o que se pedia); `so(corpo)` escolhe quais."""
        q = r.request
        corpo = q.post_data_json if q.method == "POST" and q.post_data else None
        if not isinstance(corpo, dict) or (so and not so(corpo)):
            return r.continue_()
        rota = q.url.split("/api/", 1)[1].split("?")[0]
        r.fulfill(status=400, json={"erro": f"Recusado: {rota} {corpo.get('acao') or ','.join(sorted(corpo))}."})

    def test_gravacoes_que_falham(self):
        """Cada gravação que o servidor recusa diz o porquê e não muda nada: na janela da série (o próximo episódio, o
        Atualizar, o Quem e o Apagar), no Selecionar (o Alterar sem mudança, o Alterar e o Apagar), nas
        Configurações (uma chave, a chave do TMDB, a conta do IGDB, a cor, um tipo e as categorias únicas) e na categoria
        (o Salvar e o Apagar)."""
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.ana")
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Família"})
        antes = S.ler()
        pg = self.abrir(antes=lambda p: p.route("**/api/**", lambda r: self.recusa(r)))
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('Mar de Estrelas')")
        pg.click(".folha [data-a=proximo]")
        self.viu(pg, "Recusado: titulo proximo.")
        pg.click(".folha [data-a=atualizar]")
        self.viu(pg, "Recusado: titulo atualizar.")
        pg.click(".folha [data-a=quem][data-v='person.beto']")
        self.viu(pg, "Recusado: titulo mudar.")
        pg.click(".folha [data-a=conf][data-v^='apagar:']")
        pg.click(".folha [data-a=apagar]")
        self.viu(pg, "Recusado: titulo apagar_varios.")  # 0.74.0: o Apagar da ficha também tem o Desfazer
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # o Selecionar: os do tipo do primeiro da lista
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.click(".folha [data-a=lote-cat][data-v='']")  # Sem categoria, e nenhum tem: nada muda
        pg.click(".folha [data-a=lote-aplicar]")
        self.viu(pg, "Nada mudou.")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=sel-alterar]")
        pg.click(".folha [data-a=lote-quem][data-v='person.beto']")
        pg.click(".folha [data-a=lote-aplicar]")
        self.viu(pg, "Recusado: titulo lote.")
        self.assertFalse(pg.is_disabled(".folha [data-a=lote-aplicar]"), "dá para tentar de novo")
        pg.keyboard.press("Escape")
        if pg.locator("[data-a=sair-descartar]").count():
            pg.click("[data-a=sair-descartar]")
        pg.wait_for_selector(".folha", state="detached")
        self.tocar_e_ver(pg, "[data-a=sel-apagar]", "Recusado: titulo apagar_varios.")
        pg.click("[data-a=sel-fim]")
        # as Configurações
        self.config(pg)
        pg.click("[data-a=aj][data-k=sensores]")
        self.viu(pg, "Recusado: ajustes sensores.")
        pg.click("#tmdb [data-a=chave-trocar]")
        pg.fill("#f-chave", "chave-que-nao-vale")
        pg.click("#tmdb [data-a=chave-salvar]")
        self.viu(pg, "Recusado: tmdb chave.")
        pg.fill("#f-igdb-id", apoio.IGDB_ID)
        pg.fill("#f-igdb-segredo", apoio.IGDB_SEGREDO)
        pg.click("#igdb [data-a=igdb-salvar]")
        self.viu(pg, "Recusado: igdb cliente,segredo.")
        pg.click("[data-a=aba][data-v=aparencia]")
        pg.click("[data-a=cor]:not(.on)")
        self.viu(pg, "Recusado: ajustes cor.")
        pg.click("[data-a=aba][data-v=opcoes]")
        pg.click("[data-a=aj-tipo][data-k=jogo]")
        self.viu(pg, "Recusado: ajustes tipos.")
        pg.click("[data-a=aj-cat]")
        self.viu(pg, "Recusado: ajustes cat_unicas.")
        # a categoria
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click("[data-a=cat-abrir][data-id]")
        pg.fill("#cat-nome", "Família toda")
        pg.click(".folha [data-a=cat-salvar]")
        self.viu(pg, "Recusado: categorias editar.")
        self.assertFalse(pg.is_disabled(".folha [data-a=cat-salvar]"), "dá para tentar de novo")
        pg.click(".folha [data-a=conf][data-v^='cat:']")
        pg.click(".folha [data-a=cat-apagar]")
        self.viu(pg, "Recusado: categorias apagar.")
        depois = S.ler()
        self.assertEqual((depois["titulos"], depois["categorias"], depois["ajustes"]), (antes["titulos"], antes["categorias"], antes["ajustes"]), "nada mudou")

    def test_desfazer_que_falha(self):
        """O Desfazer do Apagar e do Alterar do Selecionar que o servidor recusa diz o porquê (e o que foi feito fica)."""
        for n in (101, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "quero"}, "person.ana")
        lotes = []

        def so(corpo):  # recusa o restaurar e o segundo lote (o do Desfazer)
            if corpo.get("acao") == "lote":
                lotes.append(1)
                return len(lotes) > 1
            return corpo.get("acao") == "restaurar"
        pg = self.abrir(antes=lambda p: p.route("**/api/titulo", lambda r: self.recusa(r, so)))
        pg.click("#nav [data-v=buscar]")
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.click(".folha [data-a=lote-quem][data-v='person.beto']")
        pg.click(".folha [data-a=lote-aplicar]")
        self.viu(pg, "2 títulos alterados")
        pg.click("#toast .toast-a")
        self.viu(pg, "Recusado: titulo lote.")
        self.assertTrue(all(t["quem"] == ["person.beto"] for t in S.ler()["titulos"]), "o Alterar ficou")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-apagar]")
        self.viu(pg, "2 títulos apagados")
        pg.click("#toast .toast-a")
        self.viu(pg, "Recusado: titulo restaurar.")
        self.assertEqual(S.ler()["titulos"], [], "o Apagar ficou")

    def test_mensagens_da_conversa(self):
        """A Conversa que não abriu diz por quê (0.75.2: na janela, com o Tentar de novo) e ainda envia (o Enter na caixa vazia, nada). As mensagens de cada jeito: a foto
        com a miniatura ou só «Foto», o erro, o Não e o Sim já decididos e o Sim que espera; enviar com a foto."""
        pg = self.abrir(1280, antes=lambda p: p.route("**/api/conversa", lambda r: r.fulfill(status=500, json={"erro": "A conversa não abriu."})
                                                      if r.request.method == "GET" else r.continue_()))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha:has-text('A conversa não abriu.') [data-a=falta-de-novo]")
        pg.focus("#conv-texto")
        pg.keyboard.press("Enter")  # vazia: nada vai
        pg.fill("#conv-texto", "o que ver hoje?")
        pg.keyboard.press("Enter")
        pg.wait_for_selector(".folha .msg.ia:not(.pensando)")
        self.assertIn("o que ver hoje?", pg.inner_text(".folha .msgs"))
        mini = "data:image/gif;base64,R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw=="
        conversa = {"mensagens": [
            {"papel": "eu", "texto": "olha este", "mini": mini}, {"papel": "eu", "texto": "", "foto": True},
            {"papel": "ia", "texto": "Não consegui ler a foto.", "erro": True},
            {"papel": "ia", "texto": "Pôr «Farol Distante»?", "decidido": "nao"},
            {"papel": "ia", "texto": "Pôr «A Grande Viagem»?", "decidido": "sim"},
            {"papel": "ia", "texto": "Marcar «Mar de Estrelas» como visto?", "sim": True}], "pendente": {"ferramenta": "marcar"}}
        pg = self.abrir(antes=lambda p: p.route("**/api/conversa", lambda r: r.fulfill(json=conversa) if r.request.method == "GET" else r.continue_()))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha .msg-mini")
        self.assertEqual(pg.locator(".folha .msg.eu .msg-foto").count(), 1)
        self.assertEqual(pg.locator(".folha .msg.ia.erro").count(), 1)
        t = pg.inner_text(".folha .msgs")
        self.assertIn("Você disse não.", t)
        self.assertIn("Você confirmou.", t)
        self.assertEqual(pg.locator(".folha [data-a=conv-sim]").count(), 2, "o Sim e o Não na última")
        with pg.expect_file_chooser() as fc:
            pg.click(".folha [data-a=conv-foto]")
        fc.value.set_files(files=[{"name": "poster.jpg", "mimeType": "image/jpeg", "buffer": apoio.CAPAS["/viagem.jpg"]}])
        pg.wait_for_selector(".folha .conv-anexo img")
        with pg.expect_request(lambda q: q.url.endswith("/api/conversa") and q.method == "POST") as pedido:
            pg.click(".folha [data-a=conv-enviar]")
        self.assertEqual(len(pedido.value.post_data_json["anexos"]), 1)
        pg.wait_for_selector(".folha .msg.ia.pensando", state="detached")
        self.assertNotIn("Mar de Estrelas", pg.inner_text(".folha .msgs"), "a conversa é a que o servidor devolveu")

    def test_jogos_e_livros(self):
        """Com os quatro tipos: o Concluídos vazio de cada um (a aba guardada que não existe vale a primeira), a Situação do
        Buscar pelo tipo escolhido (Concluídos, Jogados, Lidos) e a janela do jogo e do livro, com e sem o que a fonte diz."""
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["titulos"] = [
            {"id": "t0000a001", "tipo": "jogo", "igdb": 701, "nome": "Torre do Relógio", "ano": 2021, "situacao": "quero", "quem": ["person.ana"],
             "plataformas": ["PC", "PlayStation 5"], "link": "https://www.igdb.com/games/torre", "igdb_em": "2026-11-20T10:00:00", "data": "2021-06-15",
             "colecao": {"id": 501, "nome": "Saga da Torre", "capa": ""}},
            {"id": "t0000a002", "tipo": "jogo", "igdb": 703, "nome": "Torre do Relógio 3", "situacao": "quero", "quem": [], "data": "2027-03-01"},
            {"id": "t0000a003", "tipo": "livro", "ol": 901, "nome": "O Farol das Marés", "ano": 2001, "situacao": "quero", "quem": ["person.ana"],
             "autores": ["Ana Autora", "Beto Escritor"], "paginas": 320, "isbn": "9786500000016", "link": "https://openlibrary.org/works/OL901W",
             "ol_em": "2026-11-20T10:00:00"},
            {"id": "t0000a004", "tipo": "livro", "ol": 903, "nome": "Vidro", "situacao": "quero", "quem": []}]
        S.salvar(d)
        pg = self.abrir(antes=lambda p: p.add_init_script("try { localStorage.setItem('odisseia-vistos', 'nada') } catch (e) {}"))
        pg.click("#nav [data-v=vistos]")
        pg.wait_for_selector("#nada-visto")
        self.assertIn("O que a casa viu", pg.inner_text("#app"), "a aba que não existe: a primeira")
        pg.click("[data-a=hist][data-v=jogo]")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('O que a casa jogou')")
        pg.click("[data-a=hist][data-v=livro]")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('O que a casa leu')")
        pg.click("#nav [data-v=buscar]")
        self.assertIn("Concluídos", pg.text_content('.fg-ops[aria-label="Situação"]'))
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="livro"]')
        pg.wait_for_function("() => document.querySelector('.fg-ops[aria-label=Situação]').textContent.includes('Lidos')")
        pg.click("#resultado .tit:has-text('O Farol das Marés')")
        pg.wait_for_selector(".folha .credito a")
        t = pg.inner_text(".folha")
        for x in ("Autores", "Ana Autora, Beto Escritor", "ISBN 9786500000016", "320 páginas"):
            self.assertIn(x, t)
        pg.keyboard.press("Escape")
        pg.click("#resultado .tit:has-text('Vidro')")
        pg.wait_for_selector(".folha .vazio")
        self.assertIn("A fonte não diz o autor.", pg.inner_text(".folha"))
        pg.keyboard.press("Escape")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="jogo"]')
        pg.wait_for_function("() => document.querySelector('.fg-ops[aria-label=Situação]').textContent.includes('Jogados')")
        pg.click("#resultado .tit:has-text('Torre do Relógio 3')")
        pg.wait_for_selector(".folha .vazio")
        t = pg.inner_text(".folha")
        self.assertIn("O IGDB não diz as plataformas.", t)
        self.assertIn("sai ", t)
        pg.keyboard.press("Escape")
        pg.locator("#resultado .tit").filter(has_text="Torre do Relógio").filter(has_not_text="Relógio 3").click()
        pg.wait_for_selector(".folha [data-a=abrir-colecao][data-j]")
        self.assertEqual(pg.locator(".folha [data-a=plataforma]").all_inner_texts(), ["PC", "PlayStation 5"])
        self.assertEqual(pg.get_attribute(".folha .credito a", "href"), "https://www.igdb.com/games/torre")

    def test_cartoes_da_ia_em_cada_estado(self):
        """Integrações: a IA que não está pronta (sem o motivo), a fala pronta sem a IA, o Uso sem chamadas com o provedor
        único das IAs de lá; depois, com as IAs escolhidas (a de fotos só de texto não vale), a fala com o escolhido que
        sumiu e o Claude no Uso. A Memória da IA com duas frases tem o Procurar."""
        ents = [{"id": "ai_task.openai_gpt", "nome": "OpenAI GPT", "imagens": True}, {"id": "ai_task.openai_mini", "nome": "OpenAI mini", "imagens": False}]
        ia1 = {"ligada": True, "pronta": False, "motivo": "", "entidades": ents, "conversa": "",
               "fala": {"pronta": True, "nome": "", "automatico": "Whisper", "opcoes": [{"id": "stt.whisper", "nome": "Whisper"}]}}
        uso1 = {"hoje": {"chamadas": 1}, "semana": {"chamadas": 1}, "mes": {"chamadas": 1}, "dias": [{"dia": "2026-11-30", "chamadas": 1}], "ultimas": []}
        mem = {"lista": [{"id": "m1", "texto": "A Ana não gosta de terror", "em": "2026-11-20T10:00:00", "app": "OdisseIA", "quem": "Ana"},
                         {"id": "m2", "texto": "O Beto dorme cedo"}], "max": 60}

        def rotas(ia, uso):
            def antes(p):
                p.route("**/api/ia*", lambda r: r.fulfill(json=ia))
                p.route("**/api/uso", lambda r: r.fulfill(json=uso))
                p.route("**/api/memoria-ia", lambda r: r.fulfill(json=mem) if r.request.method == "GET" else r.continue_())
            return antes
        pg = self.abrir(antes=rotas(ia1, uso1))
        self.config(pg)
        pg.wait_for_selector("#uso-ia .uso-tiles")
        self.assertIn("A IA não está pronta.", pg.inner_text("#ia"))
        self.assertIn("Só com a IA pronta.", pg.inner_text("#falar"))
        self.assertIn("Nenhum pedido.", pg.text_content("#uso-ia details.uso-ult:not(.uso-onde)"))
        self.assertEqual(pg.inner_text("#uso-ia details.uso-ult:not(.uso-onde) summary").strip(), "Últimos pedidos", "sem pedidos, sem o número")
        self.assertIn("OpenAI: veja o consumo e o custo", pg.text_content("#uso-ia details.uso-onde"), "o provedor único das IAs de lá")
        pg.fill("#bq-mem", "beto")
        pg.wait_for_function("() => [...document.querySelectorAll('.mem-lista > li')].filter(li => !li.hidden).length === 1")
        self.assertIn("O Beto dorme cedo", pg.inner_text(".mem-lista"))
        pg.close()
        d = S.ler()
        d["ajustes"].update(ia_conversa="ai_task.openai_gpt", ia_fotos="ai_task.openai_mini", ia_pesquisa="ai_task.claude_sonnet", fala="stt.sumiu")
        S.salvar(d)
        ia2 = dict(ia1, pronta=True, conversa="ai_task.openai_gpt", fala=dict(ia1["fala"], escolha_sumiu=True))
        uso2 = dict(uso1, ultimas=[{"tipo": "pesquisa", "ia": "ai_task.claude_sonnet", "resultado": "ok", "segundos": 2, "tokens": 900, "quando": "2026-11-30T08:00:00"}])
        pg = self.abrir(antes=rotas(ia2, uso2))
        self.config(pg)
        pg.wait_for_selector("#uso-ia .uso-tiles")
        self.assertIn("Usando OpenAI GPT", pg.inner_text("#ia"))
        self.assertEqual(pg.input_value("#ia-conversa"), "ai_task.openai_gpt")
        self.assertTrue(pg.locator("#ia-fotos option[value='ai_task.openai_mini']").is_disabled())
        self.assertIn("(só texto)", pg.text_content("#ia-fotos"))
        self.assertIn("O escolhido não foi encontrado: usando o automático.", pg.inner_text("#falar"))
        self.assertIn("a fala para texto do Home Assistant", pg.inner_text("#falar"))
        self.assertIn("Claude: veja o consumo e o custo", pg.text_content("#uso-ia details.uso-onde"))
        pg.close()
        # 0.60.0 (como o CorrerIA 1.137.1): sem nenhuma fala para texto no Home Assistant, o status manda para o Como configurar
        ia3 = dict(ia2, fala={"pronta": False, "sem_motor": True, "opcoes": [],
                              "motivo": "O Home Assistant não tem fala para texto (Configurações › Assistentes de voz)."})
        pg = self.abrir(antes=rotas(ia3, uso2))
        self.config(pg)
        pg.wait_for_selector("#falar .passos")
        self.assertIn("Sem fala para texto · Veja abaixo como ligar.", pg.inner_text("#falar .status"))
        self.assertIn("Sem ele, instale o app Whisper e aceite a integração que o Home Assistant oferecer. Ele é de graça e roda em casa.", pg.inner_text("#falar .passos"))

    def aviso_novo(self, pg, contem):
        """Espera o próximo aviso que tem esse trecho (o mesmo aviso pode vir mais de uma vez)."""
        n = pg.evaluate("t => (window.__avisos || []).filter(x => x.includes(t)).length", contem)
        return lambda: pg.wait_for_function("([t, n]) => (window.__avisos || []).filter(x => x.includes(t)).length > n", arg=[contem, n])

    def tocar_e_ver(self, pg, sel, contem="Recusado"):
        espera = self.aviso_novo(pg, contem)
        pg.click(sel)
        espera()

    def test_mais_gravacoes_que_falham(self):
        """O que mais o servidor pode recusar, com o aviso: no Adicionar (abrir, Quero ver, Já vi, a coleção inteira, pela
        capa e pela janela da coleção), nas chaves do TMDB e do IGDB (Apagar), nos Dados (criar backup, restaurar,
        importar, apagar tudo), na Memória da IA (apagar uma frase) e na Nova conversa."""
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        apoio.pedir(self.base, "POST", "/api/dados/backup", {})
        apoio.pedir(self.base, "POST", "/api/memoria-ia", {"acao": "nova", "texto": "O Beto prefere comédia"})
        self.addCleanup(lambda: [apoio.pedir(self.base, "POST", "/api/memoria-ia", {"acao": "apagar", "id": x["id"]})
                                 for x in apoio.pedir(self.base, "GET", "/api/memoria-ia")[1]["lista"]])
        pg = self.abrir(antes=lambda p: p.route("**/api/**", lambda r: self.recusa(r, lambda c: "texto" not in c)))
        pg.click("#nav .add")
        pg.fill("#add-q", "viagem")
        cz = ".cz:has-text('A Grande Viagem 2')"
        pg.wait_for_selector(cz + " [data-a=cz-quero]")
        for a in ("cz-quero", "cz-visto", "cz-abrir"):
            self.tocar_e_ver(pg, f"{cz} [data-a={a}]")
        col = ".cz:has-text('Coleção A Grande Viagem')"
        self.tocar_e_ver(pg, f"{col} [data-a=cz-col-todos][data-v=quero]")
        pg.click(f"{col} [data-a=cz-abrir]")
        pg.wait_for_selector(".folha [data-a=col-todos][data-v=quero]")
        self.tocar_e_ver(pg, ".folha [data-a=col-todos][data-v=quero]")
        self.assertEqual(S.ler()["titulos"], [], "nada entrou")
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.config(pg)
        self.tocar_e_ver(pg, "#tmdb [data-a=chave-apagar]")
        self.tocar_e_ver(pg, "#igdb [data-a=igdb-apagar]")
        pg.wait_for_selector("[data-a=mem-del]")
        self.tocar_e_ver(pg, "[data-a=mem-del]")
        pg.click("[data-a=aba][data-v=dados]")
        self.tocar_e_ver(pg, "#backup [data-a=backup]")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.click(".folha .zips [data-a=conf]")
        self.tocar_e_ver(pg, ".folha [data-a=restaurar]")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.set_input_files("#dados-arquivo", files=[{"name": "odisseia.zip", "mimeType": "application/zip", "buffer": b"PK nada"}])
        self.tocar_e_ver(pg, "#importar [data-a=importar]")
        pg.click("#zerar [data-a=conf]")
        self.tocar_e_ver(pg, "#zerar [data-a=zerar]")
        # a Conversa: uma pergunta vai (o servidor aceita o texto); a Nova conversa, não
        pg.click("#app .chat-top")
        pg.fill("#conv-texto", "o que ver hoje?")
        pg.click(".folha [data-a=conv-enviar]")
        pg.wait_for_selector(".folha [data-a=conv-nova]:not([disabled])")
        self.tocar_e_ver(pg, ".folha [data-a=conv-nova]")
        self.assertIn("o que ver hoje?", pg.inner_text(".folha .msgs"), "a conversa ficou")

    def test_teclas_e_o_voltar(self):
        """No computador: o Enter na Memória da IA, na chave do TMDB, na pergunta nova e numa pergunta escrita; o Espaço no
        título de um cartão; o Adicionar na memória vazio põe o foco no campo. O Voltar numa categoria mudada pergunta, e o
        Voltar de novo fecha sem salvar; o Esc com a pergunta aberta fecha só a pergunta; o X da Conversa com as perguntas
        abertas fecha as duas."""
        pg = self.abrir(1280)
        pg.click("#lado [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.wait_for_selector("#mem-texto")
        pg.click("[data-a=mem-add]")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "mem-texto", "vazio: o foco no campo")
        pg.fill("#mem-texto", "A Ana gosta de séries curtas")
        espera = self.aviso_novo(pg, "Memória")
        pg.keyboard.press("Enter")
        espera()
        self.addCleanup(lambda: [apoio.pedir(self.base, "POST", "/api/memoria-ia", {"acao": "apagar", "id": x["id"]})
                                 for x in apoio.pedir(self.base, "GET", "/api/memoria-ia")[1]["lista"]])
        pg.click("#tmdb [data-a=chave-trocar]")
        pg.fill("#f-chave", apoio.CHAVE)
        espera = self.aviso_novo(pg, "TMDB")
        pg.press("#f-chave", "Enter")
        espera()
        pg.focus("#tmdb .rot")
        pg.keyboard.press(" ")
        pg.wait_for_selector("#tmdb.fechada")
        # a Conversa: a pergunta nova pelo Enter, uma pergunta escrita sai com o Enter, e o X fecha tudo
        pg.click("#lado .chat-top, #app .chat-top")
        pg.click(".folha [data-a=perg-editar]")
        n = pg.locator(".folha .perg-txt").count()
        pg.fill("#perg-nova", "O que estreia amanhã?")
        pg.press("#perg-nova", "Enter")
        pg.wait_for_function(f"() => document.querySelectorAll('.folha .perg-txt').length === {n + 1}")
        pg.focus(".folha .perg-txt >> nth=0")
        pg.keyboard.press("Enter")
        self.assertNotEqual(pg.evaluate("document.activeElement.className"), "perg-txt")
        pg.click(".folha .folha-cab [data-a=fechar]")
        pg.wait_for_selector(".folha", state="detached")
        # a categoria nova com o nome escrito: o Voltar pergunta; o Esc fecha só a pergunta; o Voltar duas vezes sai sem salvar
        pg.click("#lado [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click(".add-top")
        pg.fill("#cat-nome", "Fim de semana")
        pg.go_back()
        pg.wait_for_selector(".sair-caixa")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".sair-caixa", state="detached")
        self.assertEqual(pg.input_value("#cat-nome"), "Fim de semana", "continua escrevendo")
        pg.go_back()
        pg.wait_for_selector(".sair-caixa")
        pg.go_back()
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual([c["nome"] for c in sum(S.ler()["categorias"].values(), [])], [], "nada salvo")

    def test_codigo_de_barras_que_nao_le_e_o_fechar(self):
        """O leitor de código de barras com a câmera: um quadro que dá erro, um código sem número e um que não é de livro
        não param a leitura; o Fechar sai da câmera e o Adicionar continua aberto."""
        def antes(p):
            p.add_init_script("""navigator.mediaDevices.getUserMedia = async () => document.createElement('canvas').captureStream();
              window.__vezes = 0;
              window.BarcodeDetector = class { async detect() { window.__vezes++;
                if (window.__vezes === 1) throw new Error('quadro ruim');
                return window.__vezes === 2 ? [{}] : [{ rawValue: '7891234567895' }]; } };""")
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        S.salvar(d)
        pg = self.abrir(antes=antes)
        pg.click("#nav .add")
        pg.click("[data-a=add-tipo][data-v=livro]")
        pg.click("[data-a=add-codigo]")
        pg.wait_for_selector(".cod-cam")
        pg.wait_for_function("() => window.__vezes >= 4")
        self.assertEqual(pg.locator(".cod-cam").count(), 1, "continua lendo")
        pg.click(".cod-cam [data-a=cod-fechar]")
        pg.wait_for_selector(".cod-cam", state="detached")
        pg.wait_for_selector(".folha [data-a=add-codigo]")
        n = pg.evaluate("window.__vezes")
        pg.wait_for_timeout(600)
        self.assertEqual(pg.evaluate("window.__vezes"), n, "a leitura parou")

    # o som todo de mentira (o microfone e o AudioContext, só o webkitAudioContext, que recusa a taxa pedida, começa
    # suspenso e não fecha direito): o som chega pelo window.__falar(n), n pedaços de 4096 amostras
    SOM = """(() => {
      navigator.mediaDevices.getUserMedia = async () => ({ getTracks: () => [{ stop() {} }] });
      class Ctx {
        constructor(o) { if (o) throw new Error('sem essa taxa'); this.state = 'suspended'; this.sampleRate = 16000; this.destination = {}; }
        resume() { return Promise.reject(new Error('não')); }
        close() { return Promise.reject(new Error('não')); }
        createMediaStreamSource() { return { connect() {}, disconnect() { throw new Error('já fechado'); } }; }
        createScriptProcessor() { const no = { connect() {}, disconnect() {} }; window.__no = no; return no; }
      }
      delete window.AudioContext; window.AudioContext = undefined; window.webkitAudioContext = Ctx;
      window.__falar = n => { for (let i = 0; i < n; i++) window.__no.onaudioprocess({ inputBuffer: { getChannelData: () => new Float32Array(4096).fill(0.2) } }); };
    })();"""

    def test_falar_com_o_som_de_mentira(self):
        """O Falar (o som de mentira, que roda em qualquer máquina): pouco som, «Não ouvi nada»; a fala que volta vazia, na
        Conversa nada vai e no Adicionar «Não entendi»; a fala que falha, o aviso; o Esc que fecha a Conversa para o
        microfone."""
        falas = []

        def fala(r):
            falas.append(1)
            if len(falas) == 2:
                return r.fulfill(status=500, json={"erro": "A fala caiu."})
            r.fulfill(json={"texto": ""})

        def antes(p):
            p.add_init_script(self.SOM)
            p.route("**/api/fala", fala)
        pg = self.abrir(antes=antes)
        pg.click("#app .chat-top")
        pri = ".folha .conv-bt.gravando:not([disabled])"
        for n, aviso in ((1, "Não ouvi nada. Toque no microfone e fale."), (3, None), (3, "A fala caiu.")):
            pg.click(".folha [data-a=conv-falar]")
            pg.wait_for_selector(pri)
            pg.evaluate("n => window.__falar(n)", n)
            espera = self.aviso_novo(pg, aviso) if aviso else None
            pg.click(pri)
            if espera:
                espera()
            pg.wait_for_selector(".folha [data-a=conv-falar]:not([disabled])")
        self.assertEqual(pg.locator(".folha .msg.eu").count(), 0, "a fala vazia não vira pergunta")
        # ouvindo, o Esc fecha a Conversa e o microfone para junto
        pg.click(".folha [data-a=conv-falar]")
        pg.wait_for_selector(pri)
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # o Falar do alto (a janela Falar): a fala vazia
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha #voz-pronto:not([disabled])")
        pg.evaluate("window.__falar(3)")
        espera = self.aviso_novo(pg, "Não entendi.")
        pg.click(".folha #voz-pronto")
        espera()
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#app .mic-top")
        pg.wait_for_selector(".folha #voz-pronto:not([disabled])")
        espera = self.aviso_novo(pg, "Não ouvi nada.")
        pg.click(".folha #voz-pronto")
        espera()

    @staticmethod
    def com_estado(p, mudar):
        """O /api/estado de verdade, mudado por mudar(j) no caminho (dados que a casa de teste não tem)."""
        def rota(r):
            try:
                res = r.fetch()
                j = res.json()
            except Exception:  # noqa: BLE001  (a página fechou no meio do pedido)
                return
            mudar(j)
            r.fulfill(response=res, json=j)
        p.route("**/api/estado", rota)

    def test_titulos_de_cada_jeito(self):
        """Títulos que a casa de teste não tem: o episódio seguinte na outra temporada (ou na que vem depois de uma que
        sumiu), a série que terminou, o próximo episódio amanhã e ontem, os jogos que vão sair em ordem, o filme curto, a
        pessoa que não é mais da casa, onde assistir com o link, o Agrupar por gênero (o Sem gênero) e por categoria."""
        import datetime
        hoje = datetime.date.today()
        d = lambda n: (hoje + datetime.timedelta(days=n)).isoformat()
        base = {"quem": ["person.ana"], "categoria": "", "notas": "", "generos": [], "capa": "", "sinopse": "", "original": "", "ano": 2020}
        cats = {"filme": [{"id": "c000001", "nome": "Família", "cor": "azul"}, {"id": "c000002", "nome": "Ação", "cor": "verde"}]}
        ts = [
            dict(base, id="t00000001", tipo="serie", nome="Mar de Estrelas", situacao="quero", temp=1, ep=2,
                 temporadas=[{"n": 1, "episodios": 2}, {"n": 2, "episodios": 3}], ultimo={"data": d(-3), "temp": 2, "ep": 3, "nome": ""},
                 proximo={"data": d(1), "temp": 2, "ep": 4, "nome": ""}, fim=False, generos=["Ficção"]),
            dict(base, id="t00000002", tipo="serie", nome="Casa no Morro", situacao="quero", temp=5, ep=1,
                 temporadas=[{"n": 1, "episodios": 2}, {"n": 6, "episodios": 4}], ultimo={"data": d(-1), "temp": 6, "ep": 2, "nome": ""},
                 proximo={"data": d(0), "temp": 6, "ep": 3, "nome": ""}, fim=True),
            dict(base, id="t00000003", tipo="serie", nome="Vazia", situacao="quero", temp=0, ep=0, temporadas=[], ultimo={"data": d(-9), "temp": 1, "ep": 1, "nome": ""}),
            dict(base, id="t00000004", tipo="filme", nome="Curta", situacao="quero", duracao=45, quem=["person.ze"], categoria="c000002",
                 onde={"assinatura": ["Netflix"], "gratis": [], "alugar": [], "comprar": [], "link": "https://www.justwatch.com/br/filme/curta"}, tmdb=90004, tmdb_em=d(-2) + "T10:00:00"),
            dict(base, id="t00000005", tipo="filme", nome="Longa", situacao="quero", duracao=None, categoria="c000001", onde={}),
            dict(base, id="t00000006", tipo="jogo", nome="Torre B", situacao="quero", data=d(40), plataformas=[]),
            dict(base, id="t00000007", tipo="jogo", nome="Torre A", situacao="quero", data=d(20), plataformas=[]),
        ]

        def mudar(j):
            j.update(hoje=hoje.isoformat(), titulos=ts)
            j["categorias"].update(cats)
            j["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": False}
        pg = self.abrir(antes=lambda p: self.com_estado(p, mudar))
        t = pg.inner_text("#app")
        for x in ("Novos episódios", "amanhã", "Vão sair"):
            self.assertIn(x, t)
        self.assertLess(t.index("Torre A"), t.index("Torre B"), "o que sai antes primeiro")
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('Mar de Estrelas')")
        self.assertIn("Vi o T2 E1", pg.inner_text(".folha"), "a temporada seguinte")
        pg.keyboard.press("Escape")
        pg.click("#resultado .tit:has-text('Casa no Morro')")
        t = pg.inner_text(".folha")
        self.assertIn("terminou", t)
        self.assertIn("Vi o T6 E1", t, "a que vem depois da temporada que sumiu")
        pg.keyboard.press("Escape")
        pg.click("#resultado .tit:has-text('Curta')")
        self.assertIn("45 min", pg.inner_text(".folha"))
        self.assertEqual(pg.get_attribute(".folha .credito a", "href"), "https://www.justwatch.com/br/filme/curta")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=agrupar][data-v=genero]")
        pg.wait_for_selector(".gcard > .rot:has-text('Sem gênero')")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click("[data-a=agrupar][data-v=categoria]")
        pg.wait_for_function("() => [...document.querySelectorAll('.gcard > .rot')].map(h => h.textContent).join('|').indexOf('Família') < [...document.querySelectorAll('.gcard > .rot')].map(h => h.textContent).join('|').indexOf('Ação')")
        self.assertEqual(self.erros, [])

    def test_estados_e_respostas_de_cada_jeito(self):
        """As chaves com erro (TMDB e IGDB), o CorrerIA ligado com o último uso, os backups e as versões (o tamanho em MB, a
        versão sem motivo, a lista vazia) e as respostas da coleção inteira de cada jeito."""
        def mudar(j):
            j["tmdb"] = dict(j["tmdb"], chave=True, fim="••••abcd", erro="A chave do TMDB parou de funcionar.")
            j["igdb"] = dict(j["igdb"], chave=True, fim="••••wxyz", erro="A conta do IGDB não respondeu.")
            j["correria"] = dict(j["correria"], ligado=True, ultimo={"app": "WhatsApp", "em": j["hoje"] + "T09:15:00"})
        dados = {"backups": [{"nome": "odisseia-grande.zip", "em": "2026-11-30T10:00:00", "tamanho": 3 * 1048576}], "versoes": []}
        respostas = [{"nome": "Saga", "novos": 1, "tipo": "jogo"}, {"nome": "Saga", "marcados": 1, "ja": 2, "fora": 1, "tipo": "filme"},
                     {"nome": "Saga", "ja": 1, "fora": 2, "categoria": "", "tipo": "filme"}, {"nome": "Saga", "categoria": "Família", "tipo": "filme"}]

        def colecao(r):
            if r.request.method != "POST" or (r.request.post_data_json or {}).get("acao") != "adicionar_colecao":
                return r.continue_()
            r.fulfill(json=dict(respostas.pop(0), rev=1))

        def antes(p):
            self.com_estado(p, mudar)
            p.route("**/api/dados", lambda r: r.fulfill(json=dados))
            p.route("**/api/titulo", colecao)
        pg = self.abrir(antes=antes)
        self.config(pg)
        self.assertIn("A chave do TMDB parou de funcionar.", pg.inner_text("#tmdb .status.erro"))
        self.assertIn("A conta do IGDB não respondeu.", pg.inner_text("#igdb .status.erro"))
        self.assertIn("Último uso: WhatsApp, hoje às 09:15.", pg.inner_text("#correria"))
        pg.click("[data-a=aba][data-v=dados]")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha .zips li")
        self.assertIn("3,0 MB", pg.inner_text(".folha .zips"))
        pg.keyboard.press("Escape")
        pg.click("[data-a=ver-zips][data-v=versoes]")
        pg.wait_for_selector(".folha:has-text('Nenhuma versão anterior. A primeira aparece depois que você mudar alguma coisa.')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav .add")
        col = ".cz:has-text('Coleção A Grande Viagem') [data-a=cz-col-todos][data-v=quero]"
        for esperado in ("Saga: 1 jogo posto na lista", "Saga: 1 marcado como", "Saga: 1 já estava na lista, 2 ainda não saíram. Categoria de todos: nenhuma.",
                         "Saga: nada a mudar. Categoria de todos: Família."):
            pg.fill("#add-q", "vi")
            pg.fill("#add-q", "viagem")  # a busca de novo: a capa volta sem a situação
            pg.wait_for_selector(col + ":not([disabled])")
            espera = self.aviso_novo(pg, esperado)
            pg.click(col)
            espera()

    def test_o_texto_marcado_continua_marcado(self):
        """0.50.1: o Procurar com o texto marcado (para ser trocado) continua marcado quando a janela é pintada de novo (a busca
        que chega, a lista do Em alta): o que se digita troca o texto. Antes só o cursor voltava, no começo, e no GitHub o
        «viagem» escrito sobre o «vi» marcado virava «viagemvi» (o test_estados_e_respostas_de_cada_jeito)."""
        presas = []
        pg = self.abrir(antes=lambda p: p.route("**/api/busca?*", lambda r: presas.append(r)))
        pg.click("#nav .add")
        pg.fill("#add-q", "vi")
        for _ in range(200):  # a busca sai 400 ms depois de escrever e fica presa aqui até a janela estar marcada
            if presas:
                break
            pg.wait_for_timeout(25)
        pg.eval_on_selector("#add-q", "e => e.setSelectionRange(0, e.value.length, 'backward')")
        presas.pop().continue_()
        pg.wait_for_selector("[data-a=cz-abrir][data-o=busca]")
        self.assertEqual(pg.eval_on_selector("#add-q", "e => [document.activeElement === e, e.selectionStart, e.selectionEnd, e.selectionDirection]"),
                         [True, 0, 2, "backward"], "a janela pintada de novo, o texto continua marcado")
        pg.keyboard.insert_text("viagem")
        self.assertEqual(pg.input_value("#add-q"), "viagem", "o que se digita troca o marcado")

    def test_perguntas_e_o_sim_da_conversa(self):
        """As perguntas prontas: mudar uma escrita, o rascunho vai junto no Pronto (as vazias saem), o ✨ abre e fecha, e uma
        pronta tocada com elas abertas fecha e envia. O Sim que o servidor recusa avisa; o Sim aceito lê a lista de novo."""
        sims = []

        def sim(r):
            sims.append(1)
            if len(sims) == 1:
                return r.fulfill(status=500, json={"erro": "O Sim não foi."})
            r.fulfill(json={"mensagens": [{"papel": "ia", "texto": "Feito."}], "pendente": None})
        conversa = {"mensagens": [{"papel": "eu", "texto": "põe o Farol"}, {"papel": "ia", "texto": "Pôr «Farol Distante»?", "sim": True}], "pendente": {"f": 1}}

        def antes(p):
            p.route("**/api/conversa", lambda r: r.fulfill(json=conversa) if r.request.method == "GET" else r.continue_())
            p.route("**/api/conversa/sim", sim)
        pg = self.abrir(antes=antes)
        self.addCleanup(lambda: apoio.pedir(self.base, "POST", "/api/conversa/nova", {}))  # a conversa de verdade volta a ficar vazia
        self.addCleanup(lambda: pg.evaluate("localStorage.removeItem('odisseia-perguntas')"))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha [data-a=conv-sim][data-v='1']")
        self.tocar_e_ver(pg, ".folha [data-a=conv-sim][data-v='1']", "O Sim não foi.")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.ana")  # a lista mudou: o Sim lê de novo
        pg.click(".folha [data-a=conv-sim][data-v='1']")
        pg.wait_for_selector(".folha .msg.ia:has-text('Feito.')")
        pg.wait_for_function("() => document.querySelector('#app').innerText.includes('Farol Distante')")
        pg.click(".folha [data-a=perg-rapidas]")
        pg.wait_for_selector(".folha .conv-rapidas")
        pg.click(".folha [data-a=perg-rapidas]")
        pg.wait_for_selector(".folha .conv-rapidas", state="detached")
        pg.click(".folha [data-a=perg-rapidas]")
        pg.click(".folha [data-a=perg-editar]")
        pg.fill(".folha .perg-txt >> nth=0", "")
        pg.fill(".folha .perg-txt >> nth=1", "O que tem de novo?")
        pg.fill("#perg-nova", "E para o fim de semana?")
        pg.click(".folha [data-a=perg-pronto]")
        pg.wait_for_selector(".folha .perg-ed", state="detached")
        if not pg.locator(".folha [data-a=conv-ideia]").count():
            pg.click(".folha [data-a=perg-rapidas]")
        ideias = pg.locator(".folha [data-a=conv-ideia]").all_inner_texts()
        self.assertIn("O que tem de novo?", ideias)
        self.assertIn("E para o fim de semana?", ideias, "o rascunho vai junto")
        with pg.expect_request(lambda q: q.url.endswith("/api/conversa") and q.method == "POST"):
            pg.click(".folha [data-a=conv-ideia]:has-text('O que tem de novo?')")
        pg.wait_for_selector(".folha .conv-rapidas", state="detached")

    def test_categoria_quem_e_a_serie_que_acaba(self):
        """Na janela de um título: sem a Nova categoria (0.78.0); na janela só da categoria, escolher fecha; tirar uma
        pessoa e o Todos com todos marcados (tira todos); o último episódio acaba a série;
        o Atualizar de um jogo diz o IGDB. No Selecionar, desmarcar um e o Apagar sem nenhum marcado não faz nada."""
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "quero"}, "person.ana")
        d = S.ler()
        for t in d["titulos"]:
            if t["tipo"] == "serie":
                t.update(temp=1, ep=1, quem=["person.ana", "person.beto"])
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": False}
        S.salvar(d)
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('Casa no Morro')")
        pg.wait_for_selector(".folha [data-a=quem-todos]")
        self.assertEqual(pg.locator(".folha [data-a=cat-nova-t]").count(), 0)
        pg.click(".folha [data-a=quem-todos]")  # os dois marcados: tira todos
        pg.wait_for_function("() => !document.querySelector('.folha [data-a=quem].on')")
        pg.click(".folha [data-a=quem][data-v='person.ana']")
        pg.wait_for_selector(".folha [data-a=quem][data-v='person.ana'].on")
        pg.click(".folha [data-a=quem][data-v='person.ana']")
        pg.wait_for_selector(".folha [data-a=quem][data-v='person.ana']:not(.on)")
        self.tocar_e_ver(pg, ".folha [data-a=proximo]", "A série acabou.")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # a categoria pela etiqueta da linha (a janela só da categoria): escolher fecha a janela. 0.50.0: sem categoria, a linha
        # não mostra nada (o «+ Categoria» tracejado saiu); a etiqueta é a da categoria que o título já tem
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "jogo", "nome": "Velha"})
        d = S.ler()
        next(t for t in d["titulos"] if t["tipo"] == "jogo")["categoria"] = d["categorias"]["jogo"][0]["id"]
        S.salvar(d)
        pg.reload()
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=buscar]")
        self.assertEqual(pg.locator("#resultado [data-a=cat-rapida]").count(), 1, "só a linha com categoria tem a etiqueta")
        pg.click("#resultado [data-a=cat-rapida] >> nth=0")
        pg.click(".folha [data-a=cat] >> text=Sem categoria")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#resultado .tit:has-text('Torre do Relógio')")
        self.tocar_e_ver(pg, ".folha [data-a=atualizar]", "Atualizado pelo IGDB.")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-marcar] >> nth=0")
        pg.wait_for_selector(".selbar:has-text('1 selecionado'), .sel-n:has-text('1 selecionado')")
        pg.click("[data-a=sel-marcar] >> nth=0")
        pg.wait_for_selector(".sel-n:has-text('Selecionar')")
        pg.click("[data-a=sel-apagar]", force=True)
        self.assertEqual(len(S.ler()["titulos"]), 2, "nada apagado")

    def test_concluidos_buscar_e_categorias_de_cada_jeito(self):
        """O Concluídos sem nenhuma categoria (o Criar categorias leva às Categorias), uma categoria sem nenhum concluído
        («Nenhum com essa categoria.») e o Filtros fechado com o nome dela; o Buscar pelo Quem e pela Sem categoria, com os
        Filtros fechados dizendo o escolhido; as Categorias únicas sem nenhuma (a Nova categoria) e o Apagar de uma categoria
        com dois títulos."""
        for n in (101, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "visto"}, "person.ana")
        pg = self.abrir()
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=filme]")
        # 0.50.0: a categoria numa caixa; sem nenhuma, o «Criar categorias…» dela leva às Categorias
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="__criar"]')
        pg.wait_for_selector(".linha-t, .nova-fim, #app h1:has-text('Categorias')")
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Família"})
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Ação"})
        d = S.ler()
        fam = next(c["id"] for c in d["categorias"]["filme"] if c["nome"] == "Família")
        acao = next(c["id"] for c in d["categorias"]["filme"] if c["nome"] == "Ação")
        for t in d["titulos"]:
            t["categoria"] = fam
        S.salvar(d)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=vistos]")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v="%s"]' % (acao,))
        pg.wait_for_selector("text=Nenhum com essa categoria.")
        pg.click("[data-a=vistos-filtros]")
        self.assertIn("Ação", pg.inner_text("#vistos-filtros"))
        pg.click("[data-a=vistos-filtros]")
        pg.click('[data-a="filtro-set"][data-k="vcat"][data-v=""]')
        # o Buscar: o Quem e a Sem categoria
        pg.click("#nav [data-v=buscar]")
        pg.click('[data-a="filtro-set"][data-k="quem"][data-v="person.beto"]')
        pg.wait_for_selector("text=Nenhum título com esses filtros.")
        pg.click('[data-a="filtro-set"][data-k="quem"][data-v=""]')
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click('[data-a="filtro-set"][data-k="categoria"][data-v="sem"]')
        pg.wait_for_selector("text=Nenhum título com esses filtros.")
        pg.click("[data-a=filtros]")
        self.assertIn("Sem categoria", pg.inner_text(".filtros-h"))
        pg.click("[data-a=filtros]")
        pg.click('[data-a="filtro-set"][data-k="categoria"][data-v=""]')
        # o Apagar da Família, com os dois títulos
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click(f"[data-a=cat-abrir][data-id='{fam}']")
        pg.click(".folha [data-a=conf][data-v^='cat:']")
        self.assertIn("Os 2 títulos dela ficam sem categoria.", pg.inner_text(".folha .conf"))
        pg.click(".folha [data-a=conf-nao]")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # as categorias únicas, sem nenhuma ainda
        d = S.ler()
        d["categorias"] = {k: [] for k in d["categorias"]}
        d["ajustes"]["cat_unicas"] = True
        for t in d["titulos"]:
            t["categoria"] = ""
        S.salvar(d)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.wait_for_selector("#cat-todas [data-a=cat-abrir]")
        self.assertIn("Nova categoria", pg.inner_text("#cat-todas"))

    def test_sem_as_contas_e_sem_armazenamento(self):
        """Sem a chave do TMDB: o Comece aqui pede a chave; no Adicionar de jogos, sem a conta do IGDB, «Falta a conta do
        IGDB.»; a busca que não acha nada diz onde procurou; trocar o tipo com algo escrito procura de novo. Sem o
        armazenamento do aparelho, a tela abre do mesmo jeito; uma página no lugar da resposta é o app que não respondeu; a
        foto que não é imagem e a que não abre avisam."""
        def antes(p):
            p.add_init_script("""Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new Error('sem armazenamento'); } });""")
            p.route("**/api/titulo", lambda r: r.fulfill(status=502, body="<html>fora</html>") if r.request.method == "POST" else r.continue_())
        apoio.pedir(self.base, "POST", "/api/tmdb", {"chave": ""})
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": False}
        S.salvar(d)
        pg = self.abrir(antes=antes)
        self.assertIn("Ponha a chave grátis do TMDB", pg.inner_text("#comeco"))
        self.assertIn("Pôr a chave", pg.inner_text("#comeco"))
        apoio.pedir(self.base, "POST", "/api/tmdb", {"chave": apoio.CHAVE})
        apoio.pedir(self.base, "POST", "/api/igdb", {})
        pg.reload()
        pg.wait_for_selector("#comeco")
        self.assertIn("Conectar a conta", pg.inner_text("#comeco"))
        pg.click("#nav .add")
        pg.click("[data-a=add-tipo][data-v=jogo]")
        pg.wait_for_selector(".folha:has-text('Falta a conta do IGDB.')")
        self.assertEqual(pg.inner_text(".folha [data-a=ir-config]").strip(), "Conectar a conta", "o mesmo nome do Comece aqui")
        pg.click("[data-a=add-tipo][data-v=filme]")
        pg.fill("#add-q", "zzzz nada")
        pg.wait_for_selector(".folha:has-text('Nada com esse nome. Tente o nome original.')")
        with pg.expect_response("**/api/busca?*"):
            pg.click("[data-a=add-tipo][data-v=serie]")
        pg.wait_for_selector(".folha:has-text('Nada com esse nome. Tente o nome original.')")
        pg.click(".folha [data-a=add-limpar]")
        self.assertEqual(pg.input_value("#add-q"), "", "o Limpar esvazia a busca")
        pg.fill("#add-q", "estrelas")
        pg.wait_for_selector(".cz [data-a=cz-quero]")
        self.tocar_e_ver(pg, ".cz [data-a=cz-quero] >> nth=0", "O OdisseIA não respondeu. Espere um pouco e tente de novo.")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#app .chat-top")
        for nome, tipo, dado, aviso in (("nota.txt", "text/plain", b"oi", "Escolha uma foto."), ("quebrada.jpg", "image/jpeg", b"nada", "Não consegui abrir a foto.")):
            with pg.expect_file_chooser() as fc:
                pg.click(".folha [data-a=conv-foto]")
            espera = self.aviso_novo(pg, aviso)
            fc.value.set_files(files=[{"name": nome, "mimeType": tipo, "buffer": dado}])
            espera()
        self.assertEqual(self.erros, [])

    def test_estado_sem_partes(self):
        """O estado sem as categorias, uma série sem temporadas, títulos sem os autores e as plataformas, o Marcar quem vê desligado e uma
        cor que não existe mais (sem a Cor do dia): cada tela abre sem erro, com o que tem."""
        base = {"quem": [], "categoria": "", "notas": "", "generos": [], "capa": "", "sinopse": "", "original": "", "ano": 2020, "situacao": "visto"}
        ts = [dict(base, id="t00000011", tipo="serie", nome="Sem temporadas", temp=0, ep=0, temporadas=[]),
              dict(base, id="t00000012", tipo="livro", nome="Sem autor", ol=901),
              dict(base, id="t00000013", tipo="jogo", nome="Sem plataforma", igdb=701),
              dict(base, id="t00000014", tipo="filme", nome="Filme simples", tmdb=101, duracao=95)]

        def mudar(j):
            j["categorias"] = {}
            j["titulos"] = ts
            j["ajustes"].update(quem=False, cor_dia=False, cor="cor-que-saiu", tipos={"filme": True, "serie": True, "jogo": True, "livro": True})
        pg = self.abrir(antes=lambda p: self.com_estado(p, mudar))
        pg.click("#nav [data-v=buscar]")
        for nome in ("Sem temporadas", "Sem autor", "Sem plataforma", "Filme simples"):
            pg.click(f"#resultado .tit:has-text('{nome}')")
            pg.wait_for_selector(".folha .topo-tit")
            self.assertEqual(pg.locator(".folha [data-a=quem]").count(), 0, "sem o Marcar quem vê, sem o Quem")
            pg.keyboard.press("Escape")
            pg.wait_for_selector(".folha", state="detached")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.wait_for_selector(".folha [data-a=lote-cat]")
        pg.keyboard.press("Escape")
        pg.click("#nav [data-v=vistos]")
        for k in ("serie", "filme", "jogo", "livro"):
            pg.click(f"[data-a=hist][data-v={k}]")
            pg.wait_for_selector(f"[data-a=hist][data-v={k}].on")
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click("#nav .add")
        pg.wait_for_selector("#cat-nome")
        self.assertEqual(self.erros, [])

    def test_campos_fechados_grupos_e_o_salvar_da_pergunta(self):
        """Os campos da janela fechados dizem o que têm: «Sem categoria», a cor pelo nome, as notas longas cortadas com «…»;
        a temporada e o episódio escolhidos marcam onde parou; um grupo do Agrupar por fecha e abre; no Alterar, tirar a
        pessoa escolhida; com a mudança, o Esc pergunta e o Salvar da pergunta aplica; o CorrerIA e as Categorias únicas
        ligam e desligam."""
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.ana")
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "Dramas"})
        pg = self.abrir()
        pg.click("#nav [data-v=buscar]")
        pg.click("#resultado .tit:has-text('Mar de Estrelas')")
        pg.select_option("#f-temp", "2")
        pg.select_option("#f-ep", "1")
        pg.wait_for_timeout(300)
        self.assertTrue(any(t.get("temp") == 2 and t.get("ep") == 1 for t in S.ler()["titulos"]), "parou em T2 E1")
        notas = "Ana quer ver de novo com o Beto no feriado, depois do almoço de domingo na casa da praia"
        # o servidor demorando (como no GitHub): a resposta das notas só chega depois de fechar os campos
        presas = []
        pg.route("**/api/titulo", lambda r: presas.append(r))
        pg.fill("#f-notas", notas)
        pg.click(".folha .dobra-campo:has-text('Categoria')")
        pg.wait_for_selector(".folha .campo.fechado .fl-val:has-text('Sem categoria')")
        pg.click(".folha .dobra-campo:has-text('Notas')")
        v = pg.inner_text(".folha .campo.fechado:has(#f-notas) .fl-val")
        self.assertTrue(v.rstrip().endswith("…"), v)
        self.assertEqual(len(presas), 1, "as notas foram para o servidor")
        for r in presas:
            r.continue_()
        pg.unroute("**/api/titulo")
        pg.wait_for_function("() => document.querySelector('#f-notas') !== null")
        for _ in range(50):  # o servidor grava no tempo dele
            if any(t.get("notas") == notas for t in S.ler()["titulos"]):
                break
            pg.wait_for_timeout(100)
        self.assertTrue(any(t.get("notas") == notas for t in S.ler()["titulos"]), "as notas gravadas")
        pg.wait_for_timeout(300)
        pg.click(".folha .dobra-campo:has-text('Categoria')")
        pg.click(".folha .dobra-campo:has-text('Notas')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=agrupar][data-v=genero]")
        pg.click(".gcard > .rot >> nth=0")
        pg.wait_for_selector(".gcard.fechada")
        pg.click(".gcard > .rot >> nth=0")
        pg.wait_for_selector(".gcard.fechada", state="detached")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.click(".folha [data-a=lote-quem][data-v='person.beto']")
        pg.click(".folha [data-a=lote-quem][data-v='person.ana']")
        pg.click(".folha [data-a=lote-quem][data-v='person.ana']")  # tira de novo
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".sair-caixa")
        espera = self.aviso_novo(pg, "títulos alterados")
        pg.click("[data-a=sair-salvar]")
        espera()
        self.assertTrue(all(t["quem"] == ["person.beto"] for t in S.ler()["titulos"] if t["tipo"] == "filme"))
        # a categoria nova: a cor fechada diz o nome
        pg.click("#nav [data-v=mais]")
        pg.click(".linha[data-tela=categorias]")
        pg.click("#nav .add")
        pg.click(".folha .dobra-campo:has-text('Cor')")
        self.assertTrue(pg.inner_text(".folha .campo.fechado .fl-val").strip(" ·"), "a cor pelo nome")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        self.config(pg)
        for _ in range(2):
            pg.click("[data-a=aj][data-k=correria]")
            pg.wait_for_function("v => document.querySelector('[data-a=aj][data-k=correria]').getAttribute('aria-checked') === v", arg="true" if _ == 0 else "false")
        pg.click("[data-a=aba][data-v=opcoes]")
        for aviso in ("Uma lista só de categorias.", "Cada tipo com as suas categorias."):
            self.tocar_e_ver(pg, "[data-a=aj-cat]", aviso)

    def test_falar_interrompido(self):
        """O Falar interrompido (o som de mentira): o Cancelar enquanto o microfone ainda abre; o Esc enquanto entende (a
        resposta que chega depois não vale); o app que vai para o fundo para de ouvir; o erro sem nome e o navegador sem o
        microfone. Na Conversa e no Adicionar."""
        presas = []

        def antes(p):
            p.add_init_script(self.SOM + """
              const gum = navigator.mediaDevices.getUserMedia; window.__lento = 0; window.__erroMic = null;
              navigator.mediaDevices.getUserMedia = async (c) => { if (window.__erroMic) throw window.__erroMic;
                if (window.__lento) await new Promise(r => setTimeout(r, window.__lento)); return gum(c); };
              window.__fundo = () => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
                document.dispatchEvent(new Event('visibilitychange'));
                Object.defineProperty(document, 'hidden', { configurable: true, get: () => false }); };""")
            p.route("**/api/fala", lambda r: presas.append(r))
        pg = self.abrir(antes=antes)
        # 0.50.0: no Falar do alto (a janela Falar), o X da janela é o que cancela; ouvindo, o microfone com o .on
        for abre, falar, x, pri, ouvindo in (("#app .chat-top", ".folha [data-a=conv-falar]", ".folha [data-a=conv-falar-x]", ".folha .conv-bt.gravando:not([disabled])", ".folha [data-a=conv-falar-x]"),
                                             ("#app .mic-top", None, ".folha [data-a=fechar]", ".folha #voz-pronto:not([disabled])", ".folha .voz.on")):
            # o Cancelar enquanto abre
            pg.evaluate("window.__lento = 600")
            pg.click(abre)
            if falar:
                pg.click(falar)
            pg.click(x)
            pg.wait_for_timeout(800)
            self.assertEqual(pg.locator(x).count(), 0, "parou")
            pg.evaluate("window.__lento = 0")
            # o app no fundo
            pg.click(falar) if falar else (pg.keyboard.press("Escape"), pg.click(abre))
            pg.wait_for_selector(pri)
            pg.evaluate("window.__fundo()")
            pg.wait_for_selector(ouvindo, state="detached")
            # o Esc enquanto entende
            pg.click(falar) if falar else (pg.keyboard.press("Escape"), pg.click(abre))
            pg.wait_for_selector(pri)
            pg.evaluate("window.__falar(3)")
            pg.click(pri)
            while not presas:
                pg.wait_for_timeout(50)
            pg.keyboard.press("Escape")
            pg.wait_for_selector(".folha", state="detached")
            presas.pop().fulfill(json={"texto": "Farol"})
            pg.wait_for_timeout(200)
            self.assertEqual(pg.locator(".folha").count(), 0, "a resposta que chegou depois não abre nada")
        pg.click("#app .chat-top")
        for erro, aviso in (("({})", "Não consegui abrir o microfone. Tente de novo."), ("null", "Este navegador não deixa usar o microfone aqui.")):
            if erro == "null":
                pg.evaluate("navigator.mediaDevices.getUserMedia = undefined")
            else:
                pg.evaluate(f"window.__erroMic = {erro}")
            self.tocar_e_ver(pg, ".folha [data-a=conv-falar]", aviso)

    def test_jogos_no_adicionar_e_o_que_sobra(self):
        """Com o IGDB: a coleção de jogos inteira pela capa («jogos postos») e a janela dela com a categoria dos jogos; a busca
        que não acha nada em cada fonte; segurar o dedo num título começa o Selecionar (e de novo, nada); a IA de conversar
        escolhida grava, e a que o servidor recusa avisa."""
        apoio.pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        S.salvar(d)
        apoio.pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "jogo", "nome": "Aventura"})
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.ana")
        ia = {"ligada": True, "pronta": True, "motivo": "", "conversa": "", "entidades": [{"id": "ai_task.gpt", "nome": "GPT", "imagens": True}], "fala": {"pronta": False}}
        ajustes = []

        def ajuste(r):
            if r.request.method != "POST":
                return r.continue_()
            ajustes.append(1)
            if len(ajustes) == 2:
                return r.fulfill(status=500, json={"erro": "Não gravou a IA."})
            r.continue_()

        def antes(p):
            p.route("**/api/ia*", lambda r: r.fulfill(json=ia))
            p.route("**/api/ajustes", ajuste)
        pg = self.abrir(1280, antes=antes)
        pg.click(".add-top")
        for tipo, texto in (("jogo", "Nada com esse nome. Tente o nome original."), ("livro", "Nada com esse nome. Tente outra palavra."), ("", "Nada com esse nome. Tente o nome original.")):
            pg.click(f"[data-a=add-tipo][data-v='{tipo}']")
            pg.fill("#add-q", "zzzz nada")
            pg.wait_for_selector(f".folha:has-text('{texto}')")
        pg.click("[data-a=add-tipo][data-v=jogo]")
        pg.fill("#add-q", "torre")
        col = ".cz:has-text('Saga da Torre')"
        pg.wait_for_selector(col + " [data-a=cz-col-todos][data-v=quero]")
        self.tocar_e_ver(pg, col + " [data-a=cz-col-todos][data-v=quero]", "jogos postos")
        pg.click(col + " [data-a=cz-abrir]")
        pg.wait_for_selector(".folha:has-text('Categoria de todos os jogos')")
        pg.keyboard.press("Escape")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#lado [data-v=buscar]")
        pg.click("[data-a=modo][data-v=lista]")
        segurar = "document.querySelector('#resultado .linha-tit .tit[data-a=abrir]').dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))"
        pg.wait_for_selector("#resultado .linha-tit .tit[data-a=abrir]")
        pg.evaluate(segurar)
        pg.wait_for_selector(".sel-n:has-text('1 selecionado')")
        pg.evaluate(segurar.replace(".tit[data-a=abrir]", ".tit"))
        self.assertIn("1 selecionado", pg.inner_text(".sel-n"), "com o Selecionar aberto, segurar não muda nada")
        pg.click("[data-a=sel-fim]")
        # a IA de conversar
        pg.click("#lado [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.select_option("#ia-conversa", "ai_task.gpt")
        pg.wait_for_function("() => document.querySelector('#ia-conversa').value === 'ai_task.gpt'")
        espera = self.aviso_novo(pg, "Não gravou a IA.")
        pg.select_option("#ia-conversa", "")
        espera()
        self.assertEqual(self.erros, [])

    def test_a_revisao_espera_o_campo_e_a_conexao(self):
        """A revisão a cada 20 s não lê com o foco num campo (o que a pessoa escreve não some) e, sem conexão, não quebra."""
        pg = self.abrir(antes=lambda p: p.clock.install())
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "quero"}, "person.beto")
        pg.click("#nav [data-v=buscar]")
        pg.focus("#b-texto")
        pg.clock.fast_forward("00:21")
        self.assertNotIn("Farol Distante", pg.inner_text("#app"), "com o foco no campo, espera")
        pg.evaluate("document.activeElement.blur()")
        pg.route("**/api/rev", lambda r: r.abort())
        pg.clock.fast_forward("00:21")
        self.assertEqual(self.erros, [])

    def test_estado_sem_os_extras(self):
        """O estado sem o dia de hoje (o do aparelho vale), a série sem temporadas e sem gêneros, a categoria
        com uma cor que saiu da paleta (fica na última), as 11 cores já usadas (a nova pega a da vez) e, nos Concluídos,
        o filtro guardado de uma categoria que sumiu e o Sem categoria sem nenhum sem categoria (volta para Todas)."""
        cores = ["vermelho", "coral", "laranja", "ouro", "verde", "menta", "turquesa", "azul", "indigo", "lilas", "rosa"]
        base = {"quem": ["person.ana"], "categoria": "", "notas": "", "generos": [], "capa": "", "sinopse": "", "original": "", "ano": 2020}

        def mudar(j):
            j.pop("hoje", None)
            j["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": False, "livro": False}
            cs = [{"id": f"c0000{k:02d}", "nome": f"Cat {k}", "cor": c} for k, c in enumerate(cores)]
            j["categorias"] = {"serie": cs + [{"id": "c000099", "nome": "Cor Antiga", "cor": "xyz"}],
                               "filme": [{"id": "c000050", "nome": "Drama", "cor": "azul"}]}
            j["titulos"] = [
                dict(base, id="t00000031", tipo="serie", nome="Sem Temporadas", situacao="quero", temp=0, ep=0, temporadas=[], categoria="c000099",
                     ultimo={"data": "2026-01-10", "temp": 1, "ep": 4, "nome": ""}),
                dict(base, id="t00000034", tipo="serie", nome="Data Vaga", situacao="quero", temp=1, ep=1, temporadas=[{"n": 1, "episodios": 3}],
                     ultimo={"data": "2026-01-10", "temp": 1, "ep": 1, "nome": ""}, proximo={"data": "", "temp": 1, "ep": 2, "nome": ""}),
                dict(base, id="t00000032", tipo="serie", nome="Vista Toda", situacao="visto", generos=["Drama"], temporadas=[]),
                dict(base, id="t00000033", tipo="filme", nome="Filme Visto", situacao="visto", categoria="c000050")]

        def antes(p):
            self.com_estado(p, mudar)
            p.add_init_script("""try { localStorage.setItem('odisseia-agrupar', 'genero');
                localStorage.setItem('odisseia-vistos-cat', JSON.stringify({ serie: 'c-que-sumiu', filme: 'sem' })) } catch (e) {}""")
        pg = self.abrir(antes=antes)
        pg.click("#nav [data-v=buscar]")
        pg.wait_for_selector("#resultado .tit:has-text('Sem Temporadas')")
        self.assertIn("Sem gênero", pg.inner_text("#app"))
        pg.click("[data-a=agrupar][data-v=categoria]")
        pg.wait_for_selector(".gcard > .rot:has-text('Cor Antiga')")
        pg.click("#resultado .tit:has-text('Sem Temporadas')")
        pg.wait_for_selector(".folha .topo-tit")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#resultado .tit:has-text('Data Vaga')")
        self.assertIn("Próximo: T1 E2, .", pg.inner_text(".folha"), "sem a data do próximo, nada no lugar dela")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        # a pergunta de salvar do Alterar: o Salvar aplica o Alterar (lote-aplicar)
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="serie"]')
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        pg.click(".folha [data-a=lote-cat][data-v=c000001]")
        pg.keyboard.press("Escape")
        pg.click("[data-a=sair-salvar]")
        # o servidor de teste não tem esses títulos: recusa, e a janela fica com o aviso
        pg.wait_for_function("() => (window.__avisos || []).length > 0")
        pg.keyboard.press("Escape")
        pg.click("[data-a=sair-descartar]")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("[data-a=sel-fim]")
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=serie]")
        self.assertIn("Vista Toda", pg.inner_text("#app"))
        self.assertEqual(pg.get_attribute('[data-k="vcat"].on', "data-v"), "", "volta para Todas")
        pg.click("[data-a=hist][data-v=filme]")
        self.assertIn("Filme Visto", pg.inner_text("#app"))
        self.assertEqual(pg.get_attribute('[data-k="vcat"].on', "data-v"), "", "volta para Todas")
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-categorias]")
        pg.click("#nav .add")
        pg.wait_for_selector(".folha #cat-nome")
        # um toque na própria pergunta de salvar não fecha nada (sair-nada)
        pg.fill("#cat-nome", "Nova")
        pg.keyboard.press("Escape")
        pg.click(".sair-caixa #sair-t")
        self.assertEqual(pg.locator(".sair-caixa").count(), 1, "a pergunta continua")
        pg.click("[data-a=sair-descartar]")
        pg.wait_for_selector(".folha", state="detached")
        self.assertEqual(self.erros, [])

    def test_mais_dados_de_cada_jeito(self):
        """Uma casa com uma pessoa só e sem saber quem está vendo; o jogo que sai amanhã; a série sem episódio para ver, a
        que não tem temporada depois da que parou e o filme sem duração; os concluídos sem data; o Agrupar por guardado que
        não existe mais; o Uso sem os últimos pedidos e sem provedor conhecido; os backups vazios e a versão sem motivo; e
        na busca, o livro sem autor e o jogo sem data."""
        import datetime
        base = {"quem": ["person.ana"], "categoria": "", "notas": "", "generos": [], "capa": "", "sinopse": "", "original": "", "ano": 2020}

        def mudar(j):
            amanha = (datetime.date.fromisoformat(j["hoje"]) + datetime.timedelta(days=1)).isoformat()
            ontem = (datetime.date.fromisoformat(j["hoje"]) - datetime.timedelta(days=1)).isoformat()
            j["eu"] = None
            j["pessoas"] = j["pessoas"][:1]
            j["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
            j["correria"] = dict(j["correria"], ligado=True, ultimo={"app": "WhatsApp", "em": ontem + "T08:00:00"})
            j["titulos"] = [
                dict(base, id="t00000021", tipo="jogo", nome="Sai Amanhã", situacao="quero", igdb=701, data=amanha, plataformas=[]),
                dict(base, id="t00000022", tipo="serie", nome="Parada", situacao="quero", temp=0, ep=0, temporadas=[{"n": 1, "episodios": 3}]),
                dict(base, id="t00000023", tipo="serie", nome="Sem Depois", situacao="quero", temp=5, ep=2, temporadas=[{"n": 1, "episodios": 3}, {"n": 3, "episodios": 3}],
                     ultimo={"data": ontem, "temp": 3, "ep": 3, "nome": ""}),
                dict(base, id="t00000024", tipo="filme", nome="Sem Duração", situacao="quero", tmdb=101, duracao=None),
                dict(base, id="t00000025", tipo="filme", nome="Visto A", situacao="visto", tmdb=103),
                dict(base, id="t00000026", tipo="filme", nome="Visto B", situacao="visto", tmdb=105)]
        uso = {"hoje": {}, "semana": {"chamadas": 1}, "mes": {"chamadas": 1}, "dias": [{"dia": "2026-11-30", "chamadas": 1}]}
        ia = {"ligada": True, "pronta": True, "motivo": "", "conversa": "", "entidades": [], "fala": {"pronta": False}}
        dados = {"backups": [], "versoes": [{"nome": "v1.json", "em": "2026-11-30T10:00:00", "tamanho": 900, "motivo": ""}]}
        busca = {"resultados": [{"tipo": "livro", "ol": 1, "nome": "Livro Sem Autor", "ano": 2001},
                                {"tipo": "jogo", "igdb": 9, "nome": "Jogo Sem Data", "saiu": False}]}

        def antes(p):
            self.com_estado(p, mudar)
            p.add_init_script("try { localStorage.setItem('odisseia-agrupar', 'que-saiu') } catch (e) {}")
            p.route("**/api/uso", lambda r: r.fulfill(json=uso))
            p.route("**/api/ia*", lambda r: r.fulfill(json=ia))
            p.route("**/api/dados", lambda r: r.fulfill(json=dados))
            p.route("**/api/busca?*", lambda r: r.fulfill(json=busca))
        pg = self.abrir(antes=antes)
        self.assertIn("sai amanhã", pg.inner_text("#app"))
        pg.click("#nav [data-v=buscar]")
        for nome, x in (("Parada", None), ("Sem Depois", None), ("Sem Duração", None)):
            pg.click(f"#resultado .tit:has-text('{nome}')")
            pg.wait_for_selector(".folha .topo-tit")
            self.assertEqual(pg.locator(".folha [data-a=quem-todos]").count(), 0, "uma pessoa só: sem o Todos")
            pg.keyboard.press("Escape")
            pg.wait_for_selector(".folha", state="detached")
        pg.click('[data-a="filtro-set"][data-k="tipo"][data-v="filme"]')
        pg.click("[data-a=sel-comecar]")
        pg.click("[data-a=sel-todos]")
        pg.click("[data-a=sel-alterar]")
        self.assertEqual(pg.locator(".folha [data-a=lote-quem][data-v='__todos__']").count(), 0)
        pg.keyboard.press("Escape")
        pg.click("[data-a=sel-fim]")
        pg.click("#nav [data-v=vistos]")
        pg.click("[data-a=hist][data-v=filme]")
        self.assertIn("Visto A", pg.inner_text("#app"))
        self.config(pg)
        self.assertIn("ontem", pg.inner_text("#correria"))
        pg.wait_for_selector("#uso-ia .uso-tiles")
        self.assertEqual(pg.locator("#uso-ia .nota").count(), 0, "sem provedor conhecido, nenhuma nota (T5)")
        pg.click("[data-a=aba][data-v=dados]")
        pg.click("[data-a=ver-zips][data-v=backups]")
        pg.wait_for_selector(".folha:has-text('Nenhum backup. Toque em Criar backup.')")
        pg.keyboard.press("Escape")
        pg.click("[data-a=ver-zips][data-v=versoes]")
        pg.wait_for_selector(".folha .zips:has-text('automática')")
        pg.keyboard.press("Escape")
        pg.wait_for_selector(".folha", state="detached")
        pg.click("#nav .add")
        pg.fill("#add-q", "sem")
        pg.wait_for_selector(".cz:has-text('Jogo Sem Data')")
        self.assertIn("sem data", pg.inner_text(".cz:has-text('Jogo Sem Data')"))
        self.assertEqual(self.erros, [])

    def test_perguntas_e_uso_vazios(self):
        """Sem nenhuma pergunta pronta, a Conversa só tem o Editar perguntas; com os 20 modelos postos, o Mais perguntas some.
        O Uso da IA sem o hoje, sem os dias e com dias sem chamadas mas com as últimas."""
        def antes(p):
            p.add_init_script("try { localStorage.setItem('odisseia-perguntas', '[]') } catch (e) {}")
        pg = self.abrir(antes=antes)
        self.addCleanup(lambda: pg.evaluate("localStorage.removeItem('odisseia-perguntas')"))
        pg.click("#app .chat-top")
        pg.wait_for_selector(".folha [data-a=perg-editar]")
        self.assertEqual(pg.locator(".folha .conv-ideias").count(), 0, "sem perguntas, sem os botões delas")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        for _ in range(20):
            pg.click(".folha [data-a=perg-por] >> nth=0")
        pg.wait_for_function("() => !document.querySelector('.folha [data-a=perg-por]')")
        self.assertNotIn("Mais perguntas", pg.inner_text(".folha .perg-ed"), "todos os modelos postos: sem o Mais perguntas")
        self.assertIn("Perguntas prontas (20)", pg.inner_text(".folha .perg-ed"))
        for uso, esperado in (({}, "Sem dados de uso ainda."), ({"hoje": {"chamadas": 0}}, "Sem dados de uso ainda."),
                              ({"hoje": {"chamadas": 0}, "semana": {}, "mes": {}, "dias": [{"dia": "2026-11-30", "chamadas": 0}],
                                "ultimas": [{"tipo": "novo", "ia": "ai_task.openai", "resultado": "ok", "segundos": 1, "tokens": 300}]}, "≈")):
            pg2 = self.abrir(antes=lambda p, u=uso: p.route("**/api/uso", lambda r: r.fulfill(json=u)))
            self.config(pg2)
            pg2.wait_for_function("t => (document.querySelector('#uso-ia') || {}).innerText.includes(t)", arg=esperado)
            pg2.close()

    def test_painel_do_home_assistant_mais(self):
        """No painel do Home Assistant: a mensagem que não vem da página em volta não vale; o mesmo caminho duas vezes não
        abre de novo; /buscar/quero com o Buscar aberto só troca o filtro; e, com o foco num campo do app, a página em volta
        volta para o começo (o tecladoCalmo)."""
        casa = """<!doctype html><html><body style="margin:0;height:3000px"><home-assistant></home-assistant>
<iframe id="app" src="/" style="width:390px;height:800px;border:0;margin-top:400px"></iframe>
<script>document.querySelector('home-assistant').hass = { themes: { darkMode: true } };</script></body></html>"""
        pg = self.nav.new_page(viewport={"width": 420, "height": 820})
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.addCleanup(pg.close)
        apoio.filtros_abertos(pg)
        pg.route("**/casa-falsa.html", lambda r: r.fulfill(body=casa, content_type="text/html"))
        pg.goto(self.base + "/casa-falsa.html")
        pg.frame_locator("#app").locator("#app .card").first.wait_for()
        app = next(f for f in pg.frames if f != pg.main_frame)
        mandar = lambda c: pg.evaluate("c => document.querySelector('#app').contentWindow.postMessage({type: 'home-assistant/properties', route: c}, '*')", c)
        app.evaluate("() => window.postMessage({type: 'home-assistant/properties', route: {path: '/sobre'}}, '*')")  # de dentro: não vale
        mandar({})  # sem caminho
        mandar({"path": "/buscar"})
        app.wait_for_selector('[data-k="situacao"]')
        mandar({"path": "/buscar"})  # o mesmo de novo: nada
        mandar({"path": "/buscar/quero/"})
        app.wait_for_function("() => (document.querySelector('[data-k=situacao].on') || {dataset: {}}).dataset.v === 'quero'")
        self.assertNotIn("Sobre", app.inner_text("#app h1"))
        pg.evaluate("window.scrollTo(0, 300)")
        app.focus("#b-texto")
        pg.wait_for_function("() => window.scrollY === 0")
        self.assertEqual(self.erros, [])


if __name__ == "__main__":
    unittest.main()
