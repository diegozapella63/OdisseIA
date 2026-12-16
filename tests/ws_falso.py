"""0.60.1: a API WebSocket do Home Assistant de mentira (a do tests/base.py do GerencIA), para o ws_ha.py."""
import base64
import hashlib
import json
import socket
import socketserver
import struct
import threading


def porta_fechada():
    """Uma porta onde nada escuta."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class WSFalso:
    """A API WebSocket do Home Assistant, só o bastante para o ws_ha.py: aperto de mão, auth e um comando.
    responder(comando) devolve a lista do que mandar: dicts (texto JSON), ("ping", b""), ("fechar",),
    ("partes", dict) (a mensagem em dois pedaços), ("cortar",) (cai sem aviso) ou ("bytes", b"...") (cru). Guarda o que chegou em .recebido."""

    def __init__(self, responder, token="token-teste", http101=True):
        self.responder, self.token, self.http101 = responder, token, http101
        self.recebido = []
        dono = self

        class H(socketserver.BaseRequestHandler):
            def handle(self):
                dono._atender(self.request)

        self.srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.url = f"ws://127.0.0.1:{self.srv.server_address[1]}/api/websocket"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def fechar(self):
        self.srv.shutdown()
        self.srv.server_close()

    @staticmethod
    def quadro(dados, op=1, fim=True):
        n = len(dados)
        cab = bytes([(0x80 if fim else 0) | op])
        if n < 126:
            cab += bytes([n])
        elif n < 65536:
            cab += bytes([126]) + struct.pack(">H", n)
        else:
            cab += bytes([127]) + struct.pack(">Q", n)
        return cab + dados

    def _ler_quadro(self, s, buf):
        def receber(n):
            while len(buf) < n:
                p = s.recv(65536)
                if not p:
                    raise ConnectionError("fechou")
                buf.extend(p)
            out = bytes(buf[:n])
            del buf[:n]
            return out
        b1, b2 = receber(2)
        n = b2 & 0x7F
        if n == 126:
            n = struct.unpack(">H", receber(2))[0]
        elif n == 127:
            n = struct.unpack(">Q", receber(8))[0]
        mascara = receber(4) if b2 & 0x80 else b"\0\0\0\0"
        dados = bytes(c ^ mascara[i % 4] for i, c in enumerate(receber(n)))
        self.recebido.append((b1 & 0x0F, bool(b2 & 0x80), dados))
        return b1 & 0x0F, dados

    def _atender(self, s):
        try:
            pedido = b""
            while b"\r\n\r\n" not in pedido:
                pedido += s.recv(4096)
            chave = next((l.split(b":", 1)[1].strip() for l in pedido.split(b"\r\n") if l.lower().startswith(b"sec-websocket-key")), b"")
            if not self.http101:
                s.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                return
            aceite = base64.b64encode(hashlib.sha1(chave + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest())
            s.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + aceite + b"\r\n\r\n"
                      + self.quadro(json.dumps({"type": "auth_required"}).encode()))
            buf = bytearray()
            _, auth = self._ler_quadro(s, buf)
            ok = json.loads(auth).get("access_token") == self.token
            s.sendall(self.quadro(json.dumps({"type": "auth_ok" if ok else "auth_invalid"}).encode()))
            if not ok:
                self._ler_quadro(s, buf)
                return
            _, cmd = self._ler_quadro(s, buf)
            for x in self.responder(json.loads(cmd)):
                if isinstance(x, dict):
                    s.sendall(self.quadro(json.dumps(x).encode()))
                elif x[0] == "ping":
                    s.sendall(self.quadro(x[1], op=9))
                    self._ler_quadro(s, buf)  # o pong
                elif x[0] == "fechar":
                    s.sendall(self.quadro(b"", op=8))
                elif x[0] == "cortar":  # cai a conexão, sem aviso
                    return
                elif x[0] == "partes":
                    t = json.dumps(x[1]).encode()
                    s.sendall(self.quadro(t[:5], op=1, fim=False) + self.quadro(t[5:], op=0))
                elif x[0] == "bytes":
                    s.sendall(x[1])
            self._ler_quadro(s, buf)  # o fechamento do app
        except (ConnectionError, OSError, ValueError):
            pass
        finally:
            s.close()


