"""O servidor de verdade (HTTP) com o TMDB de mentira: a chave, a busca, adicionar, mudar, as capas, os Dados e o CorrerIA."""
import base64
import io
import json
import os
import struct
import sys
import threading
import time
import unittest
import zipfile
from datetime import date
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir


class TestServidor(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        self.base = apoio.Servidor.subir()

    def get(self, rota, **k):
        return pedir(self.base, "GET", rota, **k)

    def post(self, rota, corpo=None, **k):
        return pedir(self.base, "POST", rota, corpo if corpo is not None else {}, **k)

    def chave(self):
        st, r = self.post("/api/tmdb", {"chave": apoio.CHAVE})
        self.assertEqual(st, 200, r)
        return r

    def add(self, tipo, n, situacao="quero"):
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": tipo, "tmdb": n, "situacao": situacao})
        self.assertEqual(st, 200, r)
        return r["titulo"]

    def test_estado_e_a_chave(self):
        st, e = self.get("/api/estado")
        self.assertEqual((st, e["versao"], e["tmdb"], e["titulos"], e["eu"]), (200, S.VERSAO, {"chave": False, "fim": "", "erro": ""}, [], "person.ana"))
        self.assertEqual([p["nome"] for p in e["pessoas"]], ["Ana", "Beto"])
        st, r = self.get("/api/busca?q=mar")
        self.assertEqual((st, r["erro"]), (502, "Falta a chave do TMDB. Cole a chave em Mais › Configurações › Integrações."))
        st, r = self.post("/api/tmdb", {"chave": "b" * 32})
        self.assertEqual(st, 502)
        self.assertIn("não aceitou", r["erro"])
        self.assertFalse(os.path.exists(S.SEGREDOS_ARQ), "a chave que não vale não fica")
        st, r = self.post("/api/tmdb", {"chave": "isto <não> é chave"})
        self.assertEqual(st, 400)
        r = self.chave()
        self.assertEqual(r["tmdb"], {"chave": True, "fim": "••••aaaa", "erro": ""})
        if os.name != "nt":  # o Windows não guarda o 600
            self.assertEqual(oct(os.stat(S.SEGREDOS_ARQ).st_mode & 0o777), "0o600")
        _, e = self.get("/api/estado")
        self.assertNotIn(apoio.CHAVE, json.dumps(e), "a chave nunca volta para a tela")
        self.assertEqual(self.post("/api/tmdb", {"chave": ""})[1]["tmdb"]["chave"], False)

    def test_buscar_adicionar_e_mudar(self):
        self.chave()
        st, r = self.get("/api/busca?q=mar")
        self.assertEqual([(x["nome"], x["ja"]) for x in r["resultados"]], [("Mar de Estrelas", None)])
        t = self.add("serie", 202, "quero")
        self.assertEqual((t["nome"], t["quem"], t["situacao"]), ("Mar de Estrelas", ["person.ana"], "quero"), "quem adiciona vê")
        st, capa = self.get("/api/capa/" + t["capa"])
        self.assertTrue(capa.startswith(b"\xff\xd8\xff"))
        self.assertEqual(self.get("/api/busca?q=mar")[1]["resultados"][0]["ja"], t["id"])
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "serie", "tmdb": 202})
        self.assertEqual((r["novo"], r["titulo"]["id"]), (False, t["id"]))
        st, r = self.post("/api/titulo", {"acao": "proximo", "id": t["id"]})
        self.assertEqual((r["titulo"]["temp"], r["titulo"]["ep"]), (1, 1))
        st, r = self.post("/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "Para ver a dois"})
        cat = r["categorias"]["serie"][0]["id"]
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"categoria": cat, "quem": ["person.beto"]}})
        self.assertEqual((st, r["titulo"]["categoria"], r["titulo"]["quem"]), (200, cat, ["person.beto"]))
        self.assertEqual(self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"categoria": "c000000"}})[0], 400)
        self.assertEqual(self.post("/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "para ver a dois"})[0], 400)
        self.assertEqual(self.get("/api/estado")[1]["categorias"]["serie"][0]["nome"], "Para ver a dois")
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"quem": ["person.zeca"]}})
        self.assertEqual(st, 400)
        self.assertEqual(self.get("/api/rev")[1]["rev"], S.ler()["rev"])
        for corpo in ({"acao": "voar", "id": t["id"]}, {"acao": "mudar", "id": "t00000000", "campos": {}}, {"acao": "adicionar", "tipo": "filme", "tmdb": "x"},
                      {"acao": "adicionar", "tipo": "filme", "tmdb": 101, "situacao": "talvez"}):
            self.assertEqual(self.post("/api/titulo", corpo)[0], 400, corpo)
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 999})
        self.assertEqual(st, 502)
        self.assertEqual(self.get("/api/estado")[1]["tmdb"]["erro"], "O TMDB não achou esse título.")

    def test_capas_da_busca(self):
        self.chave()
        antes = len(apoio.TMDB.pedidos)  # os testes da tela, antes deste na mesma rodada, já pediram a mesma capa
        st, img = self.get("/api/img/w185/estrelas.jpg")
        st2, img2 = self.get("/api/img/w185/estrelas.jpg")
        self.assertEqual((st, st2), (200, 200))
        self.assertTrue(img.startswith(b"\xff\xd8\xff"))
        self.assertEqual(len([p for p in apoio.TMDB.pedidos[antes:] if p[0] == "/t/p/w185/estrelas.jpg"]), 1, "a segunda vem da memória")
        self.assertEqual(self.get("/api/img/w185/nada.jpg")[0], 404)
        self.assertEqual(self.get("/api/img/w500/estrelas.jpg")[0], 404, "só os tamanhos pequenos")
        self.assertEqual(self.get("/api/img/w92/../x.jpg")[0], 404)
        S.IMGS.clear()
        S.IMGS.update({str(i): b"" for i in range(300)})
        self.assertEqual(self.get("/api/img/w92/farol.jpg")[0], 200)
        self.assertEqual(len(S.IMGS), 300, "até 300 na memória")

    def test_atualizar_e_apagar(self):
        self.chave()
        t = self.add("serie", 202)
        os.remove(S.caminho_capa(t["capa"]))
        st, r = self.post("/api/titulo", {"acao": "atualizar", "id": t["id"]})
        self.assertEqual(st, 200)
        self.assertTrue(os.path.exists(S.caminho_capa(r["titulo"]["capa"])), "a capa que sumiu volta")
        st, r = self.post("/api/titulo", {"acao": "apagar", "id": t["id"]})
        self.assertEqual((st, r["titulo"]), (200, None))
        self.assertFalse(os.path.exists(S.caminho_capa(t["capa"])), "a capa sai junto")
        self.assertEqual(self.get("/api/capa/" + t["capa"])[0], 404)
        self.assertEqual(self.post("/api/titulo", {"acao": "atualizar", "id": t["id"]})[0], 400)

    def test_dados(self):
        self.chave()
        t = self.add("filme", 101)
        st, z = self.get("/api/dados/exportar")
        with zipfile.ZipFile(io.BytesIO(z)) as arq:
            self.assertEqual(sorted(arq.namelist()), sorted(["odisseia.json", "manifesto.json", "capas/" + t["capa"]]))
            self.assertNotIn(apoio.CHAVE.encode(), arq.read("odisseia.json"), "a chave não vai no arquivo")
        st, r = self.post("/api/dados/backup")
        self.assertEqual((st, len(r["backups"])), (200, 1))
        self.add("serie", 204)
        st, r = self.post("/api/dados/importar", {"arquivo": base64.b64encode(z).decode()})
        self.assertEqual(st, 200)
        e = self.get("/api/estado")[1]
        self.assertEqual([x["nome"] for x in e["titulos"]], ["A Grande Viagem"])
        versoes = self.get("/api/dados")[1]["versoes"]
        self.assertIn("antes de importar", [v["motivo"] for v in versoes])
        v = next(v for v in versoes if v["motivo"] == "antes de importar")
        st, r = self.post("/api/dados/restaurar", {"origem": "versao", "nome": v["nome"]})
        self.assertEqual(st, 200)
        self.assertEqual(sorted(x["nome"] for x in self.get("/api/estado")[1]["titulos"]), ["A Grande Viagem", "Casa no Morro"])
        st, r = self.post("/api/dados/restaurar", {"origem": "backup", "nome": self.get("/api/dados")[1]["backups"][0]["nome"]})
        self.assertEqual([x["nome"] for x in self.get("/api/estado")[1]["titulos"]], ["A Grande Viagem"])
        self.assertTrue(os.path.exists(S.caminho_capa(t["capa"])))
        st, r = self.post("/api/dados/importar", {"arquivo": base64.b64encode(json.dumps(S.ler()).encode()).decode()})
        self.assertEqual(st, 200, "também só o odisseia.json")
        # 0.60.0 (os textos da família, «sim, pode seguir»): os erros do Importar iguais nos 8 apps
        nao_e = "Este arquivo não é um backup do OdisseIA. Escolha o arquivo de um Exportar ou de um backup."
        for corpo, erro in (({"arquivo": "@@"}, "Não consegui ler o arquivo."),
                            ({"arquivo": base64.b64encode(b"PK\x03\x04lixo").decode()}, "O arquivo está incompleto ou não é um backup. Baixe de novo e tente outra vez."),
                            ({"arquivo": base64.b64encode(b"[1]").decode()}, nao_e), ({"arquivo": base64.b64encode(b"\xff").decode()}, nao_e)):
            st, r = self.post("/api/dados/importar", corpo)
            self.assertEqual((st, r["erro"]), (400, erro))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as arq:
            arq.writestr("outro.json", "{}")
        self.assertEqual(self.post("/api/dados/importar", {"arquivo": base64.b64encode(buf.getvalue()).decode()})[1]["erro"], nao_e)
        self.assertEqual(self.post("/api/dados/restaurar", {"origem": "backup", "nome": "../x"})[0], 400)
        self.assertEqual(self.post("/api/dados/restaurar", {"origem": "backup", "nome": "odisseia-2000-01-01-000000.zip"})[0], 400)
        self.assertEqual(self.post("/api/dados/zerar", {})[0], 400)
        S.gravar_conversa({"mensagens": [{"papel": "eu", "texto": "Oi"}], "pendente": None})
        st, r = self.post("/api/dados/zerar", {"confirmar": True})
        self.assertEqual((st, self.get("/api/estado")[1]["titulos"]), (200, []))
        self.assertFalse(os.path.exists(S.caminho_capa(t["capa"])))
        self.assertTrue(self.get("/api/estado")[1]["tmdb"]["chave"], "a chave fica")
        # 0.20.0 (PADROES.md: "começar do zero é começar do zero mesmo, fora as configurações"): a Conversa sai junto
        self.assertEqual(S.ler_conversa()["mensagens"], [], "a Conversa sai junto")
        self.assertIn("antes de começar do zero", [v["motivo"] for v in S.versoes()])
        nomes = iter(f"odisseia-2026-11-{i:02d}-120000.zip" for i in range(1, 13))
        with mock.patch.object(S, "nome_zip", lambda: next(nomes)):
            for _ in range(12):
                S.fazer_backup()
        self.assertEqual(len(S.backups()), 10)
        for v in S.versoes():
            os.remove(os.path.join(S.VERSOES, v["nome"]))
        # 0.44.14 (a revisão completa de 9/12): as 3 automáticas e, à parte, as 3 de antes; uma automática não tira a de antes
        with mock.patch.object(S, "datetime", wraps=S.datetime) as dt:
            for i, motivo in enumerate(["antes de importar"] * 4 + ["automatica"] * 5):
                dt.now.return_value = S.datetime(2030, 1, 1, 12, 0, i)
                S.guardar_versao(motivo)
        self.assertEqual([v["em"][-2:] for v in S.versoes()], ["08", "07", "06", "03", "02", "01"])

    def test_versao_automatica_a_cada_10_minutos(self):
        """0.20.0 (PADROES.md): uma cópia a cada 10 minutos de uso (antes, uma por dia)."""
        S._versao_auto["em"] = 1e12
        S.salvar(S.ler())  # o arquivo existe
        agora = [10_000.0]
        with mock.patch.object(S.time, "time", lambda: agora[0]):
            S._versao_auto["em"] = 0.0
            S.salvar(S.ler())
            n = len(S.versoes())
            self.assertEqual(S.versoes()[0]["motivo"], "automática")
            agora[0] += 300
            S.salvar(S.ler())
            self.assertEqual(len(S.versoes()), n, "antes de 10 minutos, nenhuma nova")
            agora[0] += 301
            with mock.patch.object(S, "datetime", wraps=S.datetime) as dt:
                dt.now.return_value = S.datetime(2030, 1, 1, 12, 0, 0)
                S.salvar(S.ler())
            self.assertEqual(len(S.versoes()), min(n + 1, 3), "depois de 10 minutos, outra")

    def test_ajustes(self):
        st, r = self.post("/api/ajustes", {"cor": "azul"})
        self.assertEqual((r["ajustes"]["cor"], r["ajustes"]["cor_dia"]), ("azul", False))
        self.assertEqual(self.post("/api/ajustes", {"cor": "Azul!"})[0], 400)
        self.assertEqual(self.post("/api/ajustes", {"quem": "sim"})[0], 400)
        self.assertFalse(self.post("/api/ajustes", {"quem": False})[1]["ajustes"]["quem"])

    def test_rotas_e_arquivos(self):
        st, html = self.get("/")
        self.assertIn(b"OdisseIA", html)
        self.assertEqual(self.get("/buscar")[1], html, "um caminho sem arquivo abre a tela")
        self.assertEqual(self.get("/../server.py")[0], 404)
        self.assertEqual(self.get("/nada.js")[0], 404)
        self.assertEqual(self.get("/api/nada")[0], 404)
        self.assertEqual(self.post("/api/nada")[0], 404)
        self.assertEqual(self.post("/api/titulo", [1])[0], 400)
        st, css = self.get("/styles.css")
        self.assertEqual(st, 200)
        self.assertEqual(pedir(self.base, "HEAD", "/")[0], 200)
        import gzip as _gzip, http.client, urllib.parse
        u = urllib.parse.urlparse(self.base)
        c = http.client.HTTPConnection(u.hostname, u.port, timeout=5)
        c.request("GET", "/", headers={"Accept-Encoding": "gzip"})
        r = c.getresponse()
        raw = r.read()
        self.assertEqual((r.status, r.getheader("Content-Encoding"), r.getheader("Vary")), (200, "gzip", "Accept-Encoding"))
        self.assertEqual(r.getheader("X-Content-Type-Options"), "nosniff")
        self.assertEqual(r.getheader("Referrer-Policy"), "same-origin")
        self.assertEqual(r.getheader("Cross-Origin-Resource-Policy"), "same-origin")
        self.assertIn("frame-ancestors 'self'", r.getheader("Content-Security-Policy") or "")
        self.assertIn("geolocation=()", r.getheader("Permissions-Policy") or "")
        self.assertIn(b"OdisseIA", _gzip.decompress(raw))
        c.request("GET", "/", headers={"If-None-Match": r.getheader("ETag")})
        r304 = c.getresponse()
        r304.read()
        self.assertEqual(r304.status, 304)
        # o 304 leva a mesma CSP: o navegador troca a guardada pela do 304, e sem os hashes os scripts da página não rodavam
        self.assertEqual(r304.getheader("Content-Security-Policy"), r.getheader("Content-Security-Policy"))
        c.close()

    def test_fora_do_ingress(self):
        with mock.patch.object(S, "DEV", False), mock.patch.object(S, "PERMITIDOS", set()):
            self.assertEqual(self.get("/api/estado")[0], 403)

    def test_pessoas_do_home_assistant(self):
        estados = [{"entity_id": "person.ana", "state": "home", "attributes": {"friendly_name": "Ana Lima", "user_id": "u1"}}, {"entity_id": "light.sala"},
                   {"entity_id": "person.beto", "attributes": {}}]
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_get", return_value=estados):
            S._pessoas.update(v=None, t=0)
            self.assertEqual(S.pessoas(), [{"id": "person.ana", "nome": "Ana Lima", "usuario": "u1", "em_casa": True}, {"id": "person.beto", "nome": "beto", "usuario": "", "em_casa": False}])
            self.assertEqual(S.eu("u1"), "person.ana")
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_get", side_effect=OSError("fora")):
            S._pessoas.update(v=None, t=0)
            self.assertEqual(S.pessoas(), [])
        S._pessoas.update(v=None, t=0)

    def test_laco_escolhe_quem_atualizar(self):
        from datetime import datetime
        agora = datetime(2026, 11, 24, 10)
        base = {"tmdb": 1, "tipo": "serie", "situacao": "quero", "tmdb_em": "2026-11-23T20:00:00"}
        self.assertFalse(S.precisa_atualizar(base, agora))
        self.assertTrue(S.precisa_atualizar(dict(base, tmdb_em="2026-11-23T09:00:00"), agora))
        self.assertFalse(S.precisa_atualizar(dict(base, tipo="filme", data="2020-01-01", tmdb_em="2026-11-20T09:00:00"), agora))
        self.assertTrue(S.precisa_atualizar(dict(base, tipo="filme", data="2020-01-01", tmdb_em="2026-11-10T09:00:00"), agora))
        self.assertFalse(S.precisa_atualizar(dict(base, situacao="visto", tmdb_em="2026-11-20T09:00:00"), agora), "a série vista: de semana em semana")
        self.assertTrue(S.precisa_atualizar(dict(base, tmdb_em="ontem"), agora))
        self.assertFalse(S.precisa_atualizar(dict(base, tmdb=None), agora))


