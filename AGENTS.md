# Instruções para quem for mexer neste repositório (pessoas ou IAs)

> Leia também o `PADROES.md`: os padrões da família, iguais em todos os apps. Este arquivo diz o que é só deste app e como cada padrão é feito aqui.

OdisseIA é um app (add-on) do Home Assistant para os filmes, as séries e os jogos da casa: o que cada pessoa quer ver (ou
jogar) e já viu (ou jogou), o episódio em que parou, a categoria, os episódios e os jogos que vão sair e onde assistir no
Brasil. Os filmes e as séries vêm do TMDB (com a chave grátis de cada casa; onde assistir é da JustWatch, pelo TMDB); os
jogos, do IGDB (com o Client ID e o Client Secret de um app grátis da casa no Twitch Developers). Faz parte de uma família de
apps do mesmo dono, que conversam entre si pelo Home Assistant:

| App | Repositório | O que é |
|---|---|---|
| OdisseIA | `diegozapella63/OdisseIA` (este) | filmes e séries da casa |
| CronologIA | `diegozapella63/cronologia-ha` | calendário, rotinas, remédios, placar |
| ResolvIA | `diegozapella63/resolvia-ha` | listas de tarefas, pontos, repetição |
| InventarIA | `diegozapella63/inventario-ha` | inventário da casa |
| GerencIA | `diegozapella63/gerencia-ha` | finanças (sabe quais assinaturas a casa paga) |
| EconomIA | `diegozapella63/economia-ha` | lista de compras e preços |
| MemorIA | `diegozapella63/memoria-ha` | cadernos de anotação |
| CorrerIA | `diegozapella63/CorrerIA-ha` | o WhatsApp, o Claude e o Gemini: usa as ferramentas daqui |

O Home Assistant instala direto do GitHub (`repository.yaml` + `odisseia/config.yaml`), a partir da branch `main`: o que
está em `main` é o que os usuários recebem. No `config.yaml`, `panel_admin: false`: a lista é da casa toda.

## Estrutura

```
odisseia/config.yaml          versão (o único lugar onde ela é escrita) e opções do app
odisseia/CHANGELOG.md         o que mudou em cada versão (o HA mostra ao atualizar; começa com "# Mudanças")
odisseia/DOCS.md              manual do usuário (aba Documentação no HA)
odisseia/app/server.py        servidor HTTP (Python, só biblioteca padrão): dados, capas, TMDB, Dados, CorrerIA
odisseia/app/regras.py        as regras dos títulos (limpar, achar, criar, mudar, próximo episódio): as mesmas da tela e do CorrerIA
odisseia/app/tmdb.py          o TMDB: busca, detalhes em pt-BR, onde assistir no Brasil (JustWatch), capas; a chave v3 ou o token v4
odisseia/app/igdb.py          o IGDB: o acesso pela Twitch (na memória), a busca (com as coleções), as listas (a popularidade do
                              IGDB), as coleções, os detalhes e as capas; consultas em Apicalypse (POST)
odisseia/app/livros.py        a Open Library (os livros, sem conta): a busca pelo nome, pelo autor ou pelo ISBN, os detalhes e as capas
odisseia/app/ferramentas.py   as ferramentas do CorrerIA (resumo, buscar, ver, adicionar, marcar, proximo_episodio, apagar)
odisseia/app/ia.py            a Conversa: a IA do Home Assistant com as ferramentas daqui (lê na hora, muda depois do Sim)
odisseia/app/fala.py          o Falar: a fala para texto do Home Assistant (o arquivo do CorrerIA)
odisseia/app/uso.py           o Uso da IA (o do CorrerIA); memoria_ia.py: a Memória da IA de todos os apps (a dos outros apps em Python)
odisseia/app/www/             a tela: index.html, app.js (JavaScript puro, sem build), styles.css, fontes; selectsheet.js,
                              hatema.js e textareas.js são os dos outros apps (tools/iguais.py)
tests/                        testes (unittest; a tela com playwright); tests/apoio.py tem o TMDB e o IGDB de mentira (inventados)
dev/rodar.py                  o app no computador com o TMDB de mentira
tools/cobertura.py            a cobertura de linhas do servidor (fica acima de 95%)
tools/fazer_logo.py           desenha odisseia/icon.png e odisseia/logo.png
tools/prints_readme.py        refaz as capturas do README (docs/*.png) com a casa do dev/rodar.py (o TMDB e o IGDB de mentira)
tools/iguais.py               os arquivos iguais aos dos outros apps (o PADROES.md, as caixas de seleção, o fala.py, o uso.py…)
```

Os dados ficam em `/data/odisseia.json` (`{versao, rev, titulos, categorias, ajustes}`; cada gravação soma 1 em `rev`, e a
tela confere `/api/rev` a cada 20 s), as capas em `/data/capas/<id>.jpg`, a chave do TMDB e a conta do IGDB em
`/data/segredos.json` (600; nunca voltam para a tela, só o fim `••••abcd`), as versões automáticas em `/data/versoes` (as 5 últimas: uma por dia e antes de
importar, restaurar ou apagar tudo) e os backups em `share/odisseia/backups` (os 10 últimos). Um título:
`{id: t + 8 hex, tipo: filme|serie|jogo, tmdb, nome, original, ano, capa, capa_tmdb, sinopse, generos, situacao:
quero|visto, quem: [person.*], categoria (c + 6 hex ou ""), notas, visto_em, tmdb_em, onde: {assinatura, gratis, alugar,
comprar, link}}`, no filme `colecao: {id, nome, capa}` e, na série, `temporadas: [{n, episodios}]` (sem a 0, dos especiais), `temp`/`ep` (o último visto; 0/0
nenhum), `proximo` e `ultimo` (`{data, temp, ep, nome}`) e `fim`; no jogo, sem `onde`, `capa_tmdb` e `tmdb_em`, com
`igdb`, `capa_igdb`, `igdb_em`, `data`, `plataformas`, `link` e `colecao`. O laço do servidor (`uma_volta`) atualiza as
séries em Quero ver e os jogos que vão sair uma vez por dia e o resto uma vez por semana.

## Rodar no computador

```
python3 dev/rodar.py          # http://127.0.0.1:8099, com o TMDB de mentira e Ana e Beto
python3 dev/rodar.py --vazio  # sem títulos
```

À mão: `ODISSEIA_DEV=1 ODISSEIA_DATA=/tmp/o/data ODISSEIA_SHARE=/tmp/o/share python3 odisseia/app/server.py` (o TMDB de
verdade, com a sua chave em Configurações). `ODISSEIA_TMDB` e `ODISSEIA_TMDB_IMG` trocam o TMDB, `ODISSEIA_PORTA` a porta,
`ODISSEIA_URL_INTERNA` o endereço que o CorrerIA usa e `ODISSEIA_HA_API` o Home Assistant.

## Checklist de toda mudança

