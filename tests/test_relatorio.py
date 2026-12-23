"""0.49.0 (o dono: "No odisseia tem que ter daí aba de gráficos e de relatório"): a conta dos Gráficos e do Relatório
(relatorio.py), o PDF, as rotas e a ferramenta graficos; e as cores nas ferramentas (a da categoria e a do app)."""
import json
import unittest
import zlib
from unittest import mock
from datetime import date, datetime

from tests import apoio
from tests.apoio import S, pedir

R, REL = S.R, S.relatorio
HOJE = date(2026, 11, 24)


def casa():
    """Uma casa inventada: séries, filmes, jogos e livros, com categorias, pessoas e datas."""
    t = lambda i, tipo, nome, sit, criado, visto=None, **x: dict({"id": f"t{i:08x}", "tipo": tipo, "nome": nome, "situacao": sit,  # noqa: E731
                                                                  "criado": criado, "visto_em": visto, "quem": [], "generos": []}, **x)
    d = R.limpar_dados({"titulos": [
        t(1, "serie", "Rio Lua", "quero", "2026-11-02T10:00:00", temp=1, ep=2, temporadas=[{"n": 1, "episodios": 5}], ultimo={"temp": 1, "ep": 5}, generos=["Drama"],
          quem=["person.ana"], onde={"assinatura": ["Netflix"]}, categoria="c000001"),
        t(2, "filme", "Cidade Sol", "visto", "2025-01-10T10:00:00", "2026-11-20", generos=["Drama", "Comédia"], quem=["person.ana", "person.beto"],
          onde={"assinatura": ["Netflix", "Max"]}, plataforma="Max"),
        t(3, "jogo", "Jogo Coral", "visto", "2026-03-01T10:00:00", "2026-04-15", generos=["Aventura"], plataformas=["PC", "Switch"], quem=["person.beto"],
          plataforma="Switch"),
        t(4, "livro", "Mar de Papel", "quero", "2024-06-01T10:00:00", ano=2001),
        t(5, "filme", "Noite Clara", "visto", "2024-02-01T10:00:00", "2024-03-01", categoria="c000002"),
    ], "categorias": {"serie": [{"id": "c000001", "nome": "Para ver a dois", "cor": "rosa"}], "filme": [{"id": "c000002", "nome": "Clássicos", "cor": "azul"}]},
        "ajustes": {"tipos": {"livro": True}}})
    return d


PESSOAS = [{"id": "person.ana", "nome": "Ana Souza"}, {"id": "person.beto", "nome": "Beto"}]


