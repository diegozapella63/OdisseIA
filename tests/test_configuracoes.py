"""0.51.0 (a revisão das configurações, o dono: «Sim, todos»): o que está desligado em Opções › O que controlar e no Guardar
o que foi concluído some também das ferramentas do CorrerIA (e da Conversa), não pede nada ao TMDB, ao IGDB ou à Open
Library, tira os sensores dele do Home Assistant e vai no recursos do correria.json; a chave do CorrerIA é «Usar com o
CorrerIA»."""
import io
import json
import os
import unittest
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir


class TestConfiguracoes(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)
        self.addCleanup(S._sensores.update, sig=None, em=0.0, tirados=set())

    def tipos(self, **t):
        st, _ = pedir(self.base, "POST", "/api/ajustes", {"tipos": t})
        self.assertEqual(st, 200)

    def nomes(self):
        st, r = pedir(self.base, "GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})
        self.assertEqual(st, 401, "o CorrerIA desligado")
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        st, r = pedir(self.base, "GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave()})
        self.assertEqual(st, 200)
        pedir(self.base, "POST", "/api/ajustes", {"correria": False})
        return {f["nome"]: f for f in r["ferramentas"]}

    def test_0_61_a_ordem_dos_cartoes_dos_graficos(self):
        """0.61.0 (o dono: «Tem que ficar na aba no botão lá debaixo»): a ordem e os escondidos dos Gráficos, para a casa toda."""
        st, r = pedir(self.base, "GET", "/api/estado")
        self.assertEqual((r["ajustes"]["graficos_ordem"], r["ajustes"]["graficos_ocultos"]), ([], []), "de início, a ordem de sempre")
        st, r = pedir(self.base, "POST", "/api/ajustes", {"graficos_ordem": ["quem_filme", "resumo", "fila"], "graficos_ocultos": ["idade"]})
        self.assertEqual((st, r["ajustes"]["graficos_ordem"], r["ajustes"]["graficos_ocultos"]), (200, ["quem_filme", "resumo", "fila"], ["idade"]))
        for ruim in ("resumo", ["fila", "fila"], ["Fila"], ["a-b"], [""], [1], ["x"] * 61):
            with self.subTest(ruim=str(ruim)[:30]):
                st, r = pedir(self.base, "POST", "/api/ajustes", {"graficos_ordem": ruim})
                self.assertEqual(st, 400, r)
        self.assertEqual(S.ler()["ajustes"]["graficos_ordem"], ["quem_filme", "resumo", "fila"], "o que não vale não muda nada")
        # o arquivo mexido à mão: só os que valem, sem repetir
        self.assertEqual(S.R.cartoes(["fila", "fila", "Fila", 3, "quem_serie"]), ["fila", "quem_serie"])
        self.assertEqual(S.R.cartoes(None), [])
        pedir(self.base, "POST", "/api/ajustes", {"graficos_ordem": []})
        self.assertEqual(S.ler()["ajustes"]["graficos_ordem"], [], "Voltar à ordem de sempre")
        # 0.87.0: a do Relatório (e do PDF), com as listas do Mostrar itens; uma não mexe na outra
        st, r = pedir(self.base, "POST", "/api/ajustes", {"relatorio_ordem": ["itens_filme", "resumo"], "relatorio_ocultos": ["quem_jogo"]})
        self.assertEqual((st, r["ajustes"]["relatorio_ordem"], r["ajustes"]["relatorio_ocultos"], r["ajustes"]["graficos_ordem"]), (200, ["itens_filme", "resumo"], ["quem_jogo"], []))
        self.assertEqual(pedir(self.base, "POST", "/api/ajustes", {"relatorio_ocultos": ["quem jogo"]})[0], 400)

    def test_a_lista_segue_o_que_esta_ligado(self):
        todas = [f["nome"] for f in S.ferramentas.lista()]
        fs = self.nomes()  # de início: filmes, séries e jogos; os livros desligados
        self.assertEqual([n for n in todas if n not in fs], ["lendo", "buscar_livro", "novidades", "biblioteca", "precos"],
                         "as Novidades dos jogos, as lojas e os preços começam desligados")
        self.assertEqual(fs["buscar"]["entrada"]["properties"]["tipo"]["enum"], ["filme", "serie", "jogo"])
        self.assertEqual(fs["buscar"]["entrada"]["properties"]["situacao"]["enum"], ["quero", "visto"])
        self.tipos(livro=True, serie=False)
        fs = self.nomes()
        self.assertEqual([n for n in todas if n not in fs], ["proximo_episodio", "novidades", "biblioteca", "precos"])
        self.assertEqual(fs["adicionar"]["entrada"]["properties"]["tipo"]["enum"], ["filme", "jogo", "livro"])
        self.tipos(filme=False, jogo=False)
        fs = self.nomes()
        self.assertEqual([n for n in todas if n not in fs], ["lista_pronta", "adicionar_colecao", "proximo_episodio", "novidades", "biblioteca", "precos"])
        self.assertEqual(fs["categoria"]["entrada"]["properties"]["tipo"]["enum"], ["livro"])
        # sem guardar o que foi concluído, o buscar não filtra por visto
        pedir(self.base, "POST", "/api/ajustes", {"historico": False})
        fs = self.nomes()  # 0.51.2: sem a situacao (só sobraria o quero)
        self.assertEqual([n for n, f in fs.items() if "situacao" in f["entrada"]["properties"]], [])
        # a Conversa daqui também
        with mock.patch.object(S.IA, "Agente") as ag:
            S.agente("person.ana")
        self.assertNotIn("lista_pronta", [f["nome"] for f in ag.call_args[0][0]])
        # a recusa na hora: nada vai lá fora
        antes = len(apoio.TMDB.pedidos)
        with self.assertRaises(S.ferramentas.ErroFerramenta) as e:
            S.usar_ferramenta({"nome": "lista_pronta", "argumentos": {"lista": "em_alta"}, "cliente": "WhatsApp"})
        self.assertIn("filmes ou séries ou jogos estão desligados", str(e.exception))
        self.tipos(livro=False, serie=True)
        with self.assertRaises(S.ferramentas.ErroFerramenta) as e:
            S.usar_ferramenta({"nome": "buscar_livro", "argumentos": {"nome": "Rio"}, "cliente": "WhatsApp"})
        self.assertIn("livros estão desligados", str(e.exception))
        self.assertEqual(S.usar_na_conversa("buscar_livro", {"nome": "Rio"}, "person.ana")[1], True)
        self.assertEqual(len(apoio.TMDB.pedidos), antes)

    def test_um_tipo_desligado_nao_atualiza(self):
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "")
        S.adicionar({"tipo": "serie", "tmdb": 202, "situacao": "quero"}, "")
        S.adicionar({"tipo": "filme", "tmdb": 103, "situacao": "visto"}, "")
        d = S.ler()
        for t in d["titulos"]:
            t["tmdb_em"] = "2000-01-01T00:00:00"
        S.salvar(d)
        ids = {t["tmdb"]: t["id"] for t in d["titulos"]}
        self.tipos(serie=False)
        with mock.patch.object(S, "atualizar") as a, mock.patch.object(S.time, "sleep"):
            S.uma_volta()
        self.assertEqual(sorted(c[0][0] for c in a.call_args_list), sorted([ids[101], ids[103]]), "a série desligada, não")
        pedir(self.base, "POST", "/api/ajustes", {"historico": False})
        with mock.patch.object(S, "atualizar") as a, mock.patch.object(S.time, "sleep"):
            S.uma_volta()
        self.assertEqual([c[0][0] for c in a.call_args_list], [ids[101]], "sem guardar, o concluído (escondido) também não")

    def test_os_sensores_do_que_esta_desligado_saem(self):
        d = S.ler()
        self.assertEqual(S.sensores_fora(d), [S.SENSOR_PROMOCAO], "0.63.0: o da promoção, sem o Menor preço")
        d["ajustes"]["tipos"].update(serie=False, jogo=False)
        d["ajustes"]["historico"] = False
        self.assertEqual(S.sensores_fora(d), ["sensor.odisseia_em_andamento", "sensor.odisseia_proximo_episodio",
                                              "sensor.odisseia_proximo_jogo", S.SENSOR_CONCLUIDOS, S.SENSOR_PROMOCAO])
        self.assertEqual(list(S.estados_sensores(d)), ["sensor.odisseia_quero_ver", S.SENSOR_SAI_HOJE], "0.85.0: o que sai hoje conta os filmes também")
        # publicado: o que acabou de desligar sai do Home Assistant uma vez; o que voltou, volta
        d = S.ler()
        d["ajustes"]["sensores"] = True
        S.salvar(d)
        postados, apagados = [], []
        urlopen = lambda req, timeout=0: apagados.append((req.get_method(), req.full_url.rsplit("/", 1)[-1])) or io.BytesIO(b"")  # noqa: E731
        with mock.patch.object(S, "TOKEN", "x"), mock.patch.object(S, "ha_post", lambda p, c, timeout=0: postados.append(p)), \
                mock.patch.object(S.urllib.request, "urlopen", urlopen):
            S._sensores.update(sig=None, tirados=set())
            self.assertEqual(S.publicar_sensores(), 6)
            self.assertEqual(apagados, [("DELETE", S.SENSOR_PROMOCAO)], "o que já estava desligado ao começar sai, uma vez")
            del apagados[:]
            # (o Thread trocado é o do módulo threading inteiro: a mudança direto, sem o servidor HTTP no meio)
            with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: target(**k.get("kwargs", {})))):
                S.mudar_ajustes({"tipos": {"jogo": False}})
            self.assertEqual(apagados, [("DELETE", "sensor.odisseia_proximo_jogo")])
            self.assertNotIn("/states/sensor.odisseia_proximo_jogo", postados[6:])
            self.assertEqual(S.publicar_sensores(forcar=True), 5)
            self.assertEqual(len(apagados), 1, "uma vez")
            with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: target(**k.get("kwargs", {})))):
                S.mudar_ajustes({"historico": False})
                S.mudar_ajustes({"tipos": {"jogo": True}})
            self.assertEqual(apagados[1:], [("DELETE", S.SENSOR_CONCLUIDOS)])
            self.assertIn("/states/sensor.odisseia_proximo_jogo", postados[-5:])

    def test_o_recursos_no_correria_json(self):
        arq = os.path.join(S.SHARE_DIR, "correria.json")
        ler = lambda: json.load(open(arq, encoding="utf-8"))["recursos"]  # noqa: E731
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        self.assertEqual(ler(), {"filmes": True, "series": True, "jogos": True, "livros": False, "historico": True, "ia": True, "novidades": False,
                                 "biblioteca": False, "precos": False})
        self.tipos(livro=True, filme=False)
        pedir(self.base, "POST", "/api/ajustes", {"historico": False})
        pedir(self.base, "POST", "/api/ajustes", {"ia": False})
        self.assertEqual(ler(), {"filmes": False, "series": True, "jogos": True, "livros": True, "historico": False, "ia": False, "novidades": False,
                                 "biblioteca": False, "precos": False})
        pedir(self.base, "POST", "/api/ajustes", {"loja_steam": True, "gratis": True})  # 0.54.0: a Biblioteca e os Preços dos jogos
        self.assertEqual((ler()["biblioteca"], ler()["precos"]), (True, True))

    def test_a_chave_do_correria(self):
        with open(os.path.join(apoio.APP, "www", "app.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn("Usar com o CorrerIA</b>", js)
        self.assertIn('aria-label="Usar com o CorrerIA"', js)
        self.assertNotIn("Usar pelo CorrerIA", js)


if __name__ == "__main__":
    unittest.main()