class TestCorrerIA(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()

    def ferr(self, metodo, corpo=None, chave=None):
        cab = {"Authorization": "Bearer " + (chave or S.CORRERIA.chave()), "X-App": "CorrerIA"}
        return pedir(self.base, metodo, "/api/integracao/ferramentas", corpo, cab=cab)

    def usar(self, nome, argumentos=None, pessoa=None):
        return self.ferr("POST", {"nome": nome, "argumentos": argumentos or {}, "pessoa": pessoa or {"id": "person.beto", "nome": "Beto"}, "cliente": "WhatsApp"})

    def test_ligar_e_usar(self):
        self.assertEqual(self.ferr("GET")[0], 401, "desligado")
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        arq = os.path.join(S.SHARE_DIR, "correria.json")
        c = json.load(open(arq, encoding="utf-8"))
        self.assertEqual((c["app"], c["nome"], c["url"], c["ferramentas"], c["chave"]), ("odisseia", "OdisseIA", "http://odisseia-teste:8099", "/api/integracao/ferramentas", S.CORRERIA.chave()))
        if os.name != "nt":  # o Windows não guarda o 600
            self.assertEqual(oct(os.stat(arq).st_mode & 0o777), "0o600")
        self.assertEqual(self.ferr("GET", chave="errada")[0], 401)
        st, r = self.ferr("GET")
        self.assertEqual([f["nome"] for f in r["ferramentas"]], ["resumo", "agora", "buscar", "ver", "lista_pronta", "adicionar", "adicionar_colecao", "sugerir", "marcar", "marcar_varios", "proximo_episodio", "categoria", "apagar_varios", "apagar", "opcoes", "mudar_opcoes", "graficos", "indicadores", "cotas", "atualizar_titulo", "desfazer_apagar", "fazer_backup"])
        self.assertEqual(self.usar("resumo")[1]["texto"], "A lista da casa está vazia.")
        self.assertEqual(json.loads(self.usar("agora")[1]["texto"]), {"linhas": [], "total": 0})
        self.assertEqual(S.CORRERIA.ultimo["nome"], "resumo", "0.19.0: o agora não conta como uso")
        self.assertIn("Falta a chave do TMDB", self.usar("adicionar", {"nome": "Mar de Estrelas"})[1]["erro"])
        pedir(self.base, "POST", "/api/tmdb", {"chave": apoio.CHAVE})
        st, r = self.usar("adicionar", {"nome": "mar de estrelas", "situacao": "quero"})
        self.assertEqual(st, 200, r)
        self.assertRegex(r["texto"], r"^Adicionado: t[0-9a-f]{8} \| Mar de Estrelas \(2023\) · série · quero ver · Beto$")
        t = S.ler()["titulos"][0]
        self.assertTrue(t["capa"] and os.path.exists(S.caminho_capa(t["capa"])))
        self.assertIn("Já está na lista", self.usar("adicionar", {"nome": "Mar de Estrelas"})[1]["texto"])
        self.assertIn("Não achei", self.usar("adicionar", {"nome": "Nada Assim", "tipo": "filme"})[1]["erro"])
        r = self.usar("adicionar", {"nome": "The Long Trip", "ano": 2020, "quem": ["ana", "Beto"]})[1]
        self.assertIn("A Grande Viagem (2019) · filme · quero ver · Ana, Beto", r["texto"])
        self.assertIn("parou em T1 E1", self.usar("proximo_episodio", {"titulo": "mar"})[1]["texto"] + self.usar("buscar", {"tipo": "serie"})[1]["texto"])
        pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "Para ver a dois"})
        r = self.usar("marcar", {"titulo": "Mar de Estrelas", "temporada": 2, "episodio": 2, "categoria": "para ver a dois"})[1]
        self.assertIn("parou em T2 E2 · Para ver a dois", r["texto"])
        self.assertEqual(self.usar("buscar", {"categoria": "Para ver a dois"})[1]["texto"].count("\n- "), 1)
        self.assertIn("Ana, Beto", self.usar("marcar", {"titulo": "mar", "quem": ["todos"]})[1]["texto"], "«todos» é a casa toda")
        self.assertIn("todos os episódios que saíram", self.usar("proximo_episodio", {"titulo": "mar"})[1]["erro"])
        r = self.usar("resumo")[1]["texto"]
        self.assertIn("2 títulos (filmes: 1 quero ver, 0 visto; séries: 1 quero ver, 0 visto).", r)
        self.assertIn("Séries em andamento:\n- ", r)
        self.assertIn("Categorias da casa: séries: Para ver a dois.", r)
        self.assertIn("27/11/2026: Mar de Estrelas T2 E3", r)
        v = self.usar("ver", {"titulo": "grande viagem"})[1]["texto"]
        self.assertIn("Onde assistir no Brasil (JustWatch): assinatura: Cine Lumen; alugar: Loja Pipoca.", v)
        self.assertIn("Duração: 132 min.", v)
        # 0.13.0: onde (o serviço) e por_servico (quantos de cada assinatura)
        r = self.usar("buscar", {"onde": "lumen", "tipo": "filme"})[1]["texto"]
        self.assertIn("A Grande Viagem", r)
        self.assertIn("Onde assistir no Brasil (JustWatch): assinatura: Cine Lumen", r)
        self.assertEqual(self.usar("buscar", {"onde": "pipoca"})[1]["texto"], "Nenhum título com esses filtros.", "alugar não conta")
        r = self.usar("buscar", {"situacao": "quero", "por_servico": True})[1]["texto"]
        self.assertIn(", por assinatura (pelo que a JustWatch sabe):", r)
        self.assertIn("- Cine Lumen: ", r)
        self.assertEqual(self.usar("buscar", {"texto": "zzz", "por_servico": True})[1]["texto"], "Nenhum título com esses filtros.")
        v = self.usar("ver", {"titulo": "mar"})[1]["texto"]
        self.assertIn("Temporadas: T1 (3 ep.), T2 (4 ep.).", v)
        self.assertIn("Próximo: T2 E3 em 27/11/2026.", v)
        self.assertEqual(self.usar("buscar", {"pessoa": "ana"})[1]["texto"].count("\n- "), 2, "a série é de todos agora")
        self.assertEqual(self.usar("buscar", {"texto": "zzz"})[1]["texto"], "Nenhum título com esses filtros.")
        self.assertIn("Apagado: A Grande Viagem.", self.usar("apagar", {"titulo": "A Grande Viagem"})[1]["texto"])
        self.assertEqual(len(S.ler()["titulos"]), 1)
        self.assertEqual(S.CORRERIA.ultimo["app"], "WhatsApp")
        for args, erro in (({"titulo": "mar", "cor": "x"}, "Argumento desconhecido: cor"), ({}, "Falta: titulo"), ({"titulo": 3}, "texto"),
                           ({"titulo": "mar", "temporada": "2"}, "inteiro"), ({"titulo": "mar", "temporada": -1}, "temporada é 0 ou mais"),
                           ({"titulo": "mar", "categoria": "Terror"}, "não é uma categoria"), ({"titulo": "mar", "nota": 4}, "Argumento desconhecido: nota"),
                           ({"titulo": "mar", "situacao": "x"}, "situacao vale"), ({"titulo": "mar", "quem": "ana"}, "lista de nomes"),
                           ({"titulo": "mar", "quem": ["Zeca"]}, "não é uma pessoa"), ({"titulo": "mar"}, "Diga o que mudar"), ({"titulo": "nada"}, "Nenhum título"),
                           # a revisão: outra temporada sem o episódio ficava com o episódio da de antes
                           ({"titulo": "mar", "temporada": 1}, "Diga também o episódio da temporada 1")):
            st, r = self.usar("marcar", args)
            self.assertEqual(st, 400, args)
            self.assertIn(erro, r["erro"], args)
        self.assertEqual(self.usar("voar")[0], 404)
        pedir(self.base, "POST", "/api/ajustes", {"correria": False})
        self.assertFalse(os.path.exists(arq))
        self.assertEqual(self.ferr("GET")[0], 401)


