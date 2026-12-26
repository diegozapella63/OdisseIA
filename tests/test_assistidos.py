"""OdisseIA 0.90.0 (a ideia OD-N02, aprovada pelo dono em 26/12: «Trazer o que a casa viu»): o arquivo da Netflix, o do Prime Video (o da
Amazon e o do exportador da comunidade) e uma lista qualquer viram títulos; a procura no TMDB de mentira; o que entra, o que só ganha o dia e
o Desfazer. Tudo inventado (Ana e Beto); o hoje é 24/11/2026."""
import base64
import datetime
import io
import json
import os
import threading
import time
import unittest
import zipfile
from unittest import mock

from tests import apoio, test_saem as SAEM
from tests.apoio import S

import assistidos as AS
import relatorio
import tmdb as T

R = S.R
HOJE, ANA, BETO = apoio.HOJE[:10], "person.ana", "person.beto"
DIA = datetime.date.fromisoformat(HOJE)
tit = SAEM.tit
EXPORTADOR = ('"Date Watched","Type","Title","Episode Title","Global Title Identifier","Episode Global Title Identifier","Path","Episode Path","Image URL"\n'
              '"2025-09-28 02:00:24.173","Series","Mar de Estrelas - Season 1","Episode 1: ""A PARTIDA""","amzn1.dv.gti.1","amzn1.dv.gti.2","/detail/1","/detail/2","https://x/y.jpg"\n'
              '"1758024000000","Movie","A Grande Viagem","","amzn1.dv.gti.3","","/detail/3","","https://x/z.jpg"\n')


def ler(texto, ordem=None):
    return AS.ler(texto if isinstance(texto, bytes) else texto.encode("utf-8"), ordem, DIA)


def curto(texto, ordem=None):
    """[(nome, série?, dia, {temporada: [episódios]})]"""
    return [(t["nome"], t["serie"], t["dia"], {n: list(e) for n, e in t["temps"].items()}) for t in ler(texto, ordem)["itens"]]


def ziper(**arqs):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, dado in arqs.items():
            z.writestr(nome.replace("__", "/").replace("_", "."), dado)
    return b.getvalue()