1. `git pull --rebase` antes de começar.
2. Implementar. Servidor: só biblioteca padrão do Python. Tela: `odisseia/app/www/app.js` (um IIFE; ações por `data-a`
   em `ACOES`; janelas por `abrirFolha`/`fecharFolha`). Uma regra nova dos títulos vai no `regras.py` (a tela e o CorrerIA
   usam a mesma). Toda mudança pensada também para a IA e o CorrerIA (as ferramentas do `ferramentas.py`).
3. Testar: `tests/run.sh` (servidor e tela) e `tests/run.sh --cobertura` (acima de 95% das linhas). Toda mudança ou bug
   corrigido vem com o teste dele.
4. Subir a versão só em `odisseia/config.yaml` (`version:`); o servidor lê de lá e o `tests/test_versao.py` confere o
   CHANGELOG. Correção = patch (0.1.0 → 0.1.1); novidade = minor (0.1.x → 0.2.0).
5. `odisseia/CHANGELOG.md`: nova seção no topo, em português, do ponto de vista de quem usa.
6. `odisseia/DOCS.md` quando muda o comportamento ou aparece algo novo.
7. Commit em `main` com mensagem em português ("OdisseIA 0.2.0: ..."), `git pull --rebase` e push. O GitHub roda os
   testes a cada push (aba Actions).

## Arquivos iguais em todos os apps

A lista fica em `tools/iguais.py` e as regras, em **Arquivos iguais** e **Os apps conversam** do `PADROES.md`.

## Como os apps conversam

- **CorrerIA → OdisseIA** (o contrato de todos os apps da família; ver o AGENTS.md do CorrerIA): com **Mais ›
  Configurações › Integrações › CorrerIA** ligado (`ajustes.correria`, desligado de início), este app grava
  `share/odisseia/correria.json` (`app: odisseia`, `nome`, `assunto`, `versao`, `url`, `ip_url`, `chave`, `ferramentas`,
  `gravado_em`; 600; a chave em `/data/correria.key`) e responde, só com `Authorization: Bearer <chave>`, em
  `GET /api/integracao/ferramentas` → `{versao, instrucoes, ferramentas}` e `POST {nome, argumentos, pessoa, cliente}` →
  `{texto}` (400 `{erro}` com o que vale; 404 ferramenta desconhecida). O `adicionar` procura no TMDB pelo nome
  (`ferramentas.melhor`: o tipo e o ano mandam, depois o nome igual).
- O TMDB pede o crédito: o Sobre e Integrações dizem que os dados vêm do TMDB e que o app não é endossado por ele; onde
  assistir diz "Dados da JustWatch" (obrigatório no TMDB).

## Como o dono gosta (interface)

- Tudo em português do Brasil, sem palavras em inglês na tela. **Menos é mais**: textos curtos, sem avisos repetidos.
- Celular primeiro (390 px; nada passa da largura em 320 px); com 1000 px ou mais, a barra lateral (`#lado`) no lugar da de
  baixo e as janelas no meio. Tema claro e escuro.
- A barra de baixo: **Agora**, **Buscar**, o **+** (Adicionar, só o ícone), **Concluídos** e **Mais**.
- **Inativos no fim, recolhidos**: os **Abandonados (n)** no fim do Buscar, recolhidos (abrem num toque).
- **Caixas de seleção no visual do app** (`selectsheet.js`): a temporada e o episódio são `<select class="inp select">`.
- Dados de exemplo e de testes sempre inventados (Ana, Beto, títulos inventados): nunca a lista real do dono.

**Padrão da família**: as regras de todos os apps estão no `PADROES.md` (igual nos 8 repositórios; leia antes de mexer). Como cada uma é feita aqui:
- Ícones: `cab()` e `card()` (o cabeçalho com o ícone), `lbl()` (o ícone pequeno antes do título de cada campo) e `ICONE_TELA`; o `padrao()` do `tests/test_tela.py` confere os cartões e os botões.
- Contrair e expandir: o `cab()` com `data-dobra` e `odisseia-fechadas` no localStorage.

0.2.0 (o dono: "adicionar uma série inteira como vista"; "uma série inteira de filmes"; "os mais vistos, os mais bem avaliados... listas prontas onde eu clico e marco como visto"; "pensa num processo bem legal para ficar bonito e prático"; "Vistos? e se for jogos?"; "nas opções poder dizer o que quer controlar"):
- O Adicionar (`folhaAdicionar`) abre nas listas prontas (`tmdb.LISTAS`, `TMDB.lista`, `GET /api/lista?nome&tipo&pagina` → `{resultados, mais}`; `zip_longest` intercala filmes e séries) e mostra as capas em grade (`cartaz`/`grade`, `.cartazes`): na capa, **Quero ver** (`cz-quero`) e **Já vi** (`cz-visto`; fora o que ainda não saiu, pela `data`); `cz-abrir` abre o título por cima (`abrirFolha(f, true)`). Sem o foco no campo ao abrir.
- As janelas em pilha (`S.folhas`, o estado do histórico `{folha: profundidade}`): uma aberta de dentro de outra volta para ela no Voltar; `.folha.fixa` não sobe de novo quando a mesma janela é pintada outra vez.
- Coleções de filmes: `TMDB.colecoes` (na busca, até 2 na frente, `tipo: colecao`), `TMDB.colecao`, `colecao` do filme (`belongs_to_collection`), `GET /api/colecao?id` e `POST /api/titulo {acao: adicionar_colecao, colecao, situacao: quero|visto}` (`server.adicionar_colecao`: Visto só os que já saíram e marca os que estavam; Quero ver não mexe nos que estavam).
- **Histórico** (`telaHistorico`, `odisseia-historico`): uma aba por tipo ligado.
- **O que controlar** (`ajustes.tipos`, `R.tipos_ligados`, `R.conferir_tipo`): o tipo desligado sai do `/api/estado`, da busca e das listas (`tipo_de_busca`, `so_ligados`) e do que as ferramentas veem (e volta inteiro ao gravar); pelo menos um fica ligado.
- Ferramentas novas: `lista_pronta` e `adicionar_colecao` (`texto_lista`, `texto_colecao`).

0.3.0 (o dono: "pode tirar a opção de vendo, só vou controlar visto e quero ver"; "tirar a opção de nota e colocar um campo de categoria... configurável"; "Quem ter opção para todos"; "uma opção direta nessa tela para eu clicar e abrir a coleção"; "o + também deve aparecer coleções"; "a parte de filtros deixa no mesmo padrão dos outros apps"):
- `R.SITUACOES` só `quero` e `visto` (o `limpar_titulo` passa o resto para quero); `R.em_andamento` (série em quero com episódio) é o **Continuar vendo** do Agora e as séries em andamento do `resumo`.
- Categorias: `d["categorias"] = {filme: [{id, nome}], serie: [...]}` (até 40; `R.mudar_categorias`, `POST /api/categorias {acao: nova|renomear|apagar}`), `t.categoria`, `R.achar_categoria` (pelo nome, nas ferramentas), `R.nome_categoria`; a tela em **Mais › Categorias** (`telaCategorias`, `textarea.umalinha`: o Enter salva). A nota saiu (e o argumento `nota` das ferramentas).
- Quem: **Todos** (`quem-todos`); nas ferramentas, «todos» (`ids_de`).
- A coleção de cada filme nas listas e na busca (`com_colecao`: os detalhes em `DETALHES`, 12 horas, 8 de cada vez com `ThreadPoolExecutor`); a lista pronta **Coleções** (`lista_colecoes`: as coleções dos filmes populares e mais bem avaliados, até a página 5); na capa: `cz-colecao` (abre) e `cz-col-todos` (Já vi todos / Quero ver todos, pelo `adicionar_colecao`).
- Buscar no padrão dos outros apps: `.sbar`, `.filtros-h` (`odisseia-filtros` no aparelho) e `.sfiltros` (as caixas `#f-tipo`, `#f-sit`, `#f-cat`, `#f-quem`).

