"""0.52.0, o servidor: as Novidades dos jogos (o dono, com o print da ficha de um jogo: «Criar opção para novidades para que
a IA veja as novidades do jogo, ter uma aba de pesquisas com ia… igual o pesquisar por ia do inventaria»; «E na tela de
config poder definir a cada x tempo receber alerta as novidades e quem recebe»). A IA de mentira (ha_post) devolve
novidades inventadas de jogos inventados (Torre do Relógio, Ilha dos Ventos); as pessoas são Ana e Beto."""
import json
import os
import unittest
from datetime import datetime, timedelta
from unittest import mock

from tests import apoio
from tests.apoio import S

NV, IA = S.NV, S.IA
HOJE = datetime(2026, 11, 24, 10, 0)


def resposta(*itens, jogo="Torre do Relógio"):
    return {"jogo": jogo, "novidades": [dict({"resumo": "Um resumo curto.", "fonte_url": f"https://exemplo.com/{i}"}, **x) for i, x in enumerate(itens)]}


class Base(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        S.NOV_JOB.update(ativo=False, feitos=0, total=0, com=0, erro="", fim="")
        S.AVISOS.enviados.clear()
        self.torre = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "quero"}, "person.ana")["titulo"]["id"]
        self.ilha = S.adicionar({"tipo": "jogo", "igdb": 705, "situacao": "visto"}, "person.beto")["titulo"]["id"]
        self.pedidos = []

    def pedir(self, metodo, rota, corpo=None, cab=None):
        return apoio.pedir(self.base, metodo, rota, corpo, cab)

    def ligar(self, **mais):
        st, r = self.pedir("POST", "/api/ajustes", dict({"novidades": True}, **mais))
        self.assertEqual(st, 200, r)
        return r["ajustes"]

    def ia(self, *respostas):
        """A IA de verdade (pelo Home Assistant de mentira), com estas respostas em ordem."""
        fila = list(respostas)

        def post(caminho, payload, timeout=180):
            self.pedidos.append((caminho, payload))
            r = fila.pop(0)
            if isinstance(r, Exception):
                raise r
            return {"service_response": {"data": r}}
        for p in (mock.patch.object(S, "IA_MOCK", False), mock.patch.object(S, "ha_post", side_effect=post)):
            p.start()
            self.addCleanup(p.stop)


class TestDesligado(Base):
    def test_desligado_de_inicio_nada_aparece_e_nada_chama_a_ia(self):
        aj = self.pedir("GET", "/api/estado")[1]["ajustes"]
        self.assertEqual((aj["novidades"], aj["nov_cada"], aj["nov_hora"], aj["nov_aviso"], aj["nov_para"], aj["nov_grandes"]), (False, 7, "10:00", False, [], True))
        self.ia()  # nenhuma resposta: um pedido à IA quebraria o teste
        for metodo, rota, corpo in (("GET", "/api/novidades", None), ("GET", "/api/novidades/pessoas", None),
                                    ("POST", "/api/novidades", {"acao": "buscar", "id": self.torre}),
                                    ("POST", "/api/novidades", {"acao": "conferir"})):
            st, r = self.pedir(metodo, rota, corpo)
            self.assertEqual(st, 409, (rota, r))
            self.assertIn("Novidades dos jogos estão desligadas", r["erro"])
        self.assertNotIn("novidades", [f["nome"] for f in self.pedir("GET", "/api/integracao/ferramentas", cab=self.correria())[1]["ferramentas"]])
        self.assertFalse(S.recursos(S.ler())["novidades"])
        self.assertFalse(S.nov_volta(HOJE + timedelta(days=30)), "a conferência sozinha não roda")
        self.assertEqual(self.pedidos, [])
        self.assertFalse(os.path.exists(S.NOV_ARQ))

    def correria(self):
        self.pedir("POST", "/api/ajustes", {"correria": True})
        return {"Authorization": "Bearer " + S.CORRERIA.chave()}

    def test_sem_a_ia_ou_sem_os_jogos_fica_desligado(self):
        self.ligar()
        self.assertTrue(S.recursos(S.ler())["novidades"])
        self.pedir("POST", "/api/ajustes", {"ia": False})
        st, r = self.pedir("GET", "/api/novidades")
        self.assertEqual(st, 409)
        self.assertIn("IA está desligada", r["erro"])
        self.assertFalse(S.recursos(S.ler())["novidades"])
        self.pedir("POST", "/api/ajustes", {"ia": True, "tipos": {"jogo": False}})
        self.assertEqual(self.pedir("GET", "/api/novidades")[0], 409)
        self.assertFalse(S.recursos(S.ler())["novidades"])
        st, r = self.pedir("POST", "/api/integracao/ferramentas", {"nome": "novidades", "argumentos": {}}, cab=self.correria())
        self.assertEqual(st, 400)
        self.assertIn("Novidades dos jogos", r["erro"])


