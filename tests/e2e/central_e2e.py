"""0.59.0: o Claude e o Gemini pelo CorrerIA, de ponta a ponta, como no celular do dono (390 px). Com o central.json do
CorrerIA (inventado; as chaves ficam lá) e «Usar com o CorrerIA» ligado, as caixas Para conversar e Para ler fotos mostram
«Claude pelo CorrerIA» e «Gemini pelo CorrerIA» (a de pesquisar, não); escolhido o Claude, a Conversa vai pelo CorrerIA de
mentira (sem rede) e o Uso da IA mostra os tokens de verdade, o custo e onde ficam o consumo e o limite; o central.json
some, «Verificar de novo»: a escolhida fica na caixa só com o nome, que cabe fechada a 390 px, e o porquê vai no alto do
cartão. Pessoas e títulos inventados. Roda pelo tests/e2e/run.sh (as capturas em $E2E_TMP/shots)."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ)
from playwright.sync_api import sync_playwright  # noqa: E402

from tests import apoio  # noqa: E402  (o TMDB e o IGDB de mentira; os dados numa pasta temporária)
from tests.apoio import S  # noqa: E402
from tests.test_central_ia import SAIU, CorreriaFalso, central  # noqa: E402
from tests.test_tela_central import CABE, OPCOES  # noqa: E402

SHOTS = os.path.join(os.environ.get("E2E_TMP") or apoio.PASTA, "shots")
os.makedirs(SHOTS, exist_ok=True)
USO = {"entrada": 1800, "saida": 200, "custo_usd": 0.0042}
falhas = []


def confere(cond, msg):
    print(("ok " if cond else "FALHOU ") + msg, flush=True)
    if not cond:
        falhas.append(msg)


apoio.limpar()
S.guardar_chave(apoio.CHAVE)
S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")
base = apoio.Servidor.subir()
cr = CorreriaFalso(lambda c: (200, {"data": {"resposta": "Vocês querem ver *A Grande Viagem*."}, "ia": c["ia"], "modelo": "modelo-claude", "uso": USO}, {}))
central(S.CENTRAL_ARQ, cr.url)
erros = []
with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 390, "height": 844}, color_scheme="dark")
    pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: erros.append(str(e)))

    def integracoes():
        pg.click("#nav [data-v=mais]")
        pg.click("[data-a=ir-config]")
        pg.click("[data-a=aba][data-v=integracoes]")
        pg.wait_for_selector("#ia .status:not(.manual)")

    def status():
        return pg.eval_on_selector_all("#ia .status", "ps => ps.map(p => p.textContent)")

    pg.goto(base + "/")
    pg.wait_for_selector("#app .card")
    integracoes()
    confere(pg.eval_on_selector_all("#ia-conversa option", OPCOES) == ["Padrão do Home Assistant", "IA simulada (teste)"], "sem o CorrerIA ligado: só as do Home Assistant")
    pg.click("#correria [data-a=aj][data-k=correria]")
    pg.wait_for_function("() => document.querySelectorAll('#ia-conversa option').length === 4")
    dois = ["Claude pelo CorrerIA", "Gemini pelo CorrerIA"]
    confere(pg.eval_on_selector_all("#ia-conversa option", OPCOES)[2:] == dois, "Para conversar: o Claude e o Gemini pelo CorrerIA")
    confere(pg.eval_on_selector_all("#ia-fotos option", OPCOES)[2:] == dois, "Para ler fotos: também")
    confere(pg.eval_on_selector_all("#ia-pesquisa option", OPCOES) == ["Igual à de conversar", "IA simulada (teste)"], "Para pesquisar na internet: não")
    pg.select_option("#ia-conversa", "correria.claude")
    pg.wait_for_function("() => document.querySelector('#ia .status').textContent === 'Pronta. Usando Claude pelo CorrerIA.'")
    confere(S.ler()["ajustes"]["ia_conversa"] == "correria.claude", "a escolhida fica salva")
    pg.locator("#ia").screenshot(path=os.path.join(SHOTS, "central-escolhido.png"))
    # a Conversa pelo CorrerIA
    pg.click("#nav [data-v=agora]")
    pg.click("#app .chat-top")
    pg.wait_for_selector(".folha.conversa")
    pg.fill("#conv-texto", "O que a gente quer ver?")
    pg.click(".folha [data-a=conv-enviar]")
    pg.wait_for_function("() => document.querySelector('.folha .msgs').innerText.includes('Vocês querem ver')")
    confere(len(cr.pedidos) == 1 and cr.pedidos[0][1].get("X-App") == "odisseia" and cr.pedidos[0][2]["ia"] == "correria.claude", "a Conversa foi pelo CorrerIA")
    pg.screenshot(path=os.path.join(SHOTS, "central-conversa.png"))
    pg.go_back()
    pg.wait_for_selector(".folha", state="detached")
    # o Uso da IA: os tokens de verdade, o custo e a nota
    integracoes()
    pg.wait_for_selector("#uso-ia .uso-tiles")
    pg.click("#uso-ia summary")
    ult = pg.eval_on_selector("#uso-ia details li", "l => l.innerText.replace(/\\s+/g, ' ')")
    confere("Claude pelo CorrerIA" in ult and "2,0 mil tokens · US$ 0,0042" in ult and "≈" not in ult, f"o Uso da IA com os tokens e o custo ({ult})")
    confere("o limite de cada app, em Chaves para os apps" in pg.inner_text("#uso-ia"), "a nota de onde ficam o consumo e o limite")
    pg.locator("#uso-ia").screenshot(path=os.path.join(SHOTS, "central-uso.png"))
    # a chave saiu do CorrerIA
    os.remove(S.CENTRAL_ARQ)
    pg.click("#ia [data-a=ia-verificar]")
    pg.wait_for_function("t => document.querySelector('#ia .status:not(.manual)') && document.querySelector('#ia .status').textContent === t", arg=SAIU)
    confere(status() == [SAIU], "o porquê no alto do cartão")
    confere(pg.input_value("#ia-conversa") == "correria.claude", "nunca outra no lugar")
    cabe = pg.evaluate(CABE, "#ia-conversa")
    confere(cabe["texto"] == "Claude pelo CorrerIA" and cabe["largura"] <= cabe["livre"], f"390 px: só o nome, e ele cabe na caixa fechada ({cabe})")
    confere(pg.locator("#app .chat-top").count() == 0, "a Conversa sai do alto até escolher outra")
    confere(pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), "nada passa da largura")
    pg.locator("#ia").screenshot(path=os.path.join(SHOTS, "central-saiu.png"))
    nav.close()
cr.fechar()
confere(erros == [], f"nenhum erro na página {erros}")
sys.exit(1 if falhas else 0)