0.4.0 (o dono: "cadê os jogos?"; "colocar cor, fazer no mesmo padrão dos outros apps"; "não precisa ser histórico essa aba, pode ser aqui o que está salvo como visto, e daí permitir visualizar modo lista menor, ter opção de alteração em massa de categorias"; "e também o quem"; "o nome ali, D ou T, deixar no final, na direita, na mesma linha de cima"; "filtro por categoria aqui"; "a seleção de categorias nas opções de adicionar e alterar deve ser igual a outros apps"; "de onde vêm os dados não faz sentido ficar no sobre"):
- Jogos: `tipo: jogo` (`R.TIPOS`, `R.PLURAIS`), `igdb` (o número), `capa_igdb` (o image_id), `igdb_em`, `data` (o lançamento), `plataformas`, `link` e `colecao: {id, nome, capa}`; sem `onde`, `tmdb`, `capa_tmdb` nem `tmdb_em`. `R.fonte(tipo)` ("igdb" ou "tmdb"), `R.de_fonte` (o `de_tmdb` de antes), `R.nome_sit` (`SIT_JOGO`: Quero jogar e Jogado; o valor gravado é o mesmo, quero e visto). A conta em `segredos.json` (`igdb_id`, `igdb_segredo`; `POST /api/igdb {cliente, segredo}`, testada antes de guardar; `estado.igdb`). `ODISSEIA_IGDB`, `ODISSEIA_TWITCH` e `ODISSEIA_IGDB_IMG` trocam os endereços (os testes). Os tipos dos jogos (`game_type`, o `category` de antes): `NA_BUSCA`, `NAS_LISTAS` e `NA_COLECAO`.
- Tudo mistura as fontes: `fontes(tipo)` (sem tipo, as dos ligados com a conta posta) e `juntar(chamadas)` (as coleções na frente, depois um de cada fonte; uma que falha fica de fora se outra deu certo), no `buscar` e no `lista_pronta`; `lista_colecoes_jogos`; as capas da busca em `/api/img/t_cover_big/<image_id>.jpg`; `colecao(n, tipo)` e `adicionar_colecao` com `tipo` (as coleções devolvem `itens`, não mais `filmes`); `uma_volta` (o laço) para a fonte que ficou sem a conta ou sem internet.
- Vistos (`telaVistos`, `#/vistos` no lugar do Histórico, `odisseia-vistos` e `odisseia-vistos-cat` no aparelho): o mais recente primeiro, o filtro `.filtro-cat`. `listaSel` (Vistos e Buscar): `.ssum` com `.modo` (Capas ou Lista, `odisseia-modo`; a Lista é `linhaTit(..., {curta})`) e o Selecionar (`S.sel`, um tipo só, `{sel: 1}` no histórico, o Voltar sai; segurar o dedo, `contextmenu`, começa); o `.selbar` abre `folhaLote` (Categoria e Quem, cada um com Manter) → `POST /api/titulo {acao: lote, itens: [{id, campos}]}` (`R.lote`, tudo ou nada) e o `toast(..., {rotulo: 'Desfazer', fazer})`.
- Categorias com cor (`cor`, uma das 12 da paleta, `R.CORES`; sem cor, `R.cor_livre`; `{acao: editar, id, nome?, cor?}`): `telaCategorias` (as linhas com o ícone na cor, como no MemorIA) e `folhaCategoria` (o nome e as cores); no título e no Alterar, `pickCat` (`.escolha.cor` com a `.dot`, escolhida no fundo da cor dela) e a **Nova** ali mesmo (`S.novaCat`); na linha, `.t-l1` (o nome e quem) e `tagCat` (`.cat-tag`).
- O crédito do TMDB foi do Sobre para o cartão dele, em Integrações; o cabeçalho das telas e o `.voltar` como os do GerencIA.
- Ferramenta `marcar_varios` (`R.lote`); `adicionar`, `lista_pronta` e `adicionar_colecao` com `tipo: jogo`.

0.5.0 (o dono: "vistos fica estranho para jogos"; "colocar a categoria em cada linha ali"; "ter opção de agrupar por categoria do filme, e pelo gênero"; "antes do já vi todos, as opções de categorias para selecionar a categoria de todos ou individual"; "e falta de opções de retrair, igual os outros apps"; "só deve habilitar o filtro de categorias se eu selecionar só filmes, séries ou jogos"):
- A aba **Concluídos** (a rota continua `vistos`). `tagCatToque` (`.cat-tag.toque`, `.vazia`: + Categoria; um `span` com `data-a="cat-rapida"` dentro do botão da linha) abre `folhaCatTitulo` (o `campoCategoria`, o mesmo do título; escolhida, fecha); as linhas do `listaSel` têm `catToque`.
- **Agrupar por** (`.agrupar`, `odisseia-agrupar`: '', categoria, genero; `grupos(ts, ag)`; `.grupo`/`.grupo-h`, os fechados em `odisseia-grupos`).
- Buscar: a categoria só com um tipo (`catDaBusca`; com todos os tipos, a caixa `#f-cat` fica `disabled`; mudar o tipo limpa a categoria).
- Coleção: `S.colCat` (Manter ou uma categoria, `col-cat`) → `adicionar_colecao {categoria}` (vale para tudo o que entra; `res.categoria` é o nome); a etiqueta de cada capa que já está na lista. A ferramenta `adicionar_colecao` aceita `categoria`.
- Os campos das janelas fecham pelo título (`pintarJanela`: `.dobra-campo`, `data-campo` com o título, `odisseia-campos`; `.campo.fechado`).

0.6.0 (o dono, à lista do que a IA não fazia: "todas"): a ferramenta `categoria` (`acao`: nova, renomear com `novo_nome`, apagar; `tipo` e `nome`), pelo `R.mudar_categorias` da tela; um tipo desligado é erro. Teste: `TestNovidades060`.