class TestBuscar(Base):
    def test_a_ia_acha_confere_e_guarda(self):
        self.ligar()
        self.ia(json.dumps(resposta(
            {"tipo": "temporada", "titulo": "Temporada 4 com mapa novo", "data": "2026-11-20"},
            {"tipo": "expansao", "titulo": "Expansão anunciada", "data": ""},
            {"tipo": "patch", "titulo": "Correção do online", "data": "2026-13-40"},  # tipo e data inventados: outro, sem data
            {"tipo": "atualizacao", "titulo": "Atualização velha", "data": "2024-01-10"},  # de anos atrás: fora
            {"tipo": "evento", "titulo": "Sem fonte", "fonte_url": "nao é endereço"},  # sem fonte: fora
            {"tipo": "evento", "titulo": "Evento de inverno", "data": "2026-12"},
            {"tipo": "evento", "titulo": "Mais um", "data": "2026-10-01"})))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre})
        self.assertEqual(st, 200, r)
        g = next(j for j in r["jogos"] if j["id"] == self.torre)["res"]
        self.assertEqual([(n["tipo"], n["titulo"], n["data"]) for n in g["novidades"]],
                         [("evento", "Evento de inverno", "2026-12"), ("temporada", "Temporada 4 com mapa novo", "2026-11-20"),
                          ("evento", "Mais um", "2026-10-01"), ("expansao", "Expansão anunciada", "")], "as 4 mais novas, sem data no fim")
        self.assertTrue(all(n["nova"] and n["site"] == "exemplo.com" and n["fonte_url"].startswith("https://") for n in g["novidades"]))
        self.assertEqual(g["at"], apoio.HOJE)
        caminho, p = self.pedidos[0]
        self.assertEqual(caminho, "/services/ai_task/generate_data?return_response")
        self.assertIn("Jogo: Torre do Relógio (2021)", p["instructions"])
        self.assertIn("Use a busca na web agora", p["instructions"])
        self.assertIn("Hoje é 2026-11-24.", p["instructions"])
        self.assertTrue(p["instructions"].startswith(S.IA_SO_MATERIAL), "a guarda na frente")
        u = self.pedir("GET", "/api/uso")[1]
        self.assertEqual(u["hoje"]["tipos"], {"novidades": 1}, "contada no Uso da IA")
        # guardado em /data, 600, gravado de uma vez
        self.assertTrue(os.path.exists(S.NOV_ARQ))
        if os.name != "nt":
            self.assertEqual(os.stat(S.NOV_ARQ).st_mode & 0o777, 0o600)
        self.assertEqual(S.nov_ler()["jogos"][self.torre]["nome"], "Torre do Relógio")

    def test_a_ia_de_pesquisar_e_sem_busca_na_web(self):
        self.ligar()
        self.pedir("POST", "/api/ajustes", {"ia_pesquisa": "ai_task.busca"})
        self.ia('{"erro": "sem_busca"}', "não é json nenhum")
        st, r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre})
        self.assertEqual(st, 502)
        self.assertIn("sem usar a busca na web", r["erro"])
        self.assertEqual(self.pedidos[0][1]["entity_id"], "ai_task.busca", "a IA de pesquisar na internet")
        st, r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre})
        self.assertEqual(st, 200, "texto sem JSON: nada achado")
        self.assertEqual(next(j for j in r["jogos"] if j["id"] == self.torre)["res"]["novidades"], [])

    def test_novo_desde_a_ultima_olhada_e_o_cache(self):
        self.ligar()
        a = {"tipo": "temporada", "titulo": "Temporada 4 com mapa novo", "data": "2026-11-20"}
        b = {"tipo": "atualizacao", "titulo": "Atualização 4.1", "data": "2026-11-23"}
        self.ia(json.dumps(resposta(a)), json.dumps(resposta(dict(a, titulo="Temporada 4 com mapa novo!"), b)))
        self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre})
        st, r = self.pedir("POST", "/api/novidades", {"acao": "visto", "id": self.torre})
        self.assertEqual(st, 200)
        self.assertNotIn("nova", next(j for j in r["jogos"] if j["id"] == self.torre)["res"]["novidades"][0], "abriu: deixa de ser nova")
        # buscar de novo (sem forcar, há menos de 3 dias): o guardado, sem a IA
        r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre, "forcar": False})[1]
        self.assertEqual(len(self.pedidos), 1, "o guardado: sem chamar a IA")
        # forçado (o Buscar de novo): a mesma temporada, escrita de outro jeito, não é nova; a atualização é
        r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre, "forcar": True})[1]
        g = next(j for j in r["jogos"] if j["id"] == self.torre)["res"]
        self.assertEqual([(n["titulo"], n.get("nova", False)) for n in g["novidades"]], [("Atualização 4.1", True), ("Temporada 4 com mapa novo!", False)])
        self.assertEqual(g["novas_agora"], 1)
        self.assertEqual(g["novidades"][1]["desde"], apoio.HOJE, "desde quando aparece")

    def test_078_as_de_antes_voltam_a_contar_uma_vez(self):
        """0.78.0: até a 0.77, abrir a ficha dava as novidades como lidas também com a seção fechada. No arquivo de antes (versao
        1), as achadas nos últimos 30 dias voltam a contar como por ler; lidas ou conferidas de novo, o arquivo já é o novo."""
        dia = lambda n: (S.nov_agora() - timedelta(days=n)).isoformat(timespec="seconds")  # noqa: E731
        ns = [{"tipo": "evento", "titulo": f"Evento inventado {n}", "desde": dia(n)} for n in (2, 29, 31)] + [{"tipo": "evento", "titulo": "Sem data"}, "torta"]
        S._gravar(S.NOV_ARQ, json.dumps({"versao": 1, "acompanhar": {}, "jogos": {self.torre: {"at": dia(2), "novidades": ns}, "vazio": None}}), 0o600)
        novas = lambda: [n["titulo"] for n in S.nov_ler()["jogos"][self.torre]["novidades"] if isinstance(n, dict) and n.get("nova")]  # noqa: E731
        self.assertEqual(novas(), ["Evento inventado 2", "Evento inventado 29"])
        d = S.nov_ler()
        d["jogos"][self.torre]["novidades"].pop()
        S.NV.visto(d["jogos"][self.torre])
        S.nov_gravar(d)
        self.assertEqual((novas(), S.nov_ler()["versao"]), ([], 2), "depois de lidas, não voltam")

    def test_acompanhar_e_deixar_de_fora(self):
        self.ligar()
        r = self.pedir("GET", "/api/novidades")[1]
        jogos = {j["id"]: j["acompanhado"] for j in r["jogos"]}
        self.assertEqual(jogos, {self.torre: True, self.ilha: False}, "em Quero jogar, sim; jogado, só pedindo")
        r = self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.ilha, "sim": True})[1]
        self.assertTrue(next(j for j in r["jogos"] if j["id"] == self.ilha)["acompanhado"])
        r = self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.torre, "sim": False})[1]
        j = next(j for j in r["jogos"] if j["id"] == self.torre)
        self.assertEqual((j["acompanhado"], j["escolha"]), (False, False))
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.torre, "sim": "x"})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": "t00000000", "sim": True})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "nada", "id": self.torre})[0], 400)
        # sem guardar o que foi concluído, o jogado some (também das novidades), mesmo acompanhado
        self.pedir("POST", "/api/ajustes", {"historico": False})
        r = self.pedir("GET", "/api/novidades")[1]
        self.assertEqual([j["id"] for j in r["jogos"]], [self.torre])
        self.assertEqual(S.nov_jogos(S.ler()), [])
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.ilha})[0], 400)