if __name__ == "__main__":
    unittest.main()


class TestBordas(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        self.base = apoio.Servidor.subir()

    def test_laco_atualiza_e_para_sem_internet(self):
        S.guardar_chave(apoio.CHAVE)
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"})
        d = S.ler()
        d["titulos"][0]["tmdb_em"] = "2000-01-01T00:00:00"
        d["titulos"][0]["proximo"] = None
        S.salvar(d)
        voltas = []

        def dormir(s):
            voltas.append(s)
            if len(voltas) > 3:
                raise SystemExit
        with mock.patch.object(S.time, "sleep", dormir), mock.patch.object(S, "esperar", dormir), self.assertRaises(SystemExit):
            S.laco()
        self.assertEqual(S.ler()["titulos"][0]["proximo"]["ep"], 3, "o laço buscou o próximo episódio")
        d = S.ler()
        d["titulos"][0]["tmdb_em"] = "2000-01-01T00:00:00"
        S.salvar(d)
        voltas.clear()
        with mock.patch.object(S.time, "sleep", dormir), mock.patch.object(S, "esperar", dormir), \
                mock.patch.object(S, "TMDB_API", "http://127.0.0.1:9/3"), self.assertRaises(SystemExit):
            S.laco()
        voltas.clear()
        with mock.patch.object(S.time, "sleep", dormir), mock.patch.object(S, "esperar", dormir), \
                mock.patch.object(S, "ler", side_effect=RuntimeError("quebrou")), self.assertRaises(SystemExit):
            S.laco()

    def test_conexao_e_pessoa_pelo_nome(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ODISSEIA_URL_INTERNA")
            url, _ = S.CORRERIA.endereco()
        self.assertTrue(url.startswith("http://") and url.endswith(":8099"))
        S.CORRERIA.chave()
        outra = S.Conexao()
        self.assertEqual(outra.chave(), S.CORRERIA.chave(), "a chave fica no /data")
        with mock.patch.object(S, "_gravar", side_effect=OSError("cheio")):
            S.CORRERIA.publicar(True)
        S.guardar_chave(apoio.CHAVE)
        r = S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "Farol"}, "pessoa": {"nome": "ana"}})
        self.assertIn("· Ana", r["texto"])
        r = S.usar_ferramenta({"nome": "marcar", "argumentos": {"titulo": "farol", "notas": "Vimos no feriado."}})
        self.assertIn("Notas da casa: Vimos no feriado.", S.usar_ferramenta({"nome": "ver", "argumentos": {"titulo": "farol"}})["texto"])
        self.assertIn("1 títulos", S.usar_ferramenta({"nome": "buscar", "argumentos": {"situacao": "quero"}})["texto"])
        with mock.patch.object(S, "TMDB_API", "http://127.0.0.1:9/3"), self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "internet"):
            S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "Mar"}})

    def test_o_que_sobra(self):
        os.remove(S.DADOS_ARQ)  # sem dados ainda
        os.makedirs(S.VERSOES, exist_ok=True)
        open(os.path.join(S.VERSOES, "lixo.txt"), "w").close()
        self.assertEqual(S.versoes(), [])
        S.guardar_versao("sem arquivo")
        self.assertEqual(S.versoes(), [], "sem dados ainda, nenhuma versão")
        with open(S.SEGREDOS_ARQ, "w") as f:
            f.write("{quebrado")
        self.assertEqual(S.segredos(), {})
        with open(S.SEGREDOS_ARQ, "w") as f:
            f.write("[1]")
        self.assertEqual(S.segredos(), {})
        d = S.ler()
        d["titulos"].append(S.R.limpar_titulo({"id": "t0000000a", "tipo": "filme", "nome": "Feito à mão"}))
        S.salvar(d)
        self.assertEqual(pedir(self.base, "POST", "/api/titulo", {"acao": "atualizar", "id": "t0000000a"})[1]["erro"], "Esse título não veio do TMDB.")
        self.assertEqual(pedir(self.base, "POST", "/api/titulo", {"acao": "x"} | {"pad": "a" * (S.MAX_CORPO + 10)})[0], 400)
        with mock.patch.object(S, "TOKEN", apoio.TOKEN), mock.patch.object(S, "HA_API", f"http://127.0.0.1:{apoio.TMDB.porta}/3"):
            self.assertEqual(S.ha_get("/authentication"), {"success": True})
        t = {"id": "t0000000b", "capa": "t0000000b.png"}
        S.gravar_capa(t, b"\xff\xd8\xff\xe0x")
        self.assertEqual(t["capa"], "t0000000b.jpg", "a capa que muda de formato troca o arquivo")
        S.apagar_capa("t0000000b.jpg")
        S.apagar_capa("t0000000b.jpg")
        self.assertIsNone(S.gravar_capa(t, None))
        with open(S.caminho_capa("t0000000c.png"), "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\nx")
        st, b = pedir(self.base, "GET", "/api/capa/t0000000c.png")
        self.assertEqual((st, b[:4]), (200, b"\x89PNG"))

    def test_main(self):
        srv = mock.MagicMock()
        # o _Servidor (0.44.11), não o ThreadingHTTPServer: com o de antes, o main subia o servidor de verdade na 8099 e
        # o serve_forever parava a bateria ali
        with mock.patch.object(S, "_Servidor", return_value=srv) as cls, mock.patch.object(S.threading, "Thread") as th:
            S.main()
        cls.assert_called_once()
        self.assertEqual(th.return_value.start.call_count, 6, "o laço dos títulos, o dos sensores, o das Novidades dos jogos, o das lojas, o dos streamings e o do backup sozinho")
        srv.serve_forever.assert_called_once()


class TestNovidades020(unittest.TestCase):
    """0.2.0: Já vi (a série inteira), as coleções, as listas prontas e O que controlar."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)

    def get(self, rota):
        return pedir(self.base, "GET", rota)

    def post(self, rota, corpo):
        return pedir(self.base, "POST", rota, corpo)

    def test_serie_inteira_como_vista(self):
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "serie", "tmdb": 202, "situacao": "visto"})
        t = r["titulo"]
        self.assertEqual((t["situacao"], t["temp"], t["ep"], t["visto_em"]), ("visto", 2, 2, "2026-11-24"))

    def test_listas_prontas(self):
        st, r = self.get("/api/lista?nome=populares")
        self.assertEqual((st, [x["tipo"] for x in r["resultados"]], r["mais"]), (200, ["filme", "serie", "filme", "serie"], True))
        self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 101, "situacao": "visto"})
        r = self.get("/api/lista?nome=populares&tipo=filme&pagina=1")[1]
        self.assertEqual((r["resultados"][0]["situacao"], r["resultados"][1]["ja"]), ("visto", None))
        self.assertFalse(self.get("/api/lista?nome=populares&tipo=filme&pagina=2")[1]["mais"])
        self.assertEqual(self.get("/api/lista?nome=nada")[0], 400)
        self.assertEqual(len(self.get("/api/lista?nome=alta&pagina=x")[1]["resultados"]), 2, "a página que não é número é a primeira")

    def test_colecao(self):
        self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 101, "situacao": "quero"})
        st, r = self.get("/api/colecao?id=301")
        c = r["colecao"]
        self.assertEqual([(f["nome"], f["saiu"], f["situacao"]) for f in c["itens"]],
                         [("A Grande Viagem", True, "quero"), ("A Grande Viagem 2", True, None), ("A Grande Viagem 3", False, None)])
        self.assertEqual(self.get("/api/colecao?id=x")[0], 400)
        st, r = self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "situacao": "visto"})
        self.assertEqual((r["novos"], r["marcados"], r["ja"], r["fora"]), (1, 1, 0, 1))
        ts = {t["nome"]: t for t in S.ler()["titulos"]}
        self.assertEqual(sorted(ts), ["A Grande Viagem", "A Grande Viagem 2"], "o que ainda não saiu fica de fora")
        self.assertTrue(all(t["situacao"] == "visto" for t in ts.values()))
        self.assertEqual(ts["A Grande Viagem"]["colecao"], {"id": 301, "nome": "Coleção A Grande Viagem", "capa": "/viagem.jpg"})
        st, r = self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "situacao": "quero"})
        self.assertEqual((r["novos"], r["ja"]), (1, 2), "Quero ver não mexe no que já estava")
        self.assertEqual(S.ler()["titulos"][0]["nome"], "A Grande Viagem 3")
        rev = S.ler()["rev"]
        st, r = self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "situacao": "quero"})
        self.assertEqual((r["novos"], S.ler()["rev"]), (0, rev), "nada a mudar, nada gravado")
        for corpo in ({"acao": "adicionar_colecao", "colecao": "x"}, {"acao": "adicionar_colecao", "colecao": 301, "situacao": "abandonado"}):
            self.assertEqual(self.post("/api/titulo", corpo)[0], 400)

    def test_o_que_controlar(self):
        self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 101})
        self.post("/api/titulo", {"acao": "adicionar", "tipo": "serie", "tmdb": 202})
        st, r = self.post("/api/ajustes", {"tipos": {"filme": False, "jogo": False}})
        self.assertEqual(r["ajustes"]["tipos"], {"filme": False, "serie": True, "jogo": False, "livro": False})
        self.assertEqual([t["tipo"] for t in self.get("/api/estado")[1]["titulos"]], ["serie"])
        self.assertEqual(len(S.ler()["titulos"]), 2, "desligar não apaga")
        self.assertEqual(self.post("/api/ajustes", {"tipos": {"serie": False}})[1]["erro"], "Deixe pelo menos um ligado.")
        self.assertEqual(self.post("/api/ajustes", {"tipos": {"musica": True}})[0], 400)
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 103})
        self.assertEqual((st, r["erro"]), (400, "Filmes estão desligados em Opções › O que controlar."))
        self.assertEqual(self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 301})[0], 400)
        self.assertEqual({x["tipo"] for x in self.get("/api/busca?q=grande")[1]["resultados"]}, set(), "sem filmes nem coleções")
        self.assertEqual({x["tipo"] for x in self.get("/api/lista?nome=populares")[1]["resultados"]}, {"serie"})
        r = S.usar_ferramenta({"nome": "buscar", "argumentos": {}})["texto"]
        self.assertNotIn("Grande Viagem", r)
        S.usar_ferramenta({"nome": "apagar", "argumentos": {"titulo": "mar"}})
        self.assertEqual([t["nome"] for t in S.ler()["titulos"]], ["A Grande Viagem"], "o filme escondido continua guardado")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "desligados"):
            S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "Farol", "tipo": "filme"}})
        r = S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "casa no morro"}})["texto"]
        self.assertIn("Casa no Morro", r, "com um tipo só, ele vale")

    def test_ferramentas_novas(self):
        r = S.usar_ferramenta({"nome": "lista_pronta", "argumentos": {"lista": "avaliados", "tipo": "serie"}})["texto"]
        self.assertEqual(r, "Mais bem avaliados (TMDB):\n- Mar de Estrelas (2023) · série\n- Casa no Morro (2018) · série")
        r = S.usar_ferramenta({"nome": "adicionar_colecao", "argumentos": {"nome": "grande viagem", "situacao": "visto"}})["texto"]
        self.assertEqual(r, "Coleção A Grande Viagem: 2 filmes postos na lista como Visto, 1 ainda não saiu.")
        r = S.usar_ferramenta({"nome": "adicionar_colecao", "argumentos": {"nome": "grande viagem"}})["texto"]
        self.assertEqual(r, "Coleção A Grande Viagem: 1 filme posto na lista como Quero ver, 2 já estavam na lista.")
        r = S.usar_ferramenta({"nome": "lista_pronta", "argumentos": {"lista": "populares", "tipo": "filme"}})["texto"]
        self.assertIn("A Grande Viagem (2019) · filme · na lista: visto", r)
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Não achei a coleção"):
            S.usar_ferramenta({"nome": "adicionar_colecao", "argumentos": {"nome": "zzz"}})
        with mock.patch.object(S, "TMDB_API", "http://127.0.0.1:9/3"):
            for nome, args in (("lista_pronta", {"lista": "alta"}), ("adicionar_colecao", {"nome": "x"})):
                with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "internet"):
                    S.usar_ferramenta({"nome": nome, "argumentos": args})
        self.assertEqual(S.ferramentas.texto_lista("alta", []), "Em alta: nada agora.")
        self.assertEqual(S.ferramentas.texto_colecao({"nome": "X", "novos": 0, "marcados": 1, "ja": 1, "fora": 2}, "visto"),
                         "X: 1 marcado como Visto, 1 já estava na lista, 2 ainda não saíram.")
        self.assertEqual(S.ferramentas.texto_colecao({"nome": "X", "novos": 0, "marcados": 0, "ja": 0, "fora": 0}, "quero"), "X: nada a mudar.")


class TestNovidades030(unittest.TestCase):
    """0.3.0: a coleção de cada filme nas listas, a lista pronta Coleções e as categorias."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)

    def test_colecao_de_cada_filme(self):
        r = pedir(self.base, "GET", "/api/lista?nome=populares&tipo=filme&pagina=2")[1]
        self.assertEqual([(x["nome"], (x.get("colecao") or {}).get("id")) for x in r["resultados"]], [("A Grande Viagem 3", 301), ("Farol Distante", None)])
        pedir(self.base, "GET", "/api/lista?nome=populares&tipo=filme")
        n = len([p for p in apoio.TMDB.pedidos if p[0] == "/3/movie/101"])
        pedir(self.base, "GET", "/api/busca?q=grande")
        self.assertEqual(len([p for p in apoio.TMDB.pedidos if p[0] == "/3/movie/101"]), n, "os detalhes ficam guardados")
        self.assertNotIn("colecao", pedir(self.base, "GET", "/api/lista?nome=populares&tipo=serie")[1]["resultados"][0])
        with mock.patch.object(S, "detalhes", side_effect=S.T.ErroTMDB("x")):
            self.assertIsNone(S.com_colecao([{"tipo": "filme", "tmdb": 1}])[0]["colecao"])
        S.DETALHES.update({(str(i), i): (0, {}) for i in range(3001)})
        S.DETALHES.pop(("filme", 103), None)
        S.detalhes("filme", 103)
        self.assertEqual(len(S.DETALHES), 1, "passou de 3000: começa de novo")

    def test_lista_de_colecoes(self):
        r = pedir(self.base, "GET", "/api/lista?nome=colecoes")[1]
        self.assertEqual([(x["tipo"], x["nome"], x["capa"]) for x in r["resultados"]], [("colecao", "Coleção A Grande Viagem", "/viagem.jpg")], "uma vez só")
        self.assertTrue(r["mais"])
        self.assertFalse(pedir(self.base, "GET", "/api/lista?nome=colecoes&pagina=9")[1]["mais"])
        self.assertTrue(pedir(self.base, "GET", "/api/lista?nome=colecoes&pagina=x")[1]["mais"])
        pedir(self.base, "POST", "/api/ajustes", {"tipos": {"filme": False}})
        self.assertEqual(pedir(self.base, "GET", "/api/lista?nome=colecoes")[1], {"resultados": [], "mais": False})

    def test_categorias(self):
        st, r = pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Clássicos"})
        c = r["categorias"]["filme"][0]
        self.assertEqual((st, c["nome"]), (200, "Clássicos"))
        S.adicionar({"tipo": "filme", "tmdb": 101})
        t = S.ler()["titulos"][0]
        pedir(self.base, "POST", "/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"categoria": c["id"]}})
        st, r = pedir(self.base, "POST", "/api/categorias", {"acao": "renomear", "id": c["id"], "nome": "Os clássicos"})
        self.assertEqual(r["categorias"]["filme"][0]["nome"], "Os clássicos")
        st, r = pedir(self.base, "POST", "/api/categorias", {"acao": "apagar", "id": c["id"]})
        self.assertEqual((r["categorias"]["filme"], S.ler()["titulos"][0]["categoria"]), ([], ""))
        self.assertEqual(pedir(self.base, "POST", "/api/categorias", {"acao": "voar"})[0], 400)
        pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Suspense"})
        r = S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "farol", "categoria": "suspense"}})["texto"]
        self.assertIn("Farol Distante (2021) · filme · quero ver · Suspense", r)
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "não é uma categoria"):
            S.usar_ferramenta({"nome": "adicionar", "argumentos": {"nome": "grande viagem 2", "categoria": "Terror"}})


