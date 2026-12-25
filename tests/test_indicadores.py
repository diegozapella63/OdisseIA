"""0.53.0 (o estudo dos gráficos dos apps; o dono: «gráficos que realmente importam, que tragam coisas boas ou ruins»): a fila
× concluídos, o que está parado, a idade da lista Quero e o aviso dos jogos sem plataforma (relatorio.py), cada um com a
frase do bom ou do ruim; os gêneros, as plataformas e as categorias só no Relatório; o log do andamento
(/data/andamento.json) e a ferramenta indicadores do CorrerIA. Títulos e pessoas inventados."""
import json
import os
import stat
import unittest
from datetime import date, datetime
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir
from tests.test_relatorio import HOJE, PESSOAS, casa, texto_pdf

R, REL = S.R, S.relatorio


def g_de(r):
    return {x["k"]: x for x in r["graficos"]}


class TestSinais(unittest.TestCase):
    def test_fila(self):
        g = g_de(REL.dados(casa(), "tudo", "", PESSOAS, HOJE))
        f = g["fila"]
        self.assertEqual((f["titulo"], f["sinal"], f["rel"]), ("Entraram e concluídos", "neutro", False))
        self.assertEqual(f["frase"], "2 entraram e 2 foram concluídos: a fila ficou do mesmo tamanho.")
        self.assertEqual([(c["mes"], c["entrou"], c["n"]) for c in f["colunas"] if c["entrou"] or c["n"]],
                         [("2026-03", 1, 0), ("2026-04", 0, 1), ("2026-11", 1, 1)], "o Cidade Sol entrou em 2025: fora dos 12 meses")
        self.assertEqual(len(f["colunas"]), 12)
        self.assertNotIn("meses", g, "o Concluídos por mês virou a fila")
        d = casa()
        novo = lambda i, sit, visto=None: dict(d["titulos"][4], id=f"t{i:08x}", nome=f"Filme {i}", situacao=sit, criado="2026-11-10T10:00:00", visto_em=visto)  # noqa: E731
        d["titulos"] += [novo(20, "quero"), novo(21, "quero"), novo(22, "visto", "2026-11-10")]
        f = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["fila"]
        self.assertEqual((f["frase"], f["sinal"]), ("4 entraram e 2 foram concluídos: a fila cresceu 2.", "ruim"), "o que entrou já visto não conta")
        d["titulos"][1]["visto_em"] = "2026-11-21"
        d["titulos"][0].update(situacao="visto", visto_em="2026-11-22")
        d["titulos"] += [dict(novo(23 + k, "visto", "2026-11-23"), criado="2025-06-01T10:00:00") for k in range(3)]
        f = g_de(REL.dados(d, "mes", "", PESSOAS, HOJE))["fila"]
        self.assertEqual((f["frase"], f["sinal"], [c["mes"] for c in f["colunas"]]), ("3 entraram e 5 foram concluídos: a fila diminuiu 2.", "bom", ["2026-11"]),
                         "entraram o Rio Lua e os dois em Quero; concluídos o Rio Lua, o Cidade Sol e os três de 2025")
        d["ajustes"]["historico"] = False
        self.assertNotIn("fila", g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE)), "sem guardar o que foi concluído, sem a fila")
        f = REL.fila([], ["2026-11"])  # 0.58.0: sem nada no período, o «Ainda juntando dados» (não some)
        self.assertEqual((f["k"], f["vazio"], f["sinal"]), ("fila", REL.AINDA_FILA, "neutro"))

    def test_parado(self):
        d = casa()
        rio = d["titulos"][0]
        rio["atualizado"] = "2026-09-01T10:00:00"
        p = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["parado"]
        self.assertEqual((p["titulo"], p["icone"], p["sinal"], p["n"], p["total"]), ("O que está parado", "clock", "ruim", 1, 1))
        self.assertEqual(p["frase"], "O que está em andamento não anda há mais de um mês: continue ou largue.")
        self.assertEqual([(x["nome"], x["onde"], x["dias"], x["ha"]) for x in p["parados"]], [("Rio Lua", "T1 E2", 84, "2 meses")])
        # o log diz que andou: não está parado (o log vale mais que a última mudança)
        prog = {"dias": {"2026-11-20": {"ep": {rio["id"]: 1}}, "x": 3}}
        p = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog))["parado"]
        self.assertEqual((p["frase"], p["sinal"], p["parados"]), ("O que está em andamento andou no último mês.", "bom", []))
        # um livro em Lendo parado e outra série andando
        livro = d["titulos"][3]
        livro.update(pagina=40, atualizado="2026-10-01T09:00:00")
        d["titulos"].append(dict(rio, id="t00000030", nome="Outra Série", atualizado="2026-11-23T10:00:00"))
        p = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog))["parado"]
        self.assertEqual(p["frase"], "1 de 3 em andamento não anda há mais de um mês: continue ou largue.")
        self.assertEqual([(x["nome"], x["onde"], x["ha"], x["icone"]) for x in p["parados"]], [("Mar de Papel", "p. 40", "54 dias", "book-open")])
        rio["atualizado"] = livro["atualizado"] = d["titulos"][-1]["atualizado"] = "2025-01-01T10:00:00"
        p = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["parado"]
        self.assertEqual((p["frase"], p["parados"][0]["ha"]), ("Os 3 em andamento não andam há mais de um mês: continue ou largue.", "1 ano"))
        d["titulos"] += [dict(rio, id=f"t{40 + k:08x}", nome=f"Série {k}") for k in range(10)]
        p = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["parado"]
        self.assertEqual((p["n"], len(p["parados"])), (13, REL.MAX_PARADOS))
        self.assertIn("e mais 5", texto_pdf(REL.gerar_pdf(REL.dados(d, "tudo", "", PESSOAS, HOJE))))
        self.assertNotIn("parado", g_de(REL.dados(casa(), "tudo", "filme", PESSOAS, HOJE)), "nada em andamento: sem o cartão")

    def test_idade(self):
        d = casa()
        i = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["idade"]
        self.assertEqual((i["titulo"], i["icone"], i["total"], i["velhos"], i["sinal"]), ("Há quanto tempo esperam", "hourglass", 1, 1, "ruim"))
        self.assertEqual(i["frase"], "1 de 1 espera há mais de 6 meses: veja se ainda interessam.")
        self.assertEqual([(x["nome"], x["n"], x.get("cor")) for x in i["linhas"]],
                         [("Até 1 mês", 0, None), ("1 a 3 meses", 0, None), ("3 a 6 meses", 0, None), ("6 meses a 1 ano", 0, "laranja"), ("Mais de 1 ano", 1, "laranja")])
        novo = lambda k, criado, **x: dict(d["titulos"][4], id=f"t{60 + k:08x}", nome=f"Filme {k}", situacao="quero", visto_em=None, criado=criado, **x)  # noqa: E731
        d["titulos"] += [novo(k, "2026-11-01T10:00:00") for k in range(3)] + [novo(9, "2026-11-01T10:00:00", data="2027-05-01")]
        i = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["idade"]
        self.assertEqual((i["total"], i["frase"], i["sinal"]), (4, "Só 1 de 4 espera há mais de 6 meses.", "bom"), "o que ainda não saiu não conta")
        d["titulos"] += [novo(20 + k, "2026-01-01T10:00:00") for k in range(2)]
        i = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["idade"]
        self.assertEqual((i["frase"], i["sinal"]), ("3 de 6 esperam há mais de 6 meses: veja se ainda interessam.", "ruim"))
        d["titulos"] += [novo(30 + k, "2026-11-20T10:00:00") for k in range(2)]
        self.assertEqual(g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["idade"]["sinal"], "neutro")
        d["titulos"] = [t for t in d["titulos"] if t["criado"] >= "2026-11"]
        self.assertEqual(g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["idade"]["frase"], "Nenhum espera há mais de 6 meses.")
        self.assertEqual(g_de(REL.dados(casa(), "tudo", "livro", PESSOAS, HOJE))["idade"]["titulo"], "Há quanto tempo esperam", "0.74.0: o mesmo nome em todos os tipos")

    def test_so_no_relatorio_e_o_aviso(self):
        d = casa()
        d["titulos"].append(dict(d["titulos"][2], id="t00000070", nome="Torre Inventada", situacao="quero", visto_em=None, plataforma="",
                                 plataformas=["PC", "Switch"]))
        d["titulos"].append(dict(d["titulos"][2], id="t00000071", nome="Ilha Inventada", situacao="quero", visto_em=None, plataforma="", plataformas=["PC"]))
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE)
        self.assertEqual({g["k"]: g["rel"] for g in r["graficos"]}, {
            "fila": False, "parado": False, "idade": False, "episodios": False, "tipos": False, "generos_serie": False, "generos_filme": False, "generos_jogo": False,
            "plataformas_serie": True, "plataformas_filme": True, "plataformas_jogo": True, "categorias": True, "quem_serie": False,
            "quem_filme": False, "quem_jogo": False})
        self.assertEqual(r["alertas"], [{"k": "sem_plataforma", "icone": "gamepad", "titulo": "Jogos sem plataforma", "n": 1,
                                         "texto": "1 jogo sem plataforma: diga na ficha onde a casa joga.", "titulos": [{"id": "t00000070", "nome": "Torre Inventada"}]}],
                         "o de uma plataforma só já tem onde jogar")
        txt = REL.texto(r)
        self.assertIn("Atenção: 1 jogo sem plataforma: diga na ficha onde a casa joga. (Torre Inventada)", txt)
        self.assertIn("Entraram e concluídos (entraram/concluídos): dez/25 0/0,", txt)
        self.assertIn("mar/26 3/0, abr/26 0/1,", txt)
        self.assertIn("— 4 entraram e 2 foram concluídos: a fila cresceu 2.", txt)
        self.assertIn("O que está parado: nada — O que está em andamento andou no último mês.", txt)
        t = texto_pdf(REL.gerar_pdf(r))
        for s in ("Entraram e conclu\xeddos", "Entraram 4", "Conclu\xeddos 2", "O que est\xe1 parado", "H\xe1 quanto tempo esperam", "1 jogo sem plataforma",
                  "Torre Inventada", "a fila cresceu 2", "G\xeaneros dos filmes"):
            self.assertIn(s, t)
        self.assertEqual(REL.dados(casa(), "tudo", "jogo", PESSOAS, HOJE)["alertas"], [])
        self.assertEqual((REL.tempo_txt(1), REL.tempo_txt(59), REL.tempo_txt(400), REL.tempo_txt(800)), ("1 dia", "59 dias", "1 ano", "2 anos"))
        self.assertEqual(REL._dias("torto", HOJE), 0)