0.7.0 (o dono: "no topo das telas opções de chat e de falar igual os outros apps"; "toda a sorte de IA deve estar no OdisseIA"): a IA.
- Servidor: `ia.py` (o `Agente`, com o modelo do CorrerIA: as ferramentas do `ferramentas.py` mais `pesquisar` e `lembrar`; as leituras rodam na hora, até 4 rodadas, e as mudanças viram o `pendente` que espera o Sim; `validar` confere os argumentos antes, e as guardas tiram o «já fiz» e o «Toque em Sim» escritos pela IA e o apagar que veio de uma foto ou pesquisa; `simulado` no computador e nos testes), `fala.py` (o do CorrerIA), `uso.py` (o do CorrerIA) e `memoria_ia.py` (o dos outros apps em Python). No `server.py`: `ia_chamar` (o `ai_task.generate_data` com a Memória da IA na frente e o `IA_SO_MATERIAL` no fim; a foto como anexo pela pasta media, `IA_TMP_REL`; o Uso da IA), `ia_ent` (a IA de cada uso: `ajustes.ia_conversa`, `ia_fotos`, `ia_pesquisa`; `R.IA_RE`), `ia_info` (`GET /api/ia`), `conversar`/`confirmar`/`nova_conversa` (`/data/conversa.json`, a da casa, as últimas 60; `POST /api/conversa`, `/api/conversa/sim {sim}`, `/api/conversa/nova`), `usar_na_conversa` (o `usar_ferramenta` com `cliente: OdisseIA`, que não conta como uso do CorrerIA: `de_fora`), `POST /api/fala` (PCM de 16 kHz), `GET /api/uso` e `GET`/`POST /api/memoria-ia`. `ajustes.ia` começa ligado; `IA_MOCK` (`ODISSEIA_IA_MOCK` ou o computador sem o Home Assistant). O `config.yaml` mapeia a pasta media.
- Tela: `barraTopo()` no `topo()` de toda tela (a marca, o olá, `.chat-top` e `.mic-top`, só com `iaOn()`/`falaOn()`); a janela `conversa` (`folhaConversa`, `.folha.conversa`: as perguntas prontas `IDEIAS`, as mensagens com `md()`, o Sim e o Não, Nova conversa, `.conv-pe` com Escolher fotos, `lerFoto`/`encolher`, e o Falar ou o Enviar; no celular, o Enter é uma linha nova); o Falar (`Gravador`, `falarConversa`, `pararFala`); Integrações: `cardIA` (com o `.sub-box`), `cardMemoria`, `cardFalar` e `cardUso`. Testes: `tests/test_ia.py`, `tests/test_fala.py`, `tests/test_memoria_ia.py` e `test_a_ia_conversa_falar_e_integracoes` no `tests/test_tela.py`.

0.8.0 (o dono: "esse adicionar com essas opçõezinhas de retrair tem que mostrar o que foi selecionado do ladinho, quando eu retraio"; vale em todos os apps): no `pintarJanela`, cada `.dobra-campo` leva a `.fl-val` com o escolhido (`valorCampo`: os botões marcados, senão a caixa de seleção, senão o texto), que só aparece com o campo fechado. O `corpo()` lê e joga fora um pedido grande demais (até 4 vezes o limite) antes do 400: no GitHub, o `test_o_que_sobra` recebia um «Broken pipe». Teste: `test_categoria_na_linha_agrupar_e_campos` (o Quem fechado) no `tests/test_tela.py`.

0.9.0 (o dono: "cadê a opção para alterar o falar igual os outros apps?"; "no OdisseIA criar também sensores do Home Assistant"): `ajustes.fala` (`R.STT_RE`, `stt.…` ou vazio = automático): `fala.py` com `todos(formato)` (a lista dos motores que aceitam o áudio, o automático primeiro; guardada 5 minutos), `motor(formato, escolha)`, `status(formato, escolha)` (`opcoes`, `automatico`, `escolha_sumiu`) e `texto(..., escolha)`; o `ia_info` leva `fala_escolha`; na tela, `#fala-motor` (`data-aj-sel="fala"`: depois de gravar, o `carregarIA()`). Sensores: `ajustes.sensores` (desligado de início), `SENSORES`, `estados_sensores(d, hoje)` (pelos tipos ligados), `publicar_sensores(forcar)` (o `POST /api/states/<sensor>`, só o que mudou ou a cada 15 minutos, pelo `laco_sensores`), `remover_sensores()` (desligar), `sensores_depois(d)` (no `salvar`, em segundo plano); na tela, `cardSensores()` no fim de Integrações (fora do Usar IA). O `resumo` do CorrerIA leva os jogos em Quero jogar que saem nos próximos 30 dias (a etapa Vão sair do CorrerIA 1.37.0). Testes: `TestNovidades090` no `tests/test_servidor.py`, `test_escolher_a_fala_para_texto` no `tests/test_fala.py` e o `test_a_ia_conversa_falar_e_integracoes`.

0.10.0 (a revisão dos padrões da família, `PADROES.md`): as **perguntas prontas** da Conversa (`PERGUNTAS`, 26 gerais: as 6 primeiras à vista e 20 modelos; `perguntas()`, `odisseia-perguntas` no aparelho; `blocoPerguntas`: os chips e o **Editar perguntas**, `perg-*`; com mensagens, o ✨ `perg-rapidas` e o `.conv-rapidas` em cima da caixa; `abrirPerguntas`/`fecharPerguntas`: a entrada `{painel: 1}` no histórico, que o Voltar fecha; o X da Conversa com elas abertas volta as duas, `history.go(-2)`; o `abrirConversa` fecha as duas: a Conversa abre sempre no chat). O **Apagar** do Selecionar (`sel-apagar`, `.selbar.dois`): `POST /api/titulo {acao: apagar_varios, ids}` → `{apagados, rev}` (as capas vão para `capas/lixo`, um dia, `LIXO_DIAS`) e o Desfazer, `{acao: restaurar, titulos}` (`R.limpar_titulo`; a capa volta do lixo ou o laço baixa de novo). O **Uso da IA** termina com o site de cada provedor em uso (`PROVEDORES_IA`, `provedoresIA`, como no GerencIA). O `fala.py` e o `uso.py` são iguais aos do CorrerIA (`tools/iguais.py`; `Fala(..., exemplo=)` é o texto da fala simulada daqui). Testes: `test_apagar_varios_e_desfazer` no `tests/test_servidor.py` e os do Selecionar e da Conversa no `tests/test_tela.py`.

0.11.0 (o dono: "do mesmo jeito que criamos esse agrupar por… [nos Consumíveis do InventarIA]… se tiver alguma já fora do padrão, deixa nesse padrão"): no `listaSel`, o `.agrupar` com o título `.agrupar-l` (`agrupar-dobra`, `odisseia-agrupar-fechado` no aparelho; fechado, a `.agrupar-val`) e o `.modo.agrupar-seg` (`AG`: Nenhum, Categoria e Gênero, com ícone, do mesmo tamanho); cada `.grupo-h` com o `.grupo-ic` (na cor da categoria, `.cor`), o nome e o `.cont` («N títulos»). Teste: `test_categoria_na_linha_agrupar_e_campos`.