class Arquivos(unittest.TestCase):
    def test_netflix(self):
        en = '﻿Title,Date\n"Mar de Estrelas: Temporada 2: O Farol","25/12/2024"\n"Mar de Estrelas: Temporada 1: A Partida","03/02/2024"\nA Grande Viagem,01/02/2023\n"Rio Lua: Volume 2",01/02/2023\n"Vale Cinza: Minissérie: Episódio 3",01/01/2023\n'
        self.assertEqual(curto(en), [
            ("Mar de Estrelas", True, "2024-12-25", {2: ["ofarol"], 1: ["apartida"]}), ("A Grande Viagem", None, "2023-02-01", {}),
            ("Rio Lua: Volume 2", None, "2023-02-01", {}), ("Vale Cinza", True, "2023-01-01", {1: [3]})], "o Volume 2 de um filme não é temporada")
        pt = "Título;Data\r\nTorre: Torre 2: Capítulo dois;25/03/24\r\nTorre: Torre 2: Capítulo um;11/03/24\r\nTorre: Torre: O começo;01/03/24\r\n"
        self.assertEqual(curto(pt), [("Torre", True, "2024-03-25", {2: [2, 1], 1: ["ocomeco"]})], "a série que não diz a palavra temporada")
        self.assertEqual([x[2] for x in curto(en.encode("utf-16"))], [x[2] for x in curto(en)])
        self.assertEqual(curto("Título;Data\nRio Lúa;13/02/2024\n".encode("cp1252"))[0][0], "Rio Lúa")

    def test_a_ordem_do_dia_e_do_mes(self):
        dia = lambda t, o=None: ler("Title,Date\n" + t, o)  # noqa: E731
        self.assertEqual([t["dia"] for t in dia("Rio Lua,3/12/24\nTorre,12/31/23\n")["itens"]], ["2024-03-12", "2023-12-31"], "um 31 decide o arquivo inteiro")
        self.assertEqual([t["dia"] for t in dia("Rio Lua,03/12/2026\nTorre,02/05/2023\n")["itens"]], ["2026-03-12", "2023-02-05"], "ninguém viu nada em dezembro que vem")
        r = dia("Torre,05/05/23\nRio Lua,3/4/24\n")
        self.assertEqual(r, {"pergunta": {"texto": "3/4/24", "nome": "Rio Lua", "dma": "2024-04-03", "mda": "2024-03-04"}})
        self.assertEqual(dia("Rio Lua,3/4/24\n", "dma")["itens"][0]["dia"], "2024-04-03")
        self.assertEqual(dia("Rio Lua,3/4/24\n", "mda")["itens"][0]["dia"], "2024-03-04")
        self.assertEqual([t["dia"] for t in dia("Torre,05/05/23\n")["itens"]], ["2023-05-05"], "5/5 dá no mesmo: não pergunta")
        self.assertEqual([t["dia"] for t in dia("Torre,31/02/2024\nRio Lua,45/45/2024\nMar,01/01/1901\n")["itens"]], [None] * 3, "o dia que não existe fica sem data")

    def test_prime_do_exportador(self):
        self.assertEqual(curto(EXPORTADOR), [("Mar de Estrelas", True, "2025-09-28", {1: [1]}), ("A Grande Viagem", False, "2025-09-16", {})])
        js = json.dumps([{"dateWatched": 1759024824173, "type": "Series", "title": "Mar de Estrelas - Temporada 2", "episodeTitle": "Episódio 4: Terra à Vista", "id": "a", "path": "/x"},
                         {"dateWatched": "2025-09-16 10:00:00.000", "type": "Movie", "title": "A Grande Viagem", "episodeTitle": "", "id": "b", "path": "/y"}])
        self.assertEqual([(x[0], x[1], x[3]) for x in curto(js)], [("Mar de Estrelas", True, {2: [4]}), ("A Grande Viagem", False, {})])
        trocado = '"Quando","Que","Coisa","Pedaço"\n"2025-09-28 12:00:24.173","Series","Mar de Estrelas - Season 1","Episode 1: A"\n"2025-09-28 13:00:24.173","Series","Mar de Estrelas - Season 1","Episode 2: B"\n"2025-09-27 12:00:24.173","Movie","Rio Lua",""\n'
        self.assertEqual([(x[0], x[2], x[3]) for x in curto(trocado)], [("Mar de Estrelas", "2025-09-28", {1: [1, 2]}), ("Rio Lua", "2025-09-27", {})], "as colunas com outros nomes, pelo que há dentro")

    def test_prime_da_amazon(self):
        dentro = "Title,Playback Start Datetime (UTC),Seconds Viewed\nMar de Estrelas - Season 1,2025-05-02T15:10:00Z,1200\nRio Lua (Legendado),2025-05-03 15:10:00,1200\n"
        z = ziper(**{"Digital_PrimeVideo_ViewingHistory__Digital_PrimeVideo_ViewingHistory_csv": dentro, "Outra_csv": "Title,Date\nNada disso,01/01/2020\n", "leia_txt": "oi"})
        self.assertEqual(curto(z), [("Rio Lua", None, "2025-05-03", {}), ("Mar de Estrelas", True, "2025-05-02", {1: []})])
        self.assertEqual(curto(ziper(historia_json=json.dumps({"dados": {"itens": [{"title": "Rio Lua", "date": "2024-05-03"}]}}))), [("Rio Lua", None, "2024-05-03", {})])

    def test_zip_ruim_nao_abre(self):
        for dado, frase in ((b"PK\x03\x04quebrado", "danificado"), (ziper(foto_jpg="x"), "Não achei títulos"), (b"\x00\x01\x02foto", "Não achei títulos"), (b"<!DOCTYPE html><p>oi", "Não achei títulos"), (b"", "Não achei títulos")):
            with self.assertRaisesRegex(ValueError, frase):
                ler(dado)
        with mock.patch.object(AS, "MAX_ARQUIVO", 1000), self.assertRaisesRegex(ValueError, "grande demais"):
            ler(ziper(bomba_csv="Title,Date\n" + "0" * 5000))
        with mock.patch.object(AS, "MAX_ABERTO", 1500), self.assertRaisesRegex(ValueError, "grande demais"):
            ler(ziper(a_csv="Title\n" + "a" * 900, b_csv="Title\n" + "b" * 900))
        z = bytearray(ziper(a_csv="Title\nRio Lua\n"))
        for marca, onde in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):  # a senha
            z[z.index(marca) + onde] |= 1
        with self.assertRaisesRegex(ValueError, "computador"):
            ler(bytes(z))

    def test_uma_lista_colada(self):
        self.assertEqual(curto("Rio Lua - 12/03/2024\n13/03/2024 Vale Cinza T1E5\nMar Alto\nO Rei, a Lua e o Sol\nBreaking Mar 2x03\n25 de dezembro de 2023 - Torre\nmarch 5, 2023: Farol\n", "dma"), [
            ("Vale Cinza", True, "2024-03-13", {1: [5]}), ("Rio Lua", None, "2024-03-12", {}), ("Torre", None, "2023-12-25", {}), ("Farol", None, "2023-03-05", {}),
            ("Mar Alto", None, None, {}), ("O Rei, a Lua e o Sol", None, None, {}), ("Breaking Mar", True, None, {2: [3]})])
        pagina = "25 de dezembro de 2025\nVale Cinza - Temporada 2\nEpisódios assistidos\nEpisódio 8: O Fim\nEpisódio 7: Quase\nExcluir episódios do histórico de exibição\nDecember 24, 2025\nRio Lua\nDelete movie from watch history\n"
        self.assertEqual(curto(pagina), [("Vale Cinza", True, "2025-12-25", {2: [8, 7]}), ("Rio Lua", None, "2025-12-24", {})], "a página do Prime Video, copiada")
        self.assertEqual([x[0] for x in curto("Título\nRio Lua\nTorre\n")], ["Rio Lua", "Torre"])
        self.assertEqual([(x[0], x[1], x[3]) for x in curto("Open Season 2\nVale Cinza temporada 2\nTorre - Season 3\n")], [("Open Season 2", None, {}), ("Vale Cinza", True, {2: []}), ("Torre", True, {3: []})], "o filme com Season no nome")
        self.assertEqual(curto('"O Rei, a Lua",12/03/2024\nTorre,13/03/2024\n')[1][0], "O Rei, a Lua")
        a = ler("Duna Azul (2021)\nDuna Azul (1984)\n")["itens"]
        self.assertEqual([(t["nome"], t["ano"]) for t in a], [("Duna Azul", 2021), ("Duna Azul", 1984)], "o ano separa os dois filmes de mesmo nome")

    def test_planilhas_de_outros_lugares(self):
        self.assertEqual(curto("tv_show_name,episode_season_number,episode_number,created_at\nVale Cinza,1,4,2024-05-02 10:00:00\n"), [("Vale Cinza", True, "2024-05-02", {1: [4]})])
        self.assertEqual([(t["nome"], t["ano"], t["dia"]) for t in ler("Date,Name,Year,URI\n2024-05-02,Rio Lua,2021,https://x\n")["itens"]], [("Rio Lua", 2021, "2024-05-02")])
        self.assertEqual(curto("Série,Título,Temporada,Data\nVale Cinza,O Farol,Temporada dois,02/05/2024\n", "dma"), [("Vale Cinza", True, "2024-05-02", {2: ["ofarol"]})])
        with self.assertRaisesRegex(ValueError, "um perfil só"):
            ler("Profile Name,Title,Date\nAna,Rio Lua,02/05/2024\nBeto,Torre,02/05/2024\n")

    def test_um_arquivo_enorme_e_rapido(self):
        g = "Title,Date\n" + "".join(f'"Série {i % 300}: Temporada {i % 5 + 1}: Episódio {i % 23}","{i % 28 + 1:02d}/{i % 12 + 1:02d}/2023"\n' for i in range(20000))
        antes = time.process_time()
        self.assertEqual(len(ler(g)["itens"]), 300)
        self.assertLess(time.process_time() - antes, 20)


