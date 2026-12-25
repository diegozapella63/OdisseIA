"""0.87.0, no servidor: o Criar backup sozinho dos Dados (um por semana na pasta share, sem ninguém tocar, ligado de início) e a rota do
Novidades da versão, que o Sobre mostra. O TMDB de mentira; títulos inventados."""
import json
import os
import threading
import unittest
import zipfile
from datetime import datetime, timedelta
from unittest import mock

from tests import apoio
from tests.apoio import S, pedir


class TestBackupSozinho(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        apoio.fixar_hoje(self)
        self.base = apoio.Servidor.subir()
        S.guardar_chave(apoio.CHAVE)
        S.adicionar({"tipo": "filme", "tmdb": 101, "situacao": "quero"}, "person.ana")

    def antigo(self, nome, **ha):
        """Um backup que já estava na pasta, feito há tanto tempo."""
        os.makedirs(S.BACKUPS, exist_ok=True)
        arq = os.path.join(S.BACKUPS, nome)
        with open(arq, "wb") as f:
            f.write(b"PK")
        em = (datetime.now() - timedelta(**ha)).timestamp()
        os.utime(arq, (em, em))

    def nomes(self):
        return [b["nome"] for b in S.backups()]

    def test_um_por_semana(self):
        self.assertTrue(S.ler()["ajustes"]["backup_auto"], "ligado de início")
        self.assertTrue(S.falta_backup(), "nenhum backup: falta um")
        nome = S.backup_sozinho()
        self.assertEqual(self.nomes(), [nome])
        with zipfile.ZipFile(os.path.join(S.BACKUPS, nome)) as z:  # o mesmo arquivo do Criar backup
            self.assertEqual(json.loads(z.read("odisseia.json"))["titulos"][0]["nome"], "A Grande Viagem")
        self.assertEqual((S.backup_sozinho(), self.nomes()), ("", [nome]), "na mesma semana, nada")
        # o que a pessoa criou também conta; passada a semana, outro
        os.remove(os.path.join(S.BACKUPS, nome))
        self.antigo("odisseia-2026-11-01-100000.zip", days=6, hours=20)
        self.assertEqual(S.backup_sozinho(), "", "há 6 dias e pouco: não falta")
        self.antigo("odisseia-2026-11-01-100000.zip", days=7, minutes=5)
        self.assertTrue(S.backup_sozinho(), "há 7 dias: outro")
        self.assertEqual(len(self.nomes()), 2)

    def test_ficam_os_10_ultimos(self):
        for dia in range(1, 11):
            self.antigo(f"odisseia-2026-09-{dia:02d}-100000.zip", days=60 - dia)
        novo = S.backup_sozinho()
        self.assertEqual((len(self.nomes()), self.nomes()[0], self.nomes()[-1]), (10, novo, "odisseia-2026-09-02-100000.zip"), "sai o mais velho")
        os.utime(os.path.join(S.BACKUPS, novo), (1, 1))
        with mock.patch.object(S.os, "remove", side_effect=OSError("em uso")), mock.patch.object(S, "nome_zip", return_value="odisseia-2099-01-01-100000.zip"):
            S.backup_sozinho()
        self.assertEqual((len(self.nomes()), self.nomes()[0]), (11, "odisseia-2099-01-01-100000.zip"), "um que não sai não impede o novo")

    def test_quando_nao_cria(self):
        def nada(porque):
            self.assertEqual((S.backup_sozinho(), self.nomes()), ("", []), porque)
        S.mudar_ajustes({"backup_auto": False})
        nada("desligado")
        with mock.patch.object(S.threading, "Thread"):
            S.mudar_ajustes({"backup_auto": True})
        with mock.patch.object(S, "ler", return_value=S._NaoAbriu(S.R.limpar_dados({}))):
            nada("os dados que não abriram")
        with mock.patch.object(S, "ler", return_value=S.R.limpar_dados({})):
            nada("a casa vazia")
        with mock.patch.object(S.os, "access", return_value=False):
            nada("a pasta share só de leitura")
        with mock.patch.object(S.os, "makedirs", side_effect=OSError("sem a pasta")):
            nada("sem a pasta share")
        with mock.patch.object(S, "_gravar", side_effect=OSError("cheio")), mock.patch.object(S, "log") as log:
            nada("a pasta share cheia")
        self.assertIn(S.SEM_SHARE, str(log.call_args[0][1]), "o motivo no Registro")
        # um de cada vez: com o da pessoa no meio, o sozinho não começa outro
        feito, solta = threading.Event(), threading.Event()

        def da_pessoa():
            with S.BACKUP_TRAVA:
                feito.set()
                solta.wait(10)
        t = threading.Thread(target=da_pessoa)
        t.start()
        try:
            self.assertTrue(feito.wait(10))
            nada("outro backup no meio")
        finally:
            solta.set()
            t.join(10)
        self.assertTrue(S.backup_sozinho(), "e depois dele, sim")

    def test_nunca_enche_o_disco(self):
        """Com menos de 2 GB livres o sozinho espera e avisa no Registro; o botão continua valendo, e a aba Dados sabe."""
        with mock.patch.object(S, "espaco_livre", return_value=1_999_999_999), mock.patch.object(S, "log") as log:
            self.assertEqual((S.backup_sozinho(), self.nomes()), ("", []))
            self.assertEqual([c[0][0] for c in log.call_args_list], ["Backup sozinho: parado, há menos de 2 GB livres na pasta share."])
            self.assertIs(pedir(self.base, "GET", "/api/dados")[1]["sem_espaco"], True)
            st, r = pedir(self.base, "POST", "/api/dados/backup", {})
            self.assertEqual((st, self.nomes()), (200, [r["nome"]]), "o Criar backup, sim")
        for b in self.nomes():
            os.remove(os.path.join(S.BACKUPS, b))
        with mock.patch.object(S, "espaco_livre", return_value=2_000_000_000):
            self.assertIs(pedir(self.base, "GET", "/api/dados")[1]["sem_espaco"], False)
            self.assertTrue(S.backup_sozinho(), "com 2 GB, cria")
        os.remove(os.path.join(S.BACKUPS, self.nomes()[0]))
        with mock.patch.object(S, "espaco_livre", side_effect=OSError("sem resposta")):
            self.assertTrue(S.backup_sozinho(), "sem a resposta do disco, há espaço")
        with mock.patch.object(S.shutil, "disk_usage", return_value=mock.Mock(free=123)) as disco:
            self.assertEqual(apoio.ESPACO_LIVRE(), 123)
        disco.assert_called_once_with(S.BACKUPS)

    def test_ligar_ja_cria_e_a_chave_fica_guardada(self):
        corridas = []
        with mock.patch.object(S.threading, "Thread", lambda target, **k: mock.Mock(start=lambda: corridas.append(target))):
            S.mudar_ajustes({"backup_auto": False})
            self.assertFalse(S.ler()["ajustes"]["backup_auto"])
            S.mudar_ajustes({"cor": "azul"})
            self.assertEqual(corridas, [], "desligar e as outras opções não olham o backup")
            S.mudar_ajustes({"backup_auto": True})
        self.assertEqual(corridas, [S.backup_sozinho], "ligou, olha já se falta um")
        st, r = pedir(self.base, "POST", "/api/ajustes", {"backup_auto": "sim"})
        self.assertEqual(st, 400, "só ligado ou desligado")
        self.assertTrue(S.ler()["ajustes"]["backup_auto"])

    def test_o_laco_nao_para(self):
        class Parar(BaseException):
            pass
        with mock.patch.object(S.time, "sleep", side_effect=[None, None, Parar()]) as dorme, \
                mock.patch.object(S, "backup_sozinho", side_effect=[RuntimeError("falhou"), ""]) as b, mock.patch.object(S, "log") as log:
            with self.assertRaises(Parar):
                S.laco_backup()
        self.assertEqual((b.call_count, log.call_count), (2, 1), "o erro de uma volta não para o laço")
        self.assertEqual([c[0][0] for c in dorme.call_args_list], [60, 3600, 3600], "um minuto depois de abrir e, daí, de hora em hora")

    def test_pelo_correria(self):
        usa = lambda nome, a=None: S.usar_ferramenta({"nome": nome, "argumentos": a or {}, "pessoa": {"nome": "Ana"}, "cliente": "Claude"})["texto"]  # noqa: E731
        self.assertIs(json.loads(usa("opcoes"))["backup_sozinho"], True)
        self.assertEqual(usa("mudar_opcoes", {"backup_sozinho": False}), "Opções mudadas: backup sozinho desligado.")
        self.assertIs(json.loads(usa("opcoes"))["backup_sozinho"], False)
        self.assertFalse(S.ler()["ajustes"]["backup_auto"])


class TestNovidadesDaVersao(unittest.TestCase):
    def setUp(self):
        apoio.limpar()
        self.base = apoio.Servidor.subir()

    def test_a_rota(self):
        """A versão que está rodando primeiro e, no máximo, as cinco de antes, do CHANGELOG.md do app."""
        st, r = pedir(self.base, "GET", "/api/novidades/versao")
        self.assertEqual((st, r["versoes"][0]["versao"]), (200, S.VERSAO))
        self.assertTrue(1 < len(r["versoes"]) <= 6)
        for v in r["versoes"]:
            self.assertTrue(v["itens"] and all(isinstance(i, str) and i for i in v["itens"]), v["versao"])
        with open(os.path.join(apoio.RAIZ, "odisseia", "Dockerfile"), encoding="utf-8") as f:
            self.assertIn("COPY CHANGELOG.md /app/CHANGELOG.md", f.read(), "no app instalado, o arquivo vai junto")


if __name__ == "__main__":
    unittest.main()