0.12.0 (o dono: "cada tela tem tamanho de fonte diferente… documenta nos padrões.md e aplica ele em todos os apps"; "os filtros lá de cima devem poder ser retraídos igual os outros filtros"): `agruparBloco()` (o `AG` com o Nenhum por último) sai do `listaSel` e vai na `.sbar`, logo embaixo do Filtros, no Buscar e no Concluídos; no Concluídos, a categoria dentro do `#vistos-filtros` (`odisseia-vistos-filtros`); fechado, o `.filtros-val` (`filtrosVal(caixas)` no Buscar: o escolhido de cada caixa). O `.filtros-h` e o `.agrupar-l` no padrão do **O alto das listas** do `PADROES.md` (40 px, 15 px, peso 500, o ícone de 18 px na cor do app, o escolhido em cinza); o `.grupo-ic` com 36 px. Teste: `test_categoria_na_linha_agrupar_e_campos`.

0.12.1 (o dono: "faz também nos outros de mostrar o que foi selecionado ao retrair"): o `filtrosVal` sem nada escolhido diz o que vale na primeira caixa.

0.12.2 (o dono: "quando retraído sem selecionar nada deve estar como nenhum… em todos os apps"): o `pintarJanela` põe o `vazioDe(titulo)` quando o `valorCampo` não acha nada (a mesma regra do `campovalor.js` dos apps em Lit).

0.13.0 (o dono, às ferramentas que faltavam para o CorrerIA: "pode colocar todas"): o `buscar` do CorrerIA com `onde` (os títulos num serviço, por assinatura ou de graça, pelo `t.onde`; a linha leva o `_onde`) e `por_servico` (`texto_servicos`: quantos títulos de cada assinatura, o que mais tem primeiro, e os que não estão em nenhuma). Para a etapa Assinaturas em uso das rondas do CorrerIA 1.39.0. Testes: o `test_ligar_e_usar` e o `TestPorServico` no `tests/test_servidor.py`.

0.14.0 (o dono, às ferramentas que faltavam para o CorrerIA: "pode seguir em todas"): a ferramenta `apagar_varios` (`titulos`: os ids ou os nomes; `apaga`): o Apagar do Selecionar; um título não achado e nenhum sai (o `R.achar` de cada um antes de tirar); as capas saem como no `apagar` (`usar_ferramenta`). Teste: o de 0.14.0 no `test_ferramentas_com_os_jogos`, no `tests/test_servidor.py`.

0.15.0 (o dono: "pode adicionar esses também"): a ferramenta `sugerir` (leitura; `tipo`, `quem`, `servico`, `quantos` até 10): o `texto_sugestoes` no ferramentas.py, sem a IA nem o TMDB: do Quero ver (fora o jogo que ainda não saiu), as séries em andamento com episódio para ver (`R.em_andamento` e `R.faltam`) primeiro, depois o que está numa assinatura ou de graça (`t.onde`) e, entre eles, o que soma mais nos gêneros dos Vistos; cada linha diz o porquê. Para a etapa O que ver hoje das rondas do CorrerIA 1.41.0. Teste: `TestSugerir` no `tests/test_servidor.py`.

0.16.0 (o dono: "Livros (Open Library, ISBN) no OdisseIA… Ótima ideia controlar os livros também, pode adicionar"): o tipo `livro` (`R.TIPOS`, `R.PLURAIS`, `R.SIT_LIVRO`: Quero ler e Lido; `R.FONTES`, `R.fonte("livro")` = `ol`; `R.TIPOS_NOVOS`: começa desligado em `ajustes.tipos`), com `ol` (o número da obra, OL<n>W), `capa_ol` (o id da capa), `ol_em`, `autores`, `paginas`, `isbn` e `link`; sem `onde`, `tmdb`, `capa_tmdb`, `tmdb_em` nem coleção. `odisseia/app/livros.py` (a Open Library, sem conta: `isbn_de`, `numero`, `do_doc`, o nome da edição em português quando a busca traz; `Livros.buscar` pelo `search.json`, com `isbn:` num ISBN; `detalhes` pela busca `key:/works/OL<n>W` e a sinopse da página da obra; `imagem` do `covers.openlibrary.org/b/id/<id>-M|L.jpg`; `ErroLivros`). O robots.txt de lá fecha o `/search` aos robôs, mas a página dos desenvolvedores documenta o `search.json` como API para apps, com limite: por isso o `UA` que identifica o app (o nome e o repositório, sem e-mail), um pedido de cada vez com `INTERVALO` de 1 s (`_TRAVA`) e nada em lote (sem listas prontas; o laço olha um livro de 30 em 30 dias). O formato das respostas é o da documentação: daqui a Open Library não foi chamada de verdade (sem rede). No server.py: `cliente_livros`, `fontes(tipo, livros=True)` → (TMDB, IGDB, Open Library), `detalhes_da_fonte`, `CAPA_DE`/`EM_DE`, o ISBN na busca só vai à Open Library, as capas da busca em `/api/img/ol_M/<id>.jpg`; `ODISSEIA_OL`, `ODISSEIA_OL_IMG` e `ODISSEIA_OL_INTERVALO` nos testes. Na tela: `ehTV`, o `soLivro` do `folhaAdicionar` (sem as listas: o **Ler código de barras**, `add-codigo`), `lerCodigo`/`achouCodigo`/`fecharCodigo` (`COD`, `.cod-cam`: o `getUserMedia` e o `BarcodeDetector` com `ean_13`, só 978/979; uma entrada `{cod: 1}` no histórico, que o Voltar fecha; sem câmera ou sem o leitor, o aviso de escrever o número), o **Quero ler** do Agora (`#quero-ler`), a aba Livros do Concluídos e o Autor no título. Ferramentas: o `tipo: livro` em todas (o `adicionar` também pelo autor ou pelo ISBN), o autor na linha e no `ver`. Testes: `tests/test_livros.py`, `test_livros` e `test_codigo_de_barras_sem_camera` no `tests/test_tela.py`.

0.17.0 (o dono, com o print das categorias repetidas em Séries e Filmes: "Criar opção para marcar categorias únicas, neste caso elas não vão se dividir por tipo, uma categoria vai valer para todos"): `ajustes.cat_unicas` (desligado de início). O `d["categorias"]` continua por tipo; ligado, todos os tipos têm a mesma lista (os mesmos ids): `R.categorias_unicas(d, liga)` (ligar: `_juntar_categorias`, as de mesmo nome viram uma e os títulos vão para a que ficou; desligar: os tipos depois do primeiro ganham ids novos e os títulos seguem), `_espelhar_categorias` no fim de cada ação do `R.mudar_categorias` (a `nova` sem `tipo`) e o `limpar_dados` junta de novo ao ler. `POST /api/ajustes {cat_unicas}`. Na tela: `unicas()`, o cartão `#cat-unicas` em Opções (`aj-cat`), `telaCategorias` com um cartão só (`#cat-todas`) e o `#f-cat` do Buscar ativo com todos os tipos (`catDaBusca`). Ferramentas: o `categoria` sem o `tipo` obrigatório (sem as únicas, «Falta: tipo») e o `resumo` com «de todos os tipos». Testes: `test_categorias_unicas` no `tests/test_regras.py` e no `tests/test_tela.py`, `TestCategoriasUnicas` no `tests/test_servidor.py`.

