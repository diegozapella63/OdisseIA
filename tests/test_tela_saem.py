"""OdisseIA 0.85.0, no navegador (as ideias OD-R42, OD-R43 e OD-R03, aprovadas pelo dono em 25/12): o Vão sair do Agora e o ingresso com os
filmes, o cartão O que sai das Opções e a janela O que ver hoje (Quem, Tempo com o Outro, Sortear outro). A casa é inventada (Ana e Beto) e
o hoje é 24/11/2026."""
import datetime
import unittest
from unittest import mock

from tests import apoio, test_tela as T, test_tela_ingresso as I, test_tela_mais as M
from tests.apoio import S

HOJE, ANA, BETO = I.HOJE, "person.ana", "person.beto"


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Saem(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = I.Ingresso.setUp
    casa = I.Ingresso.casa
    diz = I.Ingresso.diz
    abrir = M.Mais.abrir
    padrao = T.TestTela.padrao

    def test_vao_sair_e_o_ingresso_com_os_filmes(self):
        for largura in (320, 390, 1280):
            with self.subTest(largura=largura):
                self.casa(I.filme(1, "Rio Lua", data=HOJE), I.filme(2, "Vale Cinza", data="2027-06-01"), I.filme(3, "Antigo", data="2001-01-01"), I.jogo(1, "Ilha Azul", HOJE), I.jogo(2, "Torre", "2026-11-25"),
                          I.filme(4, "Já visto", data=HOJE, situacao="visto"), dict(I.serie(1, "Mar Alto", "2026-12-01"), ultimo={"data": HOJE, "temp": 1, "ep": 4, "nome": ""}), I.serie(2, "Vento Sul", HOJE))
                pg = self.abrir(largura)
                pg.wait_for_selector("#saem")
                self.assertEqual(self.diz(pg)[:3], ["Saem hoje", "4", "2 episódios, 1 filme e 1 jogo"])
                self.assertEqual(S.estados_sensores(S.ler(), datetime.date.fromisoformat(HOJE))[S.SENSOR_SAI_HOJE]["state"], 4)
                self.assertEqual(pg.inner_text("#saem .rot h2").split(), ["Vão", "sair", "4"])
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('#saem .tit')].map(t => [t.querySelector('.t-g b').textContent, t.querySelector('.t-b small').textContent])"),
                                 [["Ilha Azul", "sai hoje"], ["Rio Lua", "sai hoje"], ["Torre", "sai amanhã"], ["Vale Cinza", "sai em 01/06/2027"]])
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('#episodios .t-b small')].map(x => x.textContent)"), ["T1 E4 · hoje", "T1 E5 · hoje"])
                self.padrao(pg, "o Agora com o que sai")
                pg.click("#saem .tit:has-text('Vale Cinza')")
                pg.wait_for_selector(".folha .topo-tit")
                self.assertIn("sai em 01/06/2027", pg.inner_text(".folha .topo-tit .meta"))
                pg.close()
        self.casa(I.filme(1, "Rio Lua", data=HOJE))
        self.assertEqual(self.diz(self.abrir(390))[:3], ["Sai hoje", "1", "filme"])

    def test_o_aviso_nas_opcoes(self):
        self.casa(I.filme(1), quem=True)
        pg = self.abrir(390)
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]") if pg.locator("[data-a=aba][data-v=opcoes]").count() else None
        pg.wait_for_selector("#sai")
        self.assertIn("Um aviso no dia em que sai um episódio, um filme ou um jogo da lista.", pg.inner_text("#sai"))
        self.assertEqual(pg.locator("#sai .sub-box").count(), 0, "desligado de início")
        pg.click("#sai .sw")
        pg.wait_for_selector("#sai [data-a=nov-pessoa]")
        self.assertIn("Escolha quem recebe o aviso.", pg.inner_text("#sai"))
        pg.click("#sai [data-a=nov-pessoa]:has-text('Ana')")
        pg.wait_for_selector("#sai [data-a=nov-pessoa].on")
        self.assertIn("Cada pessoa recebe o que está marcado para ela.", pg.inner_text("#sai"))
        pg.select_option("#sai-hora", "18:30")
        pg.wait_for_function("() => document.querySelector('#sai-hora').value === '18:30'")
        S.AVISOS.enviados.clear()
        pg.click("#sai [data-a=nov-testar]")
        pg.wait_for_selector("#toast:has-text('Aviso enviado')")
        self.assertEqual(S.AVISOS.enviados[-1][0], "mobile_app_celular_da_ana")
        a = S.ler()["ajustes"]
        self.assertEqual((a["sai_aviso"], a["sai_hora"], a["sai_para"]), (True, "18:30", [ANA]))
        self.padrao(pg, "as Opções com O que sai")

    def test_as_novidades_ligadas_na_largura_toda(self):
        self.casa(I.filme(1), novidades=True, nov_cada=7)
        pg = self.abrir(1280)
        pg.click("#lado [data-v=mais]")
        pg.click("#app [data-a=ir-config]")
        pg.click("[data-a=aba][data-v=opcoes]")
        pg.wait_for_selector("#novidades .escolhas.cada")
        r = pg.evaluate("() => { const w = s => Math.round(document.querySelector(s).getBoundingClientRect().width); return [w('.cfg-grade'), w('#sai'), w('#novidades')]; }")
        self.assertEqual((r[1], r[2]), (r[0], r[0]), "cada um numa linha, sem sobrar meia tela vazia")
        self.assertEqual(set(pg.evaluate("() => [...document.querySelectorAll('#novidades .escolhas.cada .escolha')].map(b => Math.round(b.getBoundingClientRect().height))")), {50})

    def lista(self):
        self.casa(I.filme(1, "Curto", duracao=80, quem=[ANA], generos=["Drama"], ano=2020, onde={"assinatura": ["Cine Casa"]}), I.filme(2, "Comprido", duracao=190, quem=[]), I.filme(3, "Do Beto", duracao=100, quem=[BETO]),
                  I.filme(4, "Vai estrear", data="2027-01-01", quem=[]), I.serie(1, "Meia Hora", quem=[ANA, BETO]), I.serie(2, "Em andamento", temp=1, ep=2, quem=[]), I.filme(5, "Sem saber", quem=[ANA]), quem=True)

    def test_o_que_ver_hoje(self):
        gente = [{"id": ANA, "nome": "Ana", "usuario": "u-ana", "em_casa": True}, {"id": BETO, "nome": "Beto", "usuario": "u-beto", "em_casa": False}]
        for largura in (320, 390, 1280):
            with self.subTest(largura=largura), mock.patch.object(S, "pessoas", return_value=gente):
                self.lista()
                pg = self.abrir(largura)
                pg.click("#quero [data-a=sorteio]")
                pg.wait_for_selector(".folha .sorte-nome")
                nome = lambda: pg.inner_text(".folha .sorte-nome")
                self.assertEqual(pg.evaluate("() => [...document.querySelectorAll('.folha .escolha.on')].map(b => b.innerText.trim())"), ["Ana", "Qualquer"], "de início, quem está em casa")
                self.padrao(pg, "O que ver hoje")
                vistos = [nome()]
                for _ in range(3):
                    pg.click("[data-a=sorte-outro]")
                    vistos.append(nome())
                self.assertEqual(sorted(vistos), ["Comprido", "Curto", "Meia Hora", "Sem saber"], "passa por todos antes de repetir")
                pg.click("[data-a=sorte-outro]")
                self.assertNotEqual(nome(), vistos[-1])
                pg.click("[data-a=sorte-tempo][data-v='90']")
                while nome() != "Curto":
                    pg.click("[data-a=sorte-outro]")
                self.assertEqual([x.strip() for x in pg.locator(".folha .topo-tit .meta").all_inner_texts()], ["2020 · Filme · 1h 20", "Cine Casa"])
                torto = pg.evaluate("() => { const [i, t] = [...document.querySelector('.folha .sorte-onde').children].map(e => e.getBoundingClientRect()); return Math.abs((i.top + i.bottom - t.top - t.bottom) / 2); }")
                self.assertLess(torto, 1, "a televisão no meio da linha do Cine Casa")
                pg.click("[data-a=sorte-quem]:has-text('Beto')")
                self.assertEqual(nome(), "Meia Hora", "o que serve aos dois")
                self.assertEqual(pg.locator("[data-a=sorte-outro]").count(), 0, "só um: nada para sortear de novo")
                pg.click("[data-a=sorte-tempo][data-v=outro]")
                pg.fill("#sorte-min", "5")
                self.assertTrue(pg.is_visible("#sorte-erro"))
                pg.fill("#sorte-min", "45")
                pg.wait_for_selector(".folha .vazio")
                self.assertFalse(pg.is_visible("#sorte-erro"))
                self.assertEqual(pg.inner_text(".folha .vazio"), "Nada no Quero ver com essas escolhas. Mude o tempo ou quem vai ver.")
                self.padrao(pg, "O que ver hoje, sem nada")
                pg.fill("#sorte-min", "200")
                pg.wait_for_selector(".folha .sorte-nome")
                pg.click("[data-a=abrir-sorteado]")
                pg.wait_for_selector(".folha [data-a=sit]")
                pg.keyboard.press("Escape")
                pg.wait_for_selector(".folha .sorte-nome")
                pg.close()

    def test_com_um_so_no_quero_ver_sem_o_botao(self):
        self.casa(I.filme(1), I.filme(2, "Vai estrear", data="2027-01-01"))
        pg = self.abrir(390)
        pg.wait_for_selector("#quero")
        self.assertEqual(pg.locator("[data-a=sorteio]").count(), 0)


if __name__ == "__main__":
    unittest.main()