def achado(n, nome, ano=2020, votos=10, tipo="filme", original=""):
    return {"tmdb": n, "tipo": tipo, "nome": nome, "original": original or nome, "ano": ano, "capa": "", "votos": votos}


class Escolher(unittest.TestCase):
    def test_so_o_nome_igual_e_certo(self):
        t = {"nome": "Rio Lua", "serie": None, "dia": "2022-01-01", "ano": None, "temps": {}}
        um, dois, novo = achado(1, "Rio Lua"), achado(2, "Rio Lua", 2001, 9), achado(3, "Rio Lua", 2025)
        self.assertEqual(AS.escolher(t, [um, novo]), (um, [um]), "o de 2025 não existia quando a casa viu")
        self.assertEqual(AS.escolher(t, [um, dois]), (None, [um, dois]))
        famoso = achado(4, "Lua", 2010, 5000, original="Rio Lua")
        self.assertEqual(AS.escolher(t, [um, famoso]), (famoso, [famoso, um]), "um muito mais conhecido, pelo nome original")
        self.assertEqual(AS.escolher(t, [achado(5, "Rio Lua 2")])[0], None)
        self.assertEqual(AS.escolher(t, [um], primeira=False), (None, [um]), "a segunda tentativa é sempre para conferir")
        self.assertEqual(AS.escolher(dict(t, ano=2001), [um, dois]), (dois, [dois]))
        serie = achado(6, "Rio Lua", tipo="serie")
        self.assertEqual(AS.escolher(t, [serie, um])[0], None)
        self.assertEqual(AS.escolher(t, [serie, um], filme_antes=True)[0], um, "na Netflix, sem a temporada é um filme")

    def test_onde_parou(self):
        det = {"temporadas": [{"n": 1, "episodios": 3}, {"n": 2, "episodios": 4}], "ultimo": {"temp": 2, "ep": 2}}
        p = lambda temps, nomes=None: AS.onde_parou({"temps": temps}, det, nomes)  # noqa: E731
        e = lambda *ks: {k: (f"Episódio {k}" if isinstance(k, int) else k, None) for k in ks}  # noqa: E731
        self.assertEqual(p({}), (2, 2, True), "o nome da série e mais nada: a série inteira")
        self.assertEqual(p({1: e(1, 2, 3), 2: e(1, 2)}), (2, 2, True))
        self.assertEqual(p({1: e(2)}), (1, 2, False))
        self.assertEqual(p({1: e("apartida", "osinal")}, {"osinal": 3}), (1, 3, False), "pelo nome do episódio")
        self.assertEqual(p({1: e("a", "b")}), (1, 2, False), "sem achar o nome, pela conta")
        self.assertEqual(p({5: e("a"), 1: e("b", "c", "d")}), (2, 1, False), "a temporada que o TMDB não tem: pela conta dos episódios")
        self.assertEqual(AS.onde_parou({"temps": {}}, {"temporadas": []}), (0, 0, True))
        self.assertEqual(AS.temporada_a_ler({"temps": {1: e("a")}}, det), 1)
        self.assertIsNone(AS.temporada_a_ler({"temps": {1: e(1)}}, det), "o número já veio no nome")


