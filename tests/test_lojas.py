"""0.54.0, o servidor: as bibliotecas das lojas, o menor preço e o Grátis na Epic (o dono: «E no odisseia fazer integrações
já conhecidos, ea play, Ubisoft, steam, Xbox, etc»; «o menor preço e o aviso de promoção dos jogos, e os jogos grátis da
Epic»). Tudo pelas lojas de mentira (tests/lojas_falsas.py): jogos, pessoas e chaves inventados; nada sai daqui."""
import base64
import hashlib
import json
import os
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from urllib.parse import parse_qs, urlparse

from tests import apoio, lojas_falsas as F
from tests.apoio import S

LJ, PR, BIB, R = S.LJ, S.PR, S.BIB, S.R
HOJE = datetime(2026, 11, 24, 10, 0)


class Base(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        S.LOJAS_JOB.clear()
        S.PRECOS_JOB["ativo"] = False
        S.AVISOS.enviados.clear()
        self.f = F.Falsas().ligar(self)
        self.addCleanup(self.sem_threads, threading.active_count())  # antes de desligar as lojas de mentira
        self.logs = []
        p = mock.patch.object(S, "log", side_effect=lambda *a: self.logs.append(" ".join(map(str, a))))
        p.start()
        self.addCleanup(p.stop)

    def pedir(self, metodo, rota, corpo=None, cab=None):
        return apoio.pedir(self.base, metodo, rota, corpo, cab)

    def ajustar(self, **a):
        st, r = self.pedir("POST", "/api/ajustes", a)
        self.assertEqual(st, 200, r)
        return r["ajustes"]

    def sem_threads(self, antes):
        """Nenhuma thread das lojas passa para o próximo teste (lá, sem as lojas de mentira, ela sairia para a internet)."""
        for _ in range(500):
            if threading.active_count() <= antes and not S.LOJAS_JOB and not S.PRECOS_JOB["ativo"]:
                return
            time.sleep(0.01)

    def esperar(self):
        for _ in range(400):
            if not S.LOJAS_JOB and not S.PRECOS_JOB["ativo"]:
                return
            time.sleep(0.01)
        self.fail("a thread das lojas não terminou")

    def conectar(self, perfil=F.VANITY, chave=F.CHAVE_STEAM):
        self.ajustar(loja_steam=True)
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "steam", "campos": {"chave": chave, "perfil": perfil}})
        self.esperar()
        return st, r

    def ferramenta(self, nome, args=None):
        self.ajustar(correria=True)
        cab = {"Authorization": "Bearer " + S.CORRERIA.chave()}
        st, r = self.pedir("POST", "/api/integracao/ferramentas", {"nome": nome, "argumentos": args or {}}, cab=cab)
        self.assertEqual(st, 200, r)
        return r["texto"]

    def nomes_ferramentas(self):
        self.ajustar(correria=True)
        return [f["nome"] for f in self.pedir("GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["ferramentas"]]

    def steam(self):
        return next(x for x in self.pedir("GET", "/api/lojas")[1]["lojas"] if x["id"] == "steam")

    def conectar_loja(self, loja, codigo="", **outros):
        """0.55.0: liga e conecta uma loja com o que a pessoa colou (o código, o endereço do fim ou, na Ubisoft, o e-mail)."""
        self.ajustar(**{"loja_" + loja: True})
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": loja, "campos": dict(outros, codigo=codigo)})
        self.esperar()
        return st, r

    def loja(self, k):
        return next(x for x in self.pedir("GET", "/api/lojas")[1]["lojas"] if x["id"] == k)

    @staticmethod
    def arquivo(p):
        with open(p, encoding="utf-8") as f:
            return f.read()


class TestDesligado(Base):
    def test_de_inicio_tudo_desligado_e_nada_chama_as_lojas(self):
        aj = self.pedir("GET", "/api/estado")[1]["ajustes"]
        self.assertEqual((aj["loja_steam"], aj["precos"], aj["gratis"], aj["pre_cada"], aj["pre_hora"], aj["pre_aviso"], aj["gra_aviso"]),
                         (False, False, False, 1, "10:00", False, False))
        self.assertEqual(self.steam()["ligada"], False)
        S.lojas_volta(HOJE + timedelta(days=3))
        self.assertEqual((S.precos_conferir(), S.gratis_atualizar()), ([], []))
        S.loja_sinc("steam")
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "steam", "campos": {"chave": F.CHAVE_STEAM, "perfil": F.VANITY}})
        self.assertEqual(st, 400)
        self.assertIn("ligue em Configurações", r["erro"])
        self.assertEqual(self.pedir("POST", "/api/precos", {"acao": "conferir"})[0], 400)
        self.assertEqual(self.f.chamadas, [], "desligado não chama nada de fora")
        self.assertEqual({"biblioteca", "precos"} & set(self.nomes_ferramentas()), set(), "sem as ferramentas")
        b = self.pedir("GET", "/api/biblioteca")[1]
        self.assertEqual((b["jogos"], b["desejos"]), ([], []))

    def test_desligar_os_jogos_desliga_as_lojas(self):
        self.conectar()
        self.ajustar(precos=True, gratis=True)
        self.assertTrue(R.lojas_ligadas(S.ler()))
        self.ajustar(tipos={"filme": True, "serie": True, "jogo": False, "livro": True})
        d = S.ler()
        self.assertEqual((R.lojas_ligadas(d), R.precos_ligados(d), R.gratis_ligado(d)), ([], False, False))
        n = len(self.f.chamadas)
        S.lojas_volta(HOJE + timedelta(days=3))
        self.assertEqual(len(self.f.chamadas), n)

    def test_loja_desconhecida_e_acao_errada(self):
        for corpo in ({"acao": "conectar", "loja": "outra"}, {"acao": "nada"}, {"acao": "desconectar", "loja": "outra"}):
            self.assertEqual(self.pedir("POST", "/api/lojas", corpo)[0], 400, corpo)
        self.assertEqual(self.pedir("POST", "/api/biblioteca", {"acao": "nada"})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/precos", {"acao": "nada"})[0], 400)
        self.ajustar(loja_steam=True)
        st, r = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "steam"})
        self.assertEqual(st, 400)
        self.assertIn("não tem página", r["erro"])