class TestParaLer(Base):
    """0.75.0 (o dono, do número vermelho do Agora: "tudo que eu preciso tomar alguma ação"; "tem que mostrar no agora também as
    novidades pendentes de leitura lá das pesquisas por IA"): as novidades que ninguém leu ainda, {id do jogo: quantas}."""
    def guardar(self, **jogos):
        S.nov_gravar({"acompanhar": {}, "jogos": {i: {"at": S.agora_iso(), "novidades": [
            dict({"tipo": "evento", "titulo": f"Novidade {k}", "fonte_url": "https://exemplo.com/n", "site": "exemplo.com"}, **({"nova": True} if nova else {}))
            for k, nova in enumerate(novas)]} for i, novas in jogos.items()}})

    def novas(self):
        r = [self.pedir("GET", "/api/" + rota)[1]["novas"] for rota in ("estado", "rev")]
        self.assertEqual(r[0], r[1], "o estado e a revisão dizem o mesmo")
        return r[0]

    def test_no_estado_na_revisao_e_na_ferramenta_agora(self):
        lida = S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"}, "")["titulo"]["id"]
        self.guardar(**{self.torre: (1, 0, 1), self.ilha: (1,), lida: (0, 0)})
        self.assertEqual(self.novas(), {}, "desligadas: nada")
        self.assertEqual(S.usar_ferramenta({"nome": "agora", "argumentos": {}})["texto"].count("para ler"), 0)
        self.ligar()
        self.assertEqual(self.novas(), {self.torre: 2}, "só as novas, e só dos acompanhados (o jogado, só pedindo)")
        self.assertEqual(self.pedir("GET", "/api/novidades")[1]["novas"], {self.torre: 2})
        agora = lambda: json.loads(S.usar_ferramenta({"nome": "agora", "argumentos": {}})["texto"])  # noqa: E731
        self.assertEqual(agora(), {"linhas": [{"texto": "Torre do Relógio", "detalhe": "2 novidades para ler", "tipo": "jogo"}], "total": 1})
        # acompanhado, o jogado entra; deixado de fora, o de Quero jogar sai
        r = self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.ilha, "sim": True})[1]
        self.assertEqual(r["novas"], {self.torre: 2, self.ilha: 1})
        self.assertEqual({(x["texto"], x["detalhe"]) for x in agora()["linhas"]}, {("Torre do Relógio", "2 novidades para ler"), ("Ilha dos Ventos", "1 novidade para ler")})
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.torre, "sim": False})[1]["novas"], {self.ilha: 1})
        # lida: sai de tudo, sem mexer na revisão dos dados
        rev = S.ler()["rev"]
        self.assertEqual(self.pedir("POST", "/api/novidades", {"acao": "visto", "id": self.ilha})[1]["novas"], {})
        self.assertEqual((self.novas(), agora(), S.ler()["rev"]), ({}, {"linhas": [], "total": 0}, rev))
        # sem a IA ou sem os jogos, nada
        self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.torre, "sim": True})
        self.assertEqual(self.novas(), {self.torre: 2})
        for corpo in ({"ia": False}, {"ia": True, "tipos": {"jogo": False}}):
            self.pedir("POST", "/api/ajustes", corpo)
            self.assertEqual(self.novas(), {}, corpo)
        # um arquivo mexido à mão não derruba a revisão
        self.pedir("POST", "/api/ajustes", {"tipos": {"jogo": True}})
        S.nov_gravar({"acompanhar": {}, "jogos": {self.torre: {"novidades": ["texto", {"nova": True}]}, self.ilha: None}})
        self.assertEqual(self.novas(), {self.torre: 1})


