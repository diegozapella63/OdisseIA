"""0.50.0, na tela (o dono: «Google Books» e «brasilapi ISBN também»): o Lendo com a página e o anel, o Continuar lendo do
Agora, a chave do Google Books em Integrações, a foto do código de barras e a câmera sem o leitor do navegador (o leitor
de EAN do EconomIA), as perguntas prontas dos livros. Livros e ISBN inventados (os do tests/apoio.py)."""
import os
import struct
import tempfile
import unittest
import zlib

from tests import apoio
from tests import test_tela as T
from tests.apoio import S

# o EAN-13: os módulos de cada dígito (L; o R é o contrário; o G, o R de trás para a frente) e o L/G pelo primeiro
EAN_L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
EAN_PRIMEIRO = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def modulos(ean):
    r = [x.translate(str.maketrans("01", "10")) for x in EAN_L]
    g = [x[::-1] for x in r]
    esq = "".join((EAN_L if p == "L" else g)[int(c)] for p, c in zip(EAN_PRIMEIRO[int(ean[0])], ean[1:7]))
    return "0" * 11 + "101" + esq + "01010" + "".join(r[int(c)] for c in ean[7:]) + "101" + "0" * 11


def png(ean=None, px=3, alt=140):
    """Uma foto (PNG, cinza) do código de barras desse número; sem número, uma foto branca."""
    m = modulos(ean) if ean else "0" * 113
    linha = bytes([0]) + b"".join((b"\x00" if c == "1" else b"\xff") * px for c in m)
    largura = len(m) * px
    bruto = linha * alt

    def bloco(tipo, dado):
        return struct.pack(">I", len(dado)) + tipo + dado + struct.pack(">I", zlib.crc32(tipo + dado) & 0xffffffff)
    dado = b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", struct.pack(">IIBBBBB", largura, alt, 8, 0, 0, 0, 0)) + bloco(b"IDAT", zlib.compress(bruto)) + bloco(b"IEND", b"")
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    f.write(dado)
    f.close()
    return f.name


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Livros(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    setUp = T.TestTela.setUp
    padrao = T.TestTela.padrao

    def abrir(self, largura=390, tema="dark", antes=None):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800}, color_scheme=tema)
        pg.set_default_timeout(8000)
        pg.on("pageerror", lambda e: self.erros.append(str(e)))
        if antes:
            antes(pg)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .card")
        self.addCleanup(pg.close)
        self.addCleanup(lambda: self.assertEqual(self.erros, [], "nenhum erro na página"))
        return pg

    def so_livros(self):
        d = S.ler()
        d["ajustes"]["tipos"] = {"filme": False, "serie": False, "jogo": False, "livro": True}
        S.salvar(d)

    def toast(self, pg, txt):
        pg.wait_for_function("t => document.querySelector('#toast').textContent.includes(t)", arg=txt)

    def arquivo(self, ean=None):
        p = png(ean)
        self.addCleanup(os.remove, p)
        return p

    def test_lendo_com_a_pagina(self):
        self.so_livros()
        t = S.adicionar({"tipo": "livro", "gb": "gbRioLua01"}, "person.ana")["titulo"]
        sem = S.adicionar({"tipo": "livro", "ol": 902}, "")["titulo"]
        pg = self.abrir()
        self.assertEqual(pg.locator("#lendo").count(), 0)
        pg.click(f"#app [data-a=abrir][data-id={t['id']}]")
        pg.wait_for_selector(".folha .pag-box")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.folha [data-a=sit]')].map(b => b.textContent)"), ["Quero ler", "Lendo", "Lido"])
        self.assertIn("Ainda não começou", pg.inner_text(".folha .pag-box"))
        self.assertIn("Editora Sol · ISBN 9786500000047 · Dados do Google Books", pg.inner_text(".folha .credito"))
        pg.click(".folha [data-a=sit][data-v=lendo]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=lendo].on")
        self.assertEqual(S.ler()["titulos"][1]["pagina"], 1)
        pg.fill("#f-pagina", "120")
        pg.click(".folha [data-a=pagina]")
        pg.wait_for_selector(".folha .pag-txt >> text=página 120 de 240")
        self.assertEqual((pg.inner_text(".folha .pag-box .anel b"), pg.get_attribute(".folha .pag-box .anel", "aria-label")), ("50%", "120 de 240"))
        self.assertIn("Faltam 120 páginas.", pg.inner_text(".folha .pag-txt"))
        self.padrao(pg, "O livro em Lendo")
        pg.fill("#f-pagina", "dez")
        pg.click(".folha [data-a=pagina]")
        self.toast(pg, "Escreva a página em números.")
        pg.fill("#f-pagina", "240")
        pg.press("#f-pagina", "Enter")
        pg.wait_for_selector(".folha .pag-txt >> text=Chegou ao fim: marque como Lido.")
        pg.fill("#f-pagina", "300")
        pg.press("#f-pagina", "Enter")
        self.toast(pg, "Esse livro tem 240 páginas.")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#lendo")
        self.assertIn("página 240 de 240", pg.inner_text("#lendo"))
        self.assertNotIn("Rio Lua", pg.inner_text("#quero-ler"), "o Lendo sai do Quero ler")
        pg.click(f"#lendo [data-a=abrir][data-id={t['id']}]")
        pg.click(".folha [data-a=sit][data-v=quero]")
        pg.wait_for_selector(".folha .pag-txt >> text=Ainda não começou")
        pg.click(".folha [data-a=sit][data-v=visto]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=visto].on")
        self.assertEqual(pg.locator(".folha .pag-box").count(), 0, "o Lido não tem página")
        pg.keyboard.press("Escape")
        # um livro que não diz quantas páginas tem: sem o anel
        pg.click(f"#app [data-a=abrir][data-id={sem['id']}]")
        pg.fill("#f-pagina", "3")
        pg.click(".folha [data-a=pagina]")
        pg.wait_for_selector(".folha .pag-txt >> text=página 3")
        self.assertEqual(pg.locator(".folha .pag-box .anel").count(), 0)
        self.assertIn("Dados da Open Library", pg.inner_text(".folha .credito"))

    def test_lido_sem_guardar_sai_e_a_brasilapi(self):
        self.so_livros()
        d = S.ler()
        d["ajustes"]["historico"] = False
        S.salvar(d)
        t = S.adicionar({"tipo": "livro", "isbn": "9786500000078"}, "")["titulo"]
        pg = self.abrir(320, "light")
        pg.click(f"#app [data-a=abrir][data-id={t['id']}]")
        self.assertIn("Dados da BrasilAPI", pg.inner_text(".folha .credito"))
        self.padrao(pg, "O livro em 320 px")
        # 0.51.2: sem o Lido; o Andamento (Quero ler ou Lendo) fica, porque o Lendo põe a página e leva ao Agora
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.folha [data-a=sit]')].map(b => b.dataset.v)"), ["quero", "lendo"])
        self.assertIn("Andamento", pg.inner_text(".folha"))
        self.assertNotIn("Lido", pg.inner_text(".folha"))
        pg.click(".folha [data-a=sit][data-v=lendo]")
        pg.wait_for_selector(".folha [data-a=sit][data-v=lendo].on")
        self.assertEqual(S.ler()["titulos"][0]["pagina"], 1)
        pg.fill("#f-pagina", str(t["paginas"] or 200))
        pg.click(".folha [data-a=pagina]")
        pg.wait_for_selector(".folha .pag-txt >> text=Chegou ao fim? A lixeira embaixo tira da lista.")
        pg.click(".folha [data-a=conf]")
        self.assertIn("Sai da lista.", pg.inner_text(".folha .conf"))
        pg.click(".folha [data-a=apagar]")
        self.toast(pg, "Saiu da lista.")
        self.assertEqual(S.ler()["titulos"], [])
        self.assertEqual(pg.locator("#app [data-a=abrir]").count(), 0)

    def test_chave_do_google_books(self):
        self.so_livros()
        S.ESTADO_GB.update(erro="A cota do Google Books acabou por hoje: sem a chave, ela é dividida com todo mundo.")
        pg = self.abrir()
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#gb #f-gb")
        self.assertIn("dividida com todo mundo", pg.inner_text("#gb .status.erro"))
        self.padrao(pg, "Integrações com os livros")
        pg.click("#gb [data-a=gb-salvar]")
        self.toast(pg, "Cole a chave do Google Books.")
        pg.fill("#f-gb", "curta")
        pg.click("#gb [data-a=gb-salvar]")
        self.toast(pg, "não parece do Google")
        pg.fill("#f-gb", apoio.GB_CHAVE)
        pg.press("#f-gb", "Enter")
        pg.wait_for_selector("#gb .status >> text=Chave ••••0001 · funcionando")
        self.assertNotIn(apoio.GB_CHAVE, pg.content())
        pg.click("#gb [data-a=gb-trocar]")
        pg.click("#gb [data-a=gb-cancelar]")
        pg.click("#gb [data-a=gb-apagar]")
        pg.wait_for_selector("#gb #f-gb")
        self.assertEqual(pg.locator("#gb .status").count(), 0)
        with open(S.SEGREDOS_ARQ, encoding="utf-8") as f:
            self.assertNotIn("google_books", f.read())

    def test_foto_do_codigo(self):
        self.so_livros()
        pg = self.abrir()
        pg.click("#nav .add")
        pg.wait_for_selector(".folha [data-a=add-foto]")
        self.assertIn("Google Books", pg.inner_text(".folha .credito"))
        self.padrao(pg, "O Adicionar dos livros")
        pg.click(".folha [data-a=add-foto]")  # abre a escolha da foto (no teste, nada acontece)
        pg.set_input_files("#cod-foto", self.arquivo())
        self.toast(pg, "Não deu para ler o código na foto")
        pg.set_input_files("#cod-foto", self.arquivo("7891234567895"))
        self.toast(pg, "Esse código não é de um livro")
        pg.set_input_files("#cod-foto", self.arquivo("9786500000078"))
        pg.wait_for_selector(".folha .cartazes >> text=Jogo Coral")
        self.assertEqual(pg.input_value("#add-q"), "9786500000078")

    def test_foto_e_camera_com_o_leitor_do_navegador(self):
        self.so_livros()

        def antes(p):
            p.add_init_script("""window.__n = 0;
              window.BarcodeDetector = class { constructor() { if (++window.__n === 2) throw new Error('sem ean_13'); }
                async detect() { return [{ rawValue: '9786500000078' }]; } };""")
        pg = self.abrir(antes=antes)
        pg.click("#nav .add")
        pg.set_input_files("#cod-foto", self.arquivo())  # o 1º leitor lê; nem precisa do código na foto
        pg.wait_for_selector(".folha .cartazes >> text=Jogo Coral")
        pg.fill("#add-q", "")
        pg.wait_for_selector(".folha [data-a=add-foto]")
        pg.set_input_files("#cod-foto", self.arquivo("9786500000047"))  # o 2º não nasce: o leitor daqui
        pg.wait_for_selector(".folha .cartazes >> text=Rio Lua")

    def test_camera_sem_o_leitor_do_navegador(self):
        self.so_livros()
        mods = modulos("9786500000078")

        def antes(p):
            p.add_init_script("""(() => {
              const m = '%s';
              delete window.BarcodeDetector;
              navigator.mediaDevices.getUserMedia = async () => {
                const cv = document.createElement('canvas'), x = cv.getContext('2d');
                cv.width = m.length * 4; cv.height = 160;
                const pinta = () => { x.fillStyle = '#fff'; x.fillRect(0, 0, cv.width, cv.height); x.fillStyle = '#000';
                  [...m].forEach((c, i) => { if (c === '1') x.fillRect(i * 4, 0, 4, cv.height); }); };
                pinta(); setInterval(pinta, 100);
                return cv.captureStream(10);
              };
            })();""" % mods)
        pg = self.abrir(antes=antes)
        pg.click("#nav .add")
        pg.click(".folha [data-a=add-codigo]")
        pg.wait_for_selector(".folha .cartazes >> text=Jogo Coral", timeout=15000)
        self.assertEqual(pg.locator(".cod-cam").count(), 0, "a câmera fechou")

    def test_sem_https_so_a_foto(self):
        self.so_livros()
        pg = self.abrir(antes=lambda p: p.add_init_script("Object.defineProperty(window, 'isSecureContext', { get: () => false });"))
        pg.click("#nav .add")
        pg.wait_for_selector(".folha [data-a=add-foto].pri")
        # 0.60.0 (os textos da família): o texto da câmera dos 8 apps e o número do código, que só o livro tem
        self.assertEqual(pg.inner_text(".folha .lead"), "A câmera só abre aqui com o Home Assistant num endereço seguro (https), como o do Home "
                         "Assistant Cloud. Dá para tirar a foto pelo celular e escolher. Ou escreva na busca o número embaixo do código de barras.")
        self.assertEqual(pg.locator(".folha [data-a=add-codigo]").count(), 0)

    def test_perguntas_dos_livros(self):
        pg = self.abrir()
        pg.click("#app .chat-top")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-ed")
        self.assertNotIn("O que estou lendo?", pg.inner_text(".folha"), "sem os livros, sem as perguntas deles")
        pg.close()
        self.so_livros()
        pg = self.abrir()
        pg.click("#app .chat-top")
        pg.click(".folha [data-a=perg-editar]")
        pg.wait_for_selector(".folha .perg-modelo >> text=O que estou lendo?")


if __name__ == "__main__":
    unittest.main()