class TestConta(unittest.TestCase):
    def test_tudo(self):
        r = REL.dados(casa(), "tudo", "", PESSOAS, HOJE, itens=True, agora=datetime(2026, 11, 24, 9, 5))
        self.assertEqual((r["contagem"], r["quando"], r["periodo_nome"]), ("5 títulos", "24/11/2026 às 09:05", "Tudo"))
        n = {x["k"]: x for x in r["numeros"]}
        self.assertEqual((n["lista"]["valor"], n["quero"]["valor"], n["concluidos"]["valor"], n["concluidos"]["de"], n["andamento"]["valor"]), (5, 2, 3, 5, 1))
        self.assertEqual((n["lista"]["sub"], n["andamento"]["nome"]), ("", "Em andamento"))
        self.assertEqual((n["quero"]["sub"], n["andamento"]["sub"]), ("1 em andamento", "3 episódios para ver"))
        g = {x["k"]: x for x in r["graficos"]}
        self.assertEqual([(x["nome"], x["n"]) for x in g["tipos"]["linhas"]], [("Filmes", 2), ("Séries", 1), ("Jogos", 1), ("Livros", 1)])
        self.assertEqual(len(g["fila"]["colunas"]), 12, "Tudo: os 12 últimos meses (0.53.0: a fila × concluídos no lugar do Concluídos por mês)")
        self.assertEqual([(c["mes"], c["n"]) for c in g["fila"]["colunas"] if c["n"]], [("2026-04", 1), ("2026-11", 1)], "o de 2024 fica fora dos 12 meses")
        # 0.50.0: um cartão de cada tipo (só os tipos com títulos), com o ícone do tipo
        self.assertEqual([(k, g[k]["titulo"], g[k]["icone"]) for k in g if k.startswith("generos")],
                         [("generos_filme", "Gêneros dos filmes", "film"), ("generos_serie", "Gêneros das séries", "tv"), ("generos_jogo", "Gêneros dos jogos", "gamepad")])
        self.assertEqual([(x["nome"], x["n"]) for x in g["generos_filme"]["linhas"]], [("Comédia", 1), ("Drama", 1)])
        # onde a casa assiste ou joga: a escolhida (ou a única); sem ela, «Sem serviço»; nunca todas onde saiu
        self.assertEqual([(k, g[k]["titulo"]) for k in g if k.startswith("plataformas")],
                         [("plataformas_filme", "Onde assisto os filmes"), ("plataformas_serie", "Onde assisto as séries"), ("plataformas_jogo", "Plataformas dos jogos")])
        self.assertEqual([(x["nome"], x["n"]) for x in g["plataformas_filme"]["linhas"]], [("Max", 1), ("Sem serviço", 1)])
        self.assertEqual([(x["nome"], x["n"]) for x in g["plataformas_jogo"]["linhas"]], [("Switch", 1)])
        self.assertEqual([(x["nome"], x["n"], x["cor"]) for x in g["categorias"]["linhas"]], [("Clássicos", 1, "azul"), ("Para ver a dois", 1, "rosa"), ("Sem categoria", 3, "")])
        # quem vê mais, de cada tipo: o placar (com o empate, ninguém na frente); uma pessoa só, sem placar
        self.assertEqual([(k, g[k]["titulo"]) for k in g if k.startswith("quem")], [("quem_filme", "Quem vê mais filmes"), ("quem_serie", "Quem vê as séries"), ("quem_jogo", "Quem joga")])
        self.assertEqual([(x["nome"], x["n"], x["lider"], x["pcor"]) for x in g["quem_filme"]["linhas"]], [("Ana", 1, False, "azul"), ("Beto", 1, False, "rosa")])
        self.assertEqual((g["quem_filme"]["placar"], g["quem_filme"]["unidade"]), (True, ["filme", "filmes"]))
        self.assertEqual([s["tipo"] for s in r["itens"]], ["filme", "serie", "jogo", "livro"])
        f = r["itens"][0]["titulos"]
        self.assertEqual([(x["nome"], x["situacao"], x["data"]) for x in f], [("Cidade Sol", "Visto", "20/11/2026"), ("Noite Clara", "Visto", "01/03/2024")])
        self.assertEqual((r["itens"][1]["titulos"][0]["ep"], r["itens"][1]["titulos"][0]["categoria"]), ("T1 E2", "Para ver a dois"))
        txt = REL.texto(r)
        self.assertTrue(txt.startswith("OdisseIA em números (tudo): 5 títulos.\n- Na lista: 5\n- Quero: 2 (1 em andamento)"), txt)
        self.assertIn("Entraram e concluídos (entraram/concluídos): dez/25 0/0,", txt)
        self.assertIn("Gêneros dos filmes: Comédia 1, Drama 1", txt)
        self.assertIn("Quem vê mais filmes: Ana 1, Beto 1", txt)

    def test_periodos_e_tipo(self):
        d = casa()
        self.assertEqual([REL.inicio(p, HOJE) for p in ("tudo", "mes", "90d", "ano", "12m")], [None, "2026-11-01", "2026-08-27", "2026-01-01", "2025-12-01"])
        r = REL.dados(d, "mes", "", PESSOAS, HOJE)
        self.assertEqual((r["contagem"], [c["mes"] for c in next(g for g in r["graficos"] if g["k"] == "fila")["colunas"]]), ("2 títulos · este mês", ["2026-11"]))
        self.assertEqual(next(n for n in r["numeros"] if n["k"] == "lista")["sub"], "este mês")
        r = REL.dados(d, "ano", "filme", PESSOAS, HOJE)
        self.assertEqual((r["tipo"], r["contagem"], [n["nome"] for n in r["numeros"]]), ("filme", "1 título · este ano", ["Na lista", "Quero ver", "Visto"]))
        self.assertNotIn("tipos", [g["k"] for g in r["graficos"]], "com um tipo, sem o gráfico Por tipo")
        self.assertEqual(next(n for n in r["numeros"] if n["k"] == "lista")["sub"], "este ano")
        r = REL.dados(d, "x", "disco", PESSOAS, HOJE)
        self.assertEqual((r["periodo"], r["tipo"]), ("tudo", ""), "o que não vale vira Tudo e todos os tipos")
        self.assertEqual(REL.dados(d, "tudo", "jogo", [], HOJE)["numeros"][1]["nome"], "Quero jogar")
        self.assertEqual(REL.parte(1, 3), "33%")
        self.assertEqual(REL.parte(1, 40), "2,5%")
        self.assertEqual(REL.parte(0, 0), "0%")

    def test_por_tipo_em_portugues_e_o_placar(self):
        """0.50.0 (o dono: "Criar cards separados dos gêneros"; "Mesma coisa do plataforma"; "Separar quem vê mais bonito"): os
        gêneros e as plataformas em português e um nome só («Adventure» e «Aventura» contam juntos; PC e Windows); com o
        tipo escolhido, só o cartão dele; o da frente no placar."""
        t = lambda i, nome, **x: dict({"id": f"t{i:08x}", "tipo": "jogo", "nome": nome, "situacao": "quero", "criado": "2026-11-01T10:00:00", "quem": []}, **x)  # noqa: E731
        d = R.limpar_dados({"titulos": [
            t(1, "Torre Azul", generos=["Adventure", "Racing"], plataformas=["PC (Microsoft Windows)", "Windows", "PS5"], plataforma="Windows", quem=["person.ana"]),
            t(2, "Ilha Verde", generos=["Aventura", "Shooter", "Accessible book"], plataformas=["PlayStation 5"], quem=["person.ana", "person.beto"]),
            t(3, "Mar Alto", generos=["Arcade"], plataformas=["Xbox Series X|S", "Nintendo Switch"], quem=["person.ana"]),
            dict(t(4, "Pedra Lua", generos=["Fiction", "Ficção"], quem=["person.beto"]), tipo="livro"),
            dict(t(5, "Rio Lua", onde={"assinatura": ["HBO Max", "Max", "Disney Plus"]}, plataforma="HBO Max"), tipo="filme")],
            "ajustes": {"tipos": {"livro": True, "jogo": True}}})
        ts = {x["nome"]: x for x in d["titulos"]}
        self.assertEqual((ts["Torre Azul"]["generos"], ts["Torre Azul"]["plataformas"], ts["Torre Azul"]["plataforma"]), (["Aventura", "Corrida"], ["PC", "PlayStation 5"], "PC"))
        self.assertEqual((ts["Ilha Verde"]["generos"], ts["Pedra Lua"]["generos"]), (["Aventura", "Tiro"], ["Ficção"]))
        self.assertEqual((ts["Rio Lua"]["onde"]["assinatura"], ts["Rio Lua"]["plataforma"]), (["Max", "Disney+"], "Max"))
        r = REL.dados(d, "tudo", "jogo", PESSOAS, HOJE)
        g = {x["k"]: x for x in r["graficos"]}
        self.assertEqual(list(g), ["fila", "idade", "generos_jogo", "plataformas_jogo", "quem_jogo"], "com o tipo, só os cartões dele")
        self.assertEqual([(x["nome"], x["n"]) for x in g["generos_jogo"]["linhas"]], [("Aventura", 2), ("Corrida", 1), ("Fliperama", 1), ("Tiro", 1)])
        self.assertEqual([(x["nome"], x["n"]) for x in g["plataformas_jogo"]["linhas"]], [("PC", 1), ("PlayStation 5", 1), ("Sem plataforma", 1)])
        self.assertEqual([(x["nome"], x["n"], x["lider"]) for x in g["quem_jogo"]["linhas"]], [("Ana", 3, True), ("Beto", 1, False)])
        self.assertEqual(g["quem_jogo"]["titulo"], "Quem joga mais")
        self.assertIn("na frente", texto_pdf(REL.gerar_pdf(r)), "no PDF, o da frente marcado")
        # a plataforma que a casa escolhe é uma das do título
        jg = ts["Mar Alto"]
        R.mudar(jg, {"plataforma": "Switch"}, None)
        self.assertEqual(jg["plataforma"], "Switch")
        R.mudar(jg, {"plataforma": ""}, None)
        self.assertEqual(jg["plataforma"], "")
        with self.assertRaisesRegex(R.ErroRegra, "Escolha uma destas: Xbox Series, Switch"):
            R.mudar(jg, {"plataforma": "PC"}, None)
        with self.assertRaisesRegex(R.ErroRegra, "não tem onde escolher"):
            R.mudar(ts["Pedra Lua"], {"plataforma": "PC"}, None)

    def test_sem_guardar_o_que_foi_concluido(self):
        d = casa()
        d["ajustes"]["historico"] = False
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE, itens=True)
        self.assertEqual(([n["k"] for n in r["numeros"]], r["contagem"]), (["lista", "quero", "andamento"], "2 títulos"))
        self.assertNotIn("fila", [g["k"] for g in r["graficos"]], "a fila × concluídos precisa do que foi concluído")
        self.assertTrue(all(not x["visto"] for s in r["itens"] for x in s["titulos"]))
        d["ajustes"]["tipos"] = {"serie": True, "filme": False, "jogo": False, "livro": False}
        d["ajustes"]["quem"] = False
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE)
        self.assertEqual([g["k"] for g in r["graficos"]], ["parado", "episodios", "generos_serie", "plataformas_serie", "categorias"],
                         "um tipo só: sem o Por tipo; sem o Marcar quem vê: sem o Quem vê; os episódios vêm do andamento, não do que foi concluído")
        self.assertEqual(r["numeros"][1]["nome"], "Quero ver")