0.18.0 (o dono: "Pq cada coisa que tento usar na IA não funciona?… Eu te pedi uma análise aprofundada"; à auditoria da tela contra as ferramentas: "Segue"): o que só a tela fazia. As ferramentas `opcoes` (leitura), `mudar_opcoes` (`filmes`, `series`, `jogos`, `livros`, `categorias_unicas`, `marcar_quem_ve`, `sensores`: o `mudar_ajustes` da tela), `atualizar_titulo` (o `atualizar` do Atualizar da ficha), `desfazer_apagar` (`APAGADOS`: os títulos apagados pela conversa, por `APAGADOS_SEG` 30 minutos, voltam pelo `restaurar_titulos`; as capas deles agora vão para o lixo das capas, como no Apagar do Selecionar) e `fazer_backup`; rodam no server.py (`ferramenta_do_servidor`, `ferramentas.SO_DO_SERVIDOR`). Ficam só na tela, de propósito: as chaves do TMDB e do IGDB, o Usar IA e a IA de cada uso, a opção CorrerIA, restaurar, importar e Começar do zero. Teste: `TestNovidades018` no `tests/test_servidor.py`.

## Conversa com o dono

Respostas curtas, em português. Ao terminar uma mudança: o que mudou, a versão e se está publicado. Ele usa o app do Home
Assistant no Android: pense no Voltar do celular, no teclado e na câmera.

0.19.0 (o dono, no CorrerIA: "colocar algumas coisas do tipo agora com os dados da tela cheia, para que o correria vire uma centralzinha de infos"; à pergunta do que entra: "Resumo de cada app"): a ferramenta de leitura `agora` (logo depois do `resumo`; `texto_agora` no ferramentas.py, `AGORA_MAX` 8): `{linhas: [{texto, detalhe?, tom?: hoje}], total}`, dos tipos ligados: o episódio (`proximo`) e o jogo em Quero jogar que saem hoje, as séries em andamento com episódio para ver (`R.em_andamento`, `R.faltam`) e os episódios dos próximos `AGORA_DIAS` 7. Não conta como uso (o `de_fora` do `usar_ferramenta`; o CorrerIA 1.52.0 pede a cada minuto). Testes: `TestAgora019` e o `test_ligar_e_usar` no `tests/test_servidor.py`.

0.19.1 (o dono, no Agora do CorrerIA: "faltou ícones"): cada linha do `agora` leva o `tipo` (`serie` ou `jogo`), que o CorrerIA 1.53.0 transforma no ícone. Teste: `TestAgora019`.

0.20.0 (o dono: "o restaurar backup deve estar dentro de um botão de backups, igual o ver versões"; "começar do zero é começar do zero mesmo, fora as configurações"; "botões de apagar devem ser sempre assim nesse tom vermelho"; "o certo é ter cor só na parte importante"; "em vez de escrever desligado… colocar o que o recurso faz"; "o correria serve para whatsapp e qualquer agente com MCP"): o `abaDados` na ordem e com os textos da família (o `.exp-linha` com o Baixar ZIP; o `.acoes.dois` com o Criar backup, `pri`, e o `ver-zips` do Ver backups; o Ver versões sempre à vista; o Apagar tudo `perigo`, também no `confirma(..., 'perigo')`); as janelas `backups` e `versoes` (`folhaZips`, `pedirDados`; o `quando` com a data «às» a hora; restaurar fecha a janela); o `.btn.out` com o contorno na cor das linhas e o texto na cor do texto; os ícones `archive` e `archive-restore`. No servidor, a versão automática a cada 10 minutos de uso (`VERSAO_A_CADA`, `_versao_auto`; o motivo `automatica`, `MOTIVOS`) e as 3 últimas (`MAX_VERSOES`); o `zerar` com o motivo «antes de começar do zero», a Conversa (`nova_conversa`) e o `APAGADOS`. As frases das chaves (Criar sensores, Usar IA, Categorias únicas, CorrerIA) sem «Ligado»/«Desligado». Testes: `test_dados_backups_e_versoes_em_janelas` no `tests/test_tela.py`, `test_versao_automatica_a_cada_10_minutos` e o `test_dados` no `tests/test_servidor.py`.

0.21.0 (o dono: "se estou na tela de lista e clico no adicionar principal ele deve funcionar também"; o **Nova coisa no fim da lista** do PADROES.md): em Mais › Categorias, o `adicionar` abre a `folhaCategoria` de uma nova (o primeiro tipo ligado, série, filme, jogo e livro; `escolher` com mais de um tipo e sem as únicas: o campo Tipo, `cat-tipo`, `S.catf.k`, e o `EXEMPLO_CAT` do tipo); o `aria-label` do + diz **Nova categoria**. Teste: `test_categorias` no `tests/test_tela.py`.

0.22.0 (a revisão dos padrões da família, o PADROES.md; o dono: "pode fazer primeiro a revisão dos padrões nos apps que falta ali"): o Falar do alto (`falar-top`) abre o Adicionar ouvindo (`abrirAdicionar`, `falarAdicionar`, `pararFalaAdd`, `S.add.fala`: abrindo, ouvindo, entendendo; o `.add-fala` com o X `add-falar-x` e o ✓ `add-falar`, `#add-pri`), e o nome falado vai para a busca (`buscarTMDB`); o `aria-label` é **Falar: adicionar títulos falando**. O alto e os cabeçalhos no padrão: `ICONE_APP` (o ícone do add-on, na cor do app) ao lado do nome, o `.rot h2` com 23 px e peso 700, o `.rot-ic` com 38 px, o `h1` com 34 px e 8 px entre o Conversar e o Falar (`.mh-row`). Os Apagar com o `btn perigo` (a categoria, o título, as chaves do TMDB e do IGDB). Numa casa nova (sem o `odisseia.json`), o Marcar quem vê começa desligado (`ler`); nos testes, o `apoio.limpar` começa como uma casa que já usava. Testes: `test_falar_adiciona_titulos` no `tests/test_tela.py` e `TestCasaNova` no `tests/test_servidor.py`.

0.22.1 (o dono: "se eu clico em voltar enquanto está gravando não deve sair do app, só deve parar de gravar"; "se cliquei no botão anexos e clico em voltar, ele deve fechar a parte de anexos e não sair da tela"; "tirar o botão cancelar dessa parte em todos os apps"; "tira de todos os apps essa merda de recurso de abrir automático o teclado"): no `popstate`, ouvindo na Conversa (`S.ch.fala`) ou no Adicionar (`S.add.fala`), o Voltar só para o microfone e devolve a entrada da janela; o `tecladoCalmo` ganhou o «nada abre o teclado sozinho»: no celular (`(hover: none) and (pointer: coarse)`), o `HTMLElement.prototype.focus` num campo de texto só vale com um campo com o foco agora ou há menos de 1 s, ou depois do toque no campo, no rótulo dele ou numa área `[data-escrever]`; o `focusin` tira o foco que o navegador põe sozinho (a primeira caixa de um `<dialog>`). Teste: `test_falar_adiciona_titulos`.