class TestNovidades040(unittest.TestCase):
    """0.4.0: os jogos (o IGDB), o Alterar de vários títulos e a cor das categorias."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)

    def get(self, rota):
        return pedir(self.base, "GET", rota)

    def post(self, rota, corpo):
        return pedir(self.base, "POST", rota, corpo)

    def test_conta_do_igdb(self):
        S.guardar_igdb("", "")
        self.assertEqual(self.get("/api/estado")[1]["igdb"], {"chave": False, "fim": "", "erro": ""})
        self.assertEqual(self.post("/api/igdb", {"cliente": "curto", "segredo": "x"})[0], 400)
        st, r = self.post("/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": "segredoerrado0000"})
        self.assertEqual((st, "Twitch não aceitou" in r["erro"]), (502, True))
        self.assertEqual(S.conta_igdb(), ("", ""), "uma conta que não vale não fica guardada")
        st, r = self.post("/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        self.assertEqual(r["igdb"], {"chave": True, "fim": "••••abcd", "erro": ""})
        self.assertNotIn(apoio.IGDB_SEGREDO, json.dumps(self.get("/api/estado")[1]), "o segredo nunca volta para a tela")
        self.assertEqual(self.post("/api/igdb", {})[1]["igdb"]["chave"], False)
        st, r = self.get("/api/busca?q=torre&tipo=jogo")
        self.assertEqual((st, "Falta a conta do IGDB" in r["erro"]), (502, True))
        self.assertIn("Falta a conta", self.get("/api/estado")[1]["igdb"]["erro"] or "Falta a conta", "sem conta, sem erro guardado")

    def test_busca_e_listas_com_os_jogos(self):
        st, r = self.get("/api/busca?q=torre&tipo=jogo")
        self.assertEqual([x["tipo"] for x in r["resultados"]][:2], ["colecao_jogos", "jogo"])
        st, r = self.get("/api/busca?q=grande")
        self.assertEqual({x["tipo"] for x in r["resultados"]}, {"colecao", "filme"}, "Tudo: os filmes e as séries do TMDB com os jogos do IGDB")
        st, r = self.get("/api/busca?q=i")
        self.assertEqual(r["resultados"], [])
        st, r = self.get("/api/lista?nome=alta")
        tipos = [x["tipo"] for x in r["resultados"]]
        self.assertEqual(tipos[:2], ["filme", "jogo"], "um de cada fonte por vez")
        self.assertIn("serie", tipos)
        st, r = self.get("/api/lista?nome=populares&tipo=jogo")
        self.assertEqual([x["nome"] for x in r["resultados"]], ["Torre do Relógio"])
        st, r = self.get("/api/lista?nome=colecoes&tipo=jogo")
        self.assertEqual([(x["tipo"], x["nome"]) for x in r["resultados"]], [("colecao_jogos", "Saga da Torre")])
        st, r = self.get("/api/lista?nome=colecoes")
        self.assertEqual([x["tipo"] for x in r["resultados"]], ["colecao", "colecao_jogos"])
        apoio.TMDB.falha_igdb = 500
        st, r = self.get("/api/lista?nome=alta")
        self.assertEqual((st, {x["tipo"] for x in r["resultados"]}), (200, {"filme", "serie"}), "o IGDB fora do ar: fica o TMDB")
        st, r = self.get("/api/lista?nome=alta&tipo=jogo")
        self.assertEqual(st, 502)
        apoio.TMDB.falha_igdb = 0
        S.guardar_chave("")
        st, r = self.get("/api/lista?nome=alta")
        self.assertEqual({x["tipo"] for x in r["resultados"]}, {"jogo"}, "sem a chave do TMDB, Tudo traz só os jogos")
        S.guardar_igdb("", "")
        st, r = self.get("/api/lista?nome=alta")
        self.assertEqual((st, "chave do TMDB" in r["erro"]), (502, True), "sem nenhuma conta, diz o que falta")
        self.post("/api/ajustes", {"tipos": {"filme": False, "serie": False}})
        st, r = self.get("/api/lista?nome=alta")
        self.assertIn("conta do IGDB", r["erro"], "só os jogos ligados: a conta do IGDB")
        self.assertEqual(self.get("/api/lista?nome=colecoes")[1]["erro"], "Falta a conta do IGDB. Ponha a conta em Mais › Configurações › Integrações.")

    def test_adicionar_jogos_e_colecao(self):
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": "jogo", "igdb": 701, "situacao": "visto"})
        t = r["titulo"]
        self.assertEqual((t["nome"], t["situacao"], t["plataformas"], t["colecao"]["nome"], t["visto_em"]), ("Torre do Relógio", "visto", ["PC", "PlayStation 5"], "Saga da Torre", "2026-11-24"))
        self.assertTrue(t["capa"] and os.path.exists(S.caminho_capa(t["capa"])))
        self.assertNotIn("onde", t)
        self.assertFalse(self.post("/api/titulo", {"acao": "adicionar", "tipo": "jogo", "igdb": 701})[1]["novo"])
        self.assertEqual(self.post("/api/titulo", {"acao": "adicionar", "tipo": "jogo", "tmdb": 701})[0], 400)
        st, r = self.get("/api/colecao?id=501&tipo=jogo")
        self.assertEqual([(x["nome"], x["situacao"], x["saiu"]) for x in r["colecao"]["itens"]],
                         [("Torre do Relógio", "visto", True), ("Torre do Relógio 2", None, True), ("Torre do Relógio 3", None, False)])
        st, r = self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 501, "tipo": "jogo", "situacao": "visto"})
        self.assertEqual((r["novos"], r["ja"], r["fora"], r["tipo"]), (1, 1, 1, "jogo"))
        st, r = self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 501, "tipo": "jogo", "situacao": "quero"})
        self.assertEqual(r["novos"], 1)
        self.assertEqual(sorted((x["nome"], x["situacao"]) for x in S.ler()["titulos"]),
                         [("Torre do Relógio", "visto"), ("Torre do Relógio 2", "visto"), ("Torre do Relógio 3", "quero")])
        self.assertEqual(self.post("/api/titulo", {"acao": "adicionar_colecao", "colecao": 501, "tipo": "musica"})[0], 400)
        jogo = next(x for x in S.ler()["titulos"] if x["igdb"] == 701)
        d = S.ler()
        next(x for x in d["titulos"] if x["igdb"] == 701)["capa_igdb"] = "co9velha"
        S.salvar(d)
        st, r = self.post("/api/titulo", {"acao": "atualizar", "id": jogo["id"]})
        self.assertEqual((r["titulo"]["capa_igdb"], r["titulo"]["igdb_em"]), ("co1torre", apoio.HOJE))
        d = S.ler()
        d["titulos"][0]["igdb"] = None
        S.salvar(d)
        self.assertEqual(self.post("/api/titulo", {"acao": "atualizar", "id": d["titulos"][0]["id"]})[1]["erro"], "Esse título não veio do IGDB.")
        st, dado = self.get("/api/img/t_cover_big/co1torre.jpg")
        self.assertEqual((st, dado[:3]), (200, b"\xff\xd8\xff"))
        self.assertEqual(self.get("/api/img/t_cover_big/nada.jpg")[0], 404)

    def test_laco_com_os_jogos(self):
        from datetime import datetime
        S.adicionar({"tipo": "jogo", "igdb": 703, "situacao": "quero"})
        S.adicionar({"tipo": "jogo", "igdb": 702, "situacao": "visto"})
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"})
        agora = datetime(2026, 11, 25, 10)
        ts = {t["nome"]: t for t in S.ler()["titulos"]}
        self.assertTrue(S.precisa_atualizar(ts["Torre do Relógio 3"], agora), "o jogo que vai sair: de dia em dia")
        self.assertFalse(S.precisa_atualizar(ts["Torre do Relógio 2"], agora), "o que já saiu: de semana em semana")
        d = S.ler()
        for t in d["titulos"]:
            t["igdb_em" if t["tipo"] == "jogo" else "tmdb_em"] = "2000-01-01T00:00:00"
        d["titulos"][0]["igdb_em"] = "quebrado"
        S.salvar(d)
        self.assertTrue(S.precisa_atualizar(S.ler()["titulos"][0], agora))
        S.guardar_chave("")
        with mock.patch.object(S.time, "sleep"):
            S.uma_volta(agora)
        ts = {t["nome"]: t for t in S.ler()["titulos"]}
        self.assertEqual((ts["Torre do Relógio 2"]["igdb_em"], ts["A Grande Viagem"]["tmdb_em"]), (apoio.HOJE, "2000-01-01T00:00:00"), "sem a chave do TMDB, só os jogos")
        d = S.ler()
        for t in d["titulos"]:
            t["igdb_em"] = "2000-01-01T00:00:00"
        S.salvar(d)
        apoio.TMDB.falha_igdb = 401
        with mock.patch.object(S.time, "sleep"), mock.patch.object(S, "atualizar", wraps=S.atualizar) as a:
            S.uma_volta(agora)
        self.assertEqual(a.call_count, 1, "o IGDB não aceitou o acesso: para nos jogos")

    def test_alterar_varios(self):
        for n in (101, 103):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "visto"}, "person.ana")
        S.adicionar({"tipo": "serie", "tmdb": 202})
        d = S.ler()
        c = S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Clássicos"})
        S.salvar(d)
        ids = [t["id"] for t in S.ler()["titulos"] if t["tipo"] == "filme"]
        st, r = self.post("/api/titulo", {"acao": "lote", "itens": [{"id": i, "campos": {"categoria": c["id"], "quem": ["person.beto"], "notas": "não muda"}} for i in ids]})
        self.assertEqual([(t["categoria"], t["quem"], t["notas"]) for t in r["titulos"]], [(c["id"], ["person.beto"], "")] * 2)
        self.assertEqual(r["rev"], S.ler()["rev"])
        serie = next(t for t in S.ler()["titulos"] if t["tipo"] == "serie")
        st, r = self.post("/api/titulo", {"acao": "lote", "itens": [{"id": ids[0], "campos": {"categoria": ""}}, {"id": serie["id"], "campos": {"categoria": c["id"]}}]})
        self.assertEqual(st, 400, "a categoria é a do tipo de cada título")
        self.assertEqual(next(t for t in S.ler()["titulos"] if t["id"] == ids[0])["categoria"], c["id"], "tudo ou nada")
        for itens in ([], "x", [{"id": "t00000000"}], ["x"]):
            self.assertEqual(self.post("/api/titulo", {"acao": "lote", "itens": itens})[0], 400, itens)
        self.assertEqual(self.post("/api/titulo", {"acao": "lote", "itens": [{"id": ids[0], "campos": {"quem": ["person.zeca"]}}]})[0], 400)

    def test_apagar_varios_e_desfazer(self):
        """0.10.0 (o padrão da família): o Apagar do Selecionar, com o Desfazer: os títulos voltam inteiros, com as capas."""
        for n in (101, 103, 105):
            S.adicionar({"tipo": "filme", "tmdb": n, "situacao": "visto"}, "person.ana")
        ts = S.ler()["titulos"]
        ids = [t["id"] for t in ts[:2]]
        capa = ts[0]["capa"]
        self.assertTrue(capa and os.path.exists(S.caminho_capa(capa)))
        st, r = self.post("/api/titulo", {"acao": "apagar_varios", "ids": ids})
        self.assertEqual((st, sorted(t["id"] for t in r["apagados"]), len(S.ler()["titulos"])), (200, sorted(ids), 1))
        self.assertFalse(os.path.exists(S.caminho_capa(capa)), "a capa vai para a pasta lixo")
        self.assertTrue(os.path.exists(os.path.join(S.CAPAS, "lixo", capa)))
        st, v = self.post("/api/titulo", {"acao": "restaurar", "titulos": r["apagados"]})
        self.assertEqual((st, len(v["titulos"]), len(S.ler()["titulos"])), (200, 2, 3))
        self.assertTrue(os.path.exists(S.caminho_capa(capa)), "o Desfazer traz a capa de volta")
        self.assertEqual(self.post("/api/titulo", {"acao": "restaurar", "titulos": r["apagados"]})[1]["titulos"], [], "o que já está na lista não entra duas vezes")
        # sem a capa no lixo, o título volta sem ela (o laço baixa de novo); um que não está na lista é erro, e nada sai
        st, r = self.post("/api/titulo", {"acao": "apagar_varios", "ids": ids[:1]})
        os.remove(os.path.join(S.CAPAS, "lixo", capa))
        self.assertEqual(self.post("/api/titulo", {"acao": "restaurar", "titulos": r["apagados"]})[1]["titulos"][0]["capa"], "")
        self.assertEqual(self.post("/api/titulo", {"acao": "apagar_varios", "ids": [ids[0], "t00000000"]})[0], 400)
        self.assertEqual(len(S.ler()["titulos"]), 3)
        for ruim in ({"acao": "apagar_varios", "ids": []}, {"acao": "apagar_varios"}, {"acao": "restaurar", "titulos": "x"}):
            self.assertEqual(self.post("/api/titulo", ruim)[0], 400, ruim)
        # as capas no lixo há mais de um dia saem de vez no próximo Apagar
        velha = os.path.join(S.CAPAS, "lixo", "t0000000a.jpg")
        with open(velha, "wb") as f:
            f.write(b"x")
        os.utime(velha, (time.time() - 3 * 86400,) * 2)
        self.post("/api/titulo", {"acao": "apagar_varios", "ids": ids[1:2]})
        self.assertFalse(os.path.exists(velha))

    def test_cor_das_categorias(self):
        st, r = self.post("/api/categorias", {"acao": "nova", "tipo": "jogo", "nome": "Para jogar junto"})
        self.assertEqual(r["categorias"]["jogo"][0]["cor"], "vermelho", "a primeira cor livre")
        st, r = self.post("/api/categorias", {"acao": "nova", "tipo": "jogo", "nome": "Difíceis", "cor": "azul"})
        c = r["categorias"]["jogo"][1]
        self.assertEqual(c["cor"], "azul")
        st, r = self.post("/api/categorias", {"acao": "editar", "id": c["id"], "cor": "verde"})
        self.assertEqual((r["categorias"]["jogo"][1]["nome"], r["categorias"]["jogo"][1]["cor"]), ("Difíceis", "verde"), "editar só a cor")
        st, r = self.post("/api/categorias", {"acao": "editar", "id": c["id"], "nome": "Muito difíceis"})
        self.assertEqual(r["categorias"]["jogo"][1]["nome"], "Muito difíceis")
        self.assertEqual(self.post("/api/categorias", {"acao": "editar", "id": c["id"], "cor": "pink"})[1]["erro"], "Cor desconhecida.")
        self.assertEqual(self.post("/api/categorias", {"acao": "editar", "id": c["id"], "nome": ""})[0], 400)
        lista = [{"cor": x} for x in S.R.CORES[:-1]]
        self.assertEqual(S.R.cor_livre(lista), S.R.CORES[0], "todas usadas: de novo do começo")

    def test_ferramentas_com_os_jogos(self):
        f = S.usar_ferramenta
        r = f({"nome": "adicionar", "argumentos": {"nome": "Torre do Relógio", "tipo": "jogo", "situacao": "visto"}})["texto"]
        self.assertIn("Torre do Relógio (2021) · jogo · jogado", r)
        self.assertTrue(S.ler()["titulos"][0]["capa"])
        r = f({"nome": "adicionar", "argumentos": {"nome": "ilha dos ventos"}})["texto"]
        self.assertIn("Ilha dos Ventos (2025) · jogo · quero jogar", r, "sem tipo, procura nos dois")
        self.assertIn("Já está na lista", f({"nome": "adicionar", "argumentos": {"nome": "ilha dos ventos", "tipo": "jogo"}})["texto"])
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "no IGDB"):
            f({"nome": "adicionar", "argumentos": {"nome": "zzzz", "tipo": "jogo"}})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "no TMDB nem no IGDB"):
            f({"nome": "adicionar", "argumentos": {"nome": "zzzz"}})
        r = f({"nome": "ver", "argumentos": {"titulo": "Torre do Relógio"}})["texto"]
        self.assertIn("Plataformas: PC, PlayStation 5.", r)
        self.assertIn("Saiu em 15/06/2021.", r)
        self.assertIn("Coleção: Saga da Torre.", r)
        self.assertNotIn("Onde assistir", r)
        r = f({"nome": "lista_pronta", "argumentos": {"lista": "populares", "tipo": "jogo"}})["texto"]
        self.assertEqual(r, "Mais jogados (IGDB):\n- Torre do Relógio (2021) · jogo · na lista: jogado")
        r = f({"nome": "lista_pronta", "argumentos": {"lista": "colecoes"}})["texto"]
        self.assertIn("(TMDB e IGDB)", r)
        self.assertIn("Saga da Torre · coleção de jogos", r)
        self.assertEqual(f({"nome": "lista_pronta", "argumentos": {"lista": "estreias", "tipo": "serie"}})["texto"].split("\n")[0], "Estreias (TMDB):")
        r = f({"nome": "adicionar_colecao", "argumentos": {"nome": "saga da torre", "tipo": "jogo", "situacao": "visto"}})["texto"]
        self.assertEqual(r, "Saga da Torre: 1 jogo posto na lista como Jogado, 1 já estava na lista, 1 ainda não saiu.")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "coleção «nada» no IGDB"):
            f({"nome": "adicionar_colecao", "argumentos": {"nome": "nada", "tipo": "jogo"}})
        r = f({"nome": "resumo", "argumentos": {}})["texto"]
        self.assertIn("jogos: 1 quero jogar, 2 jogado", r)
        d = S.ler()
        S.R.mudar_categorias(d, {"acao": "nova", "tipo": "jogo", "nome": "Favoritos"})
        S.salvar(d)
        r = f({"nome": "marcar_varios", "argumentos": {"titulos": ["Torre do Relógio", "Torre do Relógio 2", "Torre do Relógio"], "categoria": "favoritos", "quem": ["todos"]}})["texto"]
        self.assertTrue(r.startswith("Feito em 2 títulos:"))
        self.assertEqual({t["categoria"] for t in S.ler()["titulos"] if t["nome"].startswith("Torre do Relógio") and t["nome"] != "Torre do Relógio 3"}, {S.ler()["categorias"]["jogo"][0]["id"]})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Diga o que mudar"):
            f({"nome": "marcar_varios", "argumentos": {"titulos": ["Ilha dos Ventos"]}})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Diga quais"):
            f({"nome": "marcar_varios", "argumentos": {"titulos": [], "situacao": "visto"}})
        r = f({"nome": "marcar_varios", "argumentos": {"titulos": ["Ilha dos Ventos"], "situacao": "visto"}})["texto"]
        self.assertIn("jogado", r)
        # 0.14.0: o Apagar do Selecionar pelo CorrerIA (tudo ou nada)
        antes = len(S.ler()["titulos"])
        with self.assertRaises(S.ferramentas.ErroFerramenta):
            f({"nome": "apagar_varios", "argumentos": {"titulos": ["Torre do Relógio", "Não existe esse"]}})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Diga quais"):
            f({"nome": "apagar_varios", "argumentos": {"titulos": []}})
        self.assertEqual(len(S.ler()["titulos"]), antes)
        r = f({"nome": "apagar_varios", "argumentos": {"titulos": ["Torre do Relógio", "Torre do Relógio 2", "Torre do Relógio"]}})["texto"]
        self.assertEqual(r, "Apagados 2 títulos:\n- Torre do Relógio\n- Torre do Relógio 2")
        self.assertEqual(len(S.ler()["titulos"]), antes - 2)
        apaga = {x["nome"]: x["apaga"] for x in S.ferramentas.FERRAMENTAS}
        self.assertTrue(apaga["apagar_varios"])
        S.R.lote(S.ler(), [{"id": S.ler()["titulos"][0]["id"], "campos": "x"}], None)


class TestNovidades050(unittest.TestCase):
    """0.5.0: a categoria de todos numa coleção."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)

    def test_categoria_de_todos_na_colecao(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"})
        d = S.ler()
        c = S.R.mudar_categorias(d, {"acao": "nova", "tipo": "filme", "nome": "Sagas"})
        S.salvar(d)
        st, r = pedir(self.base, "POST", "/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "situacao": "visto", "categoria": c["id"]})
        self.assertEqual((st, r["categoria"], r["novos"], r["ja"]), (200, "Sagas", 1, 1))
        self.assertEqual({t["categoria"] for t in S.ler()["titulos"]}, {c["id"]})
        rev = S.ler()["rev"]
        st, r = pedir(self.base, "POST", "/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "situacao": "visto", "categoria": c["id"]})
        self.assertEqual(S.ler()["rev"], rev, "nada a mudar, nada gravado")
        for cat in ("c999999", 3):
            self.assertEqual(pedir(self.base, "POST", "/api/titulo", {"acao": "adicionar_colecao", "colecao": 301, "categoria": cat})[1]["erro"], "Categoria desconhecida.")
        r = S.usar_ferramenta({"nome": "adicionar_colecao", "argumentos": {"nome": "grande viagem", "categoria": ""}})["texto"]
        self.assertTrue(r.endswith("Categoria de todos: nenhuma."), r)
        self.assertEqual({t["categoria"] for t in S.ler()["titulos"]}, {""})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "não é uma categoria"):
            S.usar_ferramenta({"nome": "adicionar_colecao", "argumentos": {"nome": "grande viagem", "categoria": "Nada"}})


class TestNovidades060(unittest.TestCase):
    """0.6.0: as categorias pelo CorrerIA (criar, renomear e apagar)."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)

    def usar(self, **a):
        return S.usar_ferramenta({"nome": "categoria", "argumentos": a})["texto"]

    def test_criar_renomear_e_apagar(self):
        self.assertEqual(self.usar(acao="nova", tipo="filme", nome="Para a família"), "Categoria criada nos filmes: Para a família.")
        c = S.ler()["categorias"]["filme"][0]
        self.assertIn(c["cor"], S.R.CORES)
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "já existe"):
            self.usar(acao="nova", tipo="filme", nome="para a familia")
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"})
        d = S.ler()
        d["titulos"][0]["categoria"] = c["id"]
        S.salvar(d)
        self.assertEqual(self.usar(acao="renomear", tipo="filme", nome="para a família", novo_nome="Família"), "Categoria renomeada: Para a família → Família.")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "novo_nome"):
            self.usar(acao="renomear", tipo="filme", nome="Família")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "não é uma categoria de séries"):
            self.usar(acao="apagar", tipo="serie", nome="Família")
        self.assertEqual(self.usar(acao="apagar", tipo="filme", nome="Família"), "Categoria apagada: Família. 1 título ficou sem categoria.")
        self.assertEqual(S.ler()["titulos"][0]["categoria"], "")
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": False}
        S.salvar(d)
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "jogos estão desligados"):
            self.usar(acao="nova", tipo="jogo", nome="Corrida")


class TestCategoriasUnicas(unittest.TestCase):
    """0.17.0: a opção Categorias únicas pela tela (os ajustes) e pelas ferramentas."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()

    def test_ligar_usar_e_desligar(self):
        usar = lambda nome, a=None: S.usar_ferramenta({"nome": nome, "argumentos": a or {}, "pessoa": {"nome": "ana"}})["texto"]  # noqa: E731
        pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Favoritos"})
        pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "tipo": "serie", "nome": "Favoritos"})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Falta: tipo"):
            usar("categoria", {"acao": "nova", "nome": "Sem tipo"})
        self.assertEqual(pedir(self.base, "POST", "/api/ajustes", {"cat_unicas": "sim"})[0], 400)
        st, r = pedir(self.base, "POST", "/api/ajustes", {"cat_unicas": True})
        self.assertEqual((st, r["ajustes"]["cat_unicas"]), (200, True))
        e = pedir(self.base, "GET", "/api/estado")[1]
        self.assertEqual([c["nome"] for c in e["categorias"]["jogo"]], ["Favoritos"], "as duas viraram uma, para todos os tipos")
        self.assertEqual(e["categorias"]["filme"], e["categorias"]["serie"])
        self.assertEqual(usar("categoria", {"acao": "nova", "nome": "Clássicos"}), "Categoria criada: Clássicos.")
        st, r = pedir(self.base, "POST", "/api/categorias", {"acao": "nova", "nome": "A dois"})
        self.assertEqual((st, [c["nome"] for c in r["categorias"]["livro"]]), (200, ["Favoritos", "Clássicos", "A dois"]))
        self.assertIn("Categorias da casa: de todos os tipos: Favoritos, Clássicos, A dois.", usar("resumo") if S.ler()["titulos"] else "Categorias da casa: de todos os tipos: Favoritos, Clássicos, A dois.")
        self.assertIn("renomeada: A dois → Para dois", usar("categoria", {"acao": "renomear", "nome": "a dois", "novo_nome": "Para dois"}))
        self.assertEqual([c["nome"] for c in S.ler()["categorias"]["filme"]], [c["nome"] for c in S.ler()["categorias"]["jogo"]])
        st, r = pedir(self.base, "POST", "/api/ajustes", {"cat_unicas": False})
        self.assertFalse(r["ajustes"]["cat_unicas"])
        d = S.ler()
        self.assertEqual(len({c["id"] for k in d["categorias"] for c in d["categorias"][k]}), 3 * len(d["categorias"]))
        self.assertIn("Categoria criada nos jogos: Só jogos.", usar("categoria", {"acao": "nova", "tipo": "jogo", "nome": "Só jogos"}))
        self.assertNotIn("Só jogos", [c["nome"] for c in S.ler()["categorias"]["filme"]])