def texto_pdf(b):
    """O texto das páginas de um PDF (os fluxos comprimidos)."""
    out = []
    for parte in b.split(b"stream\n")[1:]:
        try:
            out.append(zlib.decompress(parte.split(b"\nendstream")[0]).decode("latin-1"))
        except zlib.error:
            pass
    return "\n".join(out)


class TestPdf(unittest.TestCase):
    def test_pdf(self):
        r = REL.dados(casa(), "tudo", "", PESSOAS, HOJE)
        b = REL.gerar_pdf(r, "#FF5A4F", "#C42A1F")
        self.assertTrue(b.startswith(b"%PDF-1.4"))
        t = texto_pdf(b)
        self.assertNotIn("Relat\xf3rio da jornada", t, "0.62.2: o título é só Relatório")
        for s in ("Relat\xf3rio", "Na lista", "Entraram e conclu\xeddos", "Drama", "DESENVOLVIMENTO DE SOFTWARES", "G\xeaneros dos filmes",
                  "Onde assisto os filmes", "Quem v\xea mais filmes", "Quem joga"):
            self.assertIn(s, t)
        self.assertNotIn("p\xe1gina 1 de", texto_pdf(REL.gerar_pdf(REL.dados(casa(), "tudo", "serie", PESSOAS, HOJE))), "uma página só: sem o número")
        self.assertNotIn("Cidade Sol", t, "sem o Mostrar itens, sem os títulos")
        self.assertIn("Cidade Sol", texto_pdf(REL.gerar_pdf(REL.dados(casa(), "tudo", "", PESSOAS, HOJE, itens=True))))
        # muitos títulos: várias páginas, o tipo continua com o «(continuação)» e cada página com o número
        d = casa()
        d["titulos"] += [dict(d["titulos"][3], id=f"t{100 + k:08x}", nome=f"Livro Inventado {k}") for k in range(90)]
        b = REL.gerar_pdf(REL.dados(d, "tudo", "", PESSOAS, HOJE, itens=True), "x", "y")
        t = texto_pdf(b)
        self.assertIn("Livros \\(continua\xe7\xe3o\\)", t)
        self.assertIn("p\xe1gina 1 de", t)
        # sem nada no período
        t = texto_pdf(REL.gerar_pdf(REL.dados(R.limpar_dados({}), "mes", "", [], HOJE)))
        self.assertIn("Nenhum t\xedtulo nesse per\xedodo.", t)

    def test_os_itens_que_nao_cabem_no_fim_da_pagina(self):
        """O Mostrar itens: o tipo que começaria colado no fim da página começa na seguinte."""
        orig = REL.mosaico

        def no_fim(alturas, topo, fim, ini, vao=12):  # o último gráfico encostado no fim da página
            pos = orig(alturas, topo, fim, ini, vao)
            p, c, _y, h = pos[-1]
            return pos[:-1] + [(p, c, fim - h - 20, h)]
        r = REL.dados(casa(), "tudo", "", PESSOAS, HOJE, itens=True)
        n = REL.gerar_pdf(r).count(b"/Type /Page")
        with mock.patch.object(REL, "mosaico", no_fim):
            self.assertEqual(REL.gerar_pdf(r).count(b"/Type /Page"), n + 1)

    def test_mosaico(self):
        # cada um na coluna mais curta; no fim, o último de cada coluna estica até o fundo do outro
        self.assertEqual(REL.mosaico([100, 50, 60], 100, 700, 66), [(0, 0, 100, 122), (0, 1, 100, 50), (0, 1, 162, 60)])
        pos = REL.mosaico([500, 500, 300], 100, 700, 66)
        self.assertEqual([p[0] for p in pos], [0, 0, 1], "o que não cabe vai para a página seguinte")


