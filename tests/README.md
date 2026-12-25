# Testes

- `tests/run.sh`: todos (servidor e tela). A tela precisa do playwright: `pip install playwright && python -m playwright install chromium`.
- `tests/run.sh --cobertura`: a cobertura de linhas do servidor (`odisseia/app/*.py`), que fica acima de 95%.
- `tests/e2e/run.sh` (ou `tests/e2e/run.sh central_e2e`): os visuais de ponta a ponta (0.59.0), que conferem e gravam
  capturas numa pasta nova (mktemp); ela sai no fim quando tudo passa e fica, com o caminho, quando algo falha.
- `python3 tools/cobertura_tela.py` (`--linhas`, `--funcoes`): a cobertura da tela (`odisseia/app/www/app.js`) nos testes que
  a desenham no Chromium (`tests/test_tela*.py`): as linhas, os caminhos e as funções. Quem mede é o `tests/cobertura_tela.py`
  (o mesmo nos apps em Python da família): com `COBERTURA_TELA=<pasta>`, cada página liga a cobertura do V8 pelo CDP e grava
  na pasta ao fechar; os caminhos são os blocos do V8, como o c8 e o `node --test` contam. No GitHub, o passo dos testes já
  mede (`COBERTURA_TELA`) e o `--juntar` só junta.

Os testes não deixam lixo na pasta temporária: o `apoio.py` põe tudo o que o `tempfile` cria (a pasta do app, as dos
testes, os perfis do Chromium do Playwright e o que os processos filhos criam) numa pasta só do processo (`RAIZ_TEMP`,
`odisseia-testes-…`), apagada no fim, também quando um teste falha; o `tests/run.sh` ainda roda numa pasta da rodada
(mktemp), apagada no fim (também com Ctrl+C).

| Arquivo | O que confere |
|---|---|
| `apoio.py` | o TMDB de mentira (títulos e capas inventados) e o servidor numa porta livre |
| `test_regras.py` | limpar, achar, criar, mudar, o próximo episódio e a série que acaba |
| `test_tmdb.py` | a chave nas duas formas, a busca, os detalhes, onde assistir no Brasil, as capas e os erros |
| `test_servidor.py` | as rotas: a chave, adicionar, mudar, as capas, os Dados, o laço, o CorrerIA |
| `test_tela.py` | a tela no Chromium: adicionar, marcar, o Voltar, Buscar, Vistos, Configurações, Sobre, 320 px e o computador |
| `test_tela_mais.py` | a tela no que o `test_tela.py` não passa: as chaves do TMDB e do IGDB, os Dados (backup, restaurar, importar, começar do zero), a janela de um título (situação, quem, apagar), as perguntas prontas, a Memória da IA, o tema e as respostas que falham |
| `test_central_ia.py` | o Claude e o Gemini pelo CorrerIA (0.59.0), contra um CorrerIA de mentira em 127.0.0.1: o `central_ia.py`, as caixas, a Conversa e as fotos pela central, a escolhida que saiu, a de pesquisar, o Uso da IA e o caminho único |
| `test_tela_central.py` | o mesmo na tela: as caixas com e sem o CorrerIA, a escolhida que saiu (só o nome, que cabe a 390 px) e o Uso da IA |
| `e2e/central_e2e.py` | de ponta a ponta a 390 px: ligar o CorrerIA, escolher o Claude, a Conversa por ele, o Uso da IA e a chave que sai |
| `test_pessoas_cor.py` | o `pessoas_cor.py` (o mesmo nos outros apps): o `pessoas` da CronologIA, lido de novo quando o arquivo muda, e a pessoa achada pelo nome |
| `test_tela_pessoas_cor.py` | a cor das pessoas na tela (0.70.0): a bolinha na da CronologIA (o arquivo de mentira) ou na da ordem; o botão com o pontinho e o fundo marcado na cor (ou neutro, sem cor lá) em Quem, Quem recebe, Alterar e no filtro; a régua; o tema igual; 390 e 1280 px |
| `test_versao.py` | a versão do config.yaml e a seção do CHANGELOG |
| `test_adicionar_correria.py` | o Adicionar do CorrerIA no servidor: o `tela` (o X-Ingress-Path) e os `novos` no correria.json |
| `test_tela_adicionar_correria.py` | o Adicionar do CorrerIA na tela: o `?novo=<tipo>&janela=1` num quadro (os avisos, a ordem fechar, nenhuma entrada no histórico) e o `/novo/<tipo>` |
| `pe.py` | o pé das janelas, medido no Chromium (igual nos 8 apps, `tools/iguais.py`) |
| `test_tela_pe.py` | o pé de cada janela com botões (a lista `janelas()`: uma nova entra nela), o aviso que nunca cobre os botões e a tela baixa |
| `test_novidades.py` | as novidades da versão: o que sai do CHANGELOG.md (igual nos apps em Python) |
| `test_backup_sozinho.py` | o Criar backup sozinho (um por semana, quando não cria, o disco quase cheio, o laço, as opções do CorrerIA) e a rota das novidades da versão |
| `test_tela_versao.py` | o Novidades da versão, no Sobre, e o Criar backup sozinho, nos Dados |