class TestConferir(Base):
    def esperar(self):
        for _ in range(200):
            if not S.NOV_JOB["ativo"]:
                return
            import time
            time.sleep(0.05)
        self.fail("a conferência não acabou")

    def test_conferir_todos_com_limite_e_cache(self):
        self.ligar()
        self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.ilha, "sim": True})
        self.ia(json.dumps(resposta({"tipo": "evento", "titulo": "Evento", "data": "2026-11-01"})), json.dumps(resposta()))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "conferir"})
        self.assertEqual(st, 200, r)
        self.esperar()
        r = self.pedir("GET", "/api/novidades")[1]
        self.assertEqual((r["job"]["feitos"], r["job"]["total"], r["job"]["com"]), (2, 2, 1))
        self.assertEqual((r["ultima"]["jogos"], r["ultima"]["com"]), (2, 1))
        # logo depois: todos conferidos há menos de 3 dias, nada a fazer (sem a IA)
        self.pedir("POST", "/api/novidades", {"acao": "conferir"})
        self.esperar()
        self.assertEqual(len(self.pedidos), 2)
        self.assertEqual(S.NOV_JOB["total"], 0)
        # o limite por vez: os mais antigos primeiro
        with mock.patch.object(NV, "LIMITE", 1):
            lista = NV.fila(S.nov_jogos(S.ler()), S.nov_ler()["jogos"], HOJE + timedelta(days=4))
        self.assertEqual(len(lista), 1)

    def test_068_o_todos_e_o_limpar(self):
        """0.68.0: o Todos confere de novo também os de há pouco (até o limite); o Limpar apaga as novidades achadas de todos,
        e o Acompanhar e a última conferência ficam; conferindo, o Limpar espera."""
        self.ligar()
        self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.ilha, "sim": True})
        self.ia(json.dumps(resposta({"tipo": "evento", "titulo": "Evento", "data": "2026-11-01"})), json.dumps(resposta()))
        self.pedir("POST", "/api/novidades", {"acao": "conferir"})
        self.esperar()
        self.assertEqual(len(self.pedidos), 2)
        # os dois conferidos agora: o Os que faltam não faz nada; o Todos confere os dois de novo
        self.ia(json.dumps(resposta()), json.dumps(resposta()))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "conferir", "todos": True})
        self.assertEqual(st, 200, r)
        self.esperar()
        self.assertEqual((len(self.pedidos), S.NOV_JOB["total"]), (4, 2))
        with mock.patch.object(NV, "LIMITE", 1):
            self.ia(json.dumps(resposta()))
            self.pedir("POST", "/api/novidades", {"acao": "conferir", "todos": True})
            self.esperar()
        self.assertEqual(S.NOV_JOB["total"], 1, "o Todos também até o limite")
        # o Limpar
        S.NOV_JOB["ativo"] = True
        st, r = self.pedir("POST", "/api/novidades", {"acao": "limpar"})
        self.assertEqual(st, 400)
        self.assertIn("espere terminar", r["erro"])
        S.NOV_JOB["ativo"] = False
        ultima = S.nov_ler()["ultima"]
        st, r = self.pedir("POST", "/api/novidades", {"acao": "limpar"})
        self.assertEqual(st, 200, r)
        self.assertTrue(all(j["res"] is None for j in r["jogos"]))
        dados = S.nov_ler()
        self.assertEqual((dados["jogos"], dados["acompanhar"].get(self.ilha), dados["ultima"]), ({}, True, ultima))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "outra"})
        self.assertIn("limpar", r["erro"])

    def test_a_cota_para_a_conferencia(self):
        self.ligar()
        self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.ilha, "sim": True})
        self.ia(IA.ErroIA("429 quota exceeded"))
        S.nov_conferir()
        self.assertEqual(len(self.pedidos), 1, "sem a IA agora: os outros ficam para a próxima")
        self.assertEqual(S.NOV_JOB["erro"], "A IA chegou ao limite de uso por agora. Tente de novo mais tarde.")
        self.pedidos.clear()
        self.ia(IA.ErroIA('{"code": 503, "status": "UNAVAILABLE"}'))
        S.nov_conferir()
        self.assertEqual((len(self.pedidos), S.NOV_JOB["erro"]), (1, "A IA não respondeu. Tente de novo."), "fora do ar: também para")
        self.ia(IA.ErroIA("outro erro"), json.dumps(resposta()))
        S.nov_conferir()
        self.assertEqual(S.NOV_JOB["feitos"], 2, "um erro qualquer: segue para o próximo")

    def test_conferir_ja_em_andamento(self):
        self.ligar()
        S.NOV_JOB["ativo"] = True
        st, r = self.pedir("POST", "/api/novidades", {"acao": "conferir"})
        self.assertEqual(st, 400)
        self.assertIn("Já estou conferindo", r["erro"])
        self.assertFalse(S.nov_volta(HOJE + timedelta(days=30)))


