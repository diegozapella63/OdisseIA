"""OdisseIA 0.29.0, três padrões da família (o PADROES.md), conferidos no código da tela (sem navegador):

- «Toda busca igual» (o dono: "o buscar deve ser aquele com fundo mais cinza, isso vale para todos os apps"; "o padrão pode
  ser sempre procurar, não precisa ser procurar XXXXX"): dentro de todo campo de busca, só «Procurar» (o que ele acha, o
  oQue, vai no nome para o leitor de tela); a busca do Buscar e a do Adicionar com o visual do Procurar das Configurações.
- «Campo obrigatório» (o dono: "campos obrigatórios deve ter talvez uma borda diferente"; "o foco deve ir para o campo
  obrigatório quando rodado em desktop, no celular nunca ir para o campo automático"): o nome de uma categoria.
- O Tab não para no Abrir tudo e no Fechar tudo, no X da janela nem na lixeira de uma frase da Memória da IA.
"""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WWW = RAIZ / "odisseia" / "app" / "www"
APP = (WWW / "app.js").read_text(encoding="utf-8")
CSS = (WWW / "styles.css").read_text(encoding="utf-8")


def node(js):
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise AssertionError(r.stdout + r.stderr)
    return json.loads(r.stdout.strip().splitlines()[-1])


class Busca(unittest.TestCase):
    def test_so_procurar_dentro(self):
        buscas = re.findall(r'<input[^>]*type="search"[^>]*>', APP)
        self.assertGreaterEqual(len(buscas), 3)
        for b in buscas:
            with self.subTest(b=b[:70]):
                self.assertIn('placeholder="Procurar"', b)
                self.assertRegex(b, r'aria-label="(\$\{(procurarPor\([^)]*\)|ph)\}|Procurar categoria)"')  # 0.76.0: o da barra do lado
        self.assertNotIn('placeholder="${oQue', APP)

    @unittest.skipUnless(shutil.which("node"), "sem o Node")
    def test_o_nome_diz_o_que_acha(self):
        m = re.search(r"^  function oQue\(tipo\) \{.*?^  \}", APP, re.M | re.S)
        p = re.search(r"^  const procurarPor = .*$", APP, re.M)
        js = "let LIG = ['filme', 'serie', 'jogo']; const ligados = () => LIG;\n" + m.group(0) + "\n" + p.group(0) + """
const a = procurarPor(), b = procurarPor('jogo'); LIG = ['livro'];
console.log(JSON.stringify([a, b, procurarPor()]));
"""
        self.assertEqual(node(js), ["Procurar pelo nome do filme, da série ou do jogo", "Procurar pelo nome do jogo", "Procurar pelo nome do livro, autor ou ISBN"])

    def test_o_visual_do_procurar(self):
        busca = re.search(r"^\.busca \{([^}]*)\}", CSS, re.M).group(1)
        inp = re.search(r"^\.inp \{([^}]*)\}", CSS, re.M).group(1)
        for d in ("background: var(--bg)", "border: 1.5px solid var(--line-2)", "border-radius: var(--r-ctl)"):
            self.assertIn(d, busca)
            self.assertIn(d, inp, "o mesmo do .inp, o campo do Procurar das Configurações")
        self.assertIn(".busca:focus-within { border-color: var(--accent); }", CSS)


class Obrigatorio(unittest.TestCase):
    def test_o_nome_da_categoria(self):
        for i in ("cat-nome", "cat-nova-t"):
            m = re.search(r'<textarea[^>]*id="%s"[^>]*>' % i, APP)
            self.assertIn('aria-required="true"', m.group(0), i)
            self.assertIn("toast('Escreva o nome da categoria.'); recusar($('#%s')); return; }" % i, APP)
        self.assertIn('.inp[aria-required="true"] { border-color: color-mix(in srgb, var(--accent) 55%, var(--line-2)); }', CSS)
        self.assertIn('.inp[aria-invalid="true"], .inp[aria-invalid="true"]:focus { border-color: var(--danger); }', CSS)

    @unittest.skipUnless(shutil.which("node"), "sem o Node")
    def test_recusar_o_foco_so_no_computador(self):
        m = re.search(r"^  function recusar\(.*?^  \}", APP, re.M | re.S)
        js = m.group(0) + """
const campo = (top, bottom) => { const feito = [], attrs = {}, ouv = {}; return { feito, attrs, ouv, setAttribute: (k, v) => (attrs[k] = v), removeAttribute: (k) => delete attrs[k], addEventListener: (n, f) => (ouv[n] = f), focus: (o) => feito.push(['foco', o]), scrollIntoView: (o) => feito.push(['rolou', o]), getBoundingClientRect: () => ({ top, bottom }) }; };
const win = (fino) => ({ innerHeight: 800, matchMedia: (q) => ({ matches: q === '(hover: hover) and (pointer: fine)' && fino }) });
const pc = campo(100, 150), cel = campo(100, 150), fora = campo(900, 950);
const r = [recusar(pc, win(true)), recusar(cel, win(false)), recusar(fora, win(false))];
const antes = pc.attrs['aria-invalid']; pc.ouv.input();
console.log(JSON.stringify({ r, pc: pc.feito, cel: cel.feito, fora: fora.feito, antes, depois: pc.attrs['aria-invalid'] || null }));
"""
        o = node(js)
        self.assertEqual(o["r"], ["foco", "", "rolou"])
        self.assertEqual(o["pc"], [["foco", {"preventScroll": True}], ["rolou", {"block": "center"}]])
        self.assertEqual(o["cel"], [], "no celular, à vista: nem o foco")
        self.assertEqual(o["fora"], [["rolou", {"block": "center"}]])
        self.assertEqual((o["antes"], o["depois"]), ("true", None), "escrever tira o vermelho")


class Tab(unittest.TestCase):
    def test_fora_do_tab(self):
        self.assertIn('<button class="fechar" data-a="fechar" tabindex="-1" aria-label="Fechar">', APP)
        self.assertIn('<button class="icbtn" data-a="mem-del" data-v="${esc(x.id)}" tabindex="-1" aria-label="Apagar">', APP)

    @unittest.skipUnless(shutil.which("node"), "sem o Node")
    def test_o_abrir_tudo_e_o_fechar_tudo(self):
        js = "const vm = require('vm'); const ctx = { window: { requestAnimationFrame: (f) => f() } };\n"
        js += "vm.runInNewContext(require('fs').readFileSync(%s, 'utf8'), ctx);\n" % json.dumps(str(WWW / "dobrartudo.js"))
        js += """const attrs = {};
const b = { classList: { contains: () => false }, hidden: true, title: '', innerHTML: '', getAttribute: (k) => (k in attrs ? attrs[k] : null), setAttribute: (k, v) => (attrs[k] = String(v)), hasAttribute: (k) => k in attrs };
const h = { getAttribute: () => 'true', hasAttribute: () => true, getClientRects: () => [1] };
ctx.window.dobrarTudo.rotular({ querySelectorAll: (sel) => (sel === '.dobrar-tudo' ? [b] : [h, h]) });
console.log(JSON.stringify({ tab: attrs.tabindex }));
"""
        self.assertEqual(node(js), {"tab": "-1"})


if __name__ == "__main__":
    unittest.main()