class TestSteam(Base):
    def test_conectar_pelo_apelido_traz_a_biblioteca(self):
        st, r = self.conectar(perfil=f"https://steamcommunity.com/id/{F.VANITY}/")
        self.assertEqual(st, 200, r)
        s = self.steam()
        self.assertEqual((s["conectada"], s["conta"], s["fim"], s["jogos"], s["desejos"], s["erro"]), (True, "Ana", "••••0F0F", 4, 2, ""))
        b = self.pedir("GET", "/api/biblioteca")[1]
        por = {j["nome"]: j for j in b["jogos"]}
        self.assertEqual(sorted(por), ["Coral Runner", "Rio de Pedra", "Torre do Relógio", "Ventos de Sal"], "sem o ™")
        rio = por["Rio de Pedra"]
        self.assertEqual((rio["lojas"], rio["min"], rio["ult"], rio["conq"], rio["appid"]), (["steam"], 754, "2026-11-20", [10, 40], 900001))
        self.assertEqual((por["Ventos de Sal"]["min"], por["Ventos de Sal"]["ult"]), (0, ""))
        self.assertEqual([j["nome"] for j in b["jogos"]][:2], ["Torre do Relógio", "Rio de Pedra"], "o jogado por último primeiro")
        des = {w["nome"]: w for w in b["desejos"]}
        self.assertEqual(des["Ilha dos Ventos"]["preco"], {"valor": 19.99, "moeda": "BRL", "corte": 75})
        self.assertEqual(des["Farol Distante"]["k"], "d:farol distante")

    def test_conectar_pelo_numero_e_pelo_endereco_do_perfil(self):
        for perfil in (F.STEAMID, f"https://steamcommunity.com/profiles/{F.STEAMID}"):
            self.assertEqual(self.conectar(perfil=perfil)[0], 200, perfil)
        self.assertEqual(self.steam()["conta"], "Ana")

    def test_o_que_foi_colado_errado(self):
        casos = [({"chave": "curta", "perfil": F.VANITY}, "32 letras"), ({"chave": F.CHAVE_STEAM, "perfil": ""}, "Cole o endereço"),
                 ({"chave": F.CHAVE_STEAM, "perfil": "https://steamcommunity.com/profiles/123"}, "não é de um perfil"),
                 ({"chave": F.CHAVE_STEAM, "perfil": "outro_nome"}, "Não achei"), ({"chave": "1A" * 16, "perfil": F.VANITY}, "não vale mais")]
        self.ajustar(loja_steam=True)
        for campos, msg in casos:
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "steam", "campos": campos})
            self.assertEqual(st, 400, campos)
            self.assertIn(msg, r["erro"])
        self.assertFalse(self.steam()["conectada"])

    def test_a_chave_nunca_volta_nem_vai_para_o_registro(self):
        self.conectar()
        tudo = json.dumps([self.pedir("GET", r)[1] for r in ("/api/estado", "/api/lojas", "/api/biblioteca", "/api/precos")], ensure_ascii=False)
        self.assertNotIn(F.CHAVE_STEAM, tudo)
        self.assertNotIn(F.CHAVE_STEAM, "\n".join(self.logs))
        self.assertIn("Steam: conectada.", self.logs)
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["steam"]["chave"], F.CHAVE_STEAM, "só no /data")
        self.assertEqual(LJ.fim(""), "")
        self.assertEqual(LJ.fim("abcdefgh1234"), "••••1234")

    @unittest.skipIf(os.name == "nt", "no Windows o arquivo não tem o modo 600")
    def test_os_arquivos_das_lojas_so_o_app_le(self):
        self.conectar()
        self.ajustar(precos=True)
        S.precos_conferir()
        for arq in (S.LOJAS_ARQ, S.BIB_ARQ, S.PRECOS_ARQ):
            self.assertEqual(os.stat(arq).st_mode & 0o777, 0o600, arq)

    def test_a_sessao_que_acabou_pede_para_entrar_de_novo(self):
        self.conectar()
        self.f.falha["steam"] = 403
        S.loja_sinc("steam")
        s = self.steam()
        self.assertEqual((s["conectada"], s["conta"], s["tipo"]), (False, "Ana", "sessao"))
        self.assertEqual(s["erro"], "A chave da Steam não vale mais. Ponha de novo.")
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            self.assertNotIn("chave", json.load(f)["steam"], "a chave que não vale é esquecida")
        self.assertEqual(len(self.pedir("GET", "/api/biblioteca")[1]["jogos"]), 4, "os jogos lidos continuam")
        n = len(self.f.chamadas)
        S.lojas_volta(HOJE + timedelta(days=3))
        self.assertEqual(len(self.f.chamadas), n, "sem sessão, o laço não chama")

    def test_a_loja_que_mudou_o_acesso_nao_derruba_o_resto(self):
        self.conectar()
        self.ajustar(precos=True, gratis=True)
        self.f.mudou.add("steam")
        S.loja_sinc("steam")
        s = self.steam()
        self.assertEqual((s["conectada"], s["tipo"], s["erro"]), (True, "mudou", "A Steam mudou o acesso. O resto continua funcionando."))
        S.precos_conferir()
        S.gratis_atualizar()
        p = self.pedir("GET", "/api/precos")[1]
        self.assertEqual((p["erro"], len(p["gratis"]["itens"])), ("", 2))
        self.assertTrue(p["jogos"])

    def test_perfil_fechado_e_loja_fora_do_ar(self):
        self.ajustar(loja_steam=True)
        self.f.privado = True
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "steam", "campos": {"chave": F.CHAVE_STEAM, "perfil": F.VANITY}})
        self.assertEqual(st, 400)
        self.assertIn("Detalhes do jogo", r["erro"])
        self.f.privado = False
        self.conectar()
        for status, msg in ((500, "não respondeu"), (429, "esperar")):
            self.f.falha["steam"] = status
            S.loja_sinc("steam")
            self.assertIn(msg, self.steam()["erro"])
            self.assertTrue(self.steam()["conectada"])

    def test_conquistas_so_dos_que_mudaram(self):
        self.conectar()
        conq = [u for _, u in self.f.chamadas if "GetPlayerAchievements" in u]
        self.assertEqual(len(conq), 3, "os jogados (o que nunca foi jogado fica de fora)")
        S.loja_sinc("steam")
        self.assertEqual(len([u for _, u in self.f.chamadas if "GetPlayerAchievements" in u]), 3, "nada mudou: nada de novo")
        self.assertEqual(self.pedir("GET", "/api/biblioteca")[1]["jogos"][1]["conq"], [10, 40], "do cache")

    def test_desconectar_e_ler_de_novo(self):
        self.conectar()
        st, r = self.pedir("POST", "/api/lojas", {"acao": "atualizar", "loja": "steam"})
        self.esperar()
        self.assertEqual(st, 200)
        S.LOJAS_JOB["steam"] = True
        self.assertFalse(S.loja_atualizar("steam"), "já está lendo")
        S.LOJAS_JOB.clear()
        st, r = self.pedir("POST", "/api/lojas", {"acao": "desconectar", "loja": "steam"})
        self.assertEqual((st, r["lojas"][0]["conectada"], r["lojas"][0]["jogos"]), (200, False, 0))
        S.loja_sinc("steam")
        self.assertEqual(self.steam()["jogos"], 0)

    def test_o_laco_le_uma_vez_por_dia(self):
        self.conectar()
        n = len(self.f.chamadas)
        S.lojas_volta(HOJE + timedelta(hours=2))
        self.esperar()
        self.assertEqual(len(self.f.chamadas), n)
        S.lojas_volta(HOJE + timedelta(hours=21))
        self.esperar()
        self.assertGreater(len(self.f.chamadas), n)

    def test_a_thread_que_cai_diz_no_registro(self):
        self.conectar()
        with mock.patch.dict(LJ.LOJAS["steam"], {"sinc": mock.Mock(side_effect=RuntimeError("quebrou"))}):
            S.LOJAS_JOB["steam"] = True
            S.loja_sinc_seguro("steam")
        self.assertIn("Steam: quebrou", self.logs)
        self.assertNotIn("steam", S.LOJAS_JOB)


class TestBiblioteca(Base):
    def test_juntar_as_lojas_tira_os_repetidos(self):
        por = {"steam": [LJ.jogo(1, "Rio de Pedra™", 60, "2026-11-01", None, 900001), LJ.jogo(2, "Coral Runner", 10, "", None, 900002)],
               "epic": [LJ.jogo("e1", "Rio de Pedra — Edição Definitiva", 30, "2026-11-10"), LJ.jogo("e2", "Coral Runner Deluxe Edition", None)],
               "gog": [LJ.jogo("g1", "Outro Nome", 5, "", None, 900002)]}
        js = BIB.juntar(por, [{"id": "t1", "tipo": "jogo", "nome": "Coral Runner", "situacao": "quero", "jogando": True}], ["steam", "epic", "gog"])
        self.assertEqual(len(js), 2)
        rio, coral = js
        self.assertEqual((rio["nome"], rio["lojas"], rio["min"], rio["ult"]), ("Rio de Pedra", ["steam", "epic"], 90, "2026-11-10"))
        self.assertEqual((coral["lojas"], coral["tid"], coral["sit"]), (["steam", "epic", "gog"], "t1", "jogando"), "pelo número da Steam também")
        self.assertEqual(BIB.horas_txt(None), "")
        texto = BIB.texto(js, [], "coral", "")
        self.assertIn("Coral Runner", texto)
        self.assertNotIn("Rio de Pedra", texto)

    def test_o_que_ja_esta_na_lista_aparece_assim(self):
        torre = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "visto"}, "person.ana")["titulo"]
        self.conectar()
        b = self.pedir("GET", "/api/biblioteca")[1]
        t = next(j for j in b["jogos"] if j["nome"] == "Torre do Relógio")
        self.assertEqual((t["tid"], t["sit"]), (torre["id"], "visto"))
        self.assertEqual([j["sit"] for j in b["jogos"] if j["nome"] != "Torre do Relógio"], ["", "", ""], "nada entra sozinho")
        self.assertEqual(len(S.ler()["titulos"]), 1)

    def test_por_na_lista_jogando_quero_e_jogado(self):
        self.conectar()
        st, r = self.pedir("POST", "/api/biblioteca", {"acao": "mover", "k": "rio de pedra", "para": "jogando"}, {"X-Remote-User-Id": "u-ana"})
        self.assertEqual(st, 200, r)
        t = next(t for t in S.ler()["titulos"] if t["nome"] == "Rio de Pedra")
        self.assertEqual((t["situacao"], t["jogando"], t["igdb"], t["quem"]), ("quero", True, 709, ["person.ana"]))
        self.pedir("POST", "/api/biblioteca", {"acao": "mover", "k": "rio de pedra", "para": "visto"})
        t = next(t for t in S.ler()["titulos"] if t["nome"] == "Rio de Pedra")
        self.assertEqual((t["situacao"], t["jogando"]), ("visto", False))
        self.assertEqual(len(S.ler()["titulos"]), 1, "o mesmo, não um novo")
        st, r = self.pedir("POST", "/api/biblioteca", {"acao": "mover", "k": "d:farol distante", "para": "quero"})
        self.assertEqual(st, 200, r)
        t = next(t for t in S.ler()["titulos"] if t["nome"] == "Farol Distante")
        self.assertEqual((t["situacao"], t["jogando"]), ("quero", False))

    def test_por_na_lista_quando_nao_da(self):
        self.conectar()
        casos = [({"k": "rio de pedra", "para": "lixo"}, "quero, jogando"), ({"k": "sumiu", "para": "quero"}, "não está mais"),
                 ({"k": "ventos de sal", "para": "quero"}, "Não achei «Ventos de Sal»")]
        for corpo, msg in casos:
            st, r = self.pedir("POST", "/api/biblioteca", dict(corpo, acao="mover"))
            self.assertEqual(st, 400, corpo)
            self.assertIn(msg, r["erro"])
        self.ajustar(historico=False)
        st, r = self.pedir("POST", "/api/biblioteca", {"acao": "mover", "k": "rio de pedra", "para": "visto"})
        self.assertEqual(st, 400)
        S.guardar_igdb("", "")
        st, r = self.pedir("POST", "/api/biblioteca", {"acao": "mover", "k": "rio de pedra", "para": "quero"})
        self.assertEqual(st, 400)
        self.assertIn("conta do IGDB", r["erro"])

    def test_a_ferramenta_biblioteca(self):
        self.conectar()
        self.assertIn("biblioteca", self.nomes_ferramentas())
        txt = self.ferramenta("biblioteca", {"busca": "rio"})
        self.assertIn("Rio de Pedra", txt)
        self.assertNotIn("Coral Runner", txt)
        self.assertIn("Coral Runner", self.ferramenta("biblioteca", {"loja": "steam"}))