class TestRotas(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)

    def test_onde_a_casa_joga_e_os_nomes_em_portugues(self):
        """0.50.0: o jogo do IGDB com os gêneros e as plataformas em português (já ao ver da fonte); onde a casa joga, pela
        janela (a rota do título) e pelo CorrerIA (o marcar), aparece no ver e conta nos Gráficos."""
        pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        S.mudar_ajustes({"tipos": {"jogo": True}})
        t = S.adicionar({"tipo": "jogo", "igdb": 701, "situacao": "quero"}, "person.ana")["titulo"]
        self.assertEqual((t["generos"], t["plataformas"], t["plataforma"]), (["Quebra-cabeça", "Aventura"], ["PC", "PlayStation 5"], ""), "nada em inglês")
        st, r = pedir(self.base, "POST", "/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"plataforma": "Xbox"}})
        self.assertEqual((st, r["erro"]), (400, "Escolha uma destas: PC, PlayStation 5."))
        st, r = pedir(self.base, "POST", "/api/titulo", {"acao": "mudar", "id": t["id"], "campos": {"plataforma": "PS5"}})
        self.assertEqual((st, S.ler()["titulos"][0]["plataforma"]), (200, "PlayStation 5"), "PS5 é o PlayStation 5")
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        cab = {"Authorization": "Bearer " + S.CORRERIA.chave()}
        usar = lambda nome, a: pedir(self.base, "POST", "/api/integracao/ferramentas", {"nome": nome, "argumentos": a, "cliente": "WhatsApp"}, cab=cab)[1]  # noqa: E731
        self.assertIn("Onde a casa joga: PlayStation 5.", usar("ver", {"titulo": "Torre do Relógio"})["texto"])
        usar("marcar", {"titulo": "Torre do Relógio", "plataforma": "PC"})
        self.assertEqual(S.ler()["titulos"][0]["plataforma"], "PC")
        self.assertIn("Plataformas dos jogos: PC 1", usar("graficos", {"tipo": "jogo"})["texto"])
        self.assertIn("Gêneros dos jogos: Aventura 1, Quebra-cabeça 1", usar("graficos", {})["texto"])

    def test_rotas_e_ferramentas(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "visto"}, "person.beto")
        st, r = pedir(self.base, "GET", "/api/graficos?periodo=mes&tipo=&itens=1")
        self.assertEqual((st, r["periodo"], r["contagem"]), (200, "mes", "2 títulos · este mês"))
        self.assertEqual([s["nome"] for s in r["itens"]], ["Filmes", "Séries"], "0.74.0: a mesma ordem dos tipos em todas as telas")
        st, b = pedir(self.base, "GET", "/api/relatorio.pdf?periodo=tudo&itens=0&cor=%23FF5A4F")
        self.assertEqual(st, 200)
        self.assertTrue(b.startswith(b"%PDF"))
        self.assertNotIn("A Grande Viagem", texto_pdf(b), "sem o Mostrar itens, sem a lista dos títulos")
        # a ferramenta graficos, a cor da categoria e a cor do app
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        cab = {"Authorization": "Bearer " + S.CORRERIA.chave()}
        usar = lambda nome, a: pedir(self.base, "POST", "/api/integracao/ferramentas", {"nome": nome, "argumentos": a, "cliente": "WhatsApp"}, cab=cab)[1]  # noqa: E731
        self.assertTrue(usar("graficos", {"periodo": "mes"})["texto"].startswith("OdisseIA em números (este mês): 2 títulos."))
        self.assertIn("filmes", usar("graficos", {"tipo": "filme"})["texto"])
        self.assertEqual(usar("categoria", {"acao": "nova", "tipo": "filme", "nome": "Clássicos", "cor": "azul"})["texto"], "Categoria criada nos filmes: Clássicos.")
        self.assertEqual(S.ler()["categorias"]["filme"][0]["cor"], "azul")
        self.assertEqual(usar("categoria", {"acao": "mudar", "tipo": "filme", "nome": "Clássicos", "cor": "verde"})["texto"], "Categoria Clássicos: cor verde.")
        self.assertEqual(usar("categoria", {"acao": "renomear", "tipo": "filme", "nome": "Clássicos", "novo_nome": "Antigos"})["texto"], "Categoria renomeada: Clássicos → Antigos.")
        self.assertIn("novo_nome ou cor", usar("categoria", {"acao": "mudar", "tipo": "filme", "nome": "Antigos"})["erro"])
        self.assertEqual(usar("mudar_opcoes", {"cor": "azul"})["texto"], "Opções mudadas: cor do app azul.")
        o = json.loads(usar("opcoes", {})["texto"])
        self.assertEqual((o["cor"], o["cor_do_dia"]), ("azul", False))
        self.assertEqual(usar("mudar_opcoes", {"cor_do_dia": True})["texto"], "Opções mudadas: cor do dia ligada.")
