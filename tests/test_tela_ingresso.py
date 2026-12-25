"""OdisseIA 0.76.0 (o dossiê, OD-A01, aprovado pelo dono em 24/12): o ingresso de cinema que abre o Agora, no navegador de
verdade. O número é o que sai hoje, os episódios e os jogos, o mesmo do sensor.odisseia_sai_hoje; sem nada hoje, o próximo, com
o dia; sem nada com data, os títulos da lista; sem nenhum título, só o convite. Embaixo, quantos estão na lista e em andamento,
as contas do Relatório. No celular, logo embaixo do título; no computador, ao lado do primeiro cartão. A casa é inventada (Ana
e Beto) e o hoje é 24/11/2026, uma terça."""
import datetime
import unittest

from tests import apoio, test_tela as T, test_tela_mais as M
from tests.apoio import S

REL, ANA = S.relatorio, "person.ana"
HOJE = apoio.HOJE[:10]


def filme(i, nome="Rio Lua", **mais):
    return dict({"id": f"t0000f{i:03d}", "tipo": "filme", "nome": nome}, **mais)


def serie(i, nome, data="", **mais):
    return dict({"id": f"t0000a{i:03d}", "tipo": "serie", "nome": nome, "temporadas": [{"n": 1, "episodios": 6}],
                 "ultimo": {"data": "2026-11-01", "temp": 1, "ep": 4, "nome": ""}, "proximo": {"data": data, "temp": 1, "ep": 5, "nome": ""} if data else None}, **mais)


def jogo(i, nome, data="", **mais):
    return dict({"id": f"t0000b{i:03d}", "tipo": "jogo", "nome": nome, "data": data}, **mais)


