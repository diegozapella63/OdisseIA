"""0.49.0 (o dono: "Criar parâmetro para desligar o recurso de histórico, quando isso acontece daí só serve o odisseia para
o que está acontecendo agora… o concluir simplesmente some com ele"): Opções › Guardar o que foi concluído, no servidor,
nas ferramentas do CorrerIA e na Conversa."""
import json
import os
import unittest

from tests import apoio
from tests.apoio import S, pedir


class TestGuardarConcluidos(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)

    def post(self, rota, corpo):
        return pedir(self.base, "POST", rota, corpo)

    def estado(self):
        return pedir(self.base, "GET", "/api/estado")[1]

    def desligar(self):
        st, r = self.post("/api/ajustes", {"historico": False})
        self.assertEqual((st, r["ajustes"]["historico"]), (200, False))

    def test_de_inicio_guarda_e_o_desligado_esconde(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "person.ana")
        e = self.estado()
        self.assertIs(e["ajustes"]["historico"], True, "ligado de início: a casa que já usava fica como estava")
        self.assertEqual(sorted(t["situacao"] for t in e["titulos"]), ["quero", "visto"])
        self.assertEqual(self.post("/api/ajustes", {"historico": "não"})[0], 400)
        self.desligar()
        e = self.estado()
        self.assertEqual([t["nome"] for t in e["titulos"]], ["A Grande Viagem"], "o concluído de antes fica escondido")
        self.assertEqual(len(S.ler()["titulos"]), 2, "e guardado")
        # na busca do +, o escondido conta como fora da lista
        r = pedir(self.base, "GET", "/api/busca?q=farol&tipo=filme")[1]["resultados"]
        self.assertEqual([(x["nome"], x["ja"]) for x in r], [("Farol Distante", None)])
        # pôr de novo é voltar para o Quero ver; já visto, não entra
        self.assertEqual(self.post("/api/titulo", {"acao": "nada"})[0], 400)
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 103, "situacao": "visto"})
        self.assertEqual((st, r["erro"]), (400, S.SEM_HISTORICO))
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 105, "situacao": "visto"})
        self.assertEqual(st, 400, "um novo já visto também não")
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 103, "situacao": "quero"})
        self.assertEqual((st, r["novo"], r["titulo"]["situacao"]), (200, True, "quero"))
        self.assertEqual(len(self.estado()["titulos"]), 2)
        # ligado de novo, tudo volta
        self.post("/api/ajustes", {"historico": True})
        self.assertEqual(len(self.estado()["titulos"]), 2)

    def test_concluir_tira_da_lista_com_o_desfazer(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "")
        self.desligar()
        t = next(x for x in S.ler()["titulos"] if x["tmdb"] == 101)
        capa = t["capa"]
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"situacao": "visto"}})
        self.assertEqual((st, r["titulo"], [x["situacao"] for x in r["concluidos"]]), (200, None, ["quero"]), "volta como estava antes de concluir")
        self.assertEqual([x["tmdb"] for x in S.ler()["titulos"]], [103], "saiu; o concluído de antes continua guardado")
        self.assertTrue(os.path.exists(os.path.join(S.CAPAS, "lixo", capa)), "a capa vai para o lixo, como no Apagar")
        st, v = self.post("/api/titulo", {"acao": "restaurar", "titulos": r["concluidos"]})
        self.assertEqual((st, v["titulos"][0]["situacao"], v["titulos"][0]["capa"]), (200, "quero", capa))
        # mudar o que não conclui não tira nada
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"notas": "boa"}})
        self.assertEqual((r["titulo"]["notas"], r["concluidos"]), ("boa", []))
        # o Alterar de vários (o lote) também
        st, r = self.post("/api/titulo", {"acao": "lote", "itens": [{"id": t["id"], "campos": {"situacao": "visto"}}]})
        self.assertEqual((st, r["titulos"], len(r["concluidos"])), (200, [], 1))
        # guardando, concluir não tira
        self.post("/api/ajustes", {"historico": True})
        st, v = self.post("/api/titulo", {"acao": "restaurar", "titulos": r["concluidos"]})
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"situacao": "visto"}})
        self.assertEqual((r["titulo"]["situacao"], r["concluidos"]), ("visto", []))

    def test_o_ultimo_episodio_e_a_colecao(self):
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "quero"}, "")
        t = S.ler()["titulos"][0]
        S.mudar_titulo({"acao": "mudar", "id": t["id"], "campos": {"temp": 1, "ep": 1}})
        self.desligar()
        st, r = self.post("/api/titulo", {"acao": "proximo", "id": t["id"]})
        self.assertEqual((st, r["titulo"], r["concluidos"][0]["ep"]), (200, None, 1), "a série acabou: sai, e o Desfazer volta no episódio de antes")
        self.assertEqual(S.ler()["titulos"], [])
        # a coleção inteira como vista: os que já estavam em Quero ver saem (com o Desfazer); os novos nem entram
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "")
        r = S.adicionar_colecao({"colecao": 301, "tipo": "filme", "situacao": "visto"})
        self.assertEqual(([x["tmdb"] for x in r["concluidos"]], S.ler()["titulos"]), ([101], []))

    def test_sensores_e_visiveis(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "")
        d = S.ler()
        self.assertIn(S.SENSOR_CONCLUIDOS, S.estados_sensores(d))
        d["ajustes"]["historico"] = False
        self.assertNotIn(S.SENSOR_CONCLUIDOS, S.estados_sensores(d), "sem guardar o que foi concluído, o sensor sai")
        self.assertEqual([t["tmdb"] for t in S.R.visiveis(d)], [101])
        self.assertEqual(S.tirar_concluidos(d, None), [], "guardando (sem a cópia de antes), nada sai")
        # trocar o Guardar com os sensores ligados: publica de novo na hora (0.51.0: o publicar_sensores tira do Home
        # Assistant o dos concluídos, pelo sensores_fora; o test_configuracoes confere)
        self.assertEqual(S.sensores_fora(d), [S.SENSOR_CONCLUIDOS, S.SENSOR_PROMOCAO], "0.63.0: e o da promoção, sem o Menor preço")
        corridas = []
        from unittest import mock
        with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: corridas.append((target, k.get("kwargs"))))):
            S.mudar_ajustes({"sensores": True})
            S.mudar_ajustes({"historico": False})
            S.mudar_ajustes({"historico": True})
        self.assertEqual(corridas, [(S.publicar_sensores, {"forcar": True})] * 3)