class TestSozinhoEAviso(Base):
    def test_a_hora_de_conferir_sozinho(self):
        aj = {"nov_cada": 7, "nov_hora": "10:00"}
        self.assertTrue(NV.devido(aj, {}, datetime(2026, 11, 24, 10, 0)), "nunca conferido: hoje, a partir do horário")
        self.assertFalse(NV.devido(aj, {}, datetime(2026, 11, 24, 9, 30)))
        ult = {"ultima": {"at": "2026-11-20T10:05:00"}}
        self.assertFalse(NV.devido(aj, ult, datetime(2026, 11, 26, 12, 0)))
        self.assertTrue(NV.devido(aj, ult, datetime(2026, 11, 27, 10, 0)), "7 dias depois do dia da última")
        self.assertTrue(NV.devido({"nov_cada": 1, "nov_hora": "08:30"}, ult, datetime(2026, 11, 21, 8, 30)))
        self.assertFalse(NV.devido(dict(aj, nov_cada=0), {}, datetime(2026, 11, 24, 23, 0)), "Só quando eu pedir")
        self.assertFalse(NV.devido(aj, {"tentativa": "2026-11-24T08:00:00"}, datetime(2026, 11, 24, 10, 0)), "6 horas depois de tentar")

    def test_sozinho_respeita_o_periodo_e_avisa_so_quem_recebe(self):
        self.ligar(nov_cada=3, nov_hora="09:00", nov_aviso=True, nov_para=["person.ana", "person.beto"])
        self.ia(json.dumps(resposta({"tipo": "temporada", "titulo": "Temporada 4", "data": "2026-11-20"},
                                    {"tipo": "atualizacao", "titulo": "Atualização 4.1", "data": "2026-11-21"})))
        self.assertFalse(S.nov_volta(datetime(2026, 11, 24, 8, 59)), "antes do horário")
        with mock.patch.dict(os.environ, {"ODISSEIA_HOST": "a1b2c3d4-odisseia"}):
            self.assertTrue(S.nov_volta(datetime(2026, 11, 24, 9, 0)))
        self.assertEqual(len(self.pedidos), 1)
        self.assertEqual(len(S.AVISOS.enviados), 1, "só o celular da Ana: o Beto não tem")
        alvo, titulo, msg, dados = S.AVISOS.enviados[0]
        self.assertEqual((alvo, titulo), ("mobile_app_celular_da_ana", "OdisseIA · 🎮 Novidade de jogo"))
        self.assertEqual(msg, "• Torre do Relógio: Temporada 4")
        self.assertEqual(dados["url"], "/app/a1b2c3d4_odisseia/pesquisas", "o toque abre as Pesquisas da IA")
        d = S.nov_ler()
        self.assertEqual(d["tentativa"], "2026-11-24T09:00:00")
        # o período: 3 dias depois do dia da última conferência
        self.assertFalse(S.nov_volta(datetime(2026, 11, 26, 23, 0)))
        self.assertFalse(NV.devido(S.ler()["ajustes"], dict(d, tentativa=""), datetime(2026, 11, 26, 23, 0)))
        self.assertTrue(NV.devido(S.ler()["ajustes"], dict(d, tentativa=""), datetime(2026, 11, 27, 9, 0)))

    def test_ninguem_escolhido_ou_so_as_grandes_sem_aviso(self):
        self.ligar(nov_cada=1, nov_aviso=True, nov_para=[])
        self.ia(json.dumps(resposta({"tipo": "temporada", "titulo": "Temporada 4", "data": "2026-11-20"})),
                json.dumps(resposta({"tipo": "atualizacao", "titulo": "Atualização 4.1", "data": "2026-11-21"})))
        self.assertTrue(S.nov_volta(datetime(2026, 11, 24, 10, 0)))
        self.assertEqual(S.AVISOS.enviados, [], "ninguém escolhido: confere, sem aviso")
        self.assertEqual(len(self.pedidos), 1)
        # Ana escolhida, só as grandes: uma atualização não avisa
        self.pedir("POST", "/api/ajustes", {"nov_para": ["person.ana"]})
        self.assertTrue(S.nov_volta(datetime(2026, 11, 28, 10, 0)))
        self.assertEqual(S.AVISOS.enviados, [])
        self.assertEqual(S.nov_avisar([("Torre do Relógio", [{"tipo": "atualizacao", "titulo": "Atualização 4.1"}])]), 0)
        self.pedir("POST", "/api/ajustes", {"nov_grandes": False})
        self.assertEqual(S.nov_avisar([("Torre do Relógio", [{"tipo": "atualizacao", "titulo": "Atualização 4.1"}]),
                                        ("Ilha dos Ventos", [{"tipo": "evento", "titulo": "Evento"}])]), 1)
        self.assertEqual(S.AVISOS.enviados[-1][1:3], ("OdisseIA · 🎮 Novidades em 2 jogos", "• Torre do Relógio: Atualização 4.1\n• Ilha dos Ventos: Evento"))
        self.pedir("POST", "/api/ajustes", {"nov_aviso": False})
        self.assertEqual(S.nov_avisar([("Torre do Relógio", [{"tipo": "temporada", "titulo": "T"}])]), 0, "Avisar desligado")

    def test_pessoas_e_testar_no_meu_celular(self):
        self.ligar()
        r = self.pedir("GET", "/api/novidades/pessoas")[1]
        self.assertEqual(r["pessoas"], [{"id": "person.ana", "nome": "Ana", "celular": True, "eu": True},
                                        {"id": "person.beto", "nome": "Beto", "celular": False, "eu": False}])
        st, r = self.pedir("POST", "/api/novidades", {"acao": "testar"})
        self.assertEqual((st, r["celulares"]), (200, 1))
        self.assertEqual(S.AVISOS.enviados[-1][:2], ("mobile_app_celular_da_ana", "OdisseIA · 🎮 Novidade de jogo"))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "testar"}, cab={"X-Remote-User-Id": "u-beto"})
        self.assertEqual(st, 400)
        self.assertIn("Nenhum celular ligado a você", r["erro"])
        st, r = self.pedir("POST", "/api/novidades", {"acao": "testar"}, cab={"X-Remote-User-Id": "u-outro"})
        self.assertIn("não está ligada a uma pessoa", r["erro"])

    def test_os_ajustes_conferidos(self):
        self.ligar()
        for corpo in ({"nov_cada": 366}, {"nov_cada": -1}, {"nov_cada": "3"}, {"nov_cada": True}, {"nov_hora": "10:15"}, {"nov_para": ["ana"]}, {"nov_para": "person.ana"},
                      {"nov_aviso": "sim"}, {"novidades": 1}):
            self.assertEqual(self.pedir("POST", "/api/ajustes", corpo)[0], 400, corpo)
        aj = self.ligar(nov_cada=30, nov_hora="23:30", nov_para=["person.beto", "person.beto"], nov_grandes=False)
        self.assertEqual((aj["nov_cada"], aj["nov_hora"], aj["nov_para"], aj["nov_grandes"]), (30, "23:30", ["person.beto"], False))

    def test_o_outro_qualquer_numero_de_dias(self):
        """0.75.0 (o dono: "todos esses casos deve ter uma opção 'Outros' para que a pessoa tenha a libverdade total de indicar a
        cada quantos dias ela quer fazer"): de 1 a 365 dias, no servidor também; o que não vale fica como estava."""
        for n in (1, 2, 10, 364, 365):
            self.assertEqual(self.ligar(nov_cada=n)["nov_cada"], n)
        st, r = self.pedir("POST", "/api/ajustes", {"nov_cada": 366})
        self.assertEqual((st, r["erro"]), (400, "nov_cada: de 1 a 365 dias (0: só quando pedir)."))
        self.assertEqual(S.ler()["ajustes"]["nov_cada"], 365, "fora da faixa: nada gravado")
        # o arquivo com o número da pessoa abre com ele; estragado, volta ao de início (toda semana e todo dia)
        for guardado, nov, pre in ((10, 10, 10), (0, 0, 0), (400, 7, 1), (True, 7, 1), ("10", 7, 1), (None, 7, 1)):
            aj = S.R.limpar_dados({"ajustes": {"nov_cada": guardado, "pre_cada": guardado}})["ajustes"]
            self.assertEqual((aj["nov_cada"], aj["pre_cada"]), (nov, pre), guardado)
        # a conferência sozinha conta os dias da pessoa
        aj, ult = {"nov_cada": 10, "nov_hora": "09:00"}, {"ultima": {"at": "2026-11-20T21:00:00"}}
        self.assertFalse(NV.devido(aj, ult, datetime(2026, 11, 30, 8, 59)))
        self.assertTrue(NV.devido(aj, ult, datetime(2026, 11, 30, 9, 0)), "10 dias depois do dia da última")
        self.assertEqual([NV.cada_nome(n) for n in (0, 1, 3, 7, 10, 15, 30, 365)],
                         ["Só quando eu pedir", "Todo dia", "A cada 3 dias", "Toda semana", "A cada 10 dias", "A cada 15 dias", "Todo mês", "A cada 365 dias"])

    def test_apagar_novidades_e_fase_acompanhando(self):
        # 0.67.0: apagar novidades encontradas + fase Acompanhando (antes de concluir)
        self.ligar()
        j1 = next(x["id"] for x in S.ler()["titulos"] if x["tipo"] == "jogo")
        self.ia(json.dumps(resposta({"tipo": "expansao", "titulo": "DLC Novo Horizonte", "data": "2026-11-20"})))
        st, r = self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": j1})
        self.assertEqual(st, 200)
        j = next(x for x in r["jogos"] if x["id"] == j1)
        self.assertTrue(j["res"] and j["res"]["novidades"])
        st, r2 = self.pedir("POST", "/api/novidades", {"acao": "apagar", "id": j1})
        self.assertEqual(st, 200)
        j2 = next(x for x in r2["jogos"] if x["id"] == j1)
        self.assertIsNone(j2["res"])
        # Fase Acompanhando: liga acompanhando e desliga jogando; ao concluir limpa ambos
        st, _ = self.pedir("POST", "/api/titulo", {"acao": "mudar", "id": j1, "campos": {"jogando": True}})
        self.assertEqual(st, 200)
        st, _ = self.pedir("POST", "/api/titulo", {"acao": "mudar", "id": j1, "campos": {"acompanhando": True}})
        self.assertEqual(st, 200)
        t = next(x for x in S.ler()["titulos"] if x["id"] == j1)
        self.assertTrue(S.R.acompanhando(t))
        self.assertFalse(S.R.jogando(t))
        import biblioteca as B
        self.assertEqual(B.situacao(t), "acompanhando")
        st, _ = self.pedir("POST", "/api/titulo", {"acao": "mudar", "id": j1, "campos": {"situacao": "visto"}})
        self.assertEqual(st, 200)
        t2 = next(x for x in S.ler()["titulos"] if x["id"] == j1)
        self.assertFalse(S.R.acompanhando(t2))
        self.assertFalse(S.R.jogando(t2))


