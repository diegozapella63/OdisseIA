"""OdisseIA 0.78.0 (o dono, com o print do Adicionar: "e se eu quiser adicionar simplesmente escrevendo as infos ao invés de improtar
de apis?"): o título escrito à mão, sem TMDB, IGDB nem fonte de livros, de cada tipo; repetido, mudado e recusado. Títulos inventados."""
import unittest

from tests import apoio
from tests.apoio import S, pedir


class Escrever(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = apoio.Servidor.subir()

    def setUp(self):
        apoio.limpar()
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        S.salvar(d)

    def escrever(self, **c):
        return pedir(self.base, "POST", "/api/titulo", dict({"acao": "escrever"}, **c))

    def test_cada_tipo(self):
        casos = {"filme": ({"duracao": "95"}, {"duracao": 95}), "serie": ({"temporadas": "2", "episodios": "8"}, {"temporadas": [{"n": 1, "episodios": 8}, {"n": 2, "episodios": 8}]}),
                 "jogo": ({"plataformas": "PC, Switch"}, {"plataformas": ["PC", "Switch"]}), "livro": ({"autores": "Ana Autora, Beto Escritor", "paginas": "210"}, {"autores": ["Ana Autora", "Beto Escritor"], "paginas": 210})}
        for tipo, (vai, vem) in casos.items():
            with self.subTest(tipo=tipo):
                st, r = self.escrever(tipo=tipo, nome="  Rio Lua ", ano="1998", generos="Drama, Comédia, Drama", sinopse="Uma casa na beira do rio.", **vai)
                self.assertEqual((st, r["novo"]), (200, True))
                t = next(x for x in S.ler()["titulos"] if x["tipo"] == tipo)
                self.assertEqual((t["nome"], t["ano"], t["generos"], t["sinopse"], t["situacao"]), ("Rio Lua", 1998, ["Drama", "Comédia"], "Uma casa na beira do rio.", "quero"))
                self.assertEqual({k: t[k] for k in vem}, vem)
                self.assertFalse(S.R.ref(t), "sem o número de uma fonte: a conferência de cada dia não o toca")
        # a série anda como as outras
        serie = next(x for x in S.ler()["titulos"] if x["tipo"] == "serie")
        self.assertEqual(S.R.seguinte(serie), (1, 1))

    def test_repetido_mudado_e_recusado(self):
        self.assertEqual(self.escrever(tipo="filme", nome="Rio Lua")[0], 200)
        self.assertEqual(self.escrever(tipo="filme", nome="rio  lúa"), (400, {"erro": "rio lúa já está na lista."}))
        self.assertEqual(self.escrever(tipo="filme", nome="Rio Lua", ano="2001")[0], 200, "de outro ano, é outro")
        self.assertEqual(self.escrever(tipo="filme", nome=" ")[1], {"erro": "Escreva o nome."})
        self.assertEqual(self.escrever(tipo="disco", nome="Rio Sol")[1], {"erro": "Escolha o tipo."})
        self.assertEqual(self.escrever(id="t99999999", nome="Rio Sol")[1], {"erro": "Esse título não está mais na lista."})
        # mudar: a série com menos episódios do que a casa já viu começa de novo
        serie = self.escrever(tipo="serie", nome="Mar Alto", temporadas="2", episodios="8")[1]["titulo"]
        d = S.ler()
        next(x for x in d["titulos"] if x["id"] == serie["id"]).update(temp=2, ep=3)
        S.salvar(d)
        st, r = self.escrever(id=serie["id"], nome="Mar Alto e Fundo", temporadas="1", episodios="6")
        self.assertEqual((st, r["novo"], r["titulo"]["nome"], r["titulo"]["temp"], r["titulo"]["ep"]), (200, False, "Mar Alto e Fundo", 0, 0))
        # o que veio de uma busca não se escreve por cima
        S.guardar_chave(apoio.CHAVE)
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "")
        tmdb = next(x for x in S.ler()["titulos"] if x.get("tmdb") == 101)
        self.assertEqual(self.escrever(id=tmdb["id"], nome="Outro")[1], {"erro": "Os dados desse título vêm de uma busca."})