class Base(SAEM.Base):
    def setUp(self):
        super().setUp()
        S.PROCURA["p"] = None
        S.esquecer_importacao()
        self.addCleanup(S.PROCURA.update, p=None)
        self.addCleanup(S.esquecer_importacao)

    def acao(self, acao, **campos):
        return self.pedir("POST", "/api/assistidos", dict(campos, acao=acao))

    def esperar(self, *estados):
        for _ in range(400):
            r = self.pedir("GET", "/api/assistidos")[1]
            if (r["procura"] or {}).get("estado") in estados:
                return r
            time.sleep(.025)
        self.fail(f"não chegou em {estados}: {r}")

    def ler(self, texto, fonte="netflix", **campos):
        st, r = self.acao("ler", fonte=fonte, arquivo=base64.b64encode(texto if isinstance(texto, bytes) else texto.encode()).decode(), **campos)
        self.assertEqual(st, 200, r)
        return self.esperar("pronto", "parado")["procura"]

    def gravar(self, escolhas=None, **campos):
        r = self.acao("gravar", id=S.PROCURA["p"].id, escolhas=escolhas or {}, **campos)
        self.assertEqual(r[0], 200, r)
        r = self.esperar(None, "pronto", "parado")
        for t in threading.enumerate():  # as capas
            if t.name.endswith("(gravar_procura)"):
                t.join(20)
        return r

    def grupo(self, g, de=0):
        return self.pedir("GET", f"/api/assistidos?grupo={g}&de={de}")[1]

    def nome(self, n):
        return next(t for t in S.ler()["titulos"] if t["nome"] == n)


HISTORICO = ('Title,Date\n"Mar de Estrelas: Temporada 1: À Deriva",21/11/2026\n"Mar de Estrelas: Temporada 1: A Partida",20/11/2026\nA Grande Viagem,25/12/2024\nThe Long Trip 2,24/12/2024\n'
             '"Casa no Morro: Temporada 1: Episódio 2",13/01/2024\n"Casa no Morro: Temporada 1: Episódio 1",12/01/2024\nFarol,11/01/2024\nTítulo que Ninguém Conhece,10/01/2024\n')