class TestAvisos(unittest.TestCase):
    """O avisos.py com o Home Assistant de mentira: as pessoas e os celulares delas, e o envio."""

    def test_pessoas_celulares_e_envio(self):
        pedidos = []

        def rest(metodo, caminho, corpo=None):
            pedidos.append((metodo, caminho, corpo))
            if caminho == "/services":
                return [{"domain": "light", "services": {}}, {"domain": "notify", "services": {"mobile_app_celular_da_ana": {}, "alexa": {}}}]
            if caminho == "/states":
                return [{"entity_id": "person.ana", "attributes": {"friendly_name": "Ana", "user_id": "u1", "device_trackers": ["device_tracker.celular_da_ana", "device_tracker.roteador"]}},
                        {"entity_id": "person.beto", "attributes": {"device_trackers": "nenhum"}}, {"entity_id": "sun.sun"}]
            if caminho.endswith("quebrado"):
                raise OSError("fora do ar")
            return None
        av = S.avisos.Avisos(rest, lambda *a: None)
        ps = av.pessoas()
        self.assertEqual([(p["id"], p["nome"], p["celulares"]) for p in ps], [("person.ana", "Ana", ["mobile_app_celular_da_ana"]), ("person.beto", "beto", [])])
        n = len(pedidos)
        av.pessoas()
        self.assertEqual(len(pedidos), n, "guardadas por um minuto")
        with mock.patch.dict(os.environ, {"ODISSEIA_HOST": "maquina-qualquer"}):
            self.assertEqual(av.enviar(["mobile_app_celular_da_ana", "mobile_app_quebrado"], {"title": "Teste", "message": "Oi"}, "tag"), 1)
        metodo, caminho, corpo = pedidos[-2]
        self.assertEqual((metodo, caminho, corpo["title"]), ("POST", "/services/notify/mobile_app_celular_da_ana", "OdisseIA · Teste"))
        self.assertNotIn("url", corpo["data"], "fora do Home Assistant, sem o endereço")
        self.assertEqual(S.avisos.titulo_do_app("OdisseIA · X"), "OdisseIA · X")
        self.assertEqual(S.avisos.titulo_do_app(""), "OdisseIA")