class TestJogando(Base):
    def test_jogando_so_no_jogo_em_quero(self):
        t = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "quero"}, "person.ana")["titulo"]
        self.assertFalse(t["jogando"])
        S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"jogando": True}})
        self.assertTrue(R.jogando(next(x for x in S.ler()["titulos"] if x["id"] == t["id"])))
        S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"situacao": "visto"}})
        x = next(x for x in S.ler()["titulos"] if x["id"] == t["id"])
        self.assertEqual((x["situacao"], x["jogando"]), ("visto", False))
        S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"jogando": True}})
        x = next(x for x in S.ler()["titulos"] if x["id"] == t["id"])
        self.assertEqual((x["situacao"], x["jogando"]), ("quero", True), "Jogando num Jogado volta para a lista")
        S.guardar_chave(apoio.CHAVE)
        f = S.adicionar({"tipo": "filme", "tmdb": 101}, "person.ana")["titulo"]
        with self.assertRaises(ValueError):
            S.mudar_titulo({"acao": "mudar", "id": f["id"], "campos": {"jogando": True}})
        with self.assertRaises(ValueError):
            S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"jogando": "sim"}})

    def test_a_ferramenta_marcar_jogando(self):
        t = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "quero"}, "person.ana")["titulo"]
        self.assertIn("jogando", self.ferramenta("marcar", {"titulo": "Torre do Relógio", "jogando": True}))
        x = next(x for x in S.ler()["titulos"] if x["id"] == t["id"])
        self.assertTrue(x["jogando"])
        self.assertIn("jogando", self.ferramenta("buscar", {"texto": "Torre"}))


class TestPrecos(Base):
    def setUp(self):
        super().setUp()
        S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "person.ana")  # Torre do Relógio 3
        self.conectar()
        self.ajustar(precos=True)

    def test_sem_chave_a_cheapshark_em_dolar(self):
        self.assertEqual(S.precos_conferir(), [("Ilha dos Ventos", mock.ANY)], "a conferência da pessoa também diz")
        p = self.pedir("GET", "/api/precos")[1]
        self.assertEqual((p["fonte"], p["ultima"]["jogos"], p["ultima"]["promo"]), ("cheapshark", 3, 1))
        ilha = p["jogos"]["d:ilha dos ventos"]
        self.assertEqual((ilha["atual"]["valor"], ilha["atual"]["moeda"], ilha["atual"]["loja"], ilha["atual"]["corte"], ilha["promo"]), (3.99, "USD", "GOG", 80, True))
        self.assertIn("cheapshark.com/redirect?dealID=ilha7", ilha["atual"]["link"])
        self.assertEqual(p["jogos"]["d:farol distante"]["promo"], False)
        torre = next(k for k, v in p["jogos"].items() if v["nome"] == "Torre do Relógio 3")
        self.assertEqual((p["jogos"][torre]["atual"], p["jogos"][torre]["menor"]["valor"]), (None, 29.99))
        self.assertEqual(S.AVISOS.enviados, [], "a conferência da pessoa não avisa")
        self.assertEqual(self.f.lojas_chamadas(), {"steam", "cheapshark"}, "sem a chave, nada no IsThereAnyDeal")

    def test_com_a_chave_o_isthereanydeal_em_reais(self):
        st, r = self.pedir("POST", "/api/lojas", {"acao": "itad", "chave": "curta!"})
        self.assertEqual(st, 400)
        st, r = self.pedir("POST", "/api/lojas", {"acao": "itad", "chave": F.CHAVE_ITAD})
        self.assertEqual(r["itad"], {"chave": True, "fim": "••••0000"})
        self.assertNotIn(F.CHAVE_ITAD, json.dumps(self.pedir("GET", "/api/estado")[1]))
        S.precos_conferir()
        p = self.pedir("GET", "/api/precos")[1]
        self.assertEqual(p["fonte"], "itad")
        ilha = p["jogos"]["d:ilha dos ventos"]
        self.assertEqual((ilha["atual"]["valor"], ilha["atual"]["moeda"], ilha["atual"]["loja"], ilha["menor"]["valor"], ilha["promo"]), (18.0, "BRL", "Loja Sol", 17.0, True))
        self.assertNotIn("cheapshark", {self.f.loja(u) for _, u in self.f.chamadas[-6:]})
        self.f.falha["itad"] = 403
        S.precos_conferir()
        p = self.pedir("GET", "/api/precos")[1]
        self.assertEqual(p["erro"], "A chave do IsThereAnyDeal não vale mais. Ponha de novo.")
        self.assertTrue(p["jogos"], "os preços de antes ficam")
        self.pedir("POST", "/api/lojas", {"acao": "itad", "chave": ""})
        self.assertEqual(self.pedir("GET", "/api/precos")[1]["erro"], "", "apagar a chave limpa o erro")

    def test_o_aviso_de_promocao_uma_vez_por_queda(self):
        self.ajustar(pre_aviso=True, pre_para=["person.ana", "person.beto"])
        S.precos_conferir(auto=True)
        self.assertEqual(len(S.AVISOS.enviados), 1, ("só a Ana tem celular", self.logs, S.precos_ler()))
        alvo, titulo, msg, dados = S.AVISOS.enviados[0]
        self.assertEqual(alvo, "mobile_app_celular_da_ana")
        self.assertIn("Jogo em promoção", titulo)
        self.assertIn("Ilha dos Ventos: US$ 3,99 na GOG (−80%)", msg)
        S.precos_conferir(auto=True)
        self.assertEqual(len(S.AVISOS.enviados), 1, "o mesmo preço: sem aviso de novo")
        F.CS_PRECOS["5002"]["deals"][0]["price"] = "2.99"
        self.addCleanup(F.CS_PRECOS["5002"]["deals"][0].__setitem__, "price", "3.99")
        S.precos_conferir(auto=True)
        self.assertEqual(len(S.AVISOS.enviados), 2, "caiu mais: avisa")
        self.ajustar(pre_aviso=False)
        F.CS_PRECOS["5002"]["deals"][0]["price"] = "1.99"
        S.precos_conferir(auto=True)
        self.assertEqual(len(S.AVISOS.enviados), 2, "Avisar desligado")

    def test_conferir_a_cada_e_horario(self):
        self.assertEqual(self.pedir("POST", "/api/ajustes", {"pre_cada": 366})[0], 400)
        self.ajustar(pre_cada=5)  # 0.75.0: qualquer número de dias, de 1 a 365
        self.assertEqual(S.ler()["ajustes"]["pre_cada"], 5)
        self.assertEqual(self.pedir("POST", "/api/ajustes", {"pre_hora": "25:00"})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/ajustes", {"pre_para": "person.ana"})[0], 400)
        self.ajustar(pre_cada=1, pre_hora="09:00")
        n = len(self.f.chamadas)
        S.lojas_volta(datetime(2026, 11, 24, 8, 0))
        self.assertEqual(len(self.f.chamadas), n, "antes do horário")
        S.lojas_volta(datetime(2026, 11, 24, 9, 30))
        self.assertGreater(len(self.f.chamadas), n)
        self.assertTrue(self.pedir("GET", "/api/precos")[1]["ultima"]["at"])
        self.ajustar(pre_cada=0)
        n = len(self.f.chamadas)
        S.lojas_volta(datetime(2026, 11, 24, 12, 30))
        self.assertEqual(len(self.f.chamadas), n, "Só quando eu pedir")

    def test_conferir_agora_pela_tela(self):
        st, r = self.pedir("POST", "/api/precos", {"acao": "conferir"})
        self.assertEqual(st, 200)
        self.esperar()
        self.assertEqual(self.pedir("GET", "/api/precos")[1]["ultima"]["promo"], 1)
        S.PRECOS_JOB["ativo"] = True
        self.assertTrue(self.pedir("POST", "/api/precos", {"acao": "conferir"})[1]["ativo"])
        S.PRECOS_JOB["ativo"] = False
        with mock.patch.object(S, "precos_conferir", side_effect=RuntimeError("quebrou")):
            S.PRECOS_JOB["ativo"] = True
            S.precos_seguro()
        self.assertFalse(S.PRECOS_JOB["ativo"])
        self.assertIn("Preços: quebrou", self.logs)

    def test_os_que_a_casa_tem_ou_joga_ficam_de_fora(self):
        S.adicionar({"tipo": "jogo", "igdb": 709, "situacao": "quero"}, "person.ana")  # Rio de Pedra: já tem na Steam
        alvos = [a["nome"] for a in S.precos_alvos(S.ler())]
        self.assertEqual(alvos, ["Torre do Relógio 3", "Farol Distante", "Ilha dos Ventos"])
        t = next(t for t in S.ler()["titulos"] if t["nome"] == "Torre do Relógio 3")
        S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"jogando": True}})
        self.assertEqual([a["nome"] for a in S.precos_alvos(S.ler())], ["Farol Distante", "Ilha dos Ventos"])

    def test_a_ferramenta_precos(self):
        S.precos_conferir()
        self.assertIn("precos", self.nomes_ferramentas())
        txt = self.ferramenta("precos")
        self.assertIn("Menor preço (CheapShark, em dólar; conferido em 2026-11-24)", txt)
        self.assertLess(txt.index("Ilha dos Ventos"), txt.index("Farol Distante"), "em promoção primeiro")
        self.assertIn("EM PROMOÇÃO", txt)
        self.assertIn("nenhum jogo com «Coral»", self.ferramenta("precos", {"jogo": "Coral"}))
        self.ajustar(precos=False)
        self.assertEqual(S.precos_texto({}), "")

    def test_a_cheapshark_que_mudou(self):
        self.f.mudou.add("cheapshark")
        S.precos_conferir()
        self.assertEqual(self.pedir("GET", "/api/precos")[1]["erro"], "A CheapShark mudou o acesso. O resto continua funcionando.")