class Importar(Base):
    def test_do_arquivo_a_lista_e_o_desfazer(self):
        self.casa()
        p = self.ler(HISTORICO)
        self.assertEqual({k: p[k] for k in ("estado", "total", "feitos", "certo", "duvida", "nada", "iguais")}, {"estado": "pronto", "total": 6, "feitos": 6, "certo": 4, "duvida": 1, "nada": 1, "iguais": 0})
        certos = {x["nome"]: x for x in self.grupo("certo")["itens"]}
        self.assertEqual([(certos["Mar de Estrelas"][k]) for k in ("parou", "muda", "eps", "dia")], [[1, 2, False], "novo", 2, "2026-11-21"], "o número do episódio, pelo nome")
        self.assertEqual(certos["Casa no Morro"]["parou"], [1, 2, True])
        self.assertEqual(certos["The Long Trip 2"]["ops"][0]["nome"], "A Grande Viagem 2", "pelo nome original")
        duvida = self.grupo("duvida")["itens"][0]
        self.assertEqual((duvida["nome"], [o["nome"] for o in duvida["ops"]]), ("Farol", ["Farol Distante"]))
        self.assertEqual([x["nome"] for x in self.grupo("nada")["itens"]], ["Título que Ninguém Conhece"])
        self.assertEqual(S.ler()["titulos"], [], "nada entra antes de a pessoa conferir")

        r = self.gravar({str(duvida["k"]): 0, str(certos["The Long Trip 2"]["k"]): -1})
        self.assertIsNone(r["procura"])
        self.assertEqual({k: r["ultima"][k] for k in ("em", "fonte", "novos", "mudados")}, {"em": apoio.HOJE, "fonte": "netflix", "novos": 4, "mudados": 0})
        v = self.nome("A Grande Viagem")
        self.assertEqual((v["situacao"], v["visto_em"], v["criado"][:10], v["idade"]), ("visto", "2024-12-25", "2024-12-25", "12"))
        m = self.nome("Mar de Estrelas")
        self.assertEqual((m["situacao"], m["temp"], m["ep"], m["criado"][:10], m["atualizado"][:10]), ("quero", 1, 2, "2026-11-20", "2026-11-21"), "pela metade: Continuar vendo")
        c = self.nome("Casa no Morro")
        self.assertEqual((c["situacao"], c["visto_em"], c["temp"], c["ep"]), ("visto", "2024-01-13", 1, 2))
        self.assertEqual(self.nome("Farol Distante")["visto_em"], "2024-01-11")
        self.assertTrue(os.path.exists(S.caminho_capa(v["capa"])), "a capa chegou")
        self.assertFalse(S.precisa_atualizar(m, S.datetime.fromisoformat(apoio.HOJE)), "os detalhes são de agora: o laço não pede tudo outra vez")
        self.assertEqual(S.prog_ler()["dias"], {"2026-11-21": {"ep": {m["id"]: 1}}, "2026-11-20": {"ep": {m["id"]: 1}}}, "cada episódio no dia dele, e nada em hoje")
        self.assertEqual(S.versoes()[0]["motivo"], "antes de importar o que já vi")

        st, d = self.acao("desfazer", id=r["ultima"]["id"])
        self.assertEqual((st, d["sairam"], d["ultima"], S.ler()["titulos"]), (200, 4, None, []))
        self.assertEqual({k: v for k, v in S.prog_ler()["dias"].items() if v.get("ep")}, {})
        self.assertEqual(self.acao("desfazer", id=r["ultima"]["id"])[0], 400, "uma vez só")

    def test_o_que_ja_esta_na_lista(self):
        nota = {"notas": "A Carla indicou", "categoria": ""}
        self.casa(tit(1, "filme", "A Grande Viagem", tmdb=101, situacao="visto", visto_em=None, **nota),
                  tit(2, "filme", "A Grande Viagem 2", tmdb=105, situacao="quero", criado="2026-10-01T10:00:00", **nota),
                  tit(3, "filme", "Farol Distante", tmdb=103, situacao="visto", visto_em="2023-01-01"),
                  tit(4, "serie", "Mar de Estrelas", tmdb=202, situacao="quero", temp=1, ep=1, temporadas=[{"n": 1, "episodios": 3}, {"n": 2, "episodios": 4}], ultimo={"temp": 2, "ep": 2, "data": "2026-11-20"}))
        p = self.ler(HISTORICO + "Farol Distante,02/02/2024\n")
        self.assertEqual((p["iguais"], p["certo"]), (2, 3), "o visto com o dia e o que voltou para o Quero ver depois ficam como estão")
        self.assertEqual({x["nome"]: x["muda"] for x in self.grupo("certo")["itens"]}, {"A Grande Viagem": "dia", "Mar de Estrelas": "ep", "Casa no Morro": "novo"})
        r = self.gravar()["ultima"]
        self.assertEqual((r["novos"], r["mudados"]), (1, 2))
        v = self.nome("A Grande Viagem")
        self.assertEqual((v["visto_em"], v["notas"]), ("2024-12-25", "A Carla indicou"))
        self.assertEqual(self.nome("A Grande Viagem 2")["situacao"], "quero")
        m = self.nome("Mar de Estrelas")
        self.assertEqual((m["temp"], m["ep"]), (1, 2))
        self.assertEqual(S.prog_ler()["dias"]["2026-11-21"]["ep"], {m["id"]: 1}, "só o episódio que ainda não estava marcado")
        self.assertNotIn("2026-11-20", S.prog_ler()["dias"])
        # a casa mexe na série depois: o Desfazer deixa como ela deixou
        self.pedir("POST", "/api/titulo", {"acao": "mudar", "id": m["id"], "campos": {"temp": 1, "ep": 3}})
        d = self.acao("desfazer", id=r["id"])[1]
        self.assertEqual((d["sairam"], d["voltaram"], d["ficaram"]), (1, 1, 1))
        self.assertIsNone(self.nome("A Grande Viagem")["visto_em"])
        self.assertEqual(self.nome("Mar de Estrelas")["ep"], 3)

    def test_o_que_foi_escrito_a_mao_nao_repete(self):
        self.casa(tit(1, "filme", "A grande viagem", situacao="quero", criado="2024-01-01T10:00:00", notas="Do Beto"), tit(2, "serie", "Casa no Morro", situacao="quero"))
        p = self.ler(HISTORICO)
        self.assertEqual({x["nome"]: x["muda"] for x in self.grupo("certo")["itens"]}["A Grande Viagem"], "visto")
        self.gravar()
        self.assertEqual((p["certo"], len(S.ler()["titulos"])), (4, 4), "os dois da casa e mais dois")
        v, c = self.nome("A grande viagem"), self.nome("Casa no Morro")
        self.assertEqual((v["situacao"], v["visto_em"], v["notas"], c["situacao"], c["visto_em"]), ("visto", "2024-12-25", "Do Beto", "visto", "2024-01-13"))

    def test_de_quem_e(self):
        d = self.casa(tit(1, "filme", "A Grande Viagem", tmdb=101, situacao="visto", visto_em="2023-01-01", quem=[BETO]),
                      tit(2, "filme", "Farol Distante", tmdb=103, situacao="quero", quem=[BETO]),
                      tit(3, "serie", "Mar de Estrelas", tmdb=202, situacao="quero", quem=[ANA, BETO], cada={ANA: {"temp": 0, "ep": 0}, BETO: {"temp": 1, "ep": 3}}, temp=1, ep=3,
                          temporadas=[{"n": 1, "episodios": 3}, {"n": 2, "episodios": 4}], ultimo={"temp": 2, "ep": 2, "data": "2026-11-20"}))
        del d
        self.pedir("POST", "/api/ajustes", {"quem": True})
        self.assertEqual(self.acao("ler", fonte="netflix", texto="Rio", quem=["person.x"])[0], 400)
        p = self.ler(HISTORICO + "Farol Distante,02/02/2024\n", quem=[ANA, ANA])
        self.assertEqual(p["quem"], [ANA])
        self.assertEqual({x["nome"]: x["muda"] for x in self.grupo("certo")["itens"]}, {"A Grande Viagem": "quem", "The Long Trip 2": "novo", "Mar de Estrelas": "ep", "Casa no Morro": "novo"})
        self.gravar()
        v = self.nome("A Grande Viagem")
        self.assertEqual((sorted(v["quem"]), v["visto_em"]), ([ANA, BETO], "2023-01-01"), "a Ana entra em Quem; o dia do Beto fica")
        self.assertEqual((self.nome("Farol Distante")["situacao"], self.nome("Farol Distante")["quem"]), ("quero", [BETO]), "o que o Beto quer ver continua dele")
        m = self.nome("Mar de Estrelas")
        self.assertEqual((m["cada"][ANA], m["cada"][BETO], m["ep"]), ({"temp": 1, "ep": 2}, {"temp": 1, "ep": 3}, 3), "só o episódio da Ana andou")
        self.assertEqual(self.nome("Casa no Morro")["quem"], [ANA])
        # o perfil dos dois: o que o Beto queria ver já foi visto pelos dois
        self.ler(HISTORICO + "Farol Distante,24/11/2026\n", quem=[ANA, BETO])
        self.gravar({str(x["k"]): 0 for x in self.grupo("certo")["itens"] if x["nome"] == "Farol Distante"}, certos=False)
        f = self.nome("Farol Distante")
        self.assertEqual((f["situacao"], f["visto_em"], sorted(f["quem"]), self.nome("Casa no Morro")["quem"]), ("visto", HOJE, [ANA, BETO], [ANA]), "com todos desmarcados, só o que a pessoa marcou")

    def test_uma_lista_sem_dias(self):
        self.casa(tit(1, "filme", "Farol Distante", tmdb=103, situacao="quero"))
        self.assertEqual(self.acao("ler", fonte="outro", texto="A Grande Viagem\nCasa no Morro\nFarol Distante\n")[0], 200)
        self.esperar("pronto")
        self.gravar()
        for n in ("A Grande Viagem", "Casa no Morro", "Farol Distante"):
            self.assertEqual((self.nome(n)["situacao"], self.nome(n)["visto_em"]), ("visto", None), n)
        self.assertEqual(S.prog_ler()["dias"], {})
        self.assertNotIn("entraram", relatorio.fila(S.ler()["titulos"], ["2026-11"]), "sem o dia, não conta como a fila que cresceu este mês")

    def test_a_pergunta_da_data(self):
        self.casa()
        st, r = self.acao("ler", fonte="netflix", texto="Title,Date\nA Grande Viagem,03/04/2024\n")
        self.assertEqual((st, r["pergunta"]["texto"]), (200, "03/04/2024"))
        self.assertIsNone(S.PROCURA["p"])
        self.acao("ler", fonte="netflix", texto="Title,Date\nA Grande Viagem,03/04/2024\n", ordem="dma")
        self.esperar("pronto")
        self.assertEqual(self.grupo("certo")["itens"][0]["dia"], "2024-04-03")

    def test_o_que_nao_da(self):
        self.casa()
        for campos, frase in (({"fonte": "outra"}, "de onde vem"), ({"arquivo": "###"}, "ler o arquivo"), ({"arquivo": ""}, "Não achei títulos")):
            st, r = self.acao("ler", **dict({"fonte": "netflix"}, **campos))
            self.assertEqual(st, 400)
            self.assertIn(frase, r["erro"])
        with mock.patch.object(AS, "MAX_ARQUIVO", 3):
            self.assertIn("grande demais", self.acao("ler", fonte="netflix", texto="Rio Lua")[1]["erro"])
        self.assertIn("não está mais aberta", self.acao("parar", id="x")[1]["erro"])
        self.assertEqual(self.pedir("GET", "/api/assistidos?grupo=certo")[0], 404)
        self.ler("Title,Date\nA Grande Viagem,25/04/2024\n")
        i = S.PROCURA["p"].id
        self.assertIn("Marque pelo menos um", self.acao("gravar", id=i, escolhas={"0": -1})[1]["erro"])
        self.assertIn("Ação", self.acao("dançar", id=i)[1]["erro"])
        self.assertEqual(self.pedir("GET", "/api/assistidos?grupo=certo&de=x")[0], 404)
        self.assertIsNone(self.acao("cancelar", id=i)[1]["procura"])
        S.guardar_chave("")
        self.assertIn("chave do TMDB", self.acao("ler", fonte="netflix", texto="Rio Lua")[1]["erro"])
        self.pedir("POST", "/api/ajustes", {"historico": False})
        self.assertIn("Guardar o que foi concluído", self.acao("ler", fonte="netflix", texto="Rio Lua")[1]["erro"])

    def test_o_tipo_desligado(self):
        self.casa()
        self.pedir("POST", "/api/ajustes", {"tipos": {"serie": False}})
        p = self.ler(HISTORICO)
        self.assertEqual((p["fora"], p["total"]), (2, 4), "as séries ficam de fora, e a tela diz quantas")
        self.acao("cancelar", id=p["id"])
        self.assertIn("só há séries", self.acao("ler", fonte="netflix", texto='Title,Date\n"Torre: Temporada 1: Um",25/04/2024\n')[1]["erro"])

    def test_a_lista_cheia_nao_grava_pela_metade(self):
        self.casa()
        self.ler(HISTORICO)
        with mock.patch.object(R, "MAX_TITULOS", 2):
            r = self.gravar()["procura"]
        self.assertIn("cabem mais 2", r["erro"])
        self.assertEqual((r["estado"], S.ler()["titulos"]), ("pronto", []))
        with mock.patch.object(S, "guardar_versao", side_effect=RuntimeError("disco")):
            self.assertIn("Não consegui guardar", self.gravar()["procura"]["erro"])
        self.assertEqual(S.ler()["titulos"], [])

    def test_o_que_sumiu_do_tmdb_ou_entrou_no_meio(self):
        self.casa()
        self.ler("Title,Date\nA Grande Viagem,25/12/2024\n")
        S.DETALHES.clear()
        with mock.patch.object(T.TMDB, "detalhes", side_effect=T.NaoAchou("sumiu")):
            self.assertIn("saíram do TMDB", self.gravar()["procura"]["erro"])
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "visto"}, ANA)  # outra pessoa pôs enquanto a janela estava aberta
        self.assertIn("já estão na lista", self.gravar()["procura"]["erro"])
        self.assertEqual(len(S.ler()["titulos"]), 1)

    def test_parar_continuar_e_o_erro(self):
        self.casa()
        solta, pediu = threading.Event(), []

        def procurar(_self, nome, tipo=""):
            pediu.append(nome)
            if len(pediu) > 3:
                solta.wait(20)
            return [dict(achado(len(pediu), nome), data="")]
        with mock.patch.object(T.TMDB, "procurar", procurar):
            self.acao("ler", fonte="outro", texto="\n".join(f"Filme número {i}" for i in range(40)))
            i = S.PROCURA["p"].id
            self.assertIn("Já há um histórico", self.acao("ler", fonte="outro", texto="Outro")[1]["erro"])
            self.assertIn("Espere", self.acao("gravar", id=i, escolhas={"0": 0})[1]["erro"]) if S.PROCURA["p"].resumo()["feitos"] else None
            for _ in range(200):
                if S.PROCURA["p"].resumo()["feitos"] >= 3:
                    break
                time.sleep(.02)
            self.assertEqual(self.acao("parar", id=i)[1]["procura"]["estado"], "parado")
            solta.set()
            time.sleep(.2)
            self.assertLessEqual(len(pediu), 6, "três por vez, e depois do Parar mais nenhum")
            self.acao("continuar", id=i)
            self.assertEqual(self.esperar("pronto")["procura"]["feitos"], 40)
            self.assertEqual(len(set(pediu)), 40)
            self.assertEqual(len(pediu), 40, "cada título uma vez só")
        with mock.patch.object(T.TMDB, "procurar", side_effect=T.ErroTMDB("Não consegui falar com o TMDB agora.")):
            self.assertEqual({k: v for k, v in self.ler("Rio Lua\nTorre", "outro").items() if k in ("estado", "erro", "feitos")}, {"estado": "parado", "erro": "Não consegui falar com o TMDB agora.", "feitos": 0})
        with mock.patch.object(T.TMDB, "procurar", side_effect=KeyError("torto")):
            self.assertEqual(self.ler("Rio Lua\nTorre", "outro")["nada"], 2, "um erro inesperado num título não para os outros")

    def test_o_tmdb_pede_um_tempo(self):
        vez = []

        def procurar(_self, nome, tipo=""):
            vez.append(1)
            if len(vez) < 3:
                raise T.Espera("espere")
            return []
        with mock.patch.object(AS.Procura, "ESPERA", 0), mock.patch.object(T.TMDB, "procurar", procurar):
            self.assertEqual(self.ler("Rio Lua", "outro")["estado"], "pronto")
            vez[:] = [-9]
        with mock.patch.object(AS.Procura, "ESPERA", 0), mock.patch.object(T.TMDB, "procurar", side_effect=T.Espera("O TMDB pediu um tempo")):
            self.assertIn("pediu um tempo", self.ler("Rio Lua", "outro")["erro"])

    def test_tres_mil_titulos(self):
        self.casa(*[tit(i + 1, "filme", f"Da casa {i}", tmdb=900000 + i) for i in range(500)])
        det = {"tipo": "filme", "sinopse": "x" * 300, "generos": ["Drama"], "onde": {}, "capa": "", "duracao": 100}
        with mock.patch.object(T.TMDB, "procurar", lambda _s, nome, tipo="": [dict(achado(int(nome.split()[-1]) + 1, nome), data="")]), \
                mock.patch.object(S, "detalhes", lambda tipo, n: dict(det, tmdb=n, nome=f"Filme {n - 1}", original="", ano=2020, data="2020-01-01")):
            antes = time.process_time()
            p = self.ler("\n".join(f"Filme {i}" for i in range(3200)), "outro")
            self.assertEqual((p["total"], p["passou"], p["certo"]), (3000, 200, 3000))
            pg = self.grupo("certo", 2940)
            self.assertEqual((len(pg["itens"]), pg["total"]), (60, 3000), "a tela recebe de 60 em 60")
            self.assertIn("cabem mais 2500", self.gravar()["procura"]["erro"])
            xs = self.grupo("certo")["itens"]
            r = self.gravar({str(k): -1 for k in range(500)})
            self.assertEqual((len(xs), r["ultima"]["novos"], len(S.ler()["titulos"])), (60, 2500, 3000))
            self.assertLess(time.process_time() - antes, 90)
        self.assertEqual(len({t["id"] for t in S.ler()["titulos"]}), 3000)

    def test_o_comecar_do_zero_e_o_importar_esquecem(self):
        self.casa()
        self.ler(HISTORICO)
        self.gravar()
        self.assertIsNotNone(S.importou())
        z = S.montar_zip()
        S.zerar()
        self.assertIsNone(S.importou())
        self.ler(HISTORICO)
        self.gravar()
        S.trocar_tudo(*S.ler_pacote(z), "antes de importar")
        self.assertIsNone(S.importou())
        with open(S.IMPORTOU_ARQ, "w", encoding="utf-8") as f:
            f.write("[1]")
        self.assertIsNone(S.importou(), "um arquivo torto é como não ter")

    def test_a_procura_esquecida_some(self):
        self.casa()
        self.ler(HISTORICO)
        S.PROCURA["p"].mexeu -= S.PROCURA_VALE + 1
        self.assertIsNone(S.assistidos_tela()["procura"])


if __name__ == "__main__":
    unittest.main()
