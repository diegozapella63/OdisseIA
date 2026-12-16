"""server.py: o que o servidor faz com pedidos fora do comum (o HEAD numa rota da API, o byte nulo, o tamanho que não é
número, o corpo grande demais) e com as respostas (o gzip, o Vary) e a gravação dos arquivos (o temporário que não
sobra, a pasta no cartão)."""
import gzip
import http.client
import json
import os
import socket
import time
import unittest
from unittest import mock
from urllib.parse import urlparse

from tests import apoio
from tests.apoio import S


def bruto(porta, pedido):
    """O pedido escrito à mão: o urllib não deixa mandar um byte nulo nem um Content-Length que não é número."""
    with socket.create_connection(("127.0.0.1", porta), timeout=10) as s:
        s.sendall(pedido)
        dados = b""
        while True:
            parte = s.recv(65536)
            if not parte:
                return dados
            dados += parte


class TestHttpRobusto(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        self.porta = urlparse(apoio.Servidor.subir()).port

    def cru(self, metodo, caminho, corpo=None, cab=None):
        """O pedido sem ler o JSON: o HEAD não tem corpo e o gzip chega comprimido."""
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=20)
        c.request(metodo, caminho, body=corpo, headers=cab or {})
        r = c.getresponse()
        self.cab, d = r.headers, r.read()
        c.close()
        return r.status, d

    def test_head_numa_rota_da_api_e_405(self):
        st, d = self.cru("HEAD", "/api/estado")
        self.assertEqual((st, self.cab.get("Allow"), d), (405, "GET, POST", b""), "o GET inteiro não roda à toa")
        st, d = self.cru("HEAD", "/")
        self.assertEqual((st, d), (200, b""), "na página, o HEAD vale")
        self.assertGreater(int(self.cab["Content-Length"]), 0)

    def test_o_byte_nulo_no_caminho_nao_derruba(self):
        r = bruto(self.porta, b"GET /a\x00.js HTTP/1.0\r\nConnection: close\r\n\r\n")
        self.assertTrue(r.startswith(b"HTTP/1.0 404"), r[:60])

    def test_o_vary_tambem_na_resposta_pequena(self):
        st, d = self.cru("GET", "/api/nada", cab={"Accept-Encoding": "gzip"})
        self.assertEqual((st, json.loads(d)), (404, {"erro": "Rota desconhecida."}))
        self.assertEqual(self.cab.get("Vary"), "Accept-Encoding")
        self.assertIsNone(self.cab.get("Content-Encoding"), "menos de 1 KB vai sem comprimir")

    def test_o_json_vai_no_gzip_rapido_e_a_tela_no_guardado(self):
        grande = {"versao": S.VERSAO, "titulos": [{"nome": f"Título {n}"} for n in range(80)]}  # passa de 1 KB
        with mock.patch.object(S, "estado", return_value=grande),                 mock.patch.object(S.gzip, "compress", wraps=gzip.compress) as comp:
            st, d = self.cru("GET", "/api/estado", cab={"Accept-Encoding": "gzip"})
        self.assertEqual((st, self.cab.get("Content-Encoding"), self.cab.get("Vary")), (200, "gzip", "Accept-Encoding"))
        self.assertEqual(json.loads(gzip.decompress(d))["versao"], S.VERSAO)
        self.assertEqual(comp.call_args.kwargs.get("compresslevel"), 1, "o que muda a cada pedido, no nível 1")
        S._gzip.cache_clear()
        st, d = self.cru("GET", "/", cab={"Accept-Encoding": "gzip"})
        self.assertEqual((st, self.cab.get("Content-Encoding")), (200, "gzip"))
        self.assertTrue(self.cab.get("ETag"))
        self.cru("GET", "/", cab={"Accept-Encoding": "gzip"})
        self.assertEqual(S._gzip.cache_info().hits, 1, "a página da tela é comprimida uma vez só (nível 6, guardada)")

    def test_o_tamanho_do_pedido(self):
        for tam in (b"abc", b"-5"):
            r = bruto(self.porta, b"POST /api/tmdb HTTP/1.0\r\nContent-Length: " + tam + b"\r\nConnection: close\r\n\r\n")
            self.assertTrue(r.startswith(b"HTTP/1.0 400"), r[:60])
            self.assertIn("Pedido inválido.".encode(), r)
        # o corpo grande de verdade é lido e jogado fora: quem mandou recebe a resposta, não a conexão caída
        st, d = self.cru("POST", "/api/tmdb", corpo=b"x" * (S.MAX_CORPO + 10), cab={"Content-Type": "application/json"})
        self.assertEqual((st, json.loads(d)), (400, {"erro": "Arquivo grande demais."}))

    def test_quem_diz_o_tamanho_e_nao_manda_espera_pouco(self):
        # quem diz um tamanho grande e não manda o corpo não segura o servidor: ele espera pouco e responde
        with mock.patch.object(S.Handler, "ESPERA_DESCARTE", 0.3):
            t = time.monotonic()
            r = bruto(self.porta, b"POST /api/tmdb HTTP/1.0\r\nContent-Length: " + str(S.MAX_CORPO + 10).encode()
                      + b"\r\nConnection: close\r\n\r\n")
        self.assertTrue(r.startswith(b"HTTP/1.0 400"), r[:60])
        self.assertIn("Arquivo grande demais.".encode(), r)
        self.assertLess(time.monotonic() - t, 3)
        # 0.60.0 (os textos da família): no Importar, o erro diz o máximo do arquivo (o base64 do pedido é 4/3 dele)
        with mock.patch.object(S.Handler, "ESPERA_DESCARTE", 0.3):
            r = bruto(self.porta, b"POST /api/dados/importar HTTP/1.0\r\nContent-Length: " + str(S.MAX_IMPORTAR + 10).encode()
                      + b"\r\nConnection: close\r\n\r\n")
        self.assertTrue(r.startswith(b"HTTP/1.0 400"), r[:60])
        self.assertIn("O arquivo passa de 90 MB, o máximo para importar.".encode(), r)


class TestGravar(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        self.pasta = os.path.join(S.DATA_DIR, "robusto")
        os.makedirs(self.pasta, exist_ok=True)
        self.arq = os.path.join(self.pasta, "x.json")

    def test_a_gravacao_que_falha_nao_deixa_o_temporario(self):
        S._gravar(self.arq, '{"a": 1}')
        with mock.patch.object(S.os, "replace", side_effect=OSError("cheio")):
            with self.assertRaises(OSError):
                S._gravar(self.arq, b'{"a": 2}')
        self.assertEqual(os.listdir(self.pasta), ["x.json"], "nenhum .tmp sobra")
        with open(self.arq, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"a": 1}, "o de antes fica inteiro")

    def test_firmar_a_pasta_nunca_derruba(self):
        with mock.patch.object(S.os, "open", side_effect=OSError("pasta")):
            self.assertIsNone(S._firmar_pasta(self.pasta))
        with mock.patch.object(S.os, "open", return_value=99), mock.patch.object(S.os, "fsync", side_effect=OSError("x")), \
                mock.patch.object(S.os, "close") as fechar:
            S._firmar_pasta(self.pasta)
        fechar.assert_called_once_with(99)


if __name__ == "__main__":
    unittest.main()