class TestCelularPeloAparelho(unittest.TestCase):
    """0.60.1 (o dono, com o print das Novidades dos jogos: «Testar no celular não deu certo»): o aviso de cada celular tem o
    nome do aparelho, não o do rastreador, como no GerencIA. Os registros vêm da API WebSocket."""
    ENTIDADES = {"entities": [{"ei": "device_tracker.meu_celular", "di": "d1"}, {"ei": "device_tracker.relogio", "di": "d2"},
                              {"ei": "device_tracker.roteador_beto", "di": "d3"}, {"ei": "light.sala", "di": "d4"}]}
    APARELHOS = [{"id": "d1", "name": "Pixel 8", "identifiers": [["mobile_app", "abc"]]},
                 {"id": "d2", "name": "Relógio da Ana", "identifiers": [["mobile_app", "def"]]},
                 {"id": "d3", "name": "Roteador", "identifiers": [["unifi", "x"]]}]

    def test_slug_e_aparelhos(self):
        A = S.avisos
        self.assertEqual(A.slug("Relógio da Ana"), "relogio_da_ana")
        self.assertEqual(A.slug(None), "")
        ap = A.aparelhos(self.ENTIDADES, self.APARELHOS)
        self.assertEqual(ap["device_tracker.meu_celular"], {"nome": "Pixel 8", "app": True})
        self.assertEqual(ap["device_tracker.roteador_beto"], {"nome": "Roteador", "app": False})
        self.assertNotIn("light.sala", ap)
        self.assertIsNone(A.aparelhos(None, self.APARELHOS), "sem os registros")
        self.assertEqual(A.aparelhos({"entities": [{"ei": "device_tracker.x"}]}, []), {"device_tracker.x": None})

    def test_o_celular_pelo_aparelho_nao_pelo_rastreador(self):
        A = S.avisos
        servicos = {"mobile_app_pixel_8", "mobile_app_relogio_da_ana", "mobile_app_meu_celular"}
        ap = A.aparelhos(self.ENTIDADES, self.APARELHOS)
        self.assertEqual(A.celulares(["device_tracker.meu_celular", "device_tracker.relogio"], servicos, ap),
                         ["mobile_app_pixel_8", "mobile_app_relogio_da_ana"], "o do aparelho, não o mobile_app_meu_celular antigo")
        self.assertEqual(A.celulares(["device_tracker.roteador_beto"], servicos | {"mobile_app_roteador_beto"}, ap), [],
                         "o rastreador do roteador não é celular")
        self.assertEqual(A.celulares(["device_tracker.pixel_8", "device_tracker.pixel_8"], {"mobile_app_pixel_8"}), ["mobile_app_pixel_8"],
                         "sem os registros, pelo id do rastreador")

    def test_pessoas_com_os_registros_e_sem_eles(self):
        def rest(metodo, caminho, corpo=None):
            if caminho == "/services":
                return [{"domain": "notify", "services": {"mobile_app_pixel_8": {}, "mobile_app_meu_celular": {}}}]
            return [{"entity_id": "person.ana", "attributes": {"friendly_name": "Ana", "user_id": "u1", "device_trackers": ["device_tracker.meu_celular"]}}]
        pedidos, logs = [], []

        def ws(cmd):
            pedidos.append(cmd["type"])
            return self.ENTIDADES if cmd["type"] == "config/entity_registry/list_for_display" else self.APARELHOS
        self.assertEqual(S.avisos.Avisos(rest, lambda *a: None, ws=ws).pessoas()[0]["celulares"], ["mobile_app_pixel_8"])
        self.assertEqual(pedidos, ["config/entity_registry/list_for_display", "config/device_registry/list"])

        def ws_fora(cmd):
            raise OSError("fora do ar")
        av = S.avisos.Avisos(rest, lambda *a: logs.append(" ".join(map(str, a))), ws=ws_fora)
        self.assertEqual(av.pessoas()[0]["celulares"], ["mobile_app_meu_celular"], "sem os registros, pelo id do rastreador")
        self.assertIn("sem os registros", logs[0])

    def test_o_servidor_pergunta_pela_api_websocket(self):
        with mock.patch.object(S.ws_ha, "perguntar", return_value={"ok": 1}) as p:
            self.assertEqual(S.AVISOS.ws({"type": "x"}), {"ok": 1})
        p.assert_called_once_with(S.HA_WS, S.TOKEN, {"type": "x"})