class TestLog(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        S.guardar_chave(apoio.CHAVE)

    def serie(self, temp, ep, sit="quero"):
        d = S.ler()
        t = d["titulos"][0]
        R.mudar(t, {"temp": temp, "ep": ep} if temp is not None else {"situacao": sit}, None, S.agora_iso())
        S.salvar(d)
        return S.prog_ler()["dias"].get("2026-11-24", {})

    def test_log_do_andamento(self):
        self.assertEqual(R.eps_entre([{"n": 1, "episodios": 8}, {"n": 2, "episodios": 10}], (1, 6), (2, 3)), 5)
        self.assertEqual(R.eps_entre([], (0, 0), (1, 3)), 3)
        self.assertEqual(R.eps_entre([], (1, 6), (2, 2)), 2, "sem o tamanho das temporadas: os da temporada nova")
        self.assertEqual(R.eps_entre([], (2, 2), (1, 9)), 0)
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "")
        self.assertFalse(os.path.exists(S.PROG_ARQ), "o título novo não anda")
        self.assertEqual(self.serie(1, 2), {"ep": {S.ler()["titulos"][0]["id"]: 2}})
        tid = S.ler()["titulos"][0]["id"]
        self.assertEqual(self.serie(1, 3)["ep"][tid], 3, "soma no dia")
        self.assertEqual(self.serie(1, 1)["ep"][tid], 3, "voltar não conta")
        self.assertEqual(self.serie(None, None, "visto")["ep"][tid], 3, "o Já vi de uma série pela metade não conta")
        if os.name != "nt":  # a permissão 600 não vale no Windows
            self.assertEqual(stat.S_IMODE(os.stat(S.PROG_ARQ).st_mode), 0o600)
        # o último episódio de uma série que acabou: conta um
        S.adicionar({"tipo": "serie", "tmdb": 204, "situacao": "quero"}, "")
        d = S.ler()
        casa_ = next(t for t in d["titulos"] if t["nome"] == "Casa no Morro")
        R.mudar(casa_, {"temp": 1, "ep": 1}, None, S.agora_iso())
        S.salvar(d)
        st, r = pedir(apoio.Servidor.subir(), "POST", "/api/titulo", {"acao": "proximo", "id": casa_["id"]})
        self.assertEqual(st, 200, r)
        self.assertEqual(S.prog_ler()["dias"]["2026-11-24"]["ep"][casa_["id"]], 2)
        # os 400 dias: o mais velho sai ao gravar
        p = S.prog_ler()
        p["dias"]["2025-10-20"] = p["dias"]["2025-10-21"] = {"ep": {"tvelho": 1}}
        S._gravar(S.PROG_ARQ, json.dumps(p))
        d = S.ler()
        t = next(t for t in d["titulos"] if t["id"] == tid)
        R.mudar(t, {"situacao": "quero", "temp": 1, "ep": 1}, None, S.agora_iso())
        S.salvar(d)
        self.assertIn("2025-10-20", S.prog_ler()["dias"], "voltar não grava")
        R.mudar(t, {"temp": 1, "ep": 2}, None, S.agora_iso())
        S.salvar(d)
        self.assertEqual(sorted(S.prog_ler()["dias"]), ["2025-10-21", "2026-11-24"], "fica com 400 dias, hoje contado")

    def test_livro_e_o_que_nunca_segura(self):
        d = S.ler()
        d["ajustes"]["tipos"]["livro"] = True
        S.salvar(d)
        S.adicionar({"tipo": "livro", "isbn": "9786500000078"}, "")
        d = S.ler()
        t = d["titulos"][0]
        R.mudar(t, {"pagina": 30}, None, S.agora_iso())
        S.salvar(d)
        self.assertEqual(S.prog_ler()["dias"]["2026-11-24"], {"pg": {t["id"]: 30}})
        R.mudar(t, {"situacao": "visto"}, None, S.agora_iso())
        S.salvar(d)
        self.assertEqual(S.prog_ler()["dias"]["2026-11-24"]["pg"][t["id"]], 30, "o Lido não conta")
        # o log estragado começa de novo; a lista de antes estragada não segura a gravação
        with open(S.PROG_ARQ, "w", encoding="utf-8") as f:
            f.write("[1, 2")
        self.assertEqual(S.prog_ler(), {"versao": 1, "dias": {}})
        with open(S.PROG_ARQ, "w", encoding="utf-8") as f:
            f.write("[1]")
        self.assertEqual(S.prog_ler()["dias"], {})
        with open(S.DADOS_ARQ, "w", encoding="utf-8") as f:
            f.write('{"titulos": [{"tipo": "serie", "temp": [1]}]}')
        with mock.patch.object(S, "log") as lg:
            S.salvar(d)
        self.assertEqual(lg.call_args[0][0], "Andamento:")
        self.assertEqual(S.ler()["titulos"][0]["id"], t["id"], "a lista gravou")