class TestGratis(Base):
    def setUp(self):
        super().setUp()
        self.ajustar(gratis=True, gra_aviso=True, gra_para=["person.ana"])

    def esperar_gratis(self):
        for _ in range(400):  # ligar o Grátis na Epic já olha, numa thread
            if S.precos_ler()["gratis"].get("em"):
                return
            time.sleep(0.01)
        self.fail("o Grátis na Epic não olhou")

    def test_ligar_ja_olha_os_gratis_de_agora_com_a_data(self):
        self.esperar_gratis()
        g = self.pedir("GET", "/api/precos")[1]["gratis"]
        cor = g["itens"][0]
        self.assertEqual((cor["ate"], cor["link"]), ("2026-11-28T16:00", "https://store.epicgames.com/pt-BR/p/coral-runner"))
        self.assertEqual(g["itens"][1]["link"], "https://store.epicgames.com/pt-BR/free-games", "o misterioso abre a página dos grátis")
        self.assertEqual(S.AVISOS.enviados, [], "a primeira olhada não avisa")
        self.assertIn("Coral Runner (até 28/11)", S.precos_texto({}))

    def test_o_novo_gratis_avisa(self):
        self.esperar_gratis()
        hoje = self.f.hoje
        ini, fim = (hoje - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S.000Z"), (hoje + timedelta(days=7)).strftime("%Y-%m-%dT16:00:00.000Z")
        self.f.gratis = [{"id": "e-farol", "title": "Farol Distante", "productSlug": "farol-distante",
                          "promotions": {"promotionalOffers": [{"promotionalOffers": [{"startDate": ini, "endDate": fim, "discountSetting": {"discountPercentage": 0}}]}]}}]
        self.assertEqual([x["nome"] for x in S.gratis_atualizar()], ["Farol Distante"])
        self.assertEqual(len(S.AVISOS.enviados), 1)
        self.assertIn("Grátis na Epic", S.AVISOS.enviados[0][1])
        self.assertIn("Farol Distante", S.AVISOS.enviados[0][2])
        self.assertEqual(S.gratis_atualizar(), [], "o mesmo: sem aviso")

    def test_a_epic_que_mudou_e_o_laco(self):
        self.esperar_gratis()
        self.f.mudou.add("epic_gratis")
        self.assertEqual(S.gratis_atualizar(), [])
        self.assertIn("mudou o acesso", self.pedir("GET", "/api/precos")[1]["gratis"]["erro"])
        self.f.mudou.clear()
        n = len(self.f.chamadas)
        S.lojas_volta(HOJE + timedelta(hours=1))
        self.assertEqual(len(self.f.chamadas), n, "tentou há pouco")
        S.lojas_volta(HOJE + timedelta(hours=7))
        self.assertEqual(len(self.f.chamadas), n + 1)

    def test_testar_os_avisos(self):
        st, r = self.pedir("POST", "/api/precos", {"acao": "testar", "qual": "gra"}, {"X-Remote-User-Id": "u-ana"})
        self.assertEqual((st, r), (200, {"celulares": 1}))
        st, r = self.pedir("POST", "/api/precos", {"acao": "testar", "qual": "pre"}, {"X-Remote-User-Id": "u-ana"})
        self.assertEqual(st, 400, "o Menor preço desligado")
        self.ajustar(precos=True)
        self.assertEqual(self.pedir("POST", "/api/precos", {"acao": "testar"}, {"X-Remote-User-Id": "u-ana"})[0], 200)
        self.assertIn("celular", self.pedir("POST", "/api/precos", {"acao": "testar"}, {"X-Remote-User-Id": "u-beto"})[1]["erro"])
        self.assertIn("não está ligada a uma pessoa", self.pedir("POST", "/api/precos", {"acao": "testar"}, {"X-Remote-User-Id": "u-zzz"})[1]["erro"])
        self.assertEqual(self.pedir("GET", "/api/novidades/pessoas", cab={"X-Remote-User-Id": "u-ana"})[0], 200)

    def test_o_correria_ve_e_muda_as_opcoes(self):
        self.assertIn("precos", self.nomes_ferramentas())
        self.assertIn("gratis_na_epic", self.ferramenta("opcoes"))
        self.ferramenta("mudar_opcoes", {"gratis_na_epic": False, "menor_preco": True})
        aj = S.ler()["ajustes"]
        self.assertEqual((aj["gratis"], aj["precos"]), (False, True))


class TestTextos(unittest.TestCase):
    def test_os_nomes_e_os_precos(self):
        self.assertEqual(PR.norm("Ventos de Sal™: Edição Definitiva"), "ventos de sal")
        self.assertEqual(PR.norm("Coral® Runner GOTY Edition"), "coral runner")
        self.assertEqual(PR.dinheiro(1234.5, "BRL"), "R$ 1.234,50")
        self.assertEqual(PR.dinheiro(3.99, "USD"), "US$ 3,99")
        self.assertTrue(PR.em_promocao({"atual": {"valor": 10.5, "corte": 50}, "menor": {"valor": 10.0}}))
        self.assertFalse(PR.em_promocao({"atual": {"valor": 12, "corte": 50}, "menor": {"valor": 10.0}}))
        self.assertFalse(PR.em_promocao({"atual": {"valor": 10, "corte": 0}, "menor": {"valor": 10.0}}))
        self.assertFalse(PR.em_promocao({"atual": None, "menor": None}))
        self.assertEqual(LJ.codigo_da_url("https://exemplo.com/volta?code=abc123&x=1"), "abc123")
        self.assertEqual(LJ.codigo_da_url("  abc123 "), "abc123")


class TestModulos(unittest.TestCase):
    """As bordas do lojas.py e do precos.py, sem o servidor."""

    def test_o_pedir(self):
        import io
        import urllib.error
        resp = mock.MagicMock()
        resp.__enter__.return_value = mock.Mock(status=200, read=lambda: b'{"a": 1}')
        with mock.patch.object(LJ.urllib.request, "urlopen", return_value=resp) as u:
            self.assertEqual(LJ._urllib("GET", "https://exemplo.com/x", {}, None, 5), (200, b'{"a": 1}'))
        self.assertEqual(u.call_args[1]["timeout"], 5)
        erro = urllib.error.HTTPError("https://exemplo.com/x", 404, "nada", {}, io.BytesIO(b"sem"))
        with mock.patch.object(LJ.urllib.request, "urlopen", side_effect=erro):
            self.assertEqual(LJ._urllib("GET", "https://exemplo.com/x", {}, None, 5), (404, b"sem"))
        vistos = []

        def falso(metodo, url, cab, corpo, tempo):
            vistos.append(corpo)
            return 200, b"texto"
        with mock.patch.object(LJ, "PEDIR", falso):
            self.assertEqual(LJ.pedir("steam", "POST", "https://exemplo.com", corpo="a=1", bruto=True), b"texto")
            self.assertEqual(vistos, [b"a=1"])
            with self.assertRaises(LJ.ErroLoja) as e:
                LJ.pedir("steam", "GET", "https://exemplo.com")
            self.assertEqual(e.exception.tipo, "mudou")
        with mock.patch.object(LJ, "PEDIR", side_effect=urllib.error.URLError("fora")):
            with self.assertRaises(LJ.ErroLoja) as e:
                LJ.pedir("itad", "GET", "https://exemplo.com")
            self.assertEqual((e.exception.tipo, str(e.exception)), ("rede", "O IsThereAnyDeal não respondeu. Tente mais tarde."))
        self.assertEqual(str(LJ.sessao("itad")), "A sessão do IsThereAnyDeal acabou. Entre de novo.")
        self.assertIsNone(LJ._int("x"))

    def test_a_steam_nas_bordas(self):
        respostas = {}

        def falso(metodo, url, cab, corpo, tempo):
            for k, v in respostas.items():
                if k in url:
                    return v
            return 404, b""
        with mock.patch.object(LJ, "PEDIR", falso):
            respostas["GetOwnedGames"] = (200, b'{"response": {"game_count": 0}}')
            self.assertEqual(LJ.steam_jogos(F.CHAVE_STEAM, F.STEAMID), [], "a biblioteca vazia")
            respostas["GetOwnedGames"] = (200, b'{"response": {"games": "x"}}')
            with self.assertRaises(LJ.ErroLoja):
                LJ.steam_jogos(F.CHAVE_STEAM, F.STEAMID)
            respostas["GetPlayerAchievements"] = (500, b"")
            with self.assertRaises(LJ.ErroLoja):
                LJ.steam_conquistas(F.CHAVE_STEAM, F.STEAMID, 1)
            respostas["GetPlayerAchievements"] = (200, b'{"playerstats": {"achievements": []}}')
            self.assertIsNone(LJ.steam_conquistas(F.CHAVE_STEAM, F.STEAMID, 1))
            respostas["GetItems"] = (200, b'{"response": {"store_items": [1, {"appid": 0}, {"appid": 5, "name": "Ventos de Sal"}]}}')
            self.assertEqual(list(LJ.steam_itens([5, 6])), [5])
        with mock.patch.dict(LJ.LOJAS, {"teste": {"entrar": lambda: ("https://exemplo.com/entrar", {"v": 1})}}):
            self.assertEqual(LJ.url_entrar("teste"), ("https://exemplo.com/entrar", {"v": 1}))

    def test_os_precos_nas_bordas(self):
        self.assertEqual((PR.dinheiro(None, "BRL"), PR.dinheiro(5, "EUR")), ("", "EUR 5,00"))
        self.assertIsNone(PR._itad_preco({"price": {"amount": "x"}}))
        self.assertIsNone(PR._quando("ontem"))
        self.assertEqual(PR.ate_txt("ontem"), "")
        self.assertIsNone(PR.aviso_promocao([]))
        self.assertIsNone(PR.aviso_gratis([]))
        p = {"atual": {"valor": 9.9, "moeda": "BRL", "loja": "Loja Sol", "corte": 50}, "menor": {"valor": 5.0, "moeda": "BRL"}}
        a = PR.aviso_promocao([(f"Jogo {i}", p) for i in range(7)])
        self.assertEqual(a["title"], "7 jogos em promoção")
        self.assertTrue(a["message"].endswith("• e mais 2"))
        self.assertIn("o menor de todos: R$ 5,00", a["message"])
        self.assertEqual(PR.preco_txt({"atual": None}), "sem oferta agora")
        self.assertEqual(PR._slug({"catalogNs": {"mappings": [{"pageType": "productHome", "pageSlug": "rio-de-pedra"}]}}), "rio-de-pedra")

        def falso(metodo, url, cab, corpo, tempo):
            if "stores" in url or "title=" in url:
                return 200, b'"outra coisa"'
            return 200, json.dumps({"5001": "x", "5002": F.CS_PRECOS["5002"]}).encode()
        with mock.patch.object(LJ, "PEDIR", falso):
            with self.assertRaises(LJ.ErroLoja):
                PR.cs_ids([{"k": "a", "nome": "Coral Runner", "appid": None}], {})
            self.assertEqual(list(PR.cs_precos({"a": "5001", "b": "5002"}, {}, "2026-11-24T10:00:00")), ["b"])
        epic = {"data": {"Catalog": {"searchStore": {"elements": [1, {"title": ""}, {"title": "Coral Runner", "promotions": {"promotionalOffers": [
            {"promotionalOffers": [{"startDate": "2026-11-20T00:00:00.000Z", "endDate": "2026-11-30T00:00:00.000Z", "discountSetting": {"discountPercentage": 0}}]}]}}]}}}}
        with mock.patch.object(LJ, "PEDIR", lambda *a: (200, json.dumps(epic).encode())):
            g = PR.epic_gratis(datetime(2026, 11, 24, tzinfo=timezone.utc))
        self.assertEqual([x["nome"] for x in g], ["Coral Runner"])
        with mock.patch.object(LJ, "PEDIR", lambda *a: (200, b'{"data": {}}')):
            with self.assertRaises(LJ.ErroLoja):
                PR.epic_gratis()

    def test_a_biblioteca_sem_jogo_invalido(self):
        js = BIB.juntar({"steam": [{"id": "x", "nome": "", "min": None, "ult": "", "conq": None, "appid": None}, LJ.jogo(1, "Rio de Pedra")]}, [], ["steam"])
        self.assertEqual([j["nome"] for j in js], ["Rio de Pedra"])



class TestEpicGog(Base):
    """0.55.0: a Epic e a GOG, pelo código colado (a pessoa entra no site da loja; a senha nunca passa por aqui)."""

    def test_entrar_abre_a_pagina_da_loja(self):
        self.ajustar(loja_epic=True, loja_gog=True)
        u = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "epic"})[1]["url"]
        self.assertTrue(u.startswith("https://www.epicgames.com/id/login?redirectUrl="))
        self.assertIn("responseType%3Dcode", u)
        u = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "gog"})[1]["url"]
        self.assertTrue(u.startswith("https://auth.gog.com/auth?client_id="))
        self.assertIn("on_login_success", u)
        self.assertEqual(self.f.chamadas, [], "entrar só monta o endereço")

    def test_a_epic(self):
        st, r = self.conectar_loja("epic", '{"redirectUrl":"https://localhost/","authorizationCode":"%s","sid":null}' % F.EPIC_CODIGO)
        self.assertEqual(st, 200, r)
        e = self.loja("epic")
        self.assertEqual((e["conectada"], e["conta"], e["jogos"], e["erro"]), (True, "AnaJoga", 2, ""))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(sorted(por), ["Coral Runner", "Farol Distante"], "sem o pacote da Unreal nem o DLC")
        self.assertEqual((por["Coral Runner"]["lojas"], por["Coral Runner"]["min"]), (["epic"], 180))
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            s = json.load(f)["epic"]
        self.assertEqual(s["renovar"], "epic-renovar-3", "a sessão renovada na primeira leitura")
        self.assertNotIn("epic-renovar", json.dumps(self.pedir("GET", "/api/estado")[1]))
        self.assertNotIn(F.EPIC_CODIGO, "\n".join(self.logs))
        n = len([u for _, u in self.f.chamadas if "/bulk/items" in u])
        S.loja_sinc("epic")
        self.assertEqual(len([u for _, u in self.f.chamadas if "/bulk/items" in u]), n, "os nomes do cache")
        self.assertEqual(self.loja("epic")["jogos"], 2)

    def test_a_epic_com_o_codigo_errado_ou_velho(self):
        self.ajustar(loja_epic=True)
        for codigo, msg in (("nada", "authorizationCode"), ("0" * 32, "não vale mais")):
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "epic", "campos": {"codigo": codigo}})
            self.assertEqual(st, 400)
            self.assertIn(msg, r["erro"])

    def test_a_sessao_da_epic_que_acabou(self):
        self.conectar_loja("epic", F.EPIC_CODIGO)
        self.f.epic_volta = 99  # o refresh guardado não vale mais
        S.loja_sinc("epic")
        e = self.loja("epic")
        self.assertEqual((e["conectada"], e["conta"], e["erro"]), (False, "AnaJoga", "A sessão da Epic acabou. Entre de novo."))

    def test_a_gog(self):
        st, r = self.conectar_loja("gog", f"https://embed.gog.com/on_login_success?origin=client&code={F.GOG_CODIGO}")
        self.assertEqual(st, 200, r)
        g = self.loja("gog")
        self.assertEqual((g["conectada"], g["conta"], g["jogos"]), (True, "ana_gog", 2))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(sorted(por), ["Ilha dos Ventos", "Ventos de Sal"], "sem o DLC e sem o que saiu do catálogo")
        self.assertEqual((por["Ventos de Sal"]["min"], por["Ventos de Sal"]["ult"]), (125, "2026-11-02"))
        self.assertEqual(por["Ilha dos Ventos"]["min"], None, "sem as sessões do Galaxy")
        S.loja_sinc("gog")
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["gog"]["renovar"], "gog-renovar-4", "a GOG dá um refresh novo a cada volta")

    def test_a_gog_com_o_endereco_errado(self):
        self.ajustar(loja_gog=True)
        casos = (("https://exemplo.com/x", "on_login_success"), ("https://embed.gog.com/on_login_success?origin=client", "não tem o código"),
                 ("https://embed.gog.com/on_login_success?origin=client&code=velho", "não vale mais"))
        for codigo, msg in casos:
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "gog", "campos": {"codigo": codigo}})
            self.assertEqual(st, 400, codigo)
            self.assertIn(msg, r["erro"])

    def test_tres_lojas_um_jogo_so(self):
        self.conectar()
        self.conectar_loja("epic", F.EPIC_CODIGO)
        self.conectar_loja("gog", F.GOG_CODIGO)
        b = self.pedir("GET", "/api/biblioteca")[1]
        por = {j["nome"]: j for j in b["jogos"]}
        self.assertEqual(por["Coral Runner"]["lojas"], ["steam", "epic"])
        self.assertEqual(por["Coral Runner"]["min"], 95 + 180, "as horas somadas")
        self.assertEqual(por["Ventos de Sal"]["lojas"], ["steam", "gog"])
        self.ajustar(precos=True)
        self.assertNotIn("Ilha dos Ventos", [a["nome"] for a in S.precos_alvos(S.ler())], "já tem na GOG: sem preço")
        txt = self.ferramenta("biblioteca", {"loja": "gog"})
        self.assertIn("Ventos de Sal", txt)
        self.assertNotIn("Coral Runner", txt)
        self.ajustar(loja_epic=False)
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(por["Coral Runner"]["lojas"], ["steam"], "a Epic desligada sai da Biblioteca")

    def test_a_epic_e_a_gog_que_nao_respondem_ou_mudaram(self):
        self.ajustar(loja_epic=True, loja_gog=True)
        for loja, como, msg in (("epic", 503, "A Epic não respondeu"), ("epic", "mudou", "A Epic mudou o acesso"),
                                ("gog", 503, "A GOG não respondeu"), ("gog", "mudou", "A GOG mudou o acesso")):
            self.f.falha.clear()
            self.f.mudou.clear()
            if como == "mudou":
                self.f.mudou.add(loja)
            else:
                self.f.falha[loja] = como
            codigo = F.EPIC_CODIGO if loja == "epic" else F.GOG_CODIGO
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": loja, "campos": {"codigo": codigo}})
            self.assertEqual(st, 400, (loja, como))
            self.assertIn(msg, r["erro"])

    def test_um_pedaco_da_loja_que_falha(self):
        """A biblioteca da Epic que mudou, os nomes e as horas da GOG que não respondem: o aviso só naquela loja."""
        self.conectar_loja("epic", F.EPIC_CODIGO)
        self.conectar_loja("gog", F.GOG_CODIGO)
        self.f.mudou_host.add("library-service.live.use1a.on.epicgames.com")
        S.loja_sinc("epic")
        self.assertEqual(self.loja("epic")["erro"], "A Epic mudou o acesso. O resto continua funcionando.")
        self.f.falha_host["gameplay.gog.com"] = 503
        S.loja_sinc("gog")
        self.assertEqual(self.loja("gog")["erro"], "A GOG não respondeu. Tente mais tarde.")
        self.assertTrue(self.loja("gog")["conectada"], "o refresh novo ficou guardado mesmo com o erro")
        S._gravar_json(S.BIB_ARQ, dict(S.bib_ler(), lojas={}))  # sem os nomes guardados
        self.f.falha_host = {"api.gog.com": 503}
        S.loja_sinc("gog")
        self.assertEqual(self.loja("gog")["erro"], "A GOG não respondeu. Tente mais tarde.")
        self.f.falha_host = {}
        self.f.mudou_host.add("embed.gog.com")
        S.loja_sinc("gog")
        self.assertEqual(self.loja("gog")["erro"], "A GOG mudou o acesso. O resto continua funcionando.")
        self.assertEqual(self.loja("steam")["erro"], "")

    def test_a_loja_que_mudou_so_nela(self):
        self.conectar()
        self.conectar_loja("gog", F.GOG_CODIGO)
        self.f.mudou.add("gog")
        S.loja_sinc("gog")
        S.loja_sinc("steam")
        self.assertEqual(self.loja("gog")["erro"], "A GOG mudou o acesso. O resto continua funcionando.")
        self.assertEqual(self.loja("steam")["erro"], "")