class TestFerramenta(Base):
    def usar(self, args, st_esperado=200):
        self.pedir("POST", "/api/ajustes", {"correria": True})
        st, r = self.pedir("POST", "/api/integracao/ferramentas", {"nome": "novidades", "argumentos": args},
                           cab={"Authorization": "Bearer " + S.CORRERIA.chave()})
        self.assertEqual(st, st_esperado, r)
        return r.get("texto") or r.get("erro")

    def test_le_o_que_foi_achado_e_as_opcoes(self):
        self.ligar(nov_cada=3, nov_hora="08:30", nov_aviso=True, nov_para=["person.ana"])
        self.pedir("POST", "/api/ajustes", {"correria": True})
        lista = self.pedir("GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["ferramentas"]
        f = next(f for f in lista if f["nome"] == "novidades")
        self.assertFalse(f["grava"], "só lê")
        self.assertTrue(S.recursos(S.ler())["novidades"])
        t = self.usar({})
        self.assertIn("conferir a cada 3 dias, às 08:30; aviso no celular para Ana (só as grandes).", t)
        self.assertIn(f"- Torre do Relógio ({self.torre}): ainda não conferido.", t)
        self.assertNotIn("Ilha dos Ventos", t, "o jogado não é acompanhado")
        # com jogo e buscar: procura agora (a IA), e o guardado há menos de 3 dias vale depois
        self.ia(json.dumps(resposta({"tipo": "expansao", "titulo": "Expansão do deserto", "data": "2026-11-18", "resumo": "Duas regiões novas."})))
        t = self.usar({"jogo": "torre do relogio", "buscar": True})
        self.assertIn("conferido em 24/11/2026): 1 novidade(s), 1 nova(s)", t)
        self.assertIn("· [nova] Expansão, 18 nov. 2026: Expansão do deserto. Duas regiões novas. (fonte: https://exemplo.com/0)", t)
        self.usar({"jogo": self.torre, "buscar": True})
        self.assertEqual(len(self.pedidos), 1, "o guardado: sem chamar a IA de novo")
        self.assertIn("Diga qual jogo", self.usar({"buscar": True}, 400))
        self.assertIn("Nenhum título", self.usar({"jogo": "Jogo que não existe"}, 400))
        # 0.75.0: o número que a pessoa escreveu no Outro
        self.pedir("POST", "/api/ajustes", {"nov_cada": 10})
        self.assertIn("conferir a cada 10 dias, às 08:30;", self.usar({}))
        # sem ninguém para avisar e só pedindo
        self.pedir("POST", "/api/ajustes", {"nov_cada": 0})
        self.assertIn("conferir só quando eu pedir; sem aviso no celular.", self.usar({}))
        self.pedir("POST", "/api/novidades", {"acao": "acompanhar", "id": self.torre, "sim": False})
        self.assertIn("Nenhum jogo acompanhado", self.usar({}))
        # as opções pela conversa
        self.assertIn('"novidades_dos_jogos": true', self.usar_ferr("opcoes", {}))
        # 0.75.0: os dias das duas conferências, também os que não são uma das opções prontas
        t = self.usar_ferr("mudar_opcoes", {"novidades_a_cada": 45, "menor_preco_a_cada": 0})
        self.assertEqual(t, "Opções mudadas: conferir as novidades dos jogos a cada 45 dias; conferir os preços só quando pedir.")
        o = json.loads(self.usar_ferr("opcoes", {}))
        self.assertEqual((o["novidades_a_cada"], o["menor_preco_a_cada"]), (45, 0))
        self.assertIn("conferir a cada 45 dias", self.usar({}))
        st, r = self.pedir("POST", "/api/integracao/ferramentas", {"nome": "mudar_opcoes", "argumentos": {"novidades_a_cada": 366}}, cab={"Authorization": "Bearer " + S.CORRERIA.chave()})
        self.assertEqual((st, r["erro"]), (400, "novidades_a_cada vai de 0 a 365."))
        self.assertIn("novidades dos jogos desligado", self.usar_ferr("mudar_opcoes", {"novidades_dos_jogos": False}))
        self.assertNotIn("novidades", [f["nome"] for f in self.pedir("GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["ferramentas"]])

    def usar_ferr(self, nome, args):
        return self.pedir("POST", "/api/integracao/ferramentas", {"nome": nome, "argumentos": args}, cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["texto"]

    def test_a_ia_simulada_conta_no_uso(self):
        self.ligar()
        self.pedir("POST", "/api/novidades", {"acao": "buscar", "id": self.torre})
        g = S.nov_ler()["jogos"][self.torre]
        self.assertEqual([n["tipo"] for n in g["novidades"]], ["evento", "temporada", "atualizacao"])
        self.assertEqual(g["novidades"][0]["data"], "2026-12-04", "as datas contadas de hoje")
        self.assertEqual(self.pedir("GET", "/api/uso")[1]["hoje"]["tipos"], {"novidades": 1})

    def test_arquivo_estragado_e_falha_das_pessoas(self):
        self.ligar(nov_aviso=True, nov_para=["person.ana"])
        with open(S.NOV_ARQ, "w", encoding="utf-8") as f:
            f.write("[1, 2")
        self.assertEqual(S.nov_ler(), {"jogos": {}, "acompanhar": {}})
        with open(S.NOV_ARQ, "w", encoding="utf-8") as f:
            f.write('["lista"]')
        self.assertEqual(S.nov_ler()["jogos"], {})
        with mock.patch.object(S.AVISOS, "pessoas", side_effect=ValueError("sem o Home Assistant")):
            self.assertEqual(S.nov_avisar([("Torre do Relógio", [{"tipo": "temporada", "titulo": "T"}])]), 0)
        with mock.patch.object(S.AVISOS, "pessoas", return_value=[{"id": "person.ana", "nome": "Ana", "user_id": "u-ana", "celulares": []}]):
            self.assertEqual(S.nov_avisar([("Torre do Relógio", [{"tipo": "temporada", "titulo": "T"}])]), 0, "sem celular")
        with mock.patch.object(S.AVISOS, "enviar", return_value=0):
            st, r = self.pedir("POST", "/api/novidades", {"acao": "testar"})
        self.assertIn("não aceitou o aviso", r["erro"])
        # a conferência numa thread que cai diz o erro
        with mock.patch.object(S, "nov_conferir", side_effect=RuntimeError("quebrou")):
            S.nov_conferir_seguro()
        self.assertEqual((S.NOV_JOB["ativo"], S.NOV_JOB["erro"]), (False, "quebrou"))
