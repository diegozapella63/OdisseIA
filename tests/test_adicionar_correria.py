"""0.31.0, o contrato «Adicionar pelo CorrerIA», no servidor: o endereço da tela no navegador (o X-Ingress-Path que o
ingress manda, guardado em /data/tela.txt) e o que o + daqui cria (os novos), no correria.json; só o que está ligado e
tem de onde vir. A janela de cadastro (?novo=<tipo>&janela=1) está no tests/test_tela_adicionar_correria.py."""
import json
import os
import unittest
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir

FILME = {"tipo": "filme", "nome": "Filme", "ic": "film"}
SERIE = {"tipo": "serie", "nome": "Série", "ic": "tv"}
JOGO = {"tipo": "jogo", "nome": "Jogo", "ic": "gamepad"}
LIVRO = {"tipo": "livro", "nome": "Livro", "ic": "book-open"}


class TestAdicionarCorrerIA(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        S.TELA["v"] = None  # o endereço da tela é da casa de cada teste
        self.addCleanup(S.TELA.update, v=None)
        self.base = apoio.Servidor.subir()
        self.arq = os.path.join(S.SHARE_DIR, "correria.json")

    def correria(self):
        with open(self.arq, encoding="utf-8") as f:
            return json.load(f)

    def tela(self, caminho, rota="/api/rev"):
        return pedir(self.base, "GET", rota, cab={"X-Ingress-Path": caminho})

    def test_a_tela_pelo_ingress(self):
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        self.assertNotIn("tela", self.correria(), "o app nunca foi aberto: sem a chave")
        for ruim in ("/api/hassio_ingress/../../x", "/api/hassio_ingress/curto", "/outro/AbC123_-xyz", ""):
            self.tela(ruim)
        self.assertNotIn("tela", self.correria(), "um endereço fora do jeito do ingress não vale")
        self.assertFalse(os.path.exists(S.TELA_ARQ))
        self.tela("/api/hassio_ingress/AbC123_-xyz/", "/")
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/AbC123_-xyz", "sem a barra do fim")
        with open(S.TELA_ARQ, encoding="utf-8") as f:
            self.assertEqual(f.read(), "/api/hassio_ingress/AbC123_-xyz", "guardado para as reinicializações")
        if os.name != "nt":  # o Windows não guarda o 600
            self.assertEqual(oct(os.stat(S.TELA_ARQ).st_mode & 0o777), "0o600")
        # o mesmo endereço a cada pedido não grava o correria.json de novo
        with mock.patch.object(S, "publicar_correria") as pub:
            self.tela("/api/hassio_ingress/AbC123_-xyz")
            pedir(self.base, "POST", "/api/titulo", {"acao": "nada"}, cab={"X-Ingress-Path": "/api/hassio_ingress/AbC123_-xyz"})
        pub.assert_not_called()
        # o endereço muda (o app instalado de novo): grava de novo
        self.tela("/api/hassio_ingress/OutroToken99")
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/OutroToken99")
        # 0.87.4: o cabeçalho novo do Home Assistant vale quando o de sempre não vem
        pedir(self.base, "GET", "/api/rev", cab={"X-Ingress-Path": "/api/hassio_ingress/OutroToken99", "X-Forwarded-Prefix": "/api/hassio_ingress/DoNavegador1"})
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/OutroToken99", "com os dois, o de sempre")
        pedir(self.base, "GET", "/api/rev", cab={"X-Forwarded-Prefix": "/api/hassio_ingress/SoONovo12345"})
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/SoONovo12345")
        self.tela("/api/hassio_ingress/OutroToken99")
        # o CorrerIA chega pela rede dos apps, não pelo ingress: o pedido dele não muda a tela
        st, _ = pedir(self.base, "GET", "/api/integracao/ferramentas", cab={"Authorization": "Bearer " + S.CORRERIA.chave(), "X-Ingress-Path": "/api/hassio_ingress/DaRede12345"})
        self.assertEqual(st, 200)
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/OutroToken99")
        # depois de reiniciar, vem do /data; um arquivo estragado não vale
        S.TELA["v"] = None
        self.assertEqual(S.tela(), "/api/hassio_ingress/OutroToken99")
        with open(S.TELA_ARQ, "w", encoding="utf-8") as f:
            f.write("javascript:alert(1)")
        S.TELA["v"] = None
        self.assertEqual(S.tela(), "")
        pedir(self.base, "POST", "/api/ajustes", {"correria": False})
        self.assertFalse(os.path.exists(self.arq), "desligado, o arquivo sai (com a tela junto)")

    def test_sem_conseguir_guardar_a_tela(self):
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        gravar = S._gravar

        def sem_tela(caminho, *a, **k):
            if caminho == S.TELA_ARQ:
                raise OSError("disco cheio")
            return gravar(caminho, *a, **k)
        with mock.patch.object(S, "_gravar", side_effect=sem_tela), mock.patch.object(S, "log") as log:
            self.tela("/api/hassio_ingress/SemDisco123")
        self.assertTrue(any("Não consegui guardar o endereço da tela:" in c[0] for c in log.call_args_list), log.call_args_list)
        self.assertEqual(self.correria()["tela"], "/api/hassio_ingress/SemDisco123", "o CorrerIA fica sabendo mesmo assim")

    def test_novos_so_o_que_esta_ligado(self):
        pedir(self.base, "POST", "/api/ajustes", {"correria": True})
        self.assertEqual(self.correria()["novos"], [], "sem a chave do TMDB, sem a conta do IGDB e os livros desligados: nada")
        pedir(self.base, "POST", "/api/tmdb", {"chave": apoio.CHAVE})
        self.assertEqual(self.correria()["novos"], [FILME, SERIE], "a chave do TMDB traz os filmes e as séries")
        st, _ = pedir(self.base, "POST", "/api/igdb", {"cliente": apoio.IGDB_ID, "segredo": apoio.IGDB_SEGREDO})
        self.assertEqual(st, 200)
        self.assertEqual(self.correria()["novos"], [FILME, SERIE, JOGO], "na ordem do +")
        pedir(self.base, "POST", "/api/ajustes", {"tipos": {"livro": True, "filme": False}})
        self.assertEqual(self.correria()["novos"], [SERIE, JOGO, LIVRO], "Opções › O que controlar: o desligado some")
        r = S.usar_ferramenta({"nome": "mudar_opcoes", "argumentos": {"series": False}, "cliente": "WhatsApp"})
        self.assertIn("séries desligados", r["texto"])
        self.assertEqual(self.correria()["novos"], [JOGO, LIVRO], "pela ferramenta também")
        pedir(self.base, "POST", "/api/igdb", {"cliente": "", "segredo": ""})
        self.assertEqual(self.correria()["novos"], [LIVRO], "sem a conta do IGDB, sem os jogos")
        pedir(self.base, "POST", "/api/ajustes", {"tipos": {"filme": True}})
        pedir(self.base, "POST", "/api/tmdb", {"chave": ""})
        self.assertEqual(self.correria()["novos"], [LIVRO], "sem a chave do TMDB, sem os filmes")
        for n in self.correria()["novos"]:
            self.assertRegex(n["tipo"], r"^[a-z_]{1,20}$")
            self.assertLessEqual(len(n["nome"]), 30)
        pedir(self.base, "POST", "/api/ajustes", {"correria": False})
        pedir(self.base, "POST", "/api/tmdb", {"chave": apoio.CHAVE})
        self.assertFalse(os.path.exists(self.arq), "com o CorrerIA desligado, nada é gravado")


if __name__ == "__main__":
    unittest.main()
