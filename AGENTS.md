# Instruções para quem for mexer neste repositório (pessoas ou IAs)

> Leia também o `PADROES.md`: os padrões da família, iguais em todos os apps. Este arquivo diz o que é só deste app e como cada padrão é feito aqui. O que mudou em cada versão (o pedido do dono e os nomes das funções) está no `HISTORICO.md`: procure nele (grep) antes de mexer numa parte; a versão nova entra no fim dele.

OdisseIA é um app (add-on) do Home Assistant para os filmes, as séries, os jogos e os livros da casa: o que cada pessoa quer ver (ou
jogar) e já viu (ou jogou), o episódio em que parou, a categoria, os episódios e os jogos que vão sair e onde assistir no
Brasil. Os filmes e as séries vêm do TMDB (com a chave grátis de cada casa; onde assistir é da JustWatch, pelo TMDB); os
jogos, do IGDB (com o Client ID e o Client Secret de um app grátis da casa no Twitch Developers). Faz parte de uma família de
apps do mesmo dono, que conversam entre si pelo Home Assistant:

| App | Repositório | O que é |
|---|---|---|
| OdisseIA | `diegozapella63/OdisseIA` (este) | filmes, séries, jogos e livros da casa |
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
odisseia/app/livros.py        os livros: a Open Library, o Google Books (a chave opcional) e a BrasilAPI (o ISBN); a busca, os detalhes e as capas
odisseia/app/assistidos.py    o Importar o que já vi (0.90.0): lê o arquivo ou a lista colada, junta os episódios, procura no TMDB e diz o que muda na lista
odisseia/app/planilha.py      a Lista em planilha (0.84.0, Dados › Exportar): um .xlsx com uma folha, só com a biblioteca padrão
odisseia/app/streamings.py    os Streamings da casa (0.88.0): os do Brasil, o nome de uma assinatura do GerencIA → o streaming, a decisão da pessoa
odisseia/app/ferramentas.py   as ferramentas do CorrerIA (a lista em `lista(d)`, só com o que está ligado: resumo, agora, buscar, ver, adicionar, marcar…)
odisseia/app/ia.py            a Conversa: a IA do Home Assistant com as ferramentas daqui (lê na hora, muda depois do Sim)
odisseia/app/central_ia.py    o Claude e o Gemini do CorrerIA nas caixas das IAs (0.59.0; o «Central do CorrerIA (v1)» do CONTRATO.md de
                              lá): igual ao do GerencIA e do InventarIA, byte a byte; nunca mude só aqui
odisseia/app/novidades.py     as novidades da versão, no Sobre (0.87.0): lê o CHANGELOG.md; igual nos apps em Python (tools/iguais.py)
odisseia/app/novidades_jogos.py  as regras das Novidades dos jogos (o pedido à IA, a conferência do que ela devolve, o Novo, quem é
                              acompanhado, a hora de conferir sozinho, o texto do aviso e o da ferramenta)
odisseia/app/lojas.py         as lojas de jogos (0.54.0): o pedir de cada uma (sessão, mudou o acesso, rede), a Steam, a Epic e a GOG (0.55.0), o Xbox e a Amazon (0.56.0), a EA e a Ubisoft (0.57.0) e o registro LOJAS
odisseia/app/precos.py        o menor preço (IsThereAnyDeal, CheapShark), o em promoção, o Grátis na Epic e o nome para comparar (norm)
odisseia/app/biblioteca.py    a Biblioteca: um por jogo entre as lojas (pelo nome ou pelo número da Steam) e o texto da ferramenta
odisseia/app/avisos.py        os avisos no celular: as pessoas e os celulares delas (os rastreadores do app Home Assistant) e o envio
odisseia/app/fala.py          o Falar: a fala para texto do Home Assistant (o arquivo do CorrerIA)
odisseia/app/uso.py           o Uso da IA (o do CorrerIA); memoria_ia.py: a Memória da IA de todos os apps (a dos outros apps em Python)
odisseia/app/www/             a tela: index.html, app.js (JavaScript puro, sem build), styles.css, fontes; selectsheet.js,
                              hatema.js e textareas.js são os dos outros apps (tools/iguais.py)
