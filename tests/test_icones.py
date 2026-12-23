"""O mesmo ícone para a mesma coisa (o PADROES.md, com a tabela): cada papel da tela com o desenho combinado para os 8 apps,
e nenhum ícone usado na tela sem o desenho dele (sairia um quadrado vazio)."""
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(RAIZ, "odisseia", "app", "www", "app.js"), encoding="utf-8") as f:
    JS = f.read()
IC = JS[JS.index("const IC = {"):]
IC = IC[:IC.index("\n  };")]
DESENHO = dict(re.findall(r"""(?<![\w-])'?([\w-]+)'?: '(<[^']*)'""", IC))

# o começo do desenho de cada um: o bastante para saber que é ele
PADRAO = {"relatorio": '<rect width="8" height="4" x="8" y="2"', "chart": '<path d="M3 3v16a2', "blocks": '<path d="M10 22V7',
          "archive": '<rect width="20" height="5" x="2" y="3"', "archive-restore": '<rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h2"',
          "sparkles": '<path d="M11.017 2.814', "chat": '<path d="M2.992 16.342', "sliders": '<path d="M10 5H3"', "activity": '<path d="M22 12h-2.48',
          "baixar": '<path d="M12 15V3"', "subir": '<path d="M12 3v12"'}
PAPEIS = [("'Relatório': 'relatorio'", 1), ("'Gráficos': 'chart'", 1), ("'Configurações': 'ajustes'", 1),
          ("['integracoes', 'Integrações', 'blocks']", 1), ("['dados', 'Dados', 'archive']", 1), ("['aparencia', 'Aparência', 'palette']", 1),
          ("${ic('archive-restore', 'ic-s')}Ver backups", 2), ("${ic('archive-restore', 'ic-s')}Ver versões", 2),
          ("${ic('sparkles', 'ic-s')}Usar IA", 1), ("card('memoria-ia', 'sparkles', 'Memória da IA'", 1),
          ("card('sensores', 'activity', 'Sensores no Home Assistant'", 1)]


class Icones(unittest.TestCase):
    def test_o_desenho_combinado(self):
        for nome, ini in PADRAO.items():
            self.assertTrue(DESENHO.get(nome, "").startswith(ini), nome)

    def test_cada_papel_com_o_seu(self):
        for trecho, n in PAPEIS:
            self.assertEqual(JS.count(trecho), n, trecho)

    def test_todo_icone_usado_tem_desenho(self):
        usados = set(re.findall(r"\b(?:ic|mini)\('([\w-]+)'", JS)) | set(re.findall(r"\bcard\('[\w-]+', '([\w-]+)'", JS))
        self.assertGreater(len(usados), 40)
        self.assertEqual(sorted(usados - set(DESENHO)), [])


if __name__ == "__main__":
    unittest.main()
