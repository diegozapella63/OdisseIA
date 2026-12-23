"""0.74.0, a revisão final da primeira versão: o servidor. O odisseia.json que estraga volta sozinho à última versão boa e a
tela diz; o toque duplo no episódio, o Desfazer, duas pessoas na mesma ficha, o total de páginas da edição da casa, a fonte
que não respondeu na busca, a capa que volta com a versão e as frases do que não respondeu. Só dados inventados."""
import http.client
import io
import json
import os
import threading
import time
import unittest
import urllib.error
from datetime import datetime
from unittest import mock

from tests import apoio, test_servidor as TS  # o módulo: as classes dele aqui rodariam duas vezes
from tests.apoio import S

R = S.R


class Base(unittest.TestCase):
    get, post, chave, add = TS.TestServidor.get, TS.TestServidor.post, TS.TestServidor.chave, TS.TestServidor.add
    ruins, quebrar = TS.TestRevisaoCompleta.ruins, TS.TestRevisaoCompleta.quebrar

    def setUp(self):
        TS.TestServidor.setUp(self)
        S.esquecer_volta()
        S.CAPA_TENTOU.clear()

    def nomes(self):
        return [t["nome"] for t in self.get("/api/estado")[1]["titulos"]]

    def mudar(self, tid, **campos):
        return self.post("/api/titulo", {"acao": "mudar", "id": tid, "campos": campos})

    def versao(self, *titulos):
        """Uma versão anterior com esses títulos, e a lista de agora com eles."""
        for tipo, n in titulos:
            self.add(tipo, n)
        time.sleep(1.1)  # o nome de uma versão vai até o segundo
        S.guardar_versao("automatica")
        return S.versoes()[0]