class TestGuardarConcluidosCorrerIA(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})

    def ferr(self, metodo, corpo=None):
        return pedir(self.base, metodo, "/api/integracao/ferramentas", corpo, cab={"Authorization": "Bearer " + S.CORRERIA.chave()})

    def usar(self, nome, argumentos=None):
        return self.ferr("POST", {"nome": nome, "argumentos": argumentos or {}, "pessoa": {"id": "person.ana", "nome": "Ana"}, "cliente": "WhatsApp"})

    def test_ultimo_episodio_sem_guardar(self):
        """0.51.2: o último episódio de uma série que acabou: sem guardar o que foi concluído, ela sai da lista (sem o Visto);
        guardando, fica como Visto."""
        for historico in (True, False):
            apoio.limpar()
            S.guardar_chave(apoio.CHAVE)
            pedir(self.base, "POST", "/api/ajustes", {"correria": True})
            S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "quero"}, "")
            d = S.ler()
            d["titulos"][0].update(temp=1, ep=1)
            d["ajustes"]["historico"] = historico
            S.salvar(d)
            st, r = self.usar("proximo_episodio", {"titulo": "Casa no Morro"})
            self.assertEqual(st, 200, r)
            self.assertIn("A série acabou: ficou como Visto." if historico else "A série acabou e sai da lista.", r["texto"])
            self.assertEqual(len(S.ler()["titulos"]), 1 if historico else 0)

    def test_ferramentas(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "")
        self.assertIs(json.loads(self.usar("opcoes")[1]["texto"])["guardar_concluidos"], True)
        self.assertNotIn("Guardar o que foi concluído está desligado", self.ferr("GET")[1]["instrucoes"])
        self.assertIn("1 visto", self.usar("resumo")[1]["texto"])
        st, r = self.usar("mudar_opcoes", {"guardar_concluidos": False})
        self.assertEqual((st, r["texto"]), (200, "Opções mudadas: guardar o que foi concluído desligado."))
        self.assertFalse(json.loads(self.usar("opcoes")[1]["texto"])["guardar_concluidos"])
        self.assertIn("Guardar o que foi concluído está desligado", self.ferr("GET")[1]["instrucoes"])
        resumo = self.usar("resumo")[1]["texto"]
        self.assertTrue(resumo.startswith("1 títulos (filmes: 1)."), resumo)
        # 0.51.2 (o dono: «Não faz sentido mostrar a situação [se] eu desliguei o recurso de concluídos»): os textos e as
        # ferramentas sem as situações; o título só está na lista
        r = self.ferr("GET")[1]
        self.assertNotIn("as duas situações", r["instrucoes"])
        self.assertNotIn("uma série inteira já vista", r["instrucoes"])
        self.assertIn("Terminou um título: apagar tira da lista", r["instrucoes"])
        fs = {f["nome"]: f for f in r["ferramentas"]}
        for n in ("buscar", "adicionar", "adicionar_colecao", "marcar", "marcar_varios"):
            self.assertNotIn("situacao", fs[n]["entrada"]["properties"], n)
        for n in ("resumo", "adicionar_colecao", "marcar", "marcar_varios", "proximo_episodio", "graficos"):
            self.assertIsNone(S.re.search(r"situa|[Vv]isto|Jogado|Lido|conclu", fs[n]["descricao"]), (n, fs[n]["descricao"]))
        self.assertNotIn("quero ver", self.usar("buscar", {})[1]["texto"])
        self.assertRegex(self.usar("buscar", {})[1]["texto"], r"\| A Grande Viagem \(2019\) · filme($|\n| · )")
        self.assertIn("Nenhum", self.usar("buscar", {"situacao": "visto"})[1]["texto"])
        self.assertIn("não entra na lista", self.usar("adicionar", {"nome": "A Grande Viagem 2", "tipo": "filme", "situacao": "visto"})[1]["erro"])
        # concluir pela ferramenta: sai da lista, e o desfazer_apagar o traz de volta como estava
        st, r = self.usar("marcar", {"titulo": "A Grande Viagem", "situacao": "visto"})
        self.assertEqual(st, 200, r)
        self.assertIn("saiu da lista", r["texto"])
        self.assertEqual([t["tmdb"] for t in S.ler()["titulos"]], [103])
        st, r = self.usar("desfazer_apagar")
        self.assertEqual(st, 200, r)
        self.assertEqual(sorted((t["tmdb"], t["situacao"]) for t in S.ler()["titulos"]), [(101, "quero"), (103, "visto")])
        # pôr de novo o concluído escondido: volta para o Quero ver
        st, r = self.usar("adicionar", {"nome": "Farol Distante", "tipo": "filme"})
        self.assertIn("Já está na lista", r["texto"])
        self.assertEqual(sorted(t["situacao"] for t in S.ler()["titulos"]), ["quero", "quero"])
        # a coleção como vista pela ferramenta: a nota e o desfazer
        st, r = self.usar("adicionar_colecao", {"nome": "Coleção A Grande Viagem", "situacao": "visto"})
        self.assertIn("saiu da lista", r["texto"])