0.22.2 (o dono: "na primeira vez que eu clico em voltar até funciona, na segunda ele sai"): `ovQuer` e `ovSync` (no `render`: a entrada `ov`), o `OV_VOLTA` no `popstate` e o `fecharFolha` com o passo a mais. A entrada do microfone e do menu do clipe é posta no toque que os abre e tirada quando fecham pelo botão; o `popstate` nunca põe entrada (o Chrome pula a entrada posta sem um toque e o Voltar seguinte saía do app). O `[data-a="mem-del"]` vermelho.

0.22.3 (o dono: "aqui o botão deve se chamar adicionar na memória, em todos os apps"): o `mem-add` diz «Adicionar na memória», com o `plus`.

0.22.4 (a revisão tela por tela contra o PADROES.md; o dono: "nosso foco agora é estabilizar os apps arrumando coisas fora do padrão, telas desorganizadas"): o `telaConfig` na ordem do PADROES.md (CorrerIA, IA, Memória, Falar, Uso, TMDB, IGDB, Sensores); o `.mais-ver` (o nome e a versão embaixo do cartão do Mais); o ícone `ajustes` em Configurações (no `ICONE_TELA` também); o `.sfiltros` um por linha até 430 px; o `.chips.filtro-cat` que quebra a linha; o `.temas` com o ícone ao lado do nome.

0.23.0 (o dono: "busca rápida de uma config, vale para todos os apps"; "busca rápida de memórias cadastradas vale para todos os apps"; "se eu altero algo e clico em fechar ou voltar, deve perguntar se quero mesmo descartar sem salvar ou salvar as alterações"; "gostei do padrão do ResolvIA, considera ele como o padrão"; "em tela grande os botões lá de cima com labels"; "o botão de conversar deve abrir na lateral e não em tela nova"; "fui tentando usar tab, mas o tab foca em expandir/retrair, quando nunca deveria… muda da tela atrás"): a busca rápida (`S.bq`, `bq`, `campoBusca(k, ph, vazio)` com o `data-bq-campo`, `aplicarBuscas` no fim do `render`, o `bq-limpar`; o `ir()` limpa): no `telaConfig`, procurando, os cartões de todas as abas; no `cardMemoria`, com mais de uma frase. A pergunta de salvar: `fotoGuarda` (o `S.catf` ou o `S.lote`), o `f.orig` no `abrirFolha`, `mudouFolha`, `guardaFechar` (o `fechar` e o Esc), a `.sair-fundo` no `pintarJanela` (`sair-ficar`, `sair-descartar`, `sair-salvar`, que toca no `cat-salvar` ou no `lote-aplicar`) e, no `popstate`, o `history.forward()` com o `PULA_POP`. A Nova categoria é o `.nova-fim` com o `btn out`. O `.top-lbl` no `.chat-top` e no `.mic-top`; a `.folha.conversa` na lateral direita no computador; o `www/teclas.js` (o do ResolvIA, no index.html, chamado no fim do app.js com `#janela .folha, #janela .sair-caixa`), a `.folha` com `tabindex="-1"` e o foco nela ao abrir no computador (`S.focarFolha`), o `focoDe`/`voltarFoco` no `pintarJanela` e o `tabindex="-1"` nos títulos que fecham (`cab()`, o `.grupo-h`, o Agrupar por e o Filtros).

0.23.1 (o dono, ao tirar o Novo bloco do MemorIA: "O + da barra também cria nessas telas. Tiro de todas?" "Sim"): no `telaCategorias`, o `.nova-fim` só com a lista vazia; o + (`adicionar`) cria. Testes: `test_categorias_unicas` e `test_busca_pergunta_e_teclado`.

0.23.2 (o dono, com o print do rodapé do Mais de outro app: "Coloca a versão e objetivo e não coisas técnicas"; "Isso já não é até em nossos padrões?"): a `.mais-ver` com a versão e a linha do Sobre.

0.23.3 (o dono, com o print de uma janela: "Esses botões de cores iguais quebram, os botões de adicionar/salvar devem ficar com outra cor, verde talvez, isso vale para todos os apps, pega um verde padrão que não tenha nas cores dos temas"): o botão cheio da ação principal em `#1e8e3e` com o texto branco (`var(--acao, #1e8e3e)`), fora da paleta; o PADROES.md diz isso em «A cor só no que importa».

0.23.4 (o dono: "No teclado tecla para cima e para baixo deveria de fato subir e descer a linha, vale para todos os apps"): o `teclas.js` (igual em todos) leva a seta para cima e para baixo à opção da linha de cima ou de baixo, a mais perto na mesma coluna (pelas posições na tela), e sem linha ali, numa janela, ao campo de antes ou ao seguinte (`pararEm(volta, ronda)`, sem dar a volta); o PADROES.md diz isso em «Teclado no computador» e, em «Tela grande», que os dois cartões de uma linha ficam com a altura do maior.

0.23.5 (o dono: "Tipo se eu apertar f2 ele abrir o adicionar, f4 ele clica no salvar"): o `teclas.js` (igual em todos) com o F2 (a opção `adicionar`: o seletor do + ou uma função; só sem janela aberta) e o F4 (`botaoPrincipal`: o botão verde, `PRINCIPAL` conferido pela cor `VERDE`, da janela de cima ou, sem janela, do `CARTAO` onde está o foco; o campo com o foco faz o `blur` antes, para entregar o `change`); no `pointerover`, o `title` com a tecla («Salvar (F4)»). O PADROES.md diz isso em «Teclado no computador».

0.24.0 (o dono, no MemorIA: "No resolvia em tela grande o adicionar fica no lado direito… deixa do lado direito também"; "Em todas as telas de configurações, algum atalho para expandir e retrair TUDO"; "Botões de novo/adicionar xxxxx deve ter uma cor fixa entre os apps, pode ser cor laranja"; "Botões devem ter a mesma largura"): o `.btn.nova.add-top` no `barraTopo()` (só a partir de 1000 px) no lugar do `side-link add` da lateral; o `adicionar` do `teclas.js` é o `.add-top, #nav [data-a="adicionar"]`; o `www/dobrartudo.js` (igual em todos os apps) com o `DOBRAR_TUDO` embaixo do `campoBusca('config')`; o `button.btn.nova` (`#d9480f`) no Adicionar do Agora vazio, na Nova categoria, no `mem-add` e no `perg-add`; o Verificar de novo da IA depois do `.sub-box`. E (o dono: "Cadê o x no final das buscas… quando eu começo a digitar?"; "Documentar isso como padrão"): o `input[type="search"]::-webkit-search-cancel-button` pintado como o X da família (cinza, 36 px de toque, `opacity: 1` também sem o foco), e escondido onde o app desenha o X dele; o PADROES.md diz isso em «O X no fim de toda busca».