class DadosQueEstragam(Base):
    def test_volta_a_ultima_versao_boa_e_conta(self):
        self.chave()
        v = self.versao(("filme", 101))
        self.add("serie", 202)
        self.quebrar('{"titulos": [{"id": "t0000000a", "nome": "Corta')
        e = self.get("/api/estado")[1]
        self.assertEqual(([t["nome"] for t in e["titulos"]], e["nao_abriu"], e["voltou"]), (["A Grande Viagem"], False, v["em"]))
        self.assertEqual(len(self.ruins()), 1, "a cópia do que estragou fica ao lado")
        self.assertEqual(self.post("/api/ajustes", {"quem": False})[0], 200, "grava como sempre")
        self.assertEqual(self.nomes(), ["A Grande Viagem"])
        self.assertEqual(self.get("/api/estado")[1]["voltou"], v["em"], "o aviso fica até alguém tocar em Entendi, também depois de reiniciar")
        self.assertEqual(self.post("/api/dados/entendi")[0], 200)
        self.assertEqual(self.get("/api/estado")[1]["voltou"], "")
        self.assertEqual(self.post("/api/dados/entendi")[0], 200, "de novo, nada acontece")

    def test_pula_a_versao_que_tambem_estragou(self):
        self.chave()
        boa = self.versao(("filme", 101))
        ruim = self.versao(("serie", 202))
        with open(os.path.join(S.VERSOES, ruim["nome"]), "w", encoding="utf-8") as f:
            f.write("")
        self.quebrar("")
        self.assertEqual(self.nomes(), ["A Grande Viagem"])
        self.assertEqual(S.voltou_a(), boa["em"])

    def test_sem_a_copia_nada_muda(self):
        self.chave()
        self.versao(("filme", 101))
        self.quebrar("{")
        with mock.patch.object(S.shutil, "copy2", side_effect=OSError("cheio")):
            e = self.get("/api/estado")[1]
            self.assertEqual((e["titulos"], e["nao_abriu"], e["voltou"]), ([], True, ""))
            st, r = self.post("/api/ajustes", {"quem": False})
            self.assertEqual((st, r["erro"]), (400, S.NAO_ABRIU))
        with open(S.DADOS_ARQ, encoding="utf-8") as f:
            self.assertEqual(f.read(), "{", "o arquivo fica como estava")

    def test_o_cartao_que_nao_leu_nao_volta_nada(self):
        self.chave()
        self.versao(("filme", 101))
        self.add("serie", 202)
        with mock.patch.object(S, "_abrir", side_effect=PermissionError("cartão")):
            self.assertIsInstance(S.ler(), S._NaoAbriu)
            self.assertEqual(self.post("/api/dados/backup")[0], 400, "sem os dados, nenhum backup vazio tira um bom")
        self.assertEqual((len(self.nomes()), S.voltou_a()), (2, ""), "leu de novo: está tudo lá")

    def test_dois_pedidos_ao_mesmo_tempo(self):
        self.chave()
        self.versao(("filme", 101))
        self.quebrar("{")
        saiu = []
        fios = [threading.Thread(target=lambda: saiu.append([t["nome"] for t in S.ler()["titulos"]])) for _ in range(6)]
        [f.start() for f in fios]
        [f.join(20) for f in fios]
        self.assertEqual(saiu, [["A Grande Viagem"]] * 6)
        self.assertEqual(len(self.ruins()), 1)

    def test_dados_trocados_tiram_o_aviso(self):
        self.chave()
        v = self.versao(("filme", 101))
        for rota, corpo in (("restaurar", {"origem": "versao", "nome": v["nome"]}), ("zerar", {"confirmar": True})):
            with self.subTest(rota=rota):
                self.quebrar("{")
                self.assertTrue(self.get("/api/estado")[1]["voltou"])
                self.assertEqual(self.post("/api/dados/" + rota, corpo)[0], 200)
                self.assertEqual(self.get("/api/estado")[1]["voltou"], "")

    def test_a_capa_volta_com_a_versao(self):
        self.chave()
        t = self.add("filme", 101)
        arq = S.caminho_capa(t["capa"])
        self.assertTrue(os.path.exists(arq))
        v = self.versao()
        self.assertEqual(self.post("/api/dados/zerar", {"confirmar": True})[0], 200)
        self.assertFalse(os.path.exists(arq))
        self.assertEqual(self.post("/api/dados/restaurar", {"origem": "versao", "nome": v["nome"]})[0], 200)
        self.assertTrue(os.path.exists(arq), "a capa guardada por um dia volta junto")
        # sem ela na pasta nem guardada: o laço busca já
        os.remove(arq)
        S.CAPAS_JA["ate"] = 0
        S.ACORDA.clear()
        self.assertTrue(S.precisa_atualizar(S.ler()["titulos"][0], datetime.now()))
        self.assertEqual(self.post("/api/dados/restaurar", {"origem": "versao", "nome": v["nome"]})[0], 200)
        self.assertTrue(S.ACORDA.is_set() and S.CAPAS_JA["ate"] > time.time())
        S.esperar(30)  # acordado: não espera os 30 segundos
        self.assertFalse(S.ACORDA.is_set())
        S.atualizar(t["id"])
        self.assertTrue(os.path.exists(arq), "o laço baixou de novo")

    def test_a_capa_que_a_fonte_nao_tem_mais(self):
        self.chave()
        t = self.add("filme", 101)
        os.remove(S.caminho_capa(t["capa"]))
        with mock.patch.object(S, "baixar_capa", return_value=None):
            for vez in (1, 2):
                S.atualizar(t["id"])
                self.assertTrue(S.ler()["titulos"][0]["capa"], f"{vez} de 3")
            S.atualizar(t["id"])
        self.assertEqual(S.ler()["titulos"][0]["capa"], "", "três vezes sem conseguir: o ícone do tipo")