class TestXboxAmazon(Base):
    """0.56.0: o Xbox e a Amazon Games, pelo endereço do fim (a pessoa entra no site da loja; a senha nunca passa por aqui)."""

    def sessao_salva(self, loja):
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            return json.load(f).get(loja) or {}

    def test_o_xbox(self):
        self.ajustar(loja_xbox=True)
        u = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "xbox"})[1]["url"]
        self.assertTrue(u.startswith("https://login.live.com/oauth20_authorize.srf?client_id="))
        self.assertIn("oauth20_desktop.srf", u)
        st, r = self.conectar_loja("xbox", f"https://login.live.com/oauth20_desktop.srf?code={F.XBOX_CODIGO}&lc=1046")
        self.assertEqual(st, 200, r)
        x = self.loja("xbox")
        self.assertEqual((x["conectada"], x["conta"], x["jogos"], x["erro"]), (True, "AnaJogaXbox", 2, ""))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(sorted(por), ["Coral Runner", "Lago Sereno"], "sem os apps")
        c = por["Coral Runner"]
        self.assertEqual((c["lojas"], c["min"], c["ult"], c["conq"]), (["xbox"], 300, "2026-11-10", [12, 40]))
        self.assertEqual((por["Lago Sereno"]["min"], por["Lago Sereno"]["conq"]), (None, None))
        s = self.sessao_salva("xbox")
        self.assertEqual(s["renovar"], "xbox-renovar-3", "a sessão renovada na primeira leitura")
        self.assertNotIn("acesso", s, "o token curto não fica guardado")
        self.assertNotIn(F.XBOX_CODIGO, json.dumps(self.sessao_salva("xbox")) + "\n".join(self.logs))
        self.f.mudou.add("xbox")
        S.loja_sinc("xbox")
        self.assertEqual(self.loja("xbox")["erro"], "O Xbox mudou o acesso. O resto continua funcionando.")
        self.assertEqual(self.loja("xbox")["jogos"], 2, "os jogos lidos ficam")

    def test_o_xbox_com_o_endereco_errado_ou_sem_perfil(self):
        self.ajustar(loja_xbox=True)
        casos = (("https://exemplo.invalid/x", "oauth20_desktop"), ("https://login.live.com/oauth20_desktop.srf?lc=1046", "não tem o código"),
                 ("https://login.live.com/oauth20_desktop.srf?code=M.velho0000000000", "não vale mais"))
        for codigo, msg in casos:
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "xbox", "campos": {"codigo": codigo}})
            self.assertEqual(st, 400, codigo)
            self.assertIn(msg, r["erro"])
        self.f.xbox_sem_perfil = True
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "xbox", "campos": {"codigo": F.XBOX_CODIGO}})
        self.assertEqual((st, r["erro"]), (400, "Essa conta da Microsoft não tem um perfil do Xbox que dê para ler."))

    def test_a_sessao_do_xbox_que_acabou(self):
        self.conectar_loja("xbox", F.XBOX_CODIGO)
        self.f.xbox_volta = 99
        S.loja_sinc("xbox")
        x = self.loja("xbox")
        self.assertEqual((x["conectada"], x["conta"], x["erro"]), (False, "AnaJogaXbox", "A sessão do Xbox acabou. Entre de novo."))

    def test_os_minutos_que_o_xbox_nao_deu(self):
        self.f.falha_host = {"userstats.xboxlive.com": 403}
        self.conectar_loja("xbox", F.XBOX_CODIGO)
        x = self.loja("xbox")
        self.assertEqual((x["conectada"], x["jogos"], x["erro"]), (True, 2, ""))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertIsNone(por["Coral Runner"]["min"])

    def test_cada_pedaco_do_xbox_e_da_amazon_que_falha(self):
        """Cada pedido do Xbox e da Amazon que não responde ou mudou: o aviso certo, só naquela loja."""
        self.ajustar(loja_xbox=True, loja_amazon=True)
        conectar = lambda loja, codigo: self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": loja, "campos": {"codigo": codigo}})  # noqa: E731
        casos = (("falha", "login.live.com", 503, "O Xbox não respondeu"), ("mudou", "login.live.com", 0, "O Xbox mudou o acesso"),
                 ("mudou", "user.auth.xboxlive.com", 0, "O Xbox mudou o acesso"), ("falha", "xsts.auth.xboxlive.com", 503, "O Xbox não respondeu"),
                 ("mudou", "xsts.auth.xboxlive.com", 0, "O Xbox mudou o acesso"))
        for tipo, host, st, msg in casos:
            self.f.falha_host, self.f.mudou_host = ({host: st}, set()) if tipo == "falha" else ({}, {host})
            st, r = conectar("xbox", F.XBOX_CODIGO)
            self.assertEqual(st, 400, host)
            self.assertIn(msg, r["erro"], host)
        self.f.falha_host, self.f.mudou_host = {}, set()
        self.conectar_loja("xbox", F.XBOX_CODIGO)
        for tipo, host, msg in (("mudou", "titlehub.xboxlive.com", "O Xbox mudou o acesso"), ("falha", "userstats.xboxlive.com", "O Xbox não respondeu")):
            self.f.falha_host, self.f.mudou_host = ({host: 503}, set()) if tipo == "falha" else ({}, {host})
            S.loja_sinc("xbox")
            self.assertIn(msg, self.loja("xbox")["erro"], host)
            self.assertTrue(self.loja("xbox")["conectada"], "a sessão renovada fica")
        self.f.falha_host, self.f.mudou_host = {}, set()
        self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "amazon"})
        fim = f"https://www.amazon.com/?openid.oa2.authorization_code={F.AMAZON_CODIGO}"
        for tipo, msg in (("falha", "A Amazon não respondeu"), ("mudou", "A Amazon mudou o acesso")):
            self.f.falha_host, self.f.mudou_host = ({"api.amazon.com": 503}, set()) if tipo == "falha" else ({}, {"api.amazon.com"})
            st, r = conectar("amazon", fim)
            self.assertEqual(st, 400)
            self.assertIn(msg, r["erro"])
        self.f.falha_host, self.f.mudou_host = {}, set()
        self.conectar_loja("amazon", fim)
        for host in ("api.amazon.com", "gaming.amazon.com"):
            self.f.mudou_host = {host}
            S.loja_sinc("amazon")
            self.assertEqual(self.loja("amazon")["erro"], "A Amazon mudou o acesso. O resto continua funcionando.", host)
        self.assertEqual(self.loja("xbox")["jogos"], 2, "o Xbox não mudou")

    def test_a_amazon(self):
        self.ajustar(loja_amazon=True)
        u = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "amazon"})[1]["url"]
        self.assertTrue(u.startswith("https://www.amazon.com/ap/signin?"))
        q = parse_qs(urlparse(u).query)
        pend = self.sessao_salva("amazon")["pendente"]
        self.assertRegex(pend["serial"], r"^[0-9A-F]{32}$", "um aparelho ao acaso deste app")
        self.assertEqual(q["openid.oa2.client_id"], ["device:" + (pend["serial"] + "#A2UMVHOX7UP4V7").encode().hex()])
        desafio = base64.urlsafe_b64encode(hashlib.sha256(pend["verificador"].encode()).digest()).decode().rstrip("=")
        self.assertEqual(q["openid.oa2.code_challenge"], [desafio], "o PKCE")
        self.assertNotIn("amazon", [x["id"] for x in self.pedir("GET", "/api/lojas")[1]["lojas"] if x["conectada"]])
        st, r = self.conectar_loja("amazon", f"https://www.amazon.com/?openid.assoc_handle=amzn_sonic_games_launcher&openid.oa2.authorization_code={F.AMAZON_CODIGO}")
        self.assertEqual(st, 200, r)
        reg = self.f.amazon_registro
        self.assertEqual((reg["registration_data"]["device_serial"], reg["auth_data"]["code_verifier"]), (pend["serial"], pend["verificador"]))
        a = self.loja("amazon")
        self.assertEqual((a["conectada"], a["conta"], a["jogos"]), (True, "Ana", 2))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(sorted(por), ["Torre do Relógio 3", "Ventos de Sal"], "sem o que não tem nome, um de cada")
        self.assertIsNone(por["Ventos de Sal"]["min"], "a Amazon não dá as horas")
        s = self.sessao_salva("amazon")
        self.assertNotIn("pendente", s)
        self.assertEqual(s["serial"], pend["serial"])
        u2 = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "amazon"})[1]["url"]
        self.assertNotEqual(parse_qs(urlparse(u2).query)["openid.oa2.client_id"], q["openid.oa2.client_id"])

    def test_a_amazon_sem_entrar_e_o_codigo_velho(self):
        self.ajustar(loja_amazon=True)
        fim = f"https://www.amazon.com/?openid.oa2.authorization_code={F.AMAZON_CODIGO}"
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "amazon", "campos": {"codigo": fim}})
        self.assertEqual(st, 400)
        self.assertIn("Toque em Entrar na Amazon", r["erro"])
        self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "amazon"})
        for codigo, msg in (("https://www.amazon.com/", "openid.oa2.authorization_code"),
                            ("https://www.amazon.com/?openid.oa2.authorization_code=velho", "não vale mais")):
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "amazon", "campos": {"codigo": codigo}})
            self.assertEqual(st, 400, codigo)
            self.assertIn(msg, r["erro"])

    def test_a_sessao_da_amazon_que_acabou(self):
        self.ajustar(loja_amazon=True)
        self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "amazon"})
        self.conectar_loja("amazon", f"https://www.amazon.com/?openid.oa2.authorization_code={F.AMAZON_CODIGO}")
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            ss = json.load(f)
        ss["amazon"]["renovar"] = "outro"
        S._gravar_json(S.LOJAS_ARQ, ss)
        S.loja_sinc("amazon")
        a = self.loja("amazon")
        self.assertEqual((a["conectada"], a["erro"]), (False, "A sessão da Amazon Games acabou. Entre de novo."))


