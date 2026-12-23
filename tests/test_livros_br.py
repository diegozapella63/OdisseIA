"""0.50.0 (o dono: «Google Books» e «brasilapi ISBN também»): a busca dos livros pelo Google Books (em português na frente,
a chave opcional), o ISBN pela BrasilAPI, o Lendo (a página), as páginas lidas por mês e as ferramentas. Tudo contra o
Google Books e a BrasilAPI de mentira do apoio.py (livros e ISBN inventados)."""
import io
import json
import os
import unittest
import urllib.error
from datetime import date, datetime
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir

L, R, F = S.L, S.R, S.ferramentas


def gb(chave=""):
    return L.GoogleBooks(chave, S.GB_API, S.GB_IMG)


def erro_http(codigo):
    return urllib.error.HTTPError("http://x", codigo, "erro", {}, io.BytesIO(b"{}"))


class TestFontes(unittest.TestCase):
    def setUp(self):
        apoio.limpar()

    def test_isbn13(self):
        self.assertEqual(L.isbn13("978-65-00000-07-8"), "9786500000078")
        self.assertEqual(L.isbn13("6500000048"), "9786500000047", "o de 10 vira o de 13")
        self.assertEqual(L.isbn13("9786500000079"), "", "o dígito do fim não confere")
        self.assertEqual(L.isbn13("6500000049"), "")
        self.assertEqual(L.isbn13("65000X0048"), "")
        self.assertEqual(L.isbn13("Rio Lua"), "")

    def test_buscar_portugues_na_frente(self):
        rs = gb().buscar("lua")
        self.assertEqual([r["gb"] for r in rs], ["gbRioLua01", "gbSunCity01"], "o em português primeiro; poucos, os outros depois")
        r = rs[0]
        self.assertEqual((r["nome"], r["autores"], r["paginas"], r["editora"], r["isbn"], r["ano"], r["generos"], r["capa"], r["idioma"]),
                         ("Rio Lua", ["Ana Autora"], 240, "Editora Sol", "9786500000047", 2019, ["Fiction"], "gb-gbRioLua01", "pt"))
        self.assertEqual(r["sinopse"], "Uma travessia de canoa sob a lua & as estrelas.")
        self.assertTrue(r["link"].startswith("https://books.google.com/books/about/"))
        self.assertEqual((rs[1]["capa"], rs[1]["link"]), ("gb-gbSunCity01", "https://books.google.com/books?id=gbSunCity01"))
        pedidos = [p for p in apoio.TMDB.pedidos if p[0] == "/gb/books/v1/volumes"]
        self.assertEqual((pedidos[-2][1].get("langRestrict"), pedidos[-1][1].get("langRestrict"), pedidos[-1][1]["country"]), ("pt", None, "BR"))
        self.assertEqual(gb().buscar("  "), [])
        self.assertEqual([(r["nome"], r["capa"], r["editora"]) for r in gb().buscar("cidade")], [("Cidade Sol", "", "")])

    def test_buscar_pelo_isbn_um_pedido(self):
        n = len(apoio.TMDB.pedidos)
        self.assertEqual([r["gb"] for r in gb().buscar("978-65-00000-05-4")], ["gbCidadeSol"])
        self.assertEqual([p[1]["q"] for p in apoio.TMDB.pedidos[n:]], ["isbn:9786500000054"])

    def test_detalhes(self):
        self.assertEqual(gb().detalhes("gbRioLua01")["nome"], "Rio Lua")
        for vid, msg in (("x y", "não veio do Google Books"), ("gbNaoTem01", "não tem esse livro")):
            with self.assertRaises(L.ErroLivros) as e:
                gb().detalhes(vid)
            self.assertIn(msg, str(e.exception))
        with mock.patch.dict(apoio.GB_VOLUMES, {"gbSemNome1": {"id": "gbSemNome1", "volumeInfo": {"title": " "}}}):
            with self.assertRaises(L.ErroLivros):
                gb().detalhes("gbSemNome1")

    def test_erros_e_chave(self):
        apoio.TMDB.falha_gb = 429
        with self.assertRaises(L.ErroLivros) as e:
            gb().buscar("lua")
        self.assertIn("sem a chave, ela é dividida com todo mundo", str(e.exception))
        self.assertEqual(gb(apoio.GB_CHAVE).buscar("lua")[0]["gb"], "gbRioLua01", "com a chave da casa, a cota é dela")
        apoio.TMDB.falha_gb = 503
        with self.assertRaises(L.ErroLivros) as e:
            gb().buscar("lua")
        self.assertIn("(503)", str(e.exception))
        apoio.TMDB.falha_gb = 0
        with self.assertRaises(L.ErroLivros) as e:
            gb("AIzaUmaChaveQueNaoVale000000000").testar()
        self.assertIn("recusou a chave", str(e.exception))
        gb(apoio.GB_CHAVE).testar()
        with mock.patch.object(L.urllib.request, "urlopen", side_effect=erro_http(429)), self.assertRaises(L.ErroLivros) as e:
            gb(apoio.GB_CHAVE).buscar("lua")
        self.assertEqual(str(e.exception), "A cota do Google Books acabou por hoje.")
        with self.assertRaises(L.ErroLivros) as e:
            L.GoogleBooks("", "http://127.0.0.1:1").buscar("lua")
        self.assertIn("Sem resposta do Google Books", str(e.exception))

    def test_capas(self):
        self.assertEqual(gb().imagem("gbRioLua01")[:2], b"\xff\xd8")
        self.assertIsNone(gb().imagem("gbCidadeSol"), "a imagem de «sem capa» do Google (PNG) fica de fora")
        self.assertIsNone(gb().imagem("../x"))
        self.assertEqual(gb().imagem_isbn("9786500000078")[:2], b"\xff\xd8")
        self.assertIsNone(gb().imagem_isbn("123"))
        ol = L.Livros(S.OL_API, S.OL_IMG, intervalo=0)
        self.assertEqual(ol.imagem("isbn-9786500000047")[:2], b"\xff\xd8")
        self.assertIsNone(ol.imagem("isbn-9786500000078"))
        self.assertIsNone(ol.imagem("gb-gbRioLua01"))

    def test_brasilapi(self):
        b = L.BrasilAPI(S.BRASILAPI)
        r = b.isbn("9786500000078")
        self.assertEqual((r["nome"], r["autores"], r["paginas"], r["ano"], r["generos"], r["editora"], r["capa"], r["isbn"]),
                         ("Jogo Coral", ["Ana Autora"], 128, 2022, ["Literatura"], "Editora Mar", "isbn-9786500000078", "9786500000078"))
        self.assertIsNone(b.isbn("9786500000092"))
        with mock.patch.dict(apoio.BRASILAPI_LIVROS, {"9786500000092": {"title": ""}}):
            self.assertIsNone(b.isbn("9786500000092"))
        apoio.TMDB.falha_brasilapi = 500
        with self.assertRaises(L.ErroLivros) as e:
            b.isbn("9786500000078")
        self.assertIn("BrasilAPI respondeu com erro (500)", str(e.exception))
        with self.assertRaises(L.ErroLivros) as e:
            L.BrasilAPI("http://127.0.0.1:1").isbn("9786500000078")
        self.assertIn("Sem resposta da BrasilAPI", str(e.exception))