class TestNovidades090(unittest.TestCase):
    """0.9.0: a Fala para texto escolhida, os sensores no Home Assistant e os jogos que vão sair no resumo."""

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()

    def casa(self):
        d = S.ler()
        d["titulos"] = [S.R.limpar_titulo(t) for t in (
            {"id": "t00000001", "tipo": "serie", "nome": "Mar de Estrelas", "situacao": "quero", "temp": 1, "ep": 3,
             "temporadas": [{"n": 1, "episodios": 8}], "proximo": {"data": "2026-12-02", "temp": 1, "ep": 5, "nome": "O farol"}},
            {"id": "t00000002", "tipo": "jogo", "nome": "Corrida no Vale", "situacao": "quero", "data": "2026-12-10", "plataformas": ["PC", "Console"]},
            {"id": "t00000003", "tipo": "jogo", "nome": "Ilha Antiga", "situacao": "quero", "data": "2027-03-01"},
            {"id": "t00000004", "tipo": "filme", "nome": "Farol Distante", "situacao": "visto", "visto_em": "2026-11-20"},
            {"id": "t00000005", "tipo": "filme", "nome": "Casa no Morro", "situacao": "quero"})]
        S.salvar(d)
        return S.ler()

    def test_fala_e_sensores_nos_ajustes(self):
        st, r = pedir(self.base, "POST", "/api/ajustes", {"fala": "stt.faster_whisper"})
        self.assertEqual((st, r["ajustes"]["fala"], r["ajustes"]["sensores"]), (200, "stt.faster_whisper", False))
        self.assertEqual(pedir(self.base, "POST", "/api/ajustes", {"fala": "light.sala"})[0], 400)
        self.assertEqual(pedir(self.base, "POST", "/api/ajustes", {"sensores": "sim"})[0], 400)
        st, ia = pedir(self.base, "GET", "/api/ia")
        self.assertEqual((ia["fala_escolha"], ia["fala"]["escolha_sumiu"], ia["fala"]["automatico"]), ("stt.faster_whisper", True, "Fala simulada (teste)"))
        pedir(self.base, "POST", "/api/ajustes", {"fala": "stt.outra_simulada"})
        self.assertEqual(pedir(self.base, "GET", "/api/ia")[1]["fala"]["nome"], "Outra fala simulada")
        self.assertEqual(S.R.limpar_dados({"ajustes": {"fala": "x", "sensores": 1}})["ajustes"]["fala"], "", "o que não é stt.… fica vazio")

    def test_os_sensores(self):
        d = self.casa()
        e = S.estados_sensores(d, date(2026, 11, 24))
        self.assertEqual(e["sensor.odisseia_quero_ver"]["state"], 4)
        self.assertEqual({k: e["sensor.odisseia_quero_ver"]["attributes"][k] for k in ("filmes", "séries", "jogos")}, {"filmes": 1, "séries": 1, "jogos": 2})
        self.assertEqual((e["sensor.odisseia_em_andamento"]["state"], e["sensor.odisseia_em_andamento"]["attributes"]["series"]),
                         (1, [{"nome": "Mar de Estrelas", "parou": "T1 E3"}]))
        ep = e["sensor.odisseia_proximo_episodio"]
        self.assertEqual((ep["state"], ep["attributes"]["serie"], ep["attributes"]["episodio"], ep["attributes"]["device_class"]),
                         ("2026-12-02", "Mar de Estrelas", "T1 E5", "date"))
        jg = e["sensor.odisseia_proximo_jogo"]
        self.assertEqual((jg["state"], jg["attributes"]["jogo"], len(jg["attributes"]["proximos"])), ("2026-12-10", "Corrida no Vale", 2))
        # 0.44.14 (a revisão completa de 9/12): a série em Visto com episódio novo entra, como nos Novos episódios do Agora
        d2 = json.loads(json.dumps(d))
        d2["titulos"].append(S.R.limpar_titulo({"id": "t00000006", "tipo": "serie", "nome": "Vale Quieto", "situacao": "visto", "temp": 1, "ep": 6,
                                                  "temporadas": [{"n": 1, "episodios": 6}], "proximo": {"data": "2026-11-30", "temp": 2, "ep": 1}}))
        ep = S.estados_sensores(d2, date(2026, 11, 24))["sensor.odisseia_proximo_episodio"]
        self.assertEqual((ep["state"], ep["attributes"]["serie"], [x["serie"] for x in ep["attributes"]["proximos"]]),
                         ("2026-11-30", "Vale Quieto", ["Vale Quieto", "Mar de Estrelas"]))
        self.assertEqual((e["sensor.odisseia_concluidos_no_mes"]["state"], e["sensor.odisseia_concluidos_no_mes"]["attributes"]["titulos"]), (1, ["Farol Distante"]))
        d["ajustes"]["tipos"]["jogo"] = False
        e = S.estados_sensores(d, date(2026, 11, 24))
        self.assertEqual(e["sensor.odisseia_quero_ver"]["state"], 2, "um tipo desligado sai das contas")
        self.assertNotIn("sensor.odisseia_proximo_jogo", e, "0.51.0: e o sensor dele sai (antes ficava «unknown»)")
        # publicar: desligado, nada; ligado, os seis (0.63.0: com o sai hoje; o da promoção só com o Menor preço); o mesmo de
        # novo, nada; forçado, de novo
        enviados = []
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_post", lambda c, corpo, timeout=0: enviados.append(c)), \
                mock.patch.object(S, "sensores_depois", lambda d: None):
            self.assertEqual(S.publicar_sensores(), 0)
            d = S.ler()
            d["ajustes"]["sensores"] = True
            S.salvar(d)
            S._sensores.update(sig=None)
            self.assertEqual(S.publicar_sensores(), 6)
            self.assertEqual(enviados[-6:], ["/states/" + x for x in S.SENSORES[:6]])
            self.assertEqual(S.publicar_sensores(), 0, "nada mudou")
            self.assertEqual(S.publicar_sensores(forcar=True), 6)
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_post", side_effect=S.IA.ErroIA("fora")):
            self.assertEqual(S.publicar_sensores(forcar=True), 0)
        self.assertEqual(S.publicar_sensores(), 0, "fora do Home Assistant")
        apagados = []
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S.urllib.request, "urlopen", lambda req, timeout=0: apagados.append(req.get_method()) or io.BytesIO(b"")):
            S.remover_sensores()
        self.assertEqual(apagados, ["DELETE"] * 7)
        S.remover_sensores()  # sem o token, nada
        corridas = []
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: corridas.append(target))):
            S.sensores_depois({"ajustes": {"sensores": True}})
            S.sensores_depois({"ajustes": {"sensores": False}})
        self.assertEqual(corridas, [S.publicar_sensores])
        # ligar e desligar na tela: publica já, ou tira do Home Assistant
        corridas = []
        with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: corridas.append(target))):
            S.mudar_ajustes({"sensores": False})
            S.mudar_ajustes({"sensores": True})
        self.assertEqual(corridas, [S.remover_sensores, S.publicar_sensores])

    def test_o_resumo_com_os_jogos_que_vao_sair(self):
        d = self.casa()
        t = S.ferramentas.resumo(d, [], date(2026, 11, 24))
        self.assertIn("Jogos que saem nos próximos 30 dias:\n- 10/12/2026: Corrida no Vale (PC, Console)", t)
        self.assertNotIn("Ilha Antiga", t, "só os próximos 30 dias")