tests/                        testes (unittest; a tela com playwright); tests/apoio.py tem o TMDB e o IGDB de mentira (inventados)
tests/e2e/                    os visuais de ponta a ponta (tests/e2e/run.sh nome …; as capturas na pasta do mktemp, apagada quando tudo passa)
dev/rodar.py                  o app no computador com o TMDB de mentira
tools/cobertura.py            a cobertura de linhas do servidor (fica acima de 95%)
tools/cobertura_tela.py       a cobertura da tela (www/app.js): linhas, caminhos e funções nos tests/test_tela*.py (a medida é a do
                              tests/cobertura_tela.py, o V8 pelo CDP, igual nos apps em Python da família)
tools/fazer_logo.py           desenha odisseia/icon.png e odisseia/logo.png
tools/prints_readme.py        refaz as capturas do README (docs/*.png) com a casa do dev/rodar.py (o TMDB e o IGDB de mentira)
tools/iguais.py               os arquivos iguais aos dos outros apps (o PADROES.md, as caixas de seleção, o fala.py, o uso.py…)
```

Os dados ficam em `/data/odisseia.json` (`{versao, rev, titulos, categorias, ajustes}`; cada gravação soma 1 em `rev`, e a
tela confere `/api/rev` a cada 20 s), as capas em `/data/capas/<id>.jpg`, a chave do TMDB e a conta do IGDB em
`/data/segredos.json` (600; nunca voltam para a tela, só o fim `••••abcd`), as Novidades dos jogos em `/data/novidades.json` (600; 0.52.0), as sessões das lojas e a chave do IsThereAnyDeal em `/data/lojas.json`, os jogos lidos em `/data/biblioteca.json` e os preços em `/data/precos.json` (600; 0.54.0; nenhum vai no Exportar), o log do andamento em `/data/andamento.json` (600; 0.53.0: `{versao, dias: {AAAA-MM-DD: {ep: {id: n}, pg: {id: n}}}}`, 400 dias, gravado pelo `salvar`), as versões em `/data/versoes` (a cada 10 minutos de uso e antes de
importar, restaurar ou apagar tudo) e os backups em `share/odisseia/backups` (os 10 últimos). Um título:
`{id: t + 8 hex, tipo: filme|serie|jogo|livro (o livro: `ol` ou `gb` ou só o `isbn`, `autores`, `paginas`, `editora`, `pagina` (Lendo), `paginas_mes`; sem `tmdb`), tmdb, nome, original, ano, capa, capa_tmdb, sinopse, generos, situacao:
quero|visto, quem: [person.*], categoria (c + 6 hex ou ""), notas, plataforma (onde a casa joga ou assiste; "" nenhuma; sem ela no livro), visto_em, tmdb_em, onde: {assinatura, gratis, alugar,
comprar, link}, idade (0.89.0: L, 6, 10, 12, 14, 16, 18; "" o TMDB não diz a do Brasil; null falta perguntar; só no filme e na série)}`, no filme `colecao: {id, nome, capa}` e, na série, `temporadas: [{n, episodios}]` (sem a 0, dos especiais), `temp`/`ep` (o último visto; 0/0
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
7. Commit em `main` com mensagem em português ("OdisseIA 0.2.0: ..."), `git pull --rebase` e push no ramo `pronto` (`git push origin HEAD:pronto`): o `main` anda sozinho quando a imagem do app está guardada (`PADROES.md`, **Toda mudança**). O GitHub roda os
   testes a cada push (aba Actions).

## Arquivos iguais em todos os apps

A lista fica em `tools/iguais.py` e as regras, em **Arquivos iguais** e **Os apps conversam** do `PADROES.md`.

## Como os apps conversam

- **CorrerIA → OdisseIA** (o contrato de todos os apps da família; ver o CONTRATO.md do CorrerIA): com **Mais ›
  Configurações › Integrações › CorrerIA** ligado (`ajustes.correria`, desligado de início), este app grava
  `share/odisseia/correria.json` (`app: odisseia`, `nome`, `assunto`, `versao`, `url`, `ip_url`, `chave`, `ferramentas`,
  `gravado_em`, `tela` e `novos` (0.31.0), `recursos` (0.51.0: `filmes`, `series`, `jogos`, `livros`, `historico`, `ia`; 0.52.0: `novidades`; 0.54.0: `biblioteca`, `precos`; a ferramenta `indicadores`, 0.53.0, segue ele); 600; a chave em `/data/correria.key`) e responde, só com `Authorization: Bearer <chave>`, em
  `GET /api/integracao/ferramentas` → `{versao, instrucoes, ferramentas}` e `POST {nome, argumentos, pessoa, cliente}` →
  `{texto}` (400 `{erro}` com o que vale; 404 ferramenta desconhecida). O `adicionar` procura no TMDB pelo nome
  (`ferramentas.melhor`: o tipo e o ano mandam, depois o nome igual).
- **CronologIA → OdisseIA, as cores das pessoas** (0.70.0): o `pessoas` (`[{nome, pet, cor}]`, cada um com uma das 12 cores) do `share/cronologia/integracao.json` (`CRONOLOGIA_ARQ`; `ODISSEIA_CRONOLOGIA` nos testes), lido pelo `pessoas_cor.py` (o mesmo arquivo no InventarIA, no GerencIA, no EconomIA e no CorrerIA; nunca mude só aqui), que acha a pessoa pelo nome (o inteiro sem acento nem maiúsculas; senão, o primeiro nome que só uma tem). O `estado` põe a `cor` em cada pessoa achada (`pessoas_tela`); a bolinha (`corPessoa`) usa essa e, sem ela, a da ordem da casa (`COR_PESSOA`, sem as que a CronologIA já deu); o botão da pessoa (`pickPessoa`) só pinta com a da CronologIA (`corCron`) e, sem ela, fica neutro.
- **OdisseIA → CronologIA, o que sai** (0.86.0): `share/odisseia/integracao.json` (`app`, `nome`, `versao`, `painel` = `/app/<slug>/`, `saem: [{id, tipo, titulo, episodio, dia, quem: [nomes]}]` dos próximos 30 dias, `gravado_em`), do `publicar_agenda` (no `laco_sensores`: ao abrir e de minuto em minuto, só quando muda). A chave fica na CronologIA; `quem`, só com o **Marcar quem vê**.
- **GerencIA → OdisseIA, as assinaturas** (0.88.0; GerencIA 1.203.0): o `share/gerencia/integracao.json` (`GERENCIA_ARQ`; `ODISSEIA_GERENCIA` nos testes) diz a rota em `assinaturas`; `GET /api/integracao/assinaturas` com a chave devolve `{versao, assinaturas: [nomes]}`, só os nomes. O `gerencia_volta` (a cada 10 minutos, no `laco_streamings`) guarda em `ajustes.servicos_gerencia` só os que são streaming (`streamings.de_assinaturas`); fechado, sem a chave ou de uma versão antiga, fica a última leitura.
- O TMDB pede o crédito: o cartão do TMDB em Integrações diz que os dados vêm do TMDB e que o app não é endossado por ele; onde
  assistir diz "Dados da JustWatch" (obrigatório no TMDB).

## Como o dono gosta (interface)

- Tudo em português do Brasil, sem palavras em inglês na tela. **Menos é mais**: textos curtos, sem avisos repetidos.
- Celular primeiro (390 px; nada passa da largura em 320 px); com 1000 px ou mais, a barra lateral (`#lado`) no lugar da de
  baixo e as janelas no meio. Tema claro e escuro.
- **Os botões de uma janela** (0.87.0) vão no `pe` da folha, nunca no fim do `corpo`: o `pintarJanela` deixa o pé preso no fim dela.
  Janela nova com botões entra na lista `janelas()` do `tests/test_tela_pe.py`.
- A barra de baixo: **Agora**, **Mídias** (até a 0.77, Buscar; a rota continua `/buscar`), o **+** (Adicionar, só o ícone), **Concluídos** e **Mais**; sem guardar o que foi concluído, os **Gráficos** no lugar do Concluídos (e fora do Mais). (0.51.1)
- **Caixas de seleção no visual do app** (`selectsheet.js`): a temporada e o episódio são `<select class="inp select">`.
- Dados de exemplo e de testes sempre inventados (Ana, Beto, títulos inventados): nunca a lista real do dono.

**Padrão da família**: as regras de todos os apps estão no `PADROES.md` (igual nos 8 repositórios; leia antes de mexer). Como cada uma é feita aqui:
- Ícones: `cab()` e `card()` (o cabeçalho com o ícone), `lbl()` (o ícone pequeno antes do título de cada campo) e `ICONE_TELA`; o `padrao()` do `tests/test_tela.py` confere os cartões e os botões.
- Contrair e expandir: o `cab()` com `data-dobra` e `odisseia-fechadas` no localStorage.

## Regras deste app

O que o dono pediu e ainda vale só aqui (entre parênteses, a versão de origem; o detalhe no `HISTORICO.md`):

- A situação gravada é só `quero` ou `visto` (sem "Vendo" e sem nota); a tela diz Quero ver/Visto, Quero jogar/Jogado, Quero ler/Lido. (0.3.0, 0.4.0, 0.16.0)
- Tipo desligado em **Mais › Opções** some do estado, da busca, das listas e das ferramentas (e volta inteiro ao ligar); pelo menos um fica ligado; livros começam desligados. (0.2.0, 0.16.0)
- Série em Quero ver com episódio é o **Continuar vendo** do **Agora** (`R.em_andamento`); `resumo`, `agora` e `sugerir` do CorrerIA usam a mesma conta. (0.3.0, 0.15.0)
- Na coleção, **Já vi todos** marca só os que já saíram (e os que já estavam); **Quero ver todos** não mexe nos que já estavam; na capa, o **Já vi** some para o que ainda não saiu. (0.2.0)
- Na capa do **Adicionar**, o **Quero ver** de um título já na lista fica marcado e o mesmo toque tira (`apagar_varios`, com Desfazer); o **Já vi** continua sumindo depois do toque. (0.45.0)
- Toda mudança nasce também como ferramenta da IA/CorrerIA; só ficam só na tela as chaves do TMDB e do IGDB, Usar IA e IA de cada uso, a opção CorrerIA, restaurar, importar, o Importar o que já vi (0.90.0) e Começar do zero. (0.18.0)
- A ferramenta `agora` é lida a cada minuto pelo CorrerIA e não conta como uso; a **Conversa** daqui também não (`de_fora`, cliente OdisseIA). (0.19.0, 0.7.0)
- O cartão **Novidades para ler** do **Agora** (`novasLer`: uma linha por jogo acompanhado com novidade nova; a novidade conta como lida quando a lista dela aparece na tela, `olharNov` e `novVisto`, não ao abrir a ficha: 0.78.0) e o número vermelho ao lado do **Agora** (`numeroAgora`): quantas linhas o cartão tem, e nada mais do OdisseIA conta; escondido ou desligado, sem número. As por ler (`nov_novas`) vão no `novas` do estado e do `/api/rev`, sem mudar a `rev`, e na ferramenta `agora`. (0.75.0)
- O **ingresso** que abre o **Agora** (`ingresso`): o número é o do `sensor.odisseia_sai_hoje` e as contas de baixo são o Na lista e o Em andamento do Relatório; mudou uma, mude a outra. No celular ele vem logo embaixo do título; no computador é o primeiro do `.g-mosaico`, com um cartão ao lado (o `mosaicoGrade` o põe na largura toda quando, sozinho na coluna, ele ficaria comprido demais). Não fecha nem entra na Ordem dos cartões. (0.76.0)
- **O que sai** (0.85.0) é uma conta só: `sai_em` e `saem` no `regras.py`, com a cópia `sai` e `queSaem` no `app.js`. Usam-na o ingresso, o **Vão sair**, o sensor, as ferramentas `agora` e `resumo` e o aviso (`sai_volta`). O `episodio_de` existe porque, no dia, o TMDB já pode contar o episódio de hoje como o último que saiu.
- **Streamings da casa** (0.88.0): `ajustes.servicos` é `{nome: bool}` só com a decisão da pessoa que difere do GerencIA (igual ao que ele diz, sai do dicionário: assim a assinatura nova entra e a cancelada sai). Os marcados são `streamings.da_casa(ajustes)` e, na tela, `streamOn`; **dá para ver agora** é `regras.nos_da_casa` e `nosDaCasa` (assinatura e grátis, nunca alugar nem comprar). Sem nenhum marcado, tudo como antes. O nome do streaming é um só (`regras.assinaturas_pt`, no `limpar_titulo` e nos detalhes): HBO Max é «Max», Apple TV por assinatura é «Apple TV+». O aviso (`entrou_volta`, `/data/entrou.json`) é uma vez por título e streaming; a primeira leitura e o streaming recém-marcado só anotam.
- **Idade indicada** (0.89.0): vem na resposta dos detalhes (`release_dates` no filme, `content_ratings` na série, no `append_to_response`), nunca num pedido à parte: por isso as capas do Adicionar não têm. `tmdb.idade` fica com a maior do Brasil; `falta_idade` põe os de antes na volta do laço, depois dos que já iam ser atualizados. O filtro é `cabe_na_idade` e `ateIdade`: sem a idade, fora. As cores são as do `[data-idade]` no `styles.css`. O IGDB não manda a idade dos jogos no que o app pede: o jogo não tem etiqueta.
- **Importar o que já vi** (0.90.0): o arquivo nunca vai para o disco e a procura (`Procura`, três pedidos por vez, uma por casa) vive só na memória. `ler` acha as colunas pelo nome (português e inglês) ou pelo que há dentro: um formato novo entra em `_coluna` ou em `partir`, com o teste. A importação grava com `salvar(d, andou=False)` e `prog_somar`: cada episódio no dia dele, nunca em hoje; `criado` e `atualizado` também são do dia em que foi visto. O que já está na lista só muda pelo `o_que_muda`. O Desfazer é o `/data/importou.json` (só a última; fora do Exportar e do backup; o Importar, o Restaurar e o Começar do zero apagam).
- **Cada um no seu** (0.86.0): a série com ele ligado tem `cada = {pessoa: {temp, ep}}`; `temp` e `ep` são os de quem está mais à frente, e por eles contam os sensores, os Gráficos e o Relatório. Para ler o de uma pessoa, `onde_parou` e `vista` no `regras.py`, e `parou(t, p)` no `app.js` (sem o `p`, quem está na tela), nunca o `t.temp` numa tela. Para gravar, `pessoa` nos campos do `mudar`; sem ela, vale para todos.
- As **Categorias** na barra lateral (`ladoCategorias`, só no computador): o número da linha é o da lista que o toque abre (`soCategoria`), todas as situações; a letra é uma só na lista inteira, a maior em que todo nome cabe numa linha (`letraLado`, de 16 a 13 px). (0.76.0)
- Livros na Open Library: um pedido por vez, 1 s entre eles, `UA` com o nome do app e o repositório (sem e-mail), nada em lote, sem listas prontas, laço de 30 em 30 dias; o código de barras só aceita 978/979. (0.16.0)
- Gêneros e plataformas sempre em português e sem repetir (`R.GENEROS_PT`, `R.PLATAFORMAS_PT`, `R.generos_pt`, `R.plataformas_pt`), já no `limpar_titulo` e nos detalhes da fonte: a tela, a IA e o CorrerIA nunca veem «Adventure» nem «PC (Microsoft Windows)». Os Gráficos contam a `plataforma` escolhida (`R.onde_vejo`: a escolhida, senão a única), nunca todas as do jogo; sem nenhuma, «Sem plataforma»/«Sem serviço». Gêneros, onde e quem vê são um gráfico por tipo (`generos_<tipo>`, `plataformas_<tipo>`, `quem_<tipo>` com `placar`). O `relatorio.dados()` é a fonte única dos Gráficos, do Relatório da jornada, do PDF e da ferramenta, com o mesmo Período (`relatorio.PERIODOS`, o `G_PERIODOS` da tela; o `outro` vai do `de` ao `ate`). (0.50.0, 0.75.0)
- Livros: o nome vai ao Google Books (`langRestrict=pt` e, com menos de 5, sem; a chave no cabeçalho `X-Goog-Api-Key`, em `segredos.json`, 600); o ISBN vai à BrasilAPI, depois ao Google Books e à Open Library; sem o Google, a Open Library. Um livro é o mesmo por qualquer número ou pelo ISBN (`R.mesmo_livro`); o ref é o número da Open Library, `gb:<id>` ou `isbn:<ISBN-13>` (`R.ref`). Lendo = Quero ler com `pagina` (`R.lendo`); o Lido zera a página. (0.50.0)
- Categorias são por tipo; com **Categorias únicas** ligado todos os tipos têm a mesma lista (as de mesmo nome viram uma ao ligar), e o filtro de categoria da aba **Mídias** só vale com um tipo ou com as únicas. (0.17.0, 0.5.0)
- Em **Mais › Categorias**, o **+** cria a categoria; o botão **Nova categoria** só aparece com a lista vazia; na nova, **Adicionar** e **Adicionar outra**. O Nome é o primeiro campo da janela e nunca fecha (`NOME_CAMPO`). (0.21.0, 0.23.1, 0.48.0, 0.75.0)
- O **+** abre o Adicionar já no tipo da aba (o de **Mídias** ou o de **Concluídos**); o Falar do alto abre o Adicionar ouvindo e o nome falado vai para a busca. (0.27.0, 0.22.0)
- O sensor `sensor.odisseia_proximo_episodio`, o `texto_agora` e os Novos episódios do **Agora** contam também as séries em Visto, pela mesma data. (0.44.14)
- Apagar pela conversa tem Desfazer por 30 minutos (`desfazer_apagar`); capas apagadas vão para o lixo por um dia. (0.18.0, 0.10.0)
- Buscar e listas misturam TMDB, IGDB e Open Library; uma fonte que falha fica de fora se outra deu certo; jogos só com a conta do IGDB posta. (0.4.0)
- Numa casa nova, **Marcar quem vê** começa desligado; os testes começam como casa que já usava. (0.22.0)
- **Novidades dos jogos** (`ajustes.novidades`, desligada de início; só com o Usar IA e os jogos ligados: `R.novidades_ligadas`): a IA de pesquisar procura as dos jogos acompanhados (Quero jogar sozinhos; Jogado só com o Acompanhar e o histórico ligado), guarda em `/data/novidades.json` (600) e a tela, a ficha e a ferramenta `novidades` leem dali; 3 dias de cache, 8 jogos por conferência, o Conferir a cada (`nov_cada`: de 1 a 365 dias, ou 0, só quando pedir, como o `pre_cada`: `regras.cada_vale`; `nov_hora`) e o aviso (`nov_aviso`, `nov_para`: ninguém de início, `nov_grandes`) pelo `avisos.py`. (0.52.0)
- **As lojas de jogos** (0.54.0): uma chave por loja (`loja_<id>`, desligada de início; só com os jogos ligados). Desligada, nada dela chama lá fora (nem laço, nem ferramenta, nem busca). A senha nunca fica guardada; a sessão ou a chave só em `/data/lojas.json`, nunca na tela (só o `fim`) nem no Registro. Só leitura: nunca comprar, mudar ou instalar. A sessão que acaba pede para conectar de novo; a loja que mudou o acesso mostra «A X mudou o acesso» só nela. Nada entra sozinho na lista: a Biblioteca mostra, a pessoa escolhe (`bib_mover`). Os preços (`precos`) e o Grátis na Epic (`gratis`) têm a chave deles e os avisos pelo `avisar_para`, como as Novidades. Na Epic e na GOG (0.55.0), no Xbox e na Amazon (0.56.0), a pessoa entra no site da loja (`entrar`, o botão **Entrar na X**) e cola o código ou o endereço do fim; fica só o refresh token, renovado a cada leitura. A EA (0.57.0): o texto do acesso, que vale poucas horas e não renova (lido ao conectar; depois, entrar de novo). A Ubisoft (0.57.0) é a única com e-mail e senha: vão só no pedido do Conectar (nunca no Registro nem em arquivo); o bilhete das 2 etapas fica no `pendente` até o código; depois, só o `rememberMeTicket`. Testes só com `tests/lojas_falsas.py` e jogos inventados.
- **Claude e Gemini pelo CorrerIA** (0.59.0): com `ajustes.correria` e o `share/correria/central.json`, `ia_centrais` põe `correria.claude` e `correria.gemini` (o nome «Claude pelo CorrerIA», o mesmo dos 8 apps) nas caixas Para conversar e Para ler fotos; na de pesquisar (0.64.0), só com o CorrerIA que pesquisa (o `pesquisar` do central.json; o `_ia_pedir` manda o `pesquisar` ao `central_ia.gerar`); a vazia com a de conversar pelo CorrerIA que não pesquisa para com o `SEM_BUSCA_CENTRAL`. Toda chamada à IA passa pelo `ia_chamar` → `_ia_pedir` (o único `ai_task.generate_data` e o único `central_ia.gerar`; o `test_o_caminho_unico` confere). A escolhida que saiu fica escolhida (`saiu` no `ia_info`, só o nome na caixa), nunca outra no lugar. A IA simulada (`simulada()`) faz as vezes só da do Home Assistant. O Uso da IA é o `UsoIA` (o `uso.py` é igual ao do CorrerIA).
- **Gráficos** (0.53.0): cada gráfico dos Gráficos traz `frase` e `sinal` (`ruim`, `bom`, `neutro`) e leva a uma ação; contagem parada não entra. Os de `rel: true` (`SO_RELATORIO`: gêneros, plataformas, categorias) só no Relatório. O que está parado usa o log do andamento (`prog_registrar` no `salvar`, nunca segura a gravação) e, antes dele, o `atualizado`. A ferramenta `indicadores` (`relatorio.indicadores`, os ids no DOCS) sai das mesmas funções da tela; com `graficos: true`, menos de 6 KB.
- **Guardar o que foi concluído** (`ajustes.historico`) começa ligado; desligado, `R.visiveis` esconde os vistos de tudo (tela, gráficos, IA, CorrerIA, sensores) sem apagar. Desligado, nada oferece Visto, Jogado ou Lido (0.51.2): a ficha sem a Situação (o livro com o Andamento: Quero ler e Lendo), a lixeira diz «Terminou? Sai da lista.», e as ferramentas sem a `situacao` e com os textos do `SEM_HISTORICO_TROCA` e do `SEM_HISTORICO_DESC`. O **Mostrar itens** do Relatório começa desligado (o aparelho lembra, `odisseia-rel-itens`). (0.49.0)
- No **Concluídos**, **Agrupar por Nenhum** é um grupo só ("Títulos") e o Abrir/Fechar tudo dos grupos aparece mesmo assim. (0.48.0)
- **Ordenar por** (0.84.0): `filtrados()` não ordena; quem ordena é o `ordenarPor`, dentro de cada grupo. De início, Mídias vai pelo `criado` e Concluídos pelo `visto_em`, os mais novos primeiro; o toque no escolhido inverte, e o título sem o dado fica no fim. **Capas** no computador é a parede (`cartazTit`, a peça do Adicionar); no celular, a linha com a capa.
- **`visto_em`** muda pela ficha, pelo Alterar vários e pelas ferramentas `marcar` e `marcar_varios` (`data`), só no que está `visto` e até hoje. O Desfazer de vários devolve o andamento de cada um (`antes`). (0.84.0)
- Categorias com cor (uma das 12 da paleta); sem cor, `R.cor_livre`; escolher a categoria no título fecha a janela da escolha. (0.4.0, 0.5.0)

## Conversa com o dono

Respostas curtas, em português. Ao terminar uma mudança: o que mudou, a versão e se está publicado. Ele usa o app do Home
Assistant no Android: pense no Voltar do celular, no teclado e na câmera.