@unittest.skipIf(T.sync_playwright is None, "sem o playwright")
class Ingresso(unittest.TestCase):
    setUpClass = classmethod(T.TestTela.setUpClass.__func__)
    tearDownClass = classmethod(T.TestTela.tearDownClass.__func__)
    abrir = M.Mais.abrir

    def setUp(self):
        T.TestTela.setUp(self)
        apoio.fixar_hoje(self)
        S.guardar_chave(apoio.CHAVE)  # as contas postas: sem o Comece aqui
        S.guardar_igdb(apoio.IGDB_ID, apoio.IGDB_SEGREDO)

    def casa(self, *titulos, **ajustes):
        d = S.ler()
        d["titulos"] = [dict({"quem": [ANA], "situacao": "quero"}, **t) for t in titulos]
        d["ajustes"]["tipos"] = {"filme": True, "serie": True, "jogo": True, "livro": True}
        d["ajustes"].update(ajustes)
        S.salvar(d)

    def diz(self, pg):
        """O que o ingresso diz: o rótulo, o número, o que vem ao lado dele, o nome e a linha de baixo."""
        return pg.evaluate("""() => { const t = s => { const x = document.querySelector('.ingresso ' + s); return x ? x.innerText.replace(/\\s+/g, ' ').trim() : ''; };
            const n = document.querySelector('.ingresso .ing-n'); return [t('.ing-rot'), n.firstChild.textContent, t('.ing-n small'), t('.ing-nome'), [...document.querySelectorAll('.ing-l span')].map(x => x.innerText.replace(/\\s+/g, ' ').trim())]; }""")

    def no_sensor(self):
        return S.estados_sensores(S.ler(), datetime.date.fromisoformat(HOJE))[S.SENSOR_SAI_HOJE]["state"]

    def test_o_que_sai_hoje_a_mesma_conta_do_sensor(self):
        """Os episódios e os jogos de hoje; o jogo já concluído e o filme não contam. Só um: no singular. Desligado o tipo, só
        o que ficou. A linha de baixo tem os números do Relatório."""
        self.casa(serie(1, "Mar Alto", HOJE, temp=1, ep=4), serie(2, "Casa no Morro", HOJE, situacao="visto"), serie(3, "Vento Sul", "2026-11-27"), jogo(1, "Ilha Azul", HOJE),
                  jogo(2, "Torre Velha", HOJE, situacao="visto"), jogo(3, "Farol", "2027-03-01", jogando=True), filme(1),
                  {"id": "t0000c001", "tipo": "livro", "nome": "O Farol", "pagina": 10, "paginas": 320})
        pg = self.abrir()
        rot, num, un, nome, linha = self.diz(pg)
        self.assertEqual((rot, num, un, nome), ("Saem hoje", "3", "2 episódios e 1 jogo", ""))
        self.assertEqual(int(num), self.no_sensor())
        numeros = {x["k"]: x["valor"] for x in REL.dados(S.ler(), hoje=datetime.date.fromisoformat(HOJE))["numeros"]}
        self.assertEqual(linha, [f"{numeros['lista']} títulos na lista", f"{numeros['andamento']} em andamento"])
        self.assertEqual(linha, ["8 títulos na lista", "3 em andamento"])
        self.assertEqual(pg.get_attribute(".ingresso", "role"), "img")
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "Saem hoje: 2 episódios e 1 jogo. 8 títulos na lista. 3 em andamento.")
        S.mudar_ajustes({"tipos": {"jogo": False}})
        pg = self.abrir()
        self.assertEqual(self.diz(pg)[:3], ["Saem hoje", "2", "episódios"])
        self.assertEqual(self.no_sensor(), 2)
        S.mudar_ajustes({"tipos": {"jogo": True, "serie": False}})
        pg = self.abrir()
        self.assertEqual(self.diz(pg)[:3], ["Sai hoje", "1", "jogo"])
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "Sai hoje: 1 jogo. 5 títulos na lista. 2 em andamento.")

    def test_sem_nada_hoje_o_proximo_com_o_dia(self):
        self.casa(serie(1, "Mar Alto", "2026-11-27"), jogo(1, "Ilha Azul", "2027-03-01"), jogo(2, "Já Saiu", "2026-11-23"))
        pg = self.abrir()
        self.assertEqual(self.diz(pg), ["Próximo a sair", "27/11", "sexta", "Mar Alto", ["3 títulos na lista"]], "sem nada em andamento, só a primeira conta")
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "Próximo a sair: Mar Alto, sexta, 27/11. 3 títulos na lista.")
        self.casa(serie(1, "Mar Alto", "2026-11-25"), jogo(1, "Ilha Azul", "2026-11-25"))
        pg = self.abrir()
        self.assertEqual(self.diz(pg)[:4], ["Próximo a sair", "Amanhã", "", "Ilha Azul e mais 1"])
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "Próximo a sair: Ilha Azul e mais 1, amanhã. 2 títulos na lista.")
        self.casa(jogo(1, "Ilha Azul", "2027-03-01"))
        pg = self.abrir()
        self.assertEqual(self.diz(pg), ["Próximo a sair", "01/03", "de 2027", "Ilha Azul", ["1 título na lista"]])
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "Próximo a sair: Ilha Azul, 01/03 de 2027. 1 título na lista.")

    def test_sem_nada_com_data_e_sem_nenhum_titulo(self):
        self.casa(filme(1), serie(1, "Mar Alto", temp=1, ep=2))
        pg = self.abrir()
        self.assertEqual(self.diz(pg), ["Na lista", "2", "títulos", "", ["1 em andamento"]], "a conta da lista não aparece duas vezes")
        self.casa(filme(1, situacao="visto", visto_em="2026-11-02"))
        pg = self.abrir()
        self.assertEqual(self.diz(pg), ["Na lista", "1", "título", "", []])
        self.assertEqual(pg.get_attribute(".ingresso", "aria-label"), "1 título na lista.")
        self.assertEqual(pg.locator("#nada-agora").count(), 1)
        self.casa()
        for largura in (390, 1280):
            pg = self.abrir(largura=largura)
            self.assertEqual(pg.locator("#vazia").count(), 1, "o convite de sempre")
            self.assertEqual(pg.locator(".ingresso").count(), 0, "sem ingresso vazio")

    LUGAR = """() => { const r = s => { const x = document.querySelector(s); return x && x.getBoundingClientRect(); }, ing = r('.ingresso');
        const cs = [...document.querySelectorAll('#app .card')].map(c => c.getBoundingClientRect());
        return { cab: Math.round(ing.top - r('.cab-tela').bottom), linha: Math.round(ing.top - r('.agora-dobrar').bottom), l: Math.round(ing.left), r: Math.round(ing.right), t: Math.round(ing.top), b: Math.round(ing.bottom),
                 app: [Math.round(r('.cab-tela').left), Math.round(r('.cab-tela').right)], cards: cs.map(c => ({ l: Math.round(c.left), r: Math.round(c.right), t: Math.round(c.top), b: Math.round(c.bottom) })) }; }"""

    def test_no_celular_logo_embaixo_do_titulo(self):
        self.casa(serie(1, "Mar Alto", HOJE, temp=1, ep=4), *[filme(i, f"Filme {i}") for i in range(4)])
        for largura in (320, 390):
            pg = self.abrir(largura=largura)
            m = pg.evaluate(self.LUGAR)
            self.assertEqual((m["l"], m["r"]), tuple(m["app"]), "na largura da tela")
            self.assertTrue(0 < m["cab"] <= 18, m)
            self.assertLess(m["linha"], 0, "antes da linha do Fechar tudo")
            self.assertTrue(all(c["t"] > m["b"] for c in m["cards"]), m)
            self.assertGreaterEqual(m["b"] - m["t"], 196, "a altura da etiqueta do InventarIA")
            self.assertEqual(pg.locator("#app .ingresso button, #app .ingresso a").count(), 0)

    def test_no_computador_ao_lado_do_primeiro_cartao(self):
        """O primeiro do mosaico, na coluna da esquerda, com um cartão ao lado e os outros embaixo dele. O cartão curto termina
        junto com ele; com um cartão só, comprido, ou todos escondidos, o ingresso fica na largura toda: nada solto no vazio."""
        self.casa(serie(1, "Mar Alto", HOJE, temp=1, ep=4), jogo(1, "Ilha Azul", HOJE), *[filme(i, f"Filme {i}") for i in range(6)])
        for largura in (1000, 1280, 1920):
            pg = self.abrir(largura=largura)
            pg.wait_for_selector(".g-mosaico.mos-on")
            m = pg.evaluate(self.LUGAR)
            self.assertGreaterEqual(m["linha"], 0, "depois da linha do Fechar tudo")
            self.assertEqual(m["l"], m["app"][0])
            self.assertEqual((m["cards"][0]["t"], m["cards"][0]["l"] - m["r"]), (m["t"], 18), "o cartão começa junto, a 18 px")
            embaixo = [c for c in m["cards"] if c["l"] == m["l"]]
            self.assertEqual(min(c["t"] for c in embaixo) - m["b"], 18, "e o seguinte embaixo do ingresso")
            self.assertEqual(max(c["b"] for c in embaixo), max(c["b"] for c in m["cards"]), "as duas colunas terminam juntas")
        # um cartão só, curto, ao lado: os dois com a mesma altura
        self.casa(jogo(1, "Ilha Azul", jogando=True))
        pg = self.abrir(largura=1280)
        m = pg.evaluate(self.LUGAR)
        self.assertEqual((m["cards"][0]["t"], m["cards"][0]["b"]), (m["t"], m["b"]))
        # um cartão só, comprido: a largura toda para os dois
        self.casa(*[jogo(i, f"Jogo {i}", jogando=True) for i in range(6)])
        pg = self.abrir(largura=1280)
        m = pg.evaluate(self.LUGAR)
        self.assertEqual((m["l"], m["r"]), tuple(m["app"]))
        self.assertEqual((m["cards"][0]["l"], m["cards"][0]["r"], m["cards"][0]["t"] - m["b"]), (m["l"], m["r"], 18))
        # fechado o cartão, o ingresso volta para o lado dele
        pg.click("#app .card > .rot")
        pg.wait_for_function("() => !document.querySelector('.ingresso.inteiro')")
        m = pg.evaluate(self.LUGAR)
        self.assertEqual(m["cards"][0]["t"], m["t"])
        # 0.78.0: os Quero têm a largura toda. Só com eles, o ingresso também; com outros antes, as duas colunas de cima terminam juntas
        self.casa(*[filme(i, f"Filme {i}") for i in range(6)])
        pg = self.abrir(largura=1280)
        m = pg.evaluate(self.LUGAR)
        self.assertEqual((m["l"], m["r"], m["cards"][0]["l"], m["cards"][0]["r"], m["cards"][0]["t"] - m["b"]), tuple(m["app"]) * 2 + (18,))
        self.casa(jogo(1, "Ilha Azul", jogando=True), serie(1, "Mar Alto", temp=1, ep=2), {"id": "t0000c001", "tipo": "livro", "nome": "Farol Azul", "pagina": 20, "paginas": 200}, *[filme(i, f"Filme {i}") for i in range(6)])
        for largura in (1000, 1280, 1920):
            pg = self.abrir(largura=largura)
            pg.wait_for_selector(".g-mosaico.mos-on")
            m = pg.evaluate(self.LUGAR)
            quero = next(c for c in m["cards"] if c["r"] - c["l"] == m["app"][1] - m["app"][0])
            cima = [c for c in m["cards"] if c["b"] <= quero["t"]]
            fins = {max([c["b"] for c in cima if c["l"] == x] + ([m["b"]] if x == m["l"] else [])) for x in {c["l"] for c in cima} | {m["l"]}}
            self.assertEqual((len(fins), quero["t"] - max(fins)), (1, 18), m)
            if largura >= 1280:  # um título em cada: a segunda linha começa junto, sem os 4 px de diferença do ingresso
                self.assertEqual({c["t"] for c in cima if c["t"] > m["t"]}, {m["b"] + 18}, m)
        # todos escondidos
        self.casa(filme(1), agora_ocultos=["quero"])
        pg = self.abrir_sem_cartao(1280)
        m = pg.evaluate(self.LUGAR.replace("r('.agora-dobrar').bottom", "0"))
        self.assertEqual((m["l"], m["r"]), tuple(m["app"]))
        self.assertIn("Todos os cartões estão escondidos.", pg.inner_text("#app"))

    def abrir_sem_cartao(self, largura):
        pg = self.nav.new_page(viewport={"width": largura, "height": 800})
        self.addCleanup(pg.close)
        pg.goto(self.base + "/")
        pg.wait_for_selector("#app .ingresso")
        return pg

    def test_nada_cortado(self):
        """O nome comprido quebra em linhas e o texto fica dentro do ingresso, também com a letra mais larga do Linux."""
        longo = "As Extraordinárias Aventuras da Família Monteiro na Ilha do Fim do Mundo"
        for titulos in ((serie(1, longo, "2026-11-27"), filme(1)), (serie(1, "Extraordinariamentecompridissimoesemespaco", "2026-11-25"), filme(1)),
                        (*[serie(i, f"Série {i}", HOJE) for i in range(12)], *[jogo(i, f"Jogo {i}", HOJE) for i in range(3)])):
            self.casa(*titulos)
            for largura in (320, 390, 1000, 1280, 1920):
                pg = self.abrir(largura=largura)
                pg.add_style_tag(content="* { letter-spacing: 0.3px !important }")
                fora = pg.evaluate("""() => { const c = document.querySelector('.ing-corpo').getBoundingClientRect(), o = [];
                    for (const x of document.querySelectorAll('.ing-corpo p, .ing-corpo small, .ing-corpo span')) { const g = document.createRange(); g.selectNodeContents(x); const r = g.getBoundingClientRect();
                      if (r.width && (r.left < c.left || r.right > c.right - 9 || r.top < c.top || r.bottom > c.bottom)) o.push([x.className || x.tagName, x.textContent, Math.round(r.right - c.right)]); } return o; }""")
                self.assertEqual(fora, [], f"{largura}: {titulos[0]['nome']}")


if __name__ == "__main__":
    unittest.main()