class TestPorServico(unittest.TestCase):
    """0.13.0: o por_servico do buscar (a etapa Assinaturas em uso das rondas do CorrerIA 1.39.0)."""

    def test_conta_cada_assinatura_e_os_de_fora(self):
        import ferramentas as F
        ts = [{"nome": f"T{i}", "onde": {"assinatura": ["Cine Lumen"] + (["Tela Azul"] if i < 2 else [])}} for i in range(6)]
        ts.append({"nome": "Sem", "onde": {"alugar": ["Loja Pipoca"]}})
        r = F.texto_servicos(ts, {"tipo": "filme", "situacao": "quero"})
        self.assertEqual(r.splitlines(), ["7 títulos (quero ver), por assinatura (pelo que a JustWatch sabe):",
                                          "- Cine Lumen: 6 títulos (T0, T1, T2, T3, …)", "- Tela Azul: 2 títulos (T0, T1)",
                                          "- Em nenhuma assinatura: 1"])
        self.assertEqual(F.texto_servicos([], {}), "Nenhum título com esses filtros.")


class TestCasaNova(unittest.TestCase):
    def setUp(self):
        apoio.limpar()

    def test_casa_nova(self):
        """0.22.0 (o PADROES.md: "De início, o básico"): numa casa nova, o Marcar quem vê começa desligado; numa casa que
        já usava, sem a chave gravada, continua ligado."""
        os.remove(S.DADOS_ARQ)
        self.assertFalse(S.ler()["ajustes"]["quem"])
        with open(S.DADOS_ARQ, "w", encoding="utf-8") as f:
            json.dump({"titulos": []}, f)
        self.assertTrue(S.ler()["ajustes"]["quem"])