0.25.0 (o dono: "Só pressionar Scroll do meio no menu lateral deveria abrir uma nova página, mas nada acontece"): o `www/abanova.js` (igual em todos os apps) ligado no fim do app.js; no `pintarNav`, o `data-caminho` de cada linha da `#lado` (`/buscar/<situação>` no Na lista); o `home-assistant/properties` abre a tela pelo `ir()` (ou o filtro da situação no Buscar).

0.25.1 (o dono: "Deixa o abrir e o fechar ao lado da busca nas telas de configs dos apps"; "não deixa ele avulso, coloca uma linha e na direita coloca a opção"; "O voltar deve fechar a tela"): o `campoBusca(k, ph, vazio, lado)` põe o `lado` na `.busca-linha`: o `DOBRAR_TUDO` (só o botão) das Configurações (o placeholder «Procurar»); o `.dobrar-linha` com a linha fina e sem nada com o botão escondido; no `popstate`, com o `S.sair`, o Voltar fecha a janela sem salvar (sem o `history.forward()`).

0.26.0 (o dono: "faltou o abrir tudo e fechar tudo dentro das telas de cadastro do + principal"; "ou fazer assim, definir um padrão e aplicar em todos os apps", com o print do Novo quadro do CorrerIA; "nas telas de configurações o abrir tudo e fechar vale para todas as abas e não só a aba selecionada"): o `dobrartudo.js` (igual em todos) põe sozinho, logo depois do título de cada janela, a `.dobrar-linha.dt-janela` com o botão (`data-escopo="^…"`: a janela do botão, achada de novo pela posição quando a janela é desenhada de novo), e com o `data-todas` avisa o app (o evento `dobrartudo-todas`, `liga` e `espera`) para desenhar por um instante as outras abas. Aqui: `dobrarTudo.observar(document, {janelas: [{janela: '.folha-corpo', cabeca: '', cabecas: '.campo > .dobra-campo[aria-expanded]'}]})`; nas Configurações, o `data-todas` no `DOBRAR_TUDO` e o `S.cfgTodas` (o evento `dobrartudo-todas`: o `telaConfig` desenha os cartões de todas as abas, como a busca).

0.26.1 (o dono: "fizemos o recurso de com o clique do scroll abrir nova janela, não está funcionando"): o `abanova.js` (igual em todos) só aceitava o painel `/app/<slug>` e o `/hassio/ingress/<slug>`; pela barra lateral do Home Assistant o painel do app é `/<slug>` (o `frontend_url_path` do painel é o slug do app), e o `base()` devolvia null. O `PAINEL` aceita os três e a aba abre no mesmo painel em que o app está; dentro de outro app (a página em volta em `/api/hassio_ingress/`, `OUTRO_APP`), nada abre. Teste: `tests/abanova.test.mjs`, pelo `tests/test_abanova.py`.

0.27.0 (o dono: "colocar os filtros e o agrupar por dentro de algum card para ficar com as bordas padrões dos apps"; "agrupar e filtrar dentro de cards padrões"; "se as opções aparecem na barra lateral na tela, não faz sentido aparecer no mais, ajustar isto em todos os apps"; "se eu clico em adicionar dentro da lista de compras ele deve já sugerir por padrão a lista de compras… vale para todos os apps"): o `.alto-card` (o visual do `.card`) com o Filtros, o que ele abre e o `agruparBloco()`, no Buscar e no Concluídos; no `telaMais`, o `MAIS` sem as telas do `telasDoLado()` quando o `comLado()` (o `matchMedia('(min-width: 1000px)')`, que desenha o Mais de novo ao mudar; hoje nenhuma se repete); o `abrirAdicionar` com o `tipoDaTela()` (o `S.busca.tipo` no Buscar, o `S.hist` no Concluídos). Não há botões de subir e descer aqui (o «Mudar a ordem é arrastar e soltar» do PADROES.md). Testes: no `tests/test_tela.py`, o `.alto-card` (Buscar e Concluídos), o Mais no computador e no celular e o + no tipo da aba.

0.28.0 (o dono, com o print da barra da Conversa larga: "em modo tela cheia pode colocar os labels nos botões, isso vale para todos os apps"; o PADROES.md, em **Conversa**): o `.cb-n` em cada `.conv-bt` da `.conv-linha` (o `folhaConversa`), que o `@container` da `.conv-linha` mostra a partir de 600 px.

0.28.1 (o dono, com o print de uma janela no computador: "esses scrolls dos apps são muito feios, não tem como melhorar?"; o PADROES.md, «Rolagem fina»): no fim do `styles.css`, o `@media (hover: hover) and (pointer: fine)` (no celular, a do aparelho) com o `*::-webkit-scrollbar` (10 px; o `-thumb` no `color-mix` do `currentColor` a 22%, com a borda transparente de 3 px e o `background-clip: padding-box`; o `-track` e o `-corner` transparentes; o `-button` escondido) e, só onde não há `::-webkit-scrollbar` (`@supports not selector(...)`, o Firefox), o `scrollbar-width: thin` e o `scrollbar-color`; nada de `scrollbar-width` fora dele (no Chrome 121 ou mais novo, ele passa por cima do `::-webkit-scrollbar` e as setas voltam). As `.abas` e os `.chips` continuam sem barra. Teste: `tests/test_rolagem.py`.

0.29.0 (os padrões novos do PADROES.md; o dono: "falta de padrão dos buscar… o buscar deve ser aquele com fundo mais cinza, isso vale para todos os apps"; "o padrão pode ser sempre procurar"; "campos obrigatórios deve ter talvez uma borda diferente"; "o foco deve ir para o campo obrigatório quando rodado em desktop, no celular nunca"; "o tab nunca deve focar nestes caras… e nem no X… esses de excluir nunca focar"): o `#b-texto` (Buscar) e o `#add-q` (Adicionar) com o `placeholder="Procurar"` e o `aria-label` do `procurarPor(tipo)` («Procurar pelo » + o `oQue`), e o `campoBusca(k, ph)` com o «Procurar» dentro e o `ph` no nome; o `.busca` com o visual do `.inp` (o campo da `.busca-rapida` das Configurações: o `--bg`, 1,5 px de `--line-2`, o `--r-ctl`; o foco na borda). O `recusar(campo)` (logo depois do `teclado()`: o `aria-invalid`, que o `input` tira, e no computador o foco e o `scrollIntoView`; no celular, só a rolagem fora da tela) no `cat-salvar` e no `cat-nova-criar` (o `#cat-nome` e o `#cat-nova-t`, com o `aria-required`); no CSS, o `.inp[aria-required="true"]` com o `color-mix` de 55% do `--accent` com o `--line-2` e o `[aria-invalid="true"]` com o `--danger`. O `tabindex="-1"` no X da `.folha-cab`, no `mem-del` e, pelo `dobrartudo.js` (igual em todos), em todo `.dobrar-tudo`; o `selectsheet.js` (igual em todos) com o `tabindex="-1"` no `.ss-x`. Testes: `tests/test_padroes_campos.py` e o `#add-q` no `tests/test_tela.py`.