class TestLivrosBR(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        st, r = pedir(self.base, "POST", "/api/ajustes", {"tipos": {"livro": True}})
        self.assertEqual(st, 200)

    def busca(self, q):
        st, r = pedir(self.base, "GET", "/api/busca?tipo=livro&q=" + q)
        return st, r.get("resultados") if st == 200 else r["erro"]

    def add(self, **ref):
        return pedir(self.base, "POST", "/api/titulo", dict({"acao": "adicionar", "tipo": "livro"}, **ref))

    def mudar(self, tid, campos):
        return pedir(self.base, "POST", "/api/titulo", {"acao": "mudar", "id": tid, "campos": campos})

    def test_pelo_nome_google_e_a_open_library_de_reserva(self):
        st, rs = self.busca("lua")
        self.assertEqual((st, [r.get("gb") for r in rs]), (200, ["gbRioLua01", "gbSunCity01"]))
        apoio.TMDB.falha_gb = 429
        st, rs = self.busca("farol")
        self.assertEqual((st, [r.get("ol") for r in rs]), (200, [901, 903]), "sem o Google Books, a Open Library")
        self.assertIn("cota", pedir(self.base, "GET", "/api/estado")[1]["gb"]["erro"])
        n = len(apoio.TMDB.pedidos)
        self.assertEqual([r.get("ol") for r in self.busca("torre")[1]], [902])
        self.assertEqual([p[0] for p in apoio.TMDB.pedidos[n:]], ["/ol/search.json"], "a cota acabou: meia hora sem pedir ao Google")

    def test_pelo_isbn(self):
        st, rs = self.busca("978-65-00000-07-8")
        self.assertEqual((st, [(r["nome"], r["capa"], r["isbn"]) for r in rs]), (200, [("Jogo Coral", "isbn-9786500000078", "9786500000078")]))
        self.assertEqual(pedir(self.base, "GET", "/api/img/ol_M/isbn-9786500000078.jpg")[0], 200, "a capa do ISBN, do Google")
        self.assertEqual([r["gb"] for r in self.busca("9786500000054")[1]], ["gbCidadeSol"], "a BrasilAPI não conhece: o Google Books")
        self.assertEqual([r["ol"] for r in self.busca("6500000013")[1]], [901], "nem o Google: a Open Library")
        self.assertEqual(self.busca("9786500000092"), (502, "Nenhuma fonte conhece esse ISBN: procure pelo nome."))
        self.assertEqual(self.busca("9786500000010"), (502, "Esse número não é um ISBN: confira os dígitos."))
        with mock.patch.dict(apoio.BRASILAPI_LIVROS, {"9786500000085": {"title": "Lua Sem Capa", "authors": ["Beto Escritor"]}}):
            self.assertEqual(self.busca("9786500000085")[1][0]["capa"], "", "nenhuma fonte tem a capa: sem")
        apoio.TMDB.falha_brasilapi = 500
        self.assertEqual(self.busca("9786500000054")[1][0]["gb"], "gbCidadeSol", "a BrasilAPI fora do ar: o Google Books")
        self.assertIn("BrasilAPI", self.busca("9786500000092")[1])

    def test_adicionar_do_google_e_pelo_isbn_um_so(self):
        st, r = self.add(gb="gbRioLua01")
        t = r["titulo"]
        self.assertEqual((st, t["gb"], t["isbn"], t["editora"], t["capa_ol"], bool(t["capa"]), t["pagina"], t["paginas_mes"]),
                         (200, "gbRioLua01", "9786500000047", "Editora Sol", "gb-gbRioLua01", True, 0, {}))
        st, r = self.add(isbn="9786500000047")
        self.assertEqual((st, r["novo"], r["titulo"]["id"]), (200, False, t["id"]), "o mesmo livro pelo código de barras")
        self.assertEqual(self.busca("lua")[1][0]["ja"], t["id"])
        st, r = self.add(isbn="9786500000078")
        self.assertEqual((st, r["titulo"]["nome"], r["titulo"]["gb"], bool(r["titulo"]["capa"])), (200, "Jogo Coral", "", True))
        self.assertEqual(self.add(gb="x")[0], 400)
        self.assertEqual(self.add(isbn="9786500000079"), (502, {"erro": "Esse número não é um ISBN: confira os dígitos."}))
        self.assertEqual(pedir(self.base, "POST", "/api/titulo", {"acao": "adicionar", "tipo": "filme", "tmdb": "101"})[0], 400)
        # depois da busca, sem resposta do Google (a cota): vale o que a busca trouxe
        self.busca("cidade")
        apoio.TMDB.falha_gb = 429
        S.DETALHES.clear()
        st, r = self.add(gb="gbCidadeSol")
        self.assertEqual((st, r["titulo"]["nome"]), (200, "Cidade Sol"))
        self.assertEqual(self.add(gb="gbNaoTem01")[0], 502, "sem busca antes, o erro do Google")
        apoio.TMDB.falha_gb = 0
        S.DETALHES.clear()
        st, r = pedir(self.base, "POST", "/api/titulo", {"acao": "atualizar", "id": t["id"]})
        self.assertEqual((st, r["titulo"]["gb"]), (200, "gbRioLua01"))

    def test_chave_do_google_books(self):
        e = pedir(self.base, "GET", "/api/estado")[1]
        self.assertEqual(e["gb"], {"chave": False, "fim": "", "erro": ""})
        self.assertEqual(pedir(self.base, "POST", "/api/googlebooks", {"chave": "curta"})[0], 400)
        st, r = pedir(self.base, "POST", "/api/googlebooks", {"chave": "AIzaUmaChaveQueNaoVale000000000"})
        self.assertEqual((st, "recusou" in r["erro"]), (502, True))
        st, r = pedir(self.base, "POST", "/api/googlebooks", {"chave": " " + apoio.GB_CHAVE + " "})
        self.assertEqual((st, r["gb"]), (200, {"chave": True, "fim": "••••0001", "erro": "", "cota": {"usadas": 0, "limite": 1000, "restam": 1000}}))
        with open(S.SEGREDOS_ARQ, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["google_books"], apoio.GB_CHAVE)
        if os.name != "nt":
            self.assertEqual(os.stat(S.SEGREDOS_ARQ).st_mode & 0o777, 0o600)
        self.assertNotIn(apoio.GB_CHAVE, json.dumps(pedir(self.base, "GET", "/api/estado")[1]), "a chave nunca vai para a tela")
        apoio.TMDB.falha_gb = 429
        self.assertEqual(self.busca("lua")[1][0]["gb"], "gbRioLua01", "com a chave, a cota sem chave não importa")
        st, r = pedir(self.base, "POST", "/api/googlebooks", {"chave": ""})
        self.assertEqual((st, r["gb"]["chave"]), (200, False))
        self.assertNotIn("google_books", json.load(open(S.SEGREDOS_ARQ, encoding="utf-8")))

    def test_lendo_e_as_paginas_lidas(self):
        t = self.add(gb="gbRioLua01")[1]["titulo"]
        st, r = self.mudar(t["id"], {"pagina": 60})
        self.assertEqual((st, r["titulo"]["pagina"], r["titulo"]["paginas_mes"]), (200, 60, {"2026-11": 60}))
        self.assertTrue(R.lendo(r["titulo"]))
        self.assertEqual(self.mudar(t["id"], {"pagina": 241})[1]["erro"], "Esse livro tem 240 páginas. Se a sua edição tem mais, mude o total.")
        self.assertEqual(self.mudar(t["id"], {"pagina": "60"})[1]["erro"], "A página é um número.")
        self.assertEqual(self.mudar(t["id"], {"pagina": 50})[1]["titulo"]["paginas_mes"], {"2026-11": 50}, "voltar a página desconta")
        st, r = self.mudar(t["id"], {"situacao": "visto"})
        self.assertEqual((r["titulo"]["pagina"], r["titulo"]["paginas_mes"], r["titulo"]["situacao"]), (0, {"2026-11": 240}, "visto"))
        st, r = self.mudar(t["id"], {"pagina": 10})
        self.assertEqual((r["titulo"]["situacao"], r["titulo"]["pagina"]), ("quero", 10), "a página de um Lido: lendo de novo")
        st, r = self.mudar(t["id"], {"pagina": 0})
        self.assertFalse(R.lendo(r["titulo"]))
        with self.assertRaises(R.ErroRegra) as e:
            R.mudar({"tipo": "filme", "situacao": "quero"}, {"pagina": 3}, None)
        self.assertEqual(str(e.exception), "Página só num livro.")

    def test_lido_sem_guardar_o_concluido_sai(self):
        t = self.add(gb="gbRioLua01")[1]["titulo"]
        self.mudar(t["id"], {"pagina": 30})
        pedir(self.base, "POST", "/api/ajustes", {"historico": False})
        st, r = self.mudar(t["id"], {"situacao": "visto"})
        self.assertEqual((st, [x["id"] for x in r["concluidos"]]), (200, [t["id"]]))
        self.assertEqual(pedir(self.base, "GET", "/api/estado")[1]["titulos"], [])

    def test_limpar_titulo(self):
        t = R.limpar_titulo({"id": "t0000abcd", "tipo": "livro", "nome": "Rio Lua", "situacao": "quero", "gb": "gbRioLua01", "capa_ol": "isbn-9786500000047",
                             "pagina": 30, "paginas_mes": {"2026-11": 30, "ontem": 5, "2026-10": 0, "2026-09": "x"}, "editora": " Editora  Sol "})
        self.assertEqual((t["gb"], t["capa_ol"], t["pagina"], t["paginas_mes"], t["editora"]), ("gbRioLua01", "isbn-9786500000047", 30, {"2026-11": 30}, "Editora Sol"))
        t = R.limpar_titulo({"id": "t0000abcd", "tipo": "livro", "nome": "Rio Lua", "situacao": "visto", "gb": "../x", "capa_ol": "http://x", "pagina": 30})
        self.assertEqual((t["gb"], t["capa_ol"], t["pagina"], t["paginas_mes"]), ("", "", 0, {}))
        self.assertEqual(R.pagina_txt({"pagina": 12}), "página 12")
        self.assertIsNone(R.ref_livro(0))
        self.assertIsNone(R.ref_livro("ol:12"))
        self.assertIsNone(R.de_fonte({"titulos": []}, "livro", None))

    def test_ferramentas(self):
        usar = lambda nome, a=None: S.usar_ferramenta({"nome": nome, "argumentos": a or {}, "pessoa": {"nome": "ana"}})["texto"]  # noqa: E731
        self.assertEqual(usar("lendo"), "Nenhum livro em leitura agora.")
        r = usar("buscar_livro", {"nome": "lua"})
        self.assertIn("Rio Lua (2019) · Ana Autora · 240 páginas · Editora Sol · ISBN 9786500000047", r)
        self.assertIn("adicionar com tipo livro", r)
        self.assertIn("Adicionado", usar("adicionar", {"nome": "9786500000078", "tipo": "livro"}))
        self.assertIn("Jogo Coral", usar("buscar_livro", {"nome": "9786500000078"}))
        self.assertIn("já na lista", usar("buscar_livro", {"nome": "9786500000078"}))
        self.assertIn("1 em Quero ler", usar("lendo"))
        r = usar("marcar", {"titulo": "jogo coral", "pagina": 32})
        self.assertIn("lendo · Ana Autora · página 32 de 128", r)
        self.assertIn("página 32 de 128 (25%)", usar("lendo"))
        self.assertIn("Lendo: página 32 de 128.", usar("ver", {"titulo": "jogo coral"}))
        self.assertIn("Editora: Editora Mar.", usar("ver", {"titulo": "jogo coral"}))
        self.assertIn("Livros que a casa está lendo:", usar("resumo"))
        self.assertIn("lendo, página 32 de 128", usar("sugerir"))
        self.assertIn({"texto": "Jogo Coral", "detalhe": "lendo: página 32 de 128", "tipo": "livro"}, json.loads(usar("agora"))["linhas"])
        self.assertIn("Páginas lidas por mês: ", usar("graficos", {"tipo": "livro"}))
        with self.assertRaises(F.ErroFerramenta) as e:
            usar("adicionar", {"nome": "Nada Disso Existe", "tipo": "livro"})
        self.assertIn("Google Books nem na BrasilAPI", str(e.exception))
        with self.assertRaises(F.ErroFerramenta):
            usar("buscar_livro", {"nome": "9786500000092"})
        pedir(self.base, "POST", "/api/ajustes", {"tipos": {"livro": False, "filme": True}})
        with self.assertRaises(F.ErroFerramenta):
            usar("buscar_livro", {"nome": "lua"})
        self.assertEqual(F.texto_livros([]), "Nenhum livro com esse nome ou ISBN.")

    def test_graficos_contam_os_livros(self):
        t = self.add(gb="gbRioLua01")[1]["titulo"]
        self.mudar(t["id"], {"pagina": 120})
        r = S.relatorio.dados(S.ler(), "tudo", "livro", [], date(2026, 11, 24), True, datetime(2026, 11, 24, 10))
        n = {x["k"]: x for x in r["numeros"]}
        self.assertEqual((n["andamento"]["nome"], n["andamento"]["valor"], n["andamento"]["sub"], n["quero"]["sub"]), ("Lendo", 1, "120 páginas lidas", "1 em andamento"))
        g = {x["k"]: x for x in r["graficos"]}
        self.assertEqual((g["paginas"]["total"], g["paginas"]["colunas"][-1]["n"]), (120, 120))
        self.assertEqual((r["itens"][0]["titulos"][0]["situacao"], r["itens"][0]["titulos"][0]["ep"]), ("Lendo", "p. 120/240"))
        pedir(self.base, "POST", "/api/ajustes", {"tipos": {"serie": True}})
        r = S.relatorio.dados(S.ler(), "tudo", "", [], date(2026, 11, 24), False, datetime(2026, 11, 24, 10))
        self.assertEqual({x["k"]: x for x in r["numeros"]}["andamento"]["valor"], 1, "sem tipo, o Em andamento conta o livro")
        r = S.relatorio.dados(S.ler(), "tudo", "serie", [], date(2026, 11, 24), False, datetime(2026, 11, 24, 10))
        self.assertNotIn("paginas", [x["k"] for x in r["graficos"]])

    def test_o_laco_para_na_cota(self):
        self.add(gb="gbRioLua01")
        self.add(gb="gbSunCity01")
        d = S.ler()
        for t in d["titulos"]:
            t["ol_em"] = "2026-01-01T00:00:00"
        S.salvar(d)
        S.DETALHES.clear()
        S.LIVROS_VISTOS.clear()
        apoio.TMDB.falha_gb = 429
        with mock.patch.object(S, "atualizar", wraps=S.atualizar) as at:
            S.uma_volta(datetime(2026, 11, 24, 10))
        self.assertEqual(at.call_count, 1, "a cota acabou: o laço para nos livros")


if __name__ == "__main__":
    unittest.main()