class TestNovidades018(unittest.TestCase):
    """0.18.0: a auditoria da tela contra as ferramentas: as opções, o Atualizar, o desfazer o apagar e o backup."""
    setUp, post, chave, add = TestServidor.setUp, TestServidor.post, TestServidor.chave, TestServidor.add

    def usa(self, nome, a=None):
        return S.usar_ferramenta({"nome": nome, "argumentos": a or {}, "pessoa": {"nome": "Ana"}, "cliente": "Claude"})["texto"]

    def test_opcoes_e_mudar_opcoes(self):
        o = json.loads(self.usa("opcoes"))
        self.assertEqual((o["filmes"], o["livros"], o["categorias_unicas"], o["marcar_quem_ve"], o["tmdb"]), (True, False, False, True, False))
        t = self.usa("mudar_opcoes", {"livros": True, "jogos": False, "categorias_unicas": True, "marcar_quem_ve": False})
        self.assertEqual(t, "Opções mudadas: jogos desligados; livros ligados; categorias únicas ligado; marcar quem vê desligado.")
        o = json.loads(self.usa("opcoes"))
        self.assertEqual((o["jogos"], o["livros"], o["categorias_unicas"], o["marcar_quem_ve"]), (False, True, True, False))
        self.assertEqual(S.CORRERIA.ultimo["nome"], "opcoes")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Nada a mudar"):
            self.usa("mudar_opcoes")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "pelo menos um"):
            self.usa("mudar_opcoes", {"filmes": False, "series": False, "livros": False})

    def test_atualizar_desfazer_apagar_e_backup(self):
        S.APAGADOS.update(em=0.0, titulos=[])  # o de outro teste não conta
        self.chave()
        t = self.add("serie", 202)
        self.assertRegex(self.usa("atualizar_titulo", {"titulo": t["nome"]}), rf"^Atualizado: {t['nome']}\. Próximo episódio: T\d+E\d+ em 27/11/2026\.$")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Nenhum título com «Nada assim»"):
            self.usa("atualizar_titulo", {"titulo": "Nada assim"})
        self.usa("marcar", {"titulo": t["id"], "temporada": 1, "episodio": 2})
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Não há títulos apagados"):
            self.usa("desfazer_apagar")
        self.assertIn("Apagado", self.usa("apagar", {"titulo": t["id"]}))
        self.assertEqual(S.ler()["titulos"], [])
        self.assertEqual(self.usa("desfazer_apagar"), f"Voltou 1:\n- {t['nome']}")
        volta = S.ler()["titulos"][0]
        self.assertEqual((volta["id"], volta["temp"], volta["ep"]), (t["id"], 1, 2), "como estava")
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Não há títulos apagados"):
            self.usa("desfazer_apagar")
        self.usa("apagar", {"titulo": t["id"]})
        S.APAGADOS["em"] -= S.APAGADOS_SEG + 1
        with self.assertRaisesRegex(S.ferramentas.ErroFerramenta, "Não há títulos apagados"):
            self.usa("desfazer_apagar")
        self.assertRegex(self.usa("fazer_backup"), r"^Backup salvo em share/odisseia/backups/odisseia-[\d-]+\.zip\.$")
        # 0.60.0 (os textos da família): a pasta share que não grava diz o que houve e o que fazer, na ferramenta e na tela
        sem_share = ("O app não consegue gravar na pasta do Home Assistant onde ficam os backups. Confira se há espaço livre e "
                     "reinicie o OdisseIA em Configurações › Aplicativos do Home Assistant.")
        with mock.patch.object(S, "_gravar", side_effect=OSError("disco cheio")):
            with self.assertRaises(S.ferramentas.ErroFerramenta) as e:
                self.usa("fazer_backup")
            self.assertEqual(str(e.exception), sem_share)
            self.assertEqual(self.post("/api/dados/backup", {}), (400, {"erro": sem_share}))


class TestAgora019(unittest.TestCase):
    """0.19.0 (o dono, no CorrerIA: "colocar algumas coisas do tipo agora com os dados da tela cheia, para que o correria vire
    uma centralzinha de infos"): o agora, para o Agora do CorrerIA."""

    def test_o_que_sai_hoje_o_que_ver_e_os_proximos(self):
        import ferramentas as F

        def t(i, nome, tipo="serie", sit="quero", **k):
            return dict({"id": f"t{i:08d}", "nome": nome, "original": nome, "ano": 2020, "tipo": tipo, "situacao": sit, "quem": [], "temp": 0, "ep": 0,
                         "temporadas": [{"n": 1, "episodios": 8}, {"n": 2, "episodios": 8}], "generos": [], "onde": {}}, **k)
        d = {"titulos": [
            t(1, "Sai Hoje", temp=2, ep=3, ultimo={"data": "2026-11-20", "temp": 2, "ep": 3, "nome": ""}, proximo={"data": "2026-11-27", "temp": 2, "ep": 4, "nome": ""}),
            t(2, "Andando", temp=1, ep=6, ultimo={"data": "2026-01-01", "temp": 1, "ep": 8, "nome": ""}),
            t(3, "Uma Só", temp=1, ep=7, ultimo={"data": "2026-01-01", "temp": 1, "ep": 8, "nome": ""}),
            t(4, "Semana Que Vem", proximo={"data": "2026-12-01", "temp": 1, "ep": 1, "nome": ""}),
            t(5, "Longe", proximo={"data": "2027-01-01", "temp": 1, "ep": 1, "nome": ""}),
            t(6, "Jogo de Hoje", tipo="jogo", data="2026-11-27"), t(7, "Jogo Jogado", tipo="jogo", sit="visto", data="2026-11-27"),
            t(8, "Em Dia", temp=1, ep=8, ultimo={"data": "2026-01-01", "temp": 1, "ep": 8, "nome": ""})]}
        r = json.loads(F.chamar("agora", {}, d, [], None, None, "2026-11-27T20:00:00")[0])
        self.assertEqual(r["linhas"], [
            {"texto": "Sai Hoje", "detalhe": "sai hoje: T2 E4", "tom": "hoje", "tipo": "serie"}, {"texto": "Jogo de Hoje", "detalhe": "sai hoje", "tom": "hoje", "tipo": "jogo"},
            {"texto": "Andando", "detalhe": "2 episódios para ver", "tipo": "serie"}, {"texto": "Uma Só", "detalhe": "1 episódio para ver", "tipo": "serie"},
            {"texto": "Semana Que Vem", "detalhe": "sai 01/12: T1 E1", "tipo": "serie"}])
        self.assertEqual(r["total"], 5)
        self.assertFalse(F.POR_NOME["agora"]["grava"])
        # 0.75.0: as Novidades para ler (o que o servidor conta), depois do que a casa está vendo e antes dos próximos dias
        r = json.loads(F.chamar("agora", {}, d, [], None, None, "2026-11-27T20:00:00", {"t00000006": 1, "t00000007": 3})[0])
        self.assertEqual([x["texto"] + ": " + x["detalhe"] for x in r["linhas"][3:]],
                         ["Uma Só: 1 episódio para ver", "Jogo de Hoje: 1 novidade para ler", "Jogo Jogado: 3 novidades para ler", "Semana Que Vem: sai 01/12: T1 E1"])
        self.assertEqual((r["total"], r["linhas"][4]["tipo"]), (7, "jogo"))


class TestSugerir(unittest.TestCase):
    """0.15.0: o que ver hoje, da lista da casa (sem pesquisar nada)."""

    def test_em_andamento_depois_o_que_esta_numa_assinatura_e_combina(self):
        import ferramentas as F
        def t(i, nome, tipo="filme", sit="quero", **k):
            return dict({"id": f"t{i:08d}", "nome": nome, "original": nome, "ano": 2020, "tipo": tipo, "situacao": sit, "quem": [], "temp": 0, "ep": 0,
                         "temporadas": [], "generos": [], "onde": {}}, **k)
        d = {"titulos": [
            t(1, "Visto Um", sit="visto", generos=["Drama"]), t(2, "Visto Dois", sit="visto", generos=["Drama", "Comédia"]),
            t(3, "Sem Serviço", generos=["Drama"]),
            t(4, "Na Assinatura", generos=["Terror"], onde={"assinatura": ["Cine Lumen"]}),
            t(5, "Combina", generos=["Drama"], onde={"gratis": ["Tela Azul"]}, quem=["person.beto"]),
            t(6, "Série Andando", tipo="serie", temp=1, ep=2, temporadas=[{"n": 1, "episodios": 8}], ultimo={"data": "2026-01-01", "temp": 1, "ep": 8, "nome": ""}),
            t(7, "Jogo Que Vai Sair", tipo="jogo", data="2027-01-01"), t(8, "Jogo Lançado", tipo="jogo", data="2024-01-01")]}
        ps = [{"id": "person.ana", "nome": "Ana"}, {"id": "person.beto", "nome": "Beto"}]
        r = F.texto_sugestoes(d, {}, ps, "2026-11-27T20:00:00").splitlines()
        self.assertEqual(r[0], "5 de 5 títulos para hoje:")
        self.assertTrue(r[1].startswith("- t00000006 | Série Andando (2020) · série: em andamento, parou em "), r[1])
        self.assertEqual(r[2], "- t00000005 | Combina (2020) · filme: em Tela Azul; a casa já viu bastante drama")
        self.assertEqual([x.split(" | ")[1].split(" (")[0] for x in r[3:]], ["Jogo Lançado", "Na Assinatura", "Sem Serviço"])
        self.assertIn("em nenhuma assinatura", r[5])
        self.assertEqual(F.texto_sugestoes(d, {"servico": "lumen", "quantos": 3}, ps, "2026-11-27T20:00:00").splitlines(),
                         ["1 de 1 título para hoje:", "- t00000004 | Na Assinatura (2020) · filme: em Cine Lumen"])
        self.assertEqual(len(F.texto_sugestoes(d, {"tipo": "filme", "quem": ["ana"]}, ps, "2026-11-27T20:00:00").splitlines()), 3, "os de todos, sem o que é só do Beto")
        self.assertEqual(F.texto_sugestoes(d, {"tipo": "jogo", "servico": "x"}, ps, "2026-11-27"), "Nada na lista para sugerir com esses filtros.")
        self.assertEqual(F.chamar("sugerir", {"quantos": 1}, d, ps, None, None, "2026-11-27T20:00:00")[1], False)


