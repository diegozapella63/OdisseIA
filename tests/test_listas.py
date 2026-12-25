"""OdisseIA 0.84.0, as ideias aprovadas em 25/12 para as listas, no servidor: a data em que viu, a Situação de vários com o Desfazer, a
planilha e a foto do Escrever à mão. A casa é inventada (Ana e Beto) e o hoje é 24/11/2026."""
import base64
import io
import os
import re
import unittest
import zipfile

from tests import apoio
from tests.apoio import S, pedir

ANA = "person.ana"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


class Listas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = apoio.Servidor.subir()

    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["categorias"]["filme"] = [{"id": "c000001", "nome": "Sessão da tarde", "cor": "azul"}]
        d["titulos"] = [dict({"situacao": "quero", "quem": []}, **t) for t in (
            {"id": "t0000f001", "tipo": "filme", "nome": "Rio & Lua", "quem": [ANA], "categoria": "c000001"}, {"id": "t0000f002", "tipo": "filme", "nome": "Alto Mar", "situacao": "visto", "visto_em": "2026-10-02"},
            {"id": "t0000a001", "tipo": "serie", "nome": "Torre", "temporadas": [{"n": 1, "episodios": 6}], "temp": 1, "ep": 2},
            {"id": "t0000c001", "tipo": "livro", "nome": "Farol", "pagina": 20, "paginas": 200})]
        S.salvar(d)

    def mandar(self, **c):
        return pedir(self.base, "POST", "/api/titulo", c)

    def titulo(self, i):
        return next(t for t in S.ler()["titulos"] if t["id"] == i)

    def test_a_data_em_que_viu(self):
        st, r = self.mandar(acao="mudar", id="t0000f002", campos={"visto_em": "2026-11-20"})
        self.assertEqual((st, r["titulo"]["visto_em"], r["antes"]["visto_em"]), (200, "2026-11-20", "2026-10-02"))
        self.mandar(acao="desfazer", id="t0000f002", antes=r["antes"])
        self.assertEqual(self.titulo("t0000f002")["visto_em"], "2026-10-02")
        for campos, erro in (({"visto_em": "2026-11-25"}, "até hoje"), ({"visto_em": "2026-02-30"}, "AAAA-MM-DD"), ({"visto_em": 20}, "AAAA-MM-DD"), ({"visto_em": None}, "AAAA-MM-DD")):
            with self.subTest(campos=campos):
                st, r = self.mandar(acao="mudar", id="t0000f002", campos=campos)
                self.assertEqual(st, 400)
                self.assertIn(erro, r["erro"])
        st, r = self.mandar(acao="mudar", id="t0000f001", campos={"visto_em": "2026-11-20"})
        self.assertEqual((st, "concluído" in r["erro"]), (400, True), "a data é só do que já foi concluído")
        # junto com o Visto; e as páginas que faltavam do livro contam no mês da data
        self.assertEqual(self.mandar(acao="mudar", id="t0000c001", campos={"situacao": "visto", "visto_em": "2026-09-30"})[1]["titulo"]["visto_em"], "2026-09-30")
        self.assertEqual(self.titulo("t0000c001")["paginas_mes"], {"2026-09": 180})

    def test_varios_de_uma_vez_e_o_desfazer(self):
        itens = [{"id": "t0000a001", "campos": {"situacao": "visto", "visto_em": "2026-11-10"}}, {"id": "t0000f002", "campos": {"visto_em": "2026-11-10"}}, {"id": "t0000f001", "campos": {"categoria": ""}}]
        st, r = self.mandar(acao="lote", itens=itens)
        self.assertEqual((st, sorted(r["antes"])), (200, ["t0000a001", "t0000f002"]), "o andamento de antes só de quem mudou")
        self.assertEqual([(self.titulo(i)["situacao"], self.titulo(i)["visto_em"], self.titulo(i).get("ep")) for i in ("t0000a001", "t0000f002")], [("visto", "2026-11-10", 6), ("visto", "2026-11-10", None)])
        st, _ = self.mandar(acao="lote", itens=[{"id": i, "campos": {}, "antes": r["antes"][i]} for i in r["antes"]])
        t = self.titulo("t0000a001")
        self.assertEqual((st, t["situacao"], t["visto_em"], t["temp"], t["ep"]), (200, "quero", None, 1, 2), "a série volta ao episódio em que estava")
        self.assertEqual(self.titulo("t0000f002")["visto_em"], "2026-10-02")
        self.assertEqual(self.mandar(acao="lote", itens=[{"id": "t0000a001", "campos": {}, "antes": 5}])[0], 400)

    def test_a_ferramenta_marcar(self):
        d, pessoas = S.ler(), S.pessoas()
        usar = lambda nome, **a: S.ferramentas.chamar(nome, a, d, pessoas, agora="2026-11-24T09:00:00")[0]  # noqa: E731
        self.assertIn("visto em 23/11/2026", usar("marcar", titulo="Rio & Lua", situacao="visto", data="2026-11-23"))
        self.assertIn("visto em 01/11/2026", usar("marcar", titulo="Alto Mar", data="2026-11-01"))
        self.assertIn("lido em 24/11/2026", usar("marcar_varios", titulos=["Farol"], situacao="visto"))
        self.assertEqual(usar("marcar_varios", titulos=["Farol", "Alto Mar"], data="2026-05-04").count("em 04/05/2026"), 2)
        with self.assertRaises(ValueError):
            usar("marcar", titulo="Torre", data="2026-11-01")
        d["ajustes"]["historico"] = False
        fs = {f["nome"]: f["entrada"]["properties"] for f in S.ferramentas.lista(d)}
        self.assertFalse({"data", "situacao"} & set(fs["marcar"]) or {"data", "situacao"} & set(fs["marcar_varios"]), "sem guardar o que foi concluído, sem a data")

    def planilha(self):
        st, b = pedir(self.base, "GET", "/api/dados/planilha")
        self.assertEqual(st, 200)
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            x = z.read("xl/worksheets/sheet1.xml").decode()
        return [re.findall(r'<c r="([A-Z])\d+"[^>]*>(?:<is><t[^>]*>|<v>)([^<]*)', n) for n in re.findall(r"<row .*?</row>", x)]

    def test_a_planilha(self):
        ls = self.planilha()
        self.assertEqual([v for _, v in ls[0]], ["Nome", "Tipo", "Situação", "Quem", "Categoria", "Concluído em"])
        self.assertEqual(ls[1], [("A", "Alto Mar"), ("B", "Filme"), ("C", "Visto"), ("F", "46297")], "a data como o Excel guarda: 02/10/2026")
        self.assertEqual(ls[2], [("A", "Rio &amp; Lua"), ("B", "Filme"), ("C", "Quero ver"), ("D", "Ana"), ("E", "Sessão da tarde")])
        self.assertEqual([[v for _, v in x][:3] for x in ls[3:]], [["Torre", "Série", "Vendo"], ["Farol", "Livro", "Lendo"]])
        # o que está desligado some daqui também
        d = S.ler()
        d["ajustes"].update(quem=False, historico=False, tipos=dict(d["ajustes"]["tipos"], livro=False))
        S.salvar(d)
        ls = self.planilha()
        self.assertEqual([v for _, v in ls[0]], ["Nome", "Tipo", "Situação", "Categoria"])
        self.assertEqual([x[0][1] for x in ls[1:]], ["Rio &amp; Lua", "Torre"])

    def test_a_foto_do_escrito_a_mao(self):
        b64 = base64.b64encode(PNG).decode()
        st, r = self.mandar(acao="escrever", tipo="filme", nome="Filme da casa", foto=b64)
        t = r["titulo"]
        self.assertEqual((st, t["capa"]), (200, t["id"] + ".png"))
        st, dado = pedir(self.base, "GET", "/api/capa/" + t["capa"])
        self.assertEqual((st, dado), (200, PNG))
        # mudar o nome não mexe na foto; o Tirar a foto apaga o arquivo
        self.assertEqual(self.mandar(acao="escrever", id=t["id"], nome="Filme de casa")[1]["titulo"]["capa"], t["capa"])
        self.assertEqual(self.mandar(acao="escrever", id=t["id"], nome="Filme de casa", sem_foto=True)[1]["titulo"]["capa"], "")
        self.assertFalse(os.path.exists(S.caminho_capa(t["capa"])))
        for ruim in ("não é base64", base64.b64encode(b"GIF89a").decode()):
            st, r = self.mandar(acao="escrever", tipo="filme", nome="Outro", foto=ruim)
            self.assertEqual((st, "foto" in r["erro"]), (400, True))
        self.assertNotIn("Outro", [t["nome"] for t in S.ler()["titulos"]], "a foto que não abre não põe nada na lista")


if __name__ == "__main__":
    unittest.main()
