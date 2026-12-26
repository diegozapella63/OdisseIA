"""0.87.4: a resposta que se corta no meio (a internet cai com o texto a caminho) é um http.client.IncompleteRead, que não é um
OSError: passava dos «except» de rede e virava o erro geral do app. Agora diz a frase de quem não respondeu. Contra um servidor
de mentira em 127.0.0.1, sem rede."""
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

from tests.apoio import S

L, LJ, G, T = S.L, S.LJ, S.G, S.T


class Corta(BaseHTTPRequestHandler):
    """Diz que manda 5000 bytes, manda 10 (numa capa, 403) e fecha."""

    def log_message(self, *a):
        pass

    def _corta(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", "5000")
        self.end_headers()
        self.wfile.write(b"\xff\xd8\xff" + b"0" * 400 if self.path.endswith(".jpg") else b'{"data": [')

    do_GET = do_POST = do_DELETE = _corta


class RespostaCortada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Corta)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_os_livros(self):
        for quem, frase in ((L.Livros(api=self.url, intervalo=0), "Sem resposta da Open Library: confira a internet."),
                            (L.GoogleBooks(api=self.url), "Sem resposta do Google Books: confira a internet.")):
            with self.assertRaises(L.ErroLivros) as e:
                quem.buscar("As Aventuras da Ana")
            self.assertEqual(str(e.exception), frase)

    def test_a_capa_pela_metade(self):
        """0.87.5: com um limite, o read devolve o que veio e não reclama: a metade de cima da capa ficava guardada para sempre."""
        self.assertIsNone(L._jpeg(self.url + "/capa.jpg", 5))
        self.assertIsNone(G.IGDB("id", "segredo", img=self.url).imagem("co1torre"))
        self.assertIsNone(T.TMDB("chave", img=self.url).imagem("/viagem.jpg"))

    def test_as_lojas(self):
        with self.assertRaises(LJ.ErroLoja) as e:
            LJ.pedir("steam", "GET", self.url)
        self.assertTrue(str(e.exception).endswith("não respondeu. Tente mais tarde."), str(e.exception))

    def test_o_home_assistant(self):
        with mock.patch.object(S, "HA_API", self.url), mock.patch.object(S, "TOKEN", "t"), \
                mock.patch.dict(S._pessoas, {"v": None, "t": 0, "falhou": 0}):
            with self.assertRaises(S.ErroHA) as e:
                S.ha_post("/services/ai_task/generate_data", {})
            self.assertEqual(str(e.exception), "O Home Assistant não respondeu. Espere um pouco e tente de novo.")
            self.assertEqual(S.pessoas(), [])
            S._apagar_estado("sensor.odisseia_teste")  # só segue


if __name__ == "__main__":
    unittest.main()