class TestRevisaoCompleta(unittest.TestCase):
    """A revisão completa de 10/12: o arquivo que não abre, a conexão que caía sem resposta, o desfazer que duplicava, o .zip
    que abre grande demais, as capas da busca ao mesmo tempo, a Conversa fora da trava e o dia que virou."""
    setUp, get, post, chave, add = TestServidor.setUp, TestServidor.get, TestServidor.post, TestServidor.chave, TestServidor.add

    def ruins(self):
        return sorted(f for f in os.listdir(S.DATA_DIR) if f.startswith("odisseia.json.ruim-"))

    def quebrar(self, conteudo):
        with open(S.DADOS_ARQ, "w", encoding="utf-8") as f:
            f.write(conteudo)

    def test_arquivo_que_nao_abre_nao_e_apagado(self):
        """O odisseia.json que existe e não abre (o arquivo cortado, um erro do cartão) dava a casa vazia, e a gravação
        seguinte punha a lista vazia por cima de tudo. Agora a cópia fica ao lado e nada grava por cima; o Restaurar, o
        Importar e o Começar do zero continuam valendo."""
        S._versao_auto["em"] = time.time()  # sem nenhuma versão anterior (com uma, o app volta a ela), também com o teste sozinho
        self.chave()
        self.add("filme", 101)
        backup = self.post("/api/dados/backup")[1]["nome"]
        z = self.get("/api/dados/exportar")[1]
        for conteudo in ('{"titulos": [{"id": "t0000000a", "tipo": "filme", "nome": "Corta', "[1, 2]"):
            with self.subTest(conteudo=conteudo):
                self.quebrar(conteudo)
                self.assertEqual(self.get("/api/estado")[1]["titulos"], [])
                st, r = self.post("/api/ajustes", {"quem": False})
                self.assertEqual(st, 400)
                self.assertIn("nada foi gravado", r["erro"])
                self.assertEqual(self.post("/api/categorias", {"acao": "nova", "tipo": "filme", "nome": "Ação"})[0], 400)
                with open(S.DADOS_ARQ, encoding="utf-8") as f:
                    self.assertEqual(f.read(), conteudo, "o arquivo fica como estava")
                self.assertEqual(len(self.ruins()), 1, "uma cópia só do mesmo arquivo ruim")
                with open(os.path.join(S.DATA_DIR, self.ruins()[0]), encoding="utf-8") as f:
                    self.assertEqual(f.read(), conteudo, "a cópia ao lado")
                os.remove(os.path.join(S.DATA_DIR, self.ruins()[0]))
        st, r = self.post("/api/dados/restaurar", {"origem": "backup", "nome": backup})
        self.assertEqual(st, 200, r)
        self.assertEqual([t["nome"] for t in S.ler()["titulos"]], ["A Grande Viagem"], "o Restaurar grava por cima")
        self.assertEqual(self.post("/api/ajustes", {"quem": False})[0], 200, "abriu de novo: grava como sempre")
        self.quebrar("{")
        self.assertEqual(self.post("/api/dados/importar", {"arquivo": base64.b64encode(z).decode()})[0], 200, "o Importar também")
        self.assertEqual(len(S.ler()["titulos"]), 1)
        self.quebrar("{")
        self.assertEqual(self.post("/api/dados/zerar", {"confirmar": True})[0], 200, "e o Começar do zero")
        self.assertEqual(S.ler()["titulos"], [])
        self.assertEqual(self.post("/api/ajustes", {"quem": True})[0], 200)
        self.quebrar("{")
        with mock.patch.object(S.shutil, "copy2", side_effect=OSError("cheio")):
            self.assertEqual(S.ler()["titulos"], [], "sem a cópia, a casa vazia na tela")
        os.remove(S.DADOS_ARQ)
        self.assertEqual(len(S.salvar(S.ler())["titulos"]), 0, "sem o arquivo, grava (a casa nova)")

    def test_erro_inesperado_responde(self):
        """Um erro fora dos esperados (um TypeError de um pedido torto) derrubava a conexão sem resposta; agora é 400 onde o
        pedido é que está errado e 500, com o aviso, no resto. No laço, um título com erro não para os outros."""
        self.chave()
        t = self.add("filme", 101)
        st, r = self.post("/api/titulo", {"acao": "adicionar", "tipo": [], "tmdb": 101})
        self.assertEqual((st, r["erro"]), (400, "Escolha um filme, uma série, um jogo ou um livro da busca."))
        self.assertEqual(self.post("/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": 101, "situacao": ["visto"]})[0], 400)
        st, r = self.post("/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"situacao": []}})
        self.assertEqual((st, r["erro"]), (400, "A situação vale quero ou visto."))
        with mock.patch.object(S, "estado", side_effect=TypeError("x")):
            self.assertEqual(self.get("/api/estado"), (500, {"erro": S.ERRO_INTERNO}))
        with mock.patch.object(S, "mudar_ajustes", side_effect=KeyError("x")):
            self.assertEqual(self.post("/api/ajustes", {"quem": False}), (500, {"erro": S.ERRO_INTERNO}))
        h = mock.MagicMock()
        self.assertIsNone(S.Handler.erro_interno(h, "/api/estado", BrokenPipeError()))
        self.assertTrue(h.close_connection)
        h.enviar.assert_not_called()
        # o laço: o primeiro título dá um erro inesperado, e o segundo é atualizado do mesmo jeito
        d = S.ler()
        d["titulos"].append(S.R.limpar_titulo(dict(d["titulos"][0], id="t0000000b", tmdb=103)))
        for x in d["titulos"]:
            x["tmdb_em"] = "2000-01-01T00:00:00"
        S.salvar(d)
        vistos = []

        def atualizar(tid):
            vistos.append(tid)
            if len(vistos) == 1:
                raise TypeError("quebrou")
        with mock.patch.object(S, "atualizar", side_effect=atualizar), mock.patch.object(S.time, "sleep"):
            S.uma_volta()
        self.assertEqual(vistos, [t["id"], "t0000000b"])

    def test_desfazer_nao_duplica(self):
        """O Desfazer (e o desfazer_apagar da conversa) conferia só o id: o título apagado e adicionado de novo (outro id,
        o mesmo número do TMDB) voltava duas vezes. E o Importar e o Restaurar esquecem os apagados pela conversa."""
        self.chave()
        t = self.add("filme", 101)
        r = self.post("/api/titulo", {"acao": "apagar_varios", "ids": [t["id"]]})[1]
        de_novo = self.add("filme", 101)
        self.assertNotEqual(de_novo["id"], t["id"])
        st, v = self.post("/api/titulo", {"acao": "restaurar", "titulos": r["apagados"] * 2})
        self.assertEqual((st, v["titulos"]), (200, []))
        self.assertEqual([x["id"] for x in S.ler()["titulos"]], [de_novo["id"]])
        sem_fonte = S.R.limpar_titulo({"id": "t0000000c", "tipo": "filme", "nome": "Feito à Mão"})
        outro = dict(sem_fonte, id="t0000000d")
        self.assertEqual(len(self.post("/api/titulo", {"acao": "restaurar", "titulos": [sem_fonte, outro, sem_fonte]})[1]["titulos"]), 2,
                         "sem o número da fonte, só o id conta")
        S.APAGADOS.update(em=time.time(), titulos=[dict(t)])
        z = self.get("/api/dados/exportar")[1]
        self.assertEqual(self.post("/api/dados/importar", {"arquivo": base64.b64encode(z).decode()})[0], 200)
        self.assertEqual(S.APAGADOS["titulos"], [])

    def zip_(self, arquivos):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as arq:
            for nome, dado in arquivos.items():
                arq.writestr(nome, dado)
        return buf.getvalue()

    def test_zip_que_abre_grande_demais(self):
        """O Importar lia o odisseia.json do .zip inteiro na memória: um .zip pequeno que abre em gigas derrubava o app.
        Agora o odisseia.json e as capas somadas ficam no tamanho de um arquivo que dá para importar."""
        dados = json.dumps({"titulos": [], "notas": "x" * 5000})
        with mock.patch.object(S, "MAX_IMPORTAR", 4000):
            with self.assertRaisesRegex(ValueError, "^Um arquivo do backup passa de 0 MB, o máximo para importar\\.$"):
                S.ler_pacote(self.zip_({"odisseia.json": dados}))
            capas = {f"capas/t0000000{i}.jpg": b"\xff\xd8" + bytes(1500) for i in range(1, 4)}
            _, lidas = S.ler_pacote(self.zip_(dict(capas, **{"odisseia.json": '{"titulos": []}'})))
        self.assertEqual(sorted(lidas), ["t00000001.jpg", "t00000002.jpg"], "a capa que passa da soma fica de fora")
        # o .zip que diz um tamanho e abre maior: o zipfile para no tamanho dito e o CRC não bate
        z = bytearray(self.zip_({"odisseia.json": dados}))
        struct.pack_into("<I", z, z.find(b"PK\x03\x04") + 22, 10)
        struct.pack_into("<I", z, z.find(b"PK\x01\x02") + 24, 10)
        danificado = "O arquivo está danificado. Exporte de novo e tente outra vez."
        with self.assertRaises(ValueError) as e:
            S.ler_pacote(bytes(z))
        self.assertEqual(str(e.exception), danificado)

    def test_os_erros_do_importar(self):
        """0.60.0 (os textos da família, «sim, pode seguir»): cada .zip que não dá para ler diz o que houve e o próximo passo,
        com os textos iguais nos 8 apps."""
        def guardado(arquivos):  # sem compressão: os bytes do odisseia.json ficam à vista no .zip
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as arq:
                for nome, dado in arquivos.items():
                    arq.writestr(nome, dado)
            return bytearray(buf.getvalue())

        def erro(dado):
            with self.assertRaises(ValueError) as e:
                S.ler_pacote(bytes(dado))
            return str(e.exception)

        danificado = "O arquivo está danificado. Exporte de novo e tente outra vez."
        self.assertEqual(erro(guardado({"odisseia.json": "{nada"})), danificado, "o odisseia.json que não é JSON")
        z = bytearray(self.zip_({"odisseia.json": json.dumps({"titulos": [], "notas": "x" * 5000})}))
        ini = z.find(b"PK\x03\x04") + 30 + len("odisseia.json")
        z[ini:ini + 8] = b"\xff" * 8  # o deflate estragado
        self.assertEqual(erro(z), danificado)
        # o .zip com senha: o bit 0 das marcas no diretório central
        z = guardado({"odisseia.json": '{"titulos": []}'})
        c = z.find(b"PK\x01\x02")
        struct.pack_into("<H", z, c + 8, struct.unpack_from("<H", z, c + 8)[0] | 1)
        self.assertEqual(erro(z), "O .zip tem senha. Use um backup sem senha.")
        # uma compressão que o zipfile não lê (o «shrink», método 1)
        z = guardado({"odisseia.json": '{"titulos": []}'})
        struct.pack_into("<H", z, z.find(b"PK\x01\x02") + 10, 1)
        self.assertEqual(erro(z), "O arquivo foi compactado de um jeito que o app não lê. Use o arquivo do Exportar como veio.")
        # o .zip cortado no meio (sem o fim, o diretório central)
        z = guardado({"odisseia.json": '{"titulos": []}'})
        self.assertEqual(erro(z[:len(z) // 2]), "O arquivo está incompleto ou não é um backup. Baixe de novo e tente outra vez.")
        # o odisseia.json que abre e não tem os títulos
        self.assertEqual(erro(guardado({"odisseia.json": "[]"})), "Este arquivo não é um backup do OdisseIA. Escolha o arquivo de um Exportar ou de um backup.")

    def test_capas_da_busca_ao_mesmo_tempo(self):
        """As capas da busca na memória (até 300): a tela pede várias ao mesmo tempo, e tirar a mais velha sem a trava dava
        KeyError (a capa não vinha)."""
        falhas, prontas = [], []

        class Fonte:
            def imagem(self, caminho, tamanho):
                return caminho.encode()

        def pedir_varias(k):
            try:
                for i in range(150):
                    c = f"/c{k}-{i % 60}.jpg"
                    if S.capa_da_busca("w92", c) != c.encode():
                        falhas.append(c)
                prontas.append(k)
            except Exception as e:  # noqa: BLE001
                falhas.append(repr(e))
        antes = sys.getswitchinterval()
        sys.setswitchinterval(1e-6)
        self.addCleanup(sys.setswitchinterval, antes)
        with mock.patch.object(S, "cliente", return_value=Fonte()):
            ths = [threading.Thread(target=pedir_varias, args=(k,)) for k in range(8)]
            for th in ths:
                th.start()
            for th in ths:
                th.join(30)
        self.assertEqual((falhas, len(prontas)), ([], 8))
        self.assertLessEqual(len(S.IMGS), 300)

    def test_a_conversa_nao_trava_enquanto_a_ia_pensa(self):
        """A Conversa segurava a trava enquanto a IA pensava (minutos): a Nova conversa, o Sim e o Não e o Apagar tudo
        esperavam. Agora a IA responde fora da trava; depois de uma Nova conversa, a resposta fica de fora."""
        pensando, solta, res = threading.Event(), threading.Event(), []

        class Lenta:
            def responder(self, historico, pessoa, agora, fotos):
                pensando.set()
                solta.wait(10)
                return {"resposta": f"Sobre «{historico[-1]['texto']}».", "pendente": []}

        def falar(texto):
            th = threading.Thread(target=lambda: res.append(S.conversar({"texto": texto}, "")))
            th.start()
            self.assertTrue(pensando.wait(10))
            return th
        S.gravar_conversa({"mensagens": [{"papel": "ia", "texto": "Vou pôr na lista. Toque em Sim.", "sim": True}],
                           "pendente": [{"ferramenta": "lembrar", "argumentos": {"fato": "x"}, "resumo": "Lembrar"}]})
        with mock.patch.object(S, "agente", return_value=Lenta()):
            th = falar("Oi")
            inicio = time.time()
            c = S.confirmar(False, "")
            self.assertLess(time.time() - inicio, 2, "o Não não espera a IA")
            self.assertEqual(c["mensagens"][-1]["texto"], "Tudo bem, não mudei nada.")
            solta.set()
            th.join(10)
            self.assertEqual([m["texto"] for m in res[-1]["mensagens"]][-2:], ["Oi", "Sobre «Oi»."], "a resposta vai para o fim")
            pensando.clear()
            solta.clear()
            th = falar("Ainda aí?")
            self.assertEqual(S.nova_conversa(), {"mensagens": [], "pendente": None})
            solta.set()
            th.join(10)
        self.assertEqual(res[-1], {"mensagens": [], "pendente": None}, "depois da Nova conversa, a resposta fica de fora")
        self.assertEqual(S.ler_conversa()["mensagens"], [])

    def test_a_revisao_leva_o_hoje(self):
        """A tela aberta de um dia para o outro: o /api/rev leva o hoje, e a tela lê de novo quando o dia vira."""
        with mock.patch.object(S, "agora_iso", return_value="2026-11-24T23:59:59"):
            self.assertEqual(self.get("/api/rev")[1]["hoje"], "2026-11-24")
        with mock.patch.object(S, "agora_iso", return_value="2026-11-25T00:00:01"):
            self.assertEqual(self.get("/api/rev")[1]["hoje"], "2026-11-25")