class TestIndicadores(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})

    def usar(self, args=None):
        st, r = pedir(self.base, "POST", "/api/integracao/ferramentas", {"nome": "indicadores", "argumentos": args or {}},
                      cab={"Authorization": "Bearer " + S.CORRERIA.chave()})
        self.assertEqual(st, 200, r)
        return r["texto"]

    def test_indicadores(self):
        lista = pedir(self.base, "GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["ferramentas"]
        f = next(f for f in lista if f["nome"] == "indicadores")
        self.assertFalse(f["grava"])
        self.assertIn("análise", f["descricao"])
        d = casa()
        d["titulos"][0]["atualizado"] = "2026-09-01T10:00:00"
        d["ajustes"].update(quem=True, correria=True)
        S.salvar(d)
        S._gravar(S.PROG_ARQ, json.dumps({"dias": {"2026-10-03": {"ep": {"tsumiu": 4}}, "2026-11-02": {"ep": {"t00000001": 2}, "pg": {"t00000004": 9}}}}))
        with mock.patch.object(S, "pessoas", return_value=PESSOAS):
            r = json.loads(self.usar())
        self.assertEqual((r["app"], r["em"]), ("odisseia", "2026-11-24"))
        i = {x["id"]: x for x in r["itens"]}
        self.assertEqual(list(i), ["fila", "fila_mes", "em_andamento", "parados", "quero_velhos", "episodios_mes", "sem_plataforma"])
        self.assertEqual((i["fila"]["valor"], i["fila"]["detalhe"]), (1, "1 livro"))
        self.assertEqual((i["fila_mes"]["valor"], i["fila_mes"]["sinal"], i["fila_mes"]["detalhe"]), (0, "neutro", "1 entrou e 1 foi concluído"))
        self.assertEqual((i["parados"]["valor"], i["parados"]["sinal"], i["parados"]["detalhe"]), (0, "bom", "nada parado"), "o log diz que andou dia 2")
        self.assertEqual((i["episodios_mes"]["valor"], i["episodios_mes"]["detalhe"]), (2, "4 no mês passado"), "o de uma série que saiu da lista conta")
        self.assertEqual((i["sem_plataforma"]["valor"], i["sem_plataforma"]["sinal"]), (0, "bom"))
        self.assertEqual(r["mensal"][0]["mes"], "2026-03", "sem os meses antes do app")
        self.assertEqual(r["mensal"][-1], {"mes": "2026-11", "entraram": 1, "concluidos": 1, "episodios": 2, "paginas": 0, "parcial": True})
        self.assertEqual(r["pessoas"], {"Ana": {"fila": 0, "em_andamento": 1, "parados": 0, "feitas_30_dias": 1},
                                        "Beto": {"fila": 0, "em_andamento": 0, "parados": 0, "feitas_30_dias": 1}},
                         "0.58.0: o Cidade Sol, visto dia 20 pelos dois (o Jogo Coral, de abril, não conta)")
        self.assertNotIn("graficos", r)
        r = json.loads(self.usar({"graficos": True}))
        self.assertEqual([g["id"] for g in r["graficos"]], ["fila", "parado", "idade", "episodios", "tipos", "generos_filme", "generos_serie", "generos_jogo", "quem_filme",
                                                                "quem_serie", "quem_jogo"],
                         "só os da tela Gráficos (as plataformas e as categorias ficam no Relatório; 0.78.0: os gêneros também aqui)")
        g = {x["id"]: x for x in r["graficos"]}
        self.assertEqual(g["fila"]["serie"][-1], {"mes": "2026-11", "entraram": 1, "concluidos": 1})
        self.assertIn("pergunta", g["idade"])
        self.assertEqual(g["tipos"]["serie"][1], {"nome": "Séries", "n": 1})
        # uma casa grande: pequeno (menos de 6 KB)
        d = S.ler()
        d["titulos"] += [dict(d["titulos"][0], id=f"t{200 + k:08x}", nome=f"Série Inventada de Nome Comprido {k}") for k in range(300)]
        S.salvar(d)
        with mock.patch.object(S, "pessoas", return_value=PESSOAS):
            txt = self.usar({"graficos": True})
        self.assertLess(len(txt.encode("utf-8")), 6000, len(txt))
        self.assertTrue(all(len(x["serie"]) <= 24 for x in json.loads(txt)["graficos"]))
        # sem guardar o que foi concluído e sem as séries: sem a fila do mês, sem os concluídos e sem os episódios
        pedir(self.base, "POST", "/api/ajustes", {"historico": False, "tipos": {"serie": False}})
        r = json.loads(self.usar({"graficos": True}))
        self.assertEqual([x["id"] for x in r["itens"]], ["fila", "em_andamento", "parados", "quero_velhos", "sem_plataforma"])
        self.assertNotIn("concluidos", r["mensal"][-1])
        self.assertNotIn("episodios", r["mensal"][-1])
        self.assertNotIn("fila", [g["id"] for g in r["graficos"]])
        with mock.patch.object(S, "pessoas", return_value=PESSOAS):
            r = json.loads(self.usar())
        self.assertNotIn("feitas_30_dias", r["pessoas"]["Ana"], "sem guardar o que foi concluído, sem o feito")
        lista = pedir(self.base, "GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})[1]["ferramentas"]
        desc = {f["nome"]: f["descricao"] for f in lista}
        self.assertEqual([n for n in ("graficos", "indicadores") if S.re.search("conclu|visto|Jogado|Lido", desc[n])], [], "sem falar do que foi concluído")


class TestPaginas(unittest.TestCase):
    def test_paginas_lidas_no_pdf_e_nos_indicadores(self):
        """As páginas lidas por mês (os livros em Lendo): o gráfico de colunas no PDF, a série curta da Conversa e o mensal."""
        d = casa()
        d["titulos"][3].update(pagina=60, paginas_mes={"2026-10": 20, "2026-11": 40}, atualizado="2026-11-20T10:00:00")
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE)
        self.assertEqual([(c["mes"], c["n"]) for c in g_de(r)["paginas"]["colunas"] if c["n"]], [("2026-10", 20), ("2026-11", 40)])
        t = texto_pdf(REL.gerar_pdf(r))
        self.assertIn("P\xe1ginas lidas por m\xeas", t)
        i = REL.indicadores(d, PESSOAS, HOJE, None, True)
        self.assertEqual(next(g for g in i["graficos"] if g["id"] == "paginas")["serie"][-2:], [{"mes": "2026-10", "n": 20}, {"mes": "2026-11", "n": 40}])
        self.assertEqual([(m["mes"], m["paginas"]) for m in i["mensal"][-2:]], [("2026-10", 20), ("2026-11", 40)])
        self.assertEqual(next(x for x in i["itens"] if x["id"] == "em_andamento")["detalhe"], "1 série, 1 livro")


class TestMesAMes(unittest.TestCase):
    """0.58.0 (a rodada de melhorias dos gráficos): o Episódios por mês e as Páginas lidas por mês com o sinal do último mês
    fechado contra o de antes, o «Ainda juntando dados» no lugar do gráfico vazio e os Gráficos dentro do Relatório."""

    def test_episodios_por_mes(self):
        d = casa()
        prog = {"dias": {"2026-09-10": {"ep": {"t00000001": 5}}, "2026-10-03": {"ep": {"t00000001": 2, "tsumiu": 1}}, "2026-11-02": {"ep": {"t00000001": 2}}}}
        g = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog))["episodios"]
        self.assertEqual((g["titulo"], g["icone"], g["total"], g["rel"]), ("Episódios por mês", "tv", 10, False))
        self.assertEqual([(c["mes"], c["n"]) for c in g["colunas"] if c["n"]], [("2026-09", 5), ("2026-10", 3), ("2026-11", 2)])
        self.assertEqual((g["frase"], g["sinal"]), ("Em outubro, 3 episódios: 2 a menos que no mês antes.", "ruim"), "novembro ainda não fechou")
        prog["dias"]["2026-10-20"] = {"ep": {"t00000001": 4}}
        g = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog))["episodios"]
        self.assertEqual((g["frase"], g["sinal"]), ("Em outubro, 7 episódios: 2 a mais que no mês antes.", "bom"))
        prog["dias"]["2026-10-20"] = {"ep": {"t00000001": 2}}
        g = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog))["episodios"]
        self.assertEqual((g["frase"], g["sinal"]), ("Em outubro, 5 episódios: o mesmo do mês antes.", "neutro"))
        # este mês só: sem o mês de antes para comparar, sem a frase
        g = g_de(REL.dados(d, "mes", "", PESSOAS, HOJE, prog=prog))["episodios"]
        self.assertEqual(([c["mes"] for c in g["colunas"]], g.get("frase"), g["sinal"]), (["2026-11"], None, "neutro"))
        # nada marcado: o «Ainda juntando dados»; num filme ou sem as séries, nem aparece
        g = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["episodios"]
        self.assertEqual(g["vazio"], "Ainda juntando dados: o gráfico aparece quando um episódio for marcado como visto.")
        self.assertNotIn("episodios", g_de(REL.dados(d, "tudo", "filme", PESSOAS, HOJE, prog=prog)))
        d["ajustes"]["tipos"]["serie"] = False
        self.assertNotIn("episodios", g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog)))

    def test_so_os_dias_do_outro(self):
        """0.75.0: com as datas escolhidas (o Outro), a coluna do mês que elas cortam conta só os dias delas, e só os meses
        inteiros entram na comparação."""
        d = casa()
        d["titulos"][3].update(paginas_mes={"2026-10": 40, "2026-11": 100})
        prog = {"dias": {"2026-09-10": {"ep": {"t00000001": 5}}, "2026-10-03": {"ep": {"t00000001": 3}}, "2026-10-08": {"pg": {"t00000004": 28}},
                         "2026-10-20": {"pg": {"t00000004": 12, "tsumiu": 7}}, "2026-11-02": {"ep": {"t00000001": 2}}, "2026-11-20": {"ep": {"t00000001": 9}}}}
        ver = lambda k, de, ate: g_de(REL.dados(d, "outro", "", PESSOAS, HOJE, prog=prog, de=de, ate=ate))[k]  # noqa: E731
        g = ver("episodios", "2026-09-01", "2026-11-10")
        self.assertEqual([(c["mes"], c["n"]) for c in g["colunas"]], [("2026-09", 5), ("2026-10", 3), ("2026-11", 2)], "o do dia 20 fica fora")
        self.assertEqual((g["frase"], g["sinal"]), ("Em outubro, 3 episódios: 2 a menos que no mês antes.", "ruim"), "novembro não está inteiro")
        self.assertIsNone(ver("episodios", "2026-09-05", "2026-11-10").get("frase"), "nem setembro: um mês inteiro só, sem com quem comparar")
        g = ver("episodios", "2026-09-01", "2026-10-31")
        self.assertEqual(g["frase"], "Em outubro, 3 episódios: 2 a menos que no mês antes.", "outubro fechou e entra na comparação")
        self.assertEqual([(c["mes"], c["n"]) for c in ver("paginas", "2026-10-10", "2026-11-24")["colunas"]], [("2026-10", 12), ("2026-11", 100)],
                         "outubro só do dia 10 em diante; novembro inteiro, até hoje")
        self.assertEqual(ver("paginas", "2026-10-01", "2026-10-31")["total"], 40, "o mês inteiro é o guardado no livro")
        self.assertEqual(g_de(REL.dados(d, "90d", "", PESSOAS, HOJE, prog=prog))["paginas"]["total"], 140, "nos outros períodos, os meses inteiros")

    def test_paginas_com_o_sinal(self):
        d = casa()
        d["titulos"][3].update(paginas_mes={"2026-09": 10, "2026-10": 40}, atualizado="2026-11-20T10:00:00")
        g = g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["paginas"]
        self.assertEqual((g["titulo"], g["frase"], g["sinal"]), ("Páginas lidas por mês", "Em outubro, 40 páginas: 30 a mais que no mês antes.", "bom"))

    def test_o_vazio_no_pdf_no_texto_e_nos_indicadores(self):
        d = casa()
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE)
        g = g_de(r)
        self.assertIn("vazio", g["episodios"])
        t = texto_pdf(REL.gerar_pdf(r))
        self.assertIn("Epis\xf3dios por m\xeas", t)
        self.assertIn("Ainda juntando dados", t)
        self.assertNotIn("Episódios por mês", REL.texto(r), "o vazio não vai para a IA")
        i = REL.indicadores(d, PESSOAS, HOJE, None, True)
        self.assertNotIn("episodios", [x["id"] for x in i["graficos"]])
        # a fila sem nada no período: o vazio na tela, e o indicadores lê o mês sem colunas
        d["titulos"] = [t for t in d["titulos"] if t["criado"] < "2025-12" and (t["visto_em"] or "") < "2025-12"]
        i = REL.indicadores(d, PESSOAS, HOJE, None, True)
        f = next(x for x in i["itens"] if x["id"] == "fila_mes")
        self.assertEqual((f["valor"], f["detalhe"]), (0, "0 entraram e 0 foram concluídos"))
        self.assertEqual(g_de(REL.dados(d, "tudo", "", PESSOAS, HOJE))["fila"]["vazio"], REL.AINDA_FILA)

    def test_os_graficos_estao_todos_no_relatorio(self):
        """Os Gráficos mostram os que não são só do Relatório; o Relatório mostra todos (a tela filtra pelo rel)."""
        d = casa()
        d["ajustes"]["quem"] = True
        prog = {"dias": {"2026-10-03": {"ep": {"t00000001": 2}}}}
        r = REL.dados(d, "tudo", "", PESSOAS, HOJE, prog=prog)
        graficos = [g["k"] for g in r["graficos"] if not g["rel"]]
        self.assertTrue({"fila", "idade", "episodios", "tipos"} <= set(graficos), graficos)
        self.assertTrue(set(graficos) < {g["k"] for g in r["graficos"]}, "o Relatório tem todos e mais os só dele")