class NaFicha(Base):
    def test_o_toque_duplo_no_episodio_anda_um_so(self):
        self.chave()
        t = self.add("serie", 202)
        um = {"acao": "proximo", "id": t["id"], "ep": [1, 1]}
        st, r = self.post("/api/titulo", um)
        self.assertEqual((st, r["titulo"]["temp"], r["titulo"]["ep"], r["antes"]["ep"]), (200, 1, 1, 0))
        st, r = self.post("/api/titulo", um)
        self.assertEqual((st, r["titulo"]["ep"], r["antes"]), (200, 1, None), "o segundo toque não anda mais um")
        self.assertEqual(self.post("/api/titulo", {"acao": "proximo", "id": t["id"]})[1]["titulo"]["ep"], 2, "sem dizer qual (o CorrerIA), anda")

    def test_desfazer(self):
        self.chave()
        t = self.add("serie", 202)
        antes = self.post("/api/titulo", {"acao": "proximo", "id": t["id"]})[1]["antes"]
        hoje = S.agora_iso()[:10]
        self.assertEqual(S.prog_ler()["dias"][hoje]["ep"][t["id"]], 1)
        st, r = self.post("/api/titulo", {"acao": "desfazer", "id": t["id"], "antes": antes})
        self.assertEqual((st, r["titulo"]["temp"], r["titulo"]["ep"], r["antes"]), (200, 0, 0, None))
        self.assertNotIn(t["id"], (S.prog_ler()["dias"].get(hoje) or {}).get("ep") or {}, "o gráfico dos episódios também volta")
        r = self.mudar(t["id"], situacao="visto")[1]
        self.assertEqual((r["titulo"]["situacao"], r["antes"]["situacao"]), ("visto", "quero"))
        r = self.post("/api/titulo", {"acao": "desfazer", "id": t["id"], "antes": r["antes"]})[1]
        self.assertEqual((r["titulo"]["situacao"], r["titulo"]["visto_em"], r["titulo"]["ep"]), ("quero", None, 0))
        self.assertIsNone(self.mudar(t["id"], quem=[])[1]["antes"], "o que não mexe em onde a casa está não tem o que desfazer")
        for ruim in (None, "x"):
            st, r = self.post("/api/titulo", {"acao": "desfazer", "id": t["id"], "antes": ruim})
            self.assertEqual((st, r["erro"]), (400, "Mande o que desfazer."))
        with mock.patch.object(S, "prog_ler", side_effect=OSError("cartão")):
            S.prog_desfazer({"id": "t1", "tipo": "serie"}, {"id": "t1", "tipo": "serie", "temp": 1, "ep": 1})  # o log do andamento nunca segura a lista

    def test_duas_pessoas_marcam_quem_ve(self):
        self.chave()
        t = self.add("filme", 101)
        self.assertEqual(t["quem"], ["person.ana"])
        self.mudar(t["id"], quem_poe=["person.beto"], quem_tira=[])
        r = self.mudar(t["id"], quem_poe=[], quem_tira=["person.ana"])[1]
        self.assertEqual(r["titulo"]["quem"], ["person.beto"], "cada aparelho manda só o que mudou")
        r = self.mudar(t["id"], quem_poe=["person.beto"], quem_tira="x")[1]
        self.assertEqual(r["titulo"]["quem"], ["person.beto"], "marcado duas vezes, uma só")

    def test_duas_pessoas_na_mesma_nota(self):
        self.chave()
        t = self.add("filme", 101)
        self.mudar(t["id"], notas="A Ana gostou.", notas_antes="")
        nota = self.mudar(t["id"], notas="O Beto dormiu.", notas_antes="")[1]["titulo"]["notas"]
        self.assertEqual(nota, "A Ana gostou.\n\nO Beto dormiu.", "ficam os dois textos")
        self.assertEqual(self.mudar(t["id"], notas="A Ana gostou.", notas_antes="")[1]["titulo"]["notas"], nota, "o que já está lá não se repete")
        self.assertEqual(self.mudar(t["id"], notas="", notas_antes="outra")[1]["titulo"]["notas"], nota, "apagar o que mudou no meio não apaga o da outra")
        self.assertEqual(self.mudar(t["id"], notas="", notas_antes=nota)[1]["titulo"]["notas"], "")
        st, r = self.mudar(t["id"], notas="a" * 2001)
        self.assertEqual((st, r["erro"]), (400, "As notas vão até 2000 letras, e o texto tem 2001. Encurte um pouco."))
        self.assertEqual(S.ler()["titulos"][0]["notas"], "", "nada cortado calado")

    def test_o_total_de_paginas_da_casa(self):
        S.mudar_ajustes({"tipos": {"livro": True}})
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "livro", "ol": 901, "situacao": "quero"})
        self.assertEqual(st, 200, r)
        t = r["titulo"]
        st, r = self.mudar(t["id"], paginas=512, pagina=500)
        self.assertEqual((st, r["titulo"]["paginas"], r["titulo"]["pagina"]), (200, 512, 500), "a edição da casa tem mais páginas")
        self.assertTrue(S.atualizar(t["id"]))
        self.assertEqual(S.ler()["titulos"][0]["paginas"], 512, "o Atualizar não troca pelo da fonte")
        self.assertIn("páginas. Se a sua edição tem mais, mude o total.", self.mudar(t["id"], pagina=900)[1]["erro"])
        self.assertEqual(self.mudar(t["id"], paginas=100)[1]["erro"], "A página marcada é a 500: o total não pode ser menor.")
        for ruim in (0, "100", True, 30000):
            self.assertEqual(self.mudar(t["id"], paginas=ruim)[1]["erro"], "O total de páginas é um número.")
        self.chave()
        self.assertEqual(self.mudar(self.add("filme", 101)["id"], paginas=10)[1]["erro"], "Página só num livro.")