class TestEaUbisoft(Base):
    """0.57.0: a EA (o texto do acesso, que vale poucas horas) e a Ubisoft (o e-mail e a senha só neste pedido; fica só o
    «lembrar de mim»)."""

    def sessao_salva(self, loja):
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            return json.load(f).get(loja) or {}

    def test_a_ea(self):
        self.ajustar(loja_ea=True)
        u = self.pedir("POST", "/api/lojas", {"acao": "entrar", "loja": "ea"})[1]["url"]
        self.assertTrue(u.startswith("https://accounts.ea.com/connect/auth?client_id=ORIGIN_JS_SDK&response_type=token"))
        st, r = self.conectar_loja("ea", '{"access_token":"%s","token_type":"Bearer","expires_in":"14399"}' % F.EA_TOKEN)
        self.assertEqual(st, 200, r)
        e = self.loja("ea")
        self.assertEqual((e["conectada"], e["conta"], e["jogos"], e["fim"]), (True, "AnaEA", 2, "••••" + F.EA_TOKEN[-4:]))
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(sorted(por), ["Farol Distante", "Rio de Pedra"], "pelo nome do jogo base; sem o que não tem número")
        self.assertEqual((por["Rio de Pedra"]["min"], por["Rio de Pedra"]["ult"], por["Farol Distante"]["min"]), (120, "2026-10-05", None))
        self.assertNotIn(F.EA_TOKEN, json.dumps(self.pedir("GET", "/api/lojas")[1]) + "\n".join(self.logs))

    def test_o_acesso_da_ea_que_passou_nao_chama_a_ea(self):
        self.conectar_loja("ea", F.EA_TOKEN)
        agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.assertGreater(self.sessao_salva("ea")["vale_ate"], agora, "vale umas horas")
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            todas = json.load(f)
        todas["ea"]["vale_ate"] = "2000-01-01T00:00:00Z"
        S._gravar_json(S.LOJAS_ARQ, todas)
        n = len(self.f.chamadas)
        S.loja_sinc("ea")
        self.assertEqual(len(self.f.chamadas), n, "passou o prazo: nem chama")
        e = self.loja("ea")
        self.assertEqual((e["conectada"], e["jogos"]), (False, 2), "os jogos lidos ficam")
        self.assertIn("vale poucas horas", e["erro"])
        self.assertNotIn("acesso", self.sessao_salva("ea"), "o acesso vencido é esquecido")

    def test_a_ea_com_o_texto_errado_ou_sem_entrar(self):
        self.ajustar(loja_ea=True)
        casos = (('{"error":"login_required"}', "Entre primeiro no site da EA"), ("nada", "access_token"),
                 ('{"access_token":"%s"}' % ("x" * 30), "não vale mais"))
        for codigo, msg in casos:
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "ea", "campos": {"codigo": codigo}})
            self.assertEqual(st, 400, codigo)
            self.assertIn(msg, r["erro"])

    def test_a_ea_que_mudou(self):
        self.conectar_loja("ea", F.EA_TOKEN)
        self.f.mudou.add("ea")
        S.loja_sinc("ea")
        self.assertEqual(self.loja("ea")["erro"], "A EA mudou o acesso. O resto continua funcionando.")

    def test_a_ubisoft_sem_2_etapas(self):
        st, r = self.conectar_loja("ubisoft", "", email=F.UBI_EMAIL, senha=F.UBI_SENHA)
        self.assertEqual(st, 200, r)
        u = self.loja("ubisoft")
        self.assertEqual((u["conectada"], u["conta"], u["jogos"]), (True, "AnaUbi", 2))
        guardado = self.arquivo(S.LOJAS_ARQ) + self.arquivo(S.BIB_ARQ)
        for segredo in (F.UBI_SENHA, F.UBI_EMAIL, "ubi-ticket"):
            self.assertNotIn(segredo, guardado + "\n".join(self.logs) + json.dumps(self.pedir("GET", "/api/lojas")[1]))
        self.assertEqual(self.sessao_salva("ubisoft")["renovar"], "ubi-lembrar-1", "só o lembrar de mim")
        self.assertFalse(any("ubi_2fa" in x or "Basic" in x for x in self.logs))

    def test_a_ubisoft_com_2_etapas(self):
        self.f.ubi_2fa = True
        self.ajustar(loja_ubisoft=True)
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "ubisoft", "campos": {"email": F.UBI_EMAIL, "senha": F.UBI_SENHA}})
        self.assertEqual(st, 400)
        self.assertIn("código de 2 etapas", r["erro"])
        self.assertEqual(self.sessao_salva("ubisoft")["pendente"], {"t2fa": "t2fa-1"})
        self.assertNotIn(F.UBI_SENHA, self.arquivo(S.LOJAS_ARQ))
        st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "ubisoft", "campos": {"codigo2": "654321"}})
        self.assertEqual(st, 400)
        self.assertIn("O código não confere", r["erro"])
        st, r = self.conectar_loja("ubisoft", "", codigo2="123 456")
        self.assertEqual(st, 200, r)
        self.assertEqual(self.loja("ubisoft")["conectada"], True)
        self.assertNotIn("pendente", self.sessao_salva("ubisoft"))

    def test_a_ubisoft_com_a_senha_errada_e_o_lembrar_que_acabou(self):
        self.ajustar(loja_ubisoft=True)
        for campos, msg in (({"email": "nao-e-email", "senha": "x"}, "Ponha o e-mail e a senha"),
                            ({"email": F.UBI_EMAIL, "senha": "errada"}, "não aceitou o e-mail e a senha")):
            st, r = self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": "ubisoft", "campos": campos})
            self.assertEqual(st, 400)
            self.assertIn(msg, r["erro"])
        self.conectar_loja("ubisoft", "", email=F.UBI_EMAIL, senha=F.UBI_SENHA)
        with open(S.LOJAS_ARQ, encoding="utf-8") as f:
            todas = json.load(f)
        todas["ubisoft"]["renovar"] = "outro"
        S._gravar_json(S.LOJAS_ARQ, todas)
        S.loja_sinc("ubisoft")
        u = self.loja("ubisoft")
        self.assertEqual((u["conectada"], u["erro"]), (False, "A sessão da Ubisoft acabou. Entre de novo."))

    def test_quatro_lojas_um_jogo_so(self):
        """O mesmo jogo em várias lojas vira um, com as lojas na ordem da tela."""
        self.conectar()
        self.conectar_loja("epic", F.EPIC_CODIGO)
        self.conectar_loja("xbox", F.XBOX_CODIGO)
        self.conectar_loja("ubisoft", "", email=F.UBI_EMAIL, senha=F.UBI_SENHA)
        por = {j["nome"]: j for j in self.pedir("GET", "/api/biblioteca")[1]["jogos"]}
        self.assertEqual(por["Coral Runner"]["lojas"], ["steam", "epic", "xbox", "ubisoft"])
        txt = self.ferramenta("biblioteca", {"loja": "ubisoft"})
        self.assertIn("Cidade de Vidro", txt)

    def test_cada_pedaco_da_ea_e_da_ubisoft_que_falha(self):
        self.ajustar(loja_ea=True, loja_ubisoft=True)
        conectar = lambda loja, **c: self.pedir("POST", "/api/lojas", {"acao": "conectar", "loja": loja, "campos": c})  # noqa: E731
        self.f.falha["ea"] = 503
        self.assertIn("A EA não respondeu", conectar("ea", codigo=F.EA_TOKEN)[1]["erro"])
        self.f.falha = {"ubisoft": 503}
        self.assertIn("A Ubisoft não respondeu", conectar("ubisoft", email=F.UBI_EMAIL, senha=F.UBI_SENHA)[1]["erro"])
        self.f.falha = {}
        self.f.mudou.add("ubisoft")
        self.assertIn("A Ubisoft mudou o acesso", conectar("ubisoft", email=F.UBI_EMAIL, senha=F.UBI_SENHA)[1]["erro"])
        self.f.mudou.clear()
        self.f.ubi_2fa = True
        conectar("ubisoft", email=F.UBI_EMAIL, senha=F.UBI_SENHA)
        self.f.falha = {"ubisoft": 503}
        self.assertIn("A Ubisoft não respondeu", conectar("ubisoft", codigo2=F.UBI_CODIGO)[1]["erro"])
        self.f.falha = {}
        self.assertEqual(conectar("ubisoft", codigo2=F.UBI_CODIGO)[0], 200, "o bilhete das 2 etapas ficou para tentar de novo")
        self.esperar()
        self.f.ubi_jogos_mudou = True
        S.loja_sinc("ubisoft")
        u = self.loja("ubisoft")
        self.assertEqual((u["erro"], u["conectada"]), ("A Ubisoft mudou o acesso. O resto continua funcionando.", True))
        # a EA: as horas que mudaram ficam sem (os jogos valem); sem resposta, a volta falha; a lista em outro formato
        self.f.ea_horas = "mudou"
        self.conectar_loja("ea", F.EA_TOKEN)
        self.assertEqual((self.loja("ea")["jogos"], self.loja("ea")["erro"]), (2, ""))
        self.f.ea_horas = 503
        S.loja_sinc("ea")
        self.assertIn("A EA não respondeu", self.loja("ea")["erro"])
        self.f.ea_horas = None
        with mock.patch.dict(F.EA_PAGINAS, {None: "outra coisa"}):
            S.loja_sinc("ea")
        self.assertEqual(self.loja("ea")["erro"], "A EA mudou o acesso. O resto continua funcionando.")


if __name__ == "__main__":
    unittest.main()