class FontesQueNaoRespondem(Base):
    def test_a_busca_e_as_listas_dizem_o_que_faltou(self):
        self.chave()
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        for rota in ("/api/busca?q=torre", "/api/lista?nome=alta", "/api/lista?nome=colecoes"):
            with self.subTest(rota=rota):
                S.DETALHES.clear()
                self.assertEqual(self.get(rota)[1]["falhas"], [])
                S.DETALHES.clear()
                with mock.patch.object(S, "cliente_igdb", side_effect=S.G.ErroIGDB(S.G.TORTA)):
                    st, r = self.get(rota)
                self.assertEqual(st, 200)
                self.assertEqual(r["falhas"], ["O IGDB não respondeu direito. Tente de novo daqui a pouco. Faltam os jogos."])

    def test_a_resposta_pela_metade(self):
        class Meia(io.BytesIO):
            status = 200

            def read(self, *a):
                raise http.client.IncompleteRead(b"{")

        cli = S.T.TMDB(apoio.CHAVE)
        # pela metade, uma página no lugar do JSON, uma lista, nada e a de outro título: nenhuma apaga o que o título já tinha
        for resposta in (Meia(), io.BytesIO(b"<html>"), io.BytesIO(b"[1]"), io.BytesIO(b""), io.BytesIO(b'{"id": 7}')):
            with mock.patch.object(S.T.urllib.request, "urlopen", return_value=resposta):
                with self.assertRaises(S.T.ErroTMDB) as e:
                    cli.detalhes("filme", 101)
                self.assertEqual(str(e.exception), S.T.TORTA)

    def test_o_home_assistant_que_nao_responde(self):
        erro = urllib.error.HTTPError("http://x", 500, "x", {}, io.BytesIO(b"Internal server error"))
        with mock.patch.object(S, "TOKEN", "x"):
            for falha, detalhe in ((erro, "respondeu 500: Internal server error"), (OSError("timed out"), "timed out")):
                with mock.patch.object(S.urllib.request, "urlopen", side_effect=falha):
                    with self.assertRaises(S.ErroHA) as e:
                        S.ha_post("/services/x", {})
                self.assertEqual(str(e.exception), "O Home Assistant não respondeu. Espere um pouco e tente de novo.")
                self.assertIn(detalhe, e.exception.detalhe)
            vezes = []
            with mock.patch.object(S, "ha_get", side_effect=lambda *a: vezes.append(a) or (_ for _ in ()).throw(OSError("fora"))):
                S._pessoas.update(v=None, t=0, falhou=0)
                self.assertEqual((S.pessoas(), S.pessoas()), ([], []))
            self.assertEqual(vezes, [("/states", S.PESSOAS_ESPERA)], "acabou de falhar: a tela abre sem esperar de novo")
        S._pessoas.update(v=None, t=0, falhou=0)


class Cartoes(Base):
    def test_a_ordem_do_agora(self):
        a = self.post("/api/ajustes", {"agora_ordem": ["querover", "vendo"], "agora_ocultos": ["gratis"]})[1]["ajustes"]
        self.assertEqual((a["agora_ordem"], a["agora_ocultos"]), (["querover", "vendo"], ["gratis"]))
        self.assertEqual(self.get("/api/estado")[1]["ajustes"]["agora_ocultos"], ["gratis"])
        self.assertEqual(self.post("/api/ajustes", {"agora_ordem": ["vendo", 3]})[0], 400)

    def test_a_cor_de_cada_pessoa_nos_graficos(self):
        ps = [{"id": "person.ana", "nome": "Ana", "cor": "verde"}, {"id": "person.beto", "nome": "Beto"}, {"id": "person.carla", "nome": "Carla", "cor": "nada"}]
        c = S.relatorio.cores_pessoas(ps)
        self.assertEqual(c["person.ana"], "verde", "a da CronologIA")
        self.assertEqual(len(set(c.values())), 3, "cada um com a sua")


if __name__ == "__main__":
    unittest.main()
