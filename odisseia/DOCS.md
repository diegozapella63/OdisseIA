# OdisseIA

Os filmes, as séries, os jogos e os livros da casa: o que cada pessoa quer ver, jogar ou ler, o que já terminou, onde parou, o que vai sair, onde assistir no Brasil e em que plataformas jogar.

## Primeiro passo: a chave do TMDB

Na casa nova, o **Agora** mostra **Vamos começar**: conectar as contas, adicionar o primeiro título, ligar os livros ou importar um backup. O cartão some com o primeiro título.

Os filmes, as séries, as capas e onde assistir vêm do [TMDB](https://www.themoviedb.org/), de graça, para uso pessoal:

1. Crie uma conta no [TMDB](https://www.themoviedb.org/signup).
2. Em [Configurações › API](https://www.themoviedb.org/settings/api), peça uma chave de **uso pessoal** (Developer).
3. No OdisseIA, em **Mais › Configurações › Integrações › Filmes e séries (TMDB)**, cole a **Chave da API** ou o **Token de leitura da API** e toque em **Salvar e testar**.

A chave fica só no app (em `/data/segredos.json`); a tela mostra só o fim dela. Ela não vai no Exportar nem no Backup.

## Os jogos: a conta do IGDB

Os jogos e as capas deles vêm do [IGDB](https://www.igdb.com/), da Twitch, de graça:

1. Entre no [Twitch Developers](https://dev.twitch.tv/console) com uma conta da Twitch (ela precisa da verificação em duas etapas ligada).
2. Em **Aplicativos › Registrar seu aplicativo**: um nome qualquer, o endereço `http://localhost`, a categoria **Application Integration** e o tipo de cliente **Confidencial**.
3. Abra o app criado, copie o **Client ID** e toque em **Novo segredo** para ter o **Client Secret**.
4. No OdisseIA, em **Mais › Configurações › Integrações › Jogos (IGDB)**, cole os dois e toque em **Salvar e testar**.

Os dois ficam só no app (em `/data/segredos.json`), como a chave do TMDB. Os nomes e as sinopses dos jogos vêm em inglês: o IGDB não tem português.

## Agora

O **ingresso** que abre a tela mostra quantos episódios, filmes e jogos saem hoje: os episódios das séries da lista, os filmes em Quero ver que estreiam e os jogos em Quero jogar. Sem nada hoje, o ingresso mostra o próximo que vai sair, com o dia. Sem nada com data, mostra quantos títulos há na lista. Embaixo, quantos estão na lista e quantos em andamento (as séries em **Continuar vendo**, os livros em **Lendo** e os jogos em **Jogando**), as mesmas contas do **Relatório**.

Os cartões fecham num toque no título; **Fechar tudo** e **Abrir tudo**, à direita, logo antes deles, fecham ou abrem todos de uma vez. No fim, a **Ordem dos cartões** muda a ordem e esconde os que a casa não usa.

O número em vermelho ao lado do **Agora**, na barra de baixo e na do lado, é quantos jogos há em **Novidades para ler**. Sem nenhum, ou com esse cartão escondido na Ordem dos cartões, ele não aparece.

- **Continuar vendo**: as séries em Quero ver com algum episódio visto, com o episódio em que parou e quantos já saíram e faltam. O botão com o episódio (**✓ T2 E6**) marca o seguinte como visto; o aviso tem o **Desfazer**.
- **Continuar lendo**: os livros em **Lendo**, com a página.
- **Continuar jogando**: os jogos em **Jogando**.
- **Acompanhando**: os jogos já terminados que a casa segue de olho nas atualizações e nas expansões.
- **Novidades para ler** (com as Novidades dos jogos ligadas): os jogos acompanhados com novidade que ninguém da casa leu ainda, cada um com quantas são («2 novas»). Tocar abre a ficha direto na seção **Novidades**. A novidade conta como lida quando aparece na tela; aí a linha sai, também nos outros aparelhos.
- **Novos episódios**: as séries da lista com episódio saindo nos próximos 30 dias.
- **Vão sair**: os filmes em Quero ver e os jogos em Quero jogar que ainda não saíram, com a data. A do filme é a da estreia no Brasil: nos cinemas ou, sem cinema, no streaming. Sem a data daqui, vale a principal do TMDB.
- **Grátis na Epic** (com o Grátis na Epic ligado): os jogos grátis de agora na Epic Games Store, com a data de fim («até 28/11»); tocar abre a página da loja.
- **Em promoção** (com o Menor preço ligado): os jogos que vocês querem que estão perto do menor preço de todos.
- **Quero ver**, **Quero jogar** e **Quero ler**: o que a casa quer ver, jogar e ler (os mais recentes; **Ver todos** abre a aba **Mídias**). No fim da linha, um toque começa: **Jogando** num jogo, **Lendo** num livro, o próximo episódio numa série e **Visto** num filme, com o **Desfazer**. No computador, os títulos ficam em duas colunas.

**O que ver hoje**, no fim do cartão **Quero ver**, sorteia um filme ou uma série que ninguém começou e que já estreou. O que está numa assinatura ou de graça tem o triplo da chance. Na janela:

- **Quem** (com o **Marcar quem vê** ligado): começa com quem está em casa, pelo Home Assistant. Entram os títulos marcados para todos os escolhidos e os que não têm ninguém marcado.
- **Tempo**: **Qualquer**, **Até 1h30**, **Até 2h** ou **Outro**, de 10 a 600 minutos. Vale o filme inteiro ou um episódio da série. O filme sem a duração não entra quando há um tempo; o episódio sem ela conta como 1 hora.
- **Idade** (0.89.0): só os que têm a idade indicada até a escolhida. Começa com a do **Filtros** das Mídias. O título sem a idade fica de fora.
- **Só nos streamings da casa** (0.88.0): com algum marcado em **Streamings da casa**, o sorteio usa só o que está neles, por assinatura ou de graça, e diz em qual. Sem nada neles, o botão **Streamings da casa** abre a escolha.
- **Sortear outro** passa por todos antes de repetir. **Ver a ficha** abre o título; o Voltar traz o sorteio de volta.

## Adicionar (o + no meio da barra)

No computador, o botão laranja **Adicionar** fica no alto, à direita; no celular, é o **+** no meio da barra. Em toda tela ele se chama **Adicionar** e faz o que a tela pede: em **Mais › Categorias**, cria uma categoria; nas outras, abre o Adicionar dos títulos.

Abre nas **listas prontas**: **Em alta**, **Mais populares**, **Mais bem avaliados**, **Coleções** e **Estreias** (os filmes nos cinemas do Brasil; nas séries, as que estão no ar). Nos jogos, a popularidade do IGDB (**Em alta** e **Mais jogados**), os **Mais bem avaliados**, as **Coleções** e os **Lançamentos** dos últimos 90 dias. **Mostrar mais** traz a próxima página. Para procurar, escreva o nome: os filmes e as séries no TMDB, em português; os jogos no IGDB. **Tudo**, **Filmes**, **Séries**, **Jogos** ou **Livros** filtra (Tudo mistura os que têm a conta conectada). Se uma das fontes não responde, o que as outras acharam aparece assim mesmo, com o **Tentar de novo**. Aberto das Mídias com um Tipo escolhido nos Filtros, ou de uma aba do Concluídos, o Adicionar já vem nesse tipo. Um jogo que não aparece pelo nome também é achado pelo link da página dele no IGDB (igdb.com/games/…), colado na busca.

Com a IA ligada, em cima das listas ficam **Colar mensagem** e **Ler com IA**. O **Colar mensagem** abre a caixa para colar uma mensagem (do WhatsApp, de um e-mail, de uma anotação) e o **Ler com IA** dela manda o texto. O **Ler com IA** do Adicionar escolhe uma foto (capas, pôsteres, caixas, lombadas, um print de streaming ou uma lista escrita). A IA acha os títulos, e eles aparecem em capas, como na busca, com o **Quero ver** e o **Já vi**. O que ela leu e não achou aparece embaixo, para procurar pelo nome. **Ver as listas prontas** volta às listas. Nada entra na lista sem o seu toque.

O **Escrever à mão** põe um título sem buscar em lugar nenhum: o nome e, se quiser, o ano, os gêneros, a sinopse e o que é de cada tipo (a duração do filme, as temporadas da série, as plataformas do jogo, o autor e as páginas do livro). A **Foto da capa** é opcional: uma foto do aparelho, em JPG ou PNG. Na ficha dele, o **Editar** muda o que você escreveu e a foto.

Em cada capa:
- **Já vi** (o visto; num jogo, **Já joguei**): põe na lista como **Visto** (**Jogado**). Numa série, marca a série inteira, até o último episódio que saiu. O que ainda não saiu não tem esse botão.
- **Quero ver** (o marcador; num jogo, **Quero jogar**): põe na lista.
- Tocar na capa abre o título (fora da lista, ele entra como Quero ver). O Voltar do celular volta para a lista.

O que já está na lista mostra a situação no canto da capa.

## Categorias

Em **Mais › Categorias** ficam as categorias da casa, uma lista para cada tipo (até 40 em cada), cada uma com uma cor. O **Adicionar** do alto (no celular, o **+** da barra), nessa tela, cria uma: o nome, o tipo (Filmes, Séries, Jogos, Livros) e a cor (começa numa cor que nenhuma usa); uma lista vazia tem a **Nova categoria** no fim; tocar numa categoria muda o nome e a cor, ou apaga pela lixeira do pé (os títulos ficam sem categoria). O **Procurar** no alto mostra só as categorias com o que você escreveu (sem ligar para acento nem maiúscula; o nome do tipo, como Filmes, mostra a lista toda dele); o X limpa. Ao lado, **Fechar tudo** e **Abrir tudo** fecham ou abrem as listas de todos os tipos. No título, a categoria aparece na cor dela; **Nova** cria uma ali mesmo. As Mídias e os Concluídos filtram pela categoria. Na janela da nova, o **Adicionar e abrir outro** grava e deixa a janela aberta para a próxima.

**Menu do lado**: no computador, o botão ao lado do nome do app recolhe o menu, e a tela ganha a largura. Ficam os ícones, com o número vermelho no canto; passe o mouse para ver o nome da tela. O mesmo botão abre de novo, e o aparelho lembra.

No computador, as categorias ficam também na barra lateral, cada uma com a cor e quantos títulos tem. Um toque na categoria abre a aba **Mídias** só com os títulos dela. O **Procurar** em cima da lista acha a categoria pelo nome, sem ligar para acento nem maiúscula. Criar, mudar e apagar continua em **Mais › Categorias**.

### Categorias únicas

Em **Configurações › Opções › Categorias**, a chave **Categorias únicas** troca as listas de cada tipo por uma só, que vale para tudo. Ao ligar, as categorias de mesmo nome se juntam (os títulos vão junto); ao desligar, cada tipo fica com uma cópia.

## Coleções

As sagas de filmes e as séries de jogos aparecem na busca com a etiqueta **Coleção**, na lista pronta **Coleções** (as sagas dos filmes mais populares e mais bem avaliados) e no botão **Coleção** embaixo da capa de um filme que faz parte de uma. Na capa da coleção, o ✓ marca todos os já lançados como Visto (Jogado), e o marcador, todos como Quero ver (jogar), sem abrir. A coleção abre com todos, na ordem em que saíram: **Quero ver todos** (**Quero jogar todos**) põe os que faltam na lista; **Já vi todos** (**Já joguei todos**) põe os que já saíram como Visto (e marca como Visto os que já estavam na lista). Numa série de jogos entram os jogos de verdade: as remasterizações, os pacotes e os conteúdos extras ficam de fora. Antes, a **Categoria de todos** escolhe a categoria que todos ganham (os novos e os que já estavam na lista); cada capa que já está na lista mostra a categoria dela, para mudar uma a uma.

## O título

Cada campo da janela (Situação, Categoria, Quem, Onde assistir, Sinopse…) fecha e abre pelo título, com a seta no canto; fechado, o escolhido aparece ao lado do título (**Situação · Quero ver**, **Parou em · Temporada 1 · Episódio 3**), e o aparelho lembra os fechados, em todos os títulos. No computador, os campos curtos ficam lado a lado.

- **Situação**: Quero ver ou Visto (num jogo, Quero jogar, **Jogando**, **Acompanhando** ou Jogado; num livro, Quero ler, **Lendo** ou Lido). Mudou sem querer? O aviso tem o **Desfazer**. Em **Mídias**, o botão no fim da linha troca a situação sem abrir a ficha. Visto numa série marca até o último episódio que saiu. A série em Quero ver com algum episódio visto aparece em **Continuar vendo**, no Agora; o jogo em Jogando, em **Continuar jogando**.
- **Visto em** (num jogo, **Jogado em**; num livro, **Lido em**): o dia em que a casa viu, no que já foi concluído. Toque na data para mudar, até hoje. Os Gráficos, o Relatório, o sensor do mês e a ordem dos Concluídos usam esse dia.
- **Menor preço** (num jogo em Quero jogar, com o Menor preço ligado): o melhor preço de agora, a loja e o desconto, e o menor preço de todos.
- **Parou em** (séries): a temporada e o último episódio visto. **Vi o T2 E6** marca o seguinte. No último episódio de uma série que acabou, ela vira **Visto** sozinha.
- **Cada um no seu** (séries, com o **Marcar quem vê** ligado e duas pessoas ou mais em **Quem**): cada pessoa marca onde parou. Vem desligado. Ligado, o **Parou em** ganha uma linha por pessoa, com o episódio de cada uma: toque na pessoa para marcar o dela. No começo, todos ficam onde a casa parou. O **Continuar vendo** e o botão do próximo episódio são os de quem está na tela. Quem não está em **Quem** vê o episódio de quem está mais à frente, o mesmo dos Gráficos, do Relatório e dos sensores. A série vira **Visto** quando todos chegam ao fim. Pela Conversa e pelo CorrerIA, diga de quem é: «o Beto viu o próximo de Mar Alto».
- **Categoria**: Sem categoria ou uma das categorias da casa do tipo do título, com a bolinha na cor dela. As categorias são criadas em **Mais › Categorias**.
- **Quem**: quem da casa quer ver ou viu (as pessoas do Home Assistant); **Todos** marca a casa toda. Liga e desliga em **Configurações › Opções › Quem vê** (numa instalação nova, começa desligado).
- **Idade indicada** (0.89.0): a etiqueta colorida ao lado do ano, a mesma da capa. É a classificação do Brasil, pelo TMDB. Se o cinema e o streaming têm idades diferentes, vale a maior. Quando o TMDB não tem a do Brasil, a ficha diz «Sem idade indicada no Brasil», e a capa não mostra nada. Os títulos que já estavam na lista ganham a deles aos poucos (até 30 a cada meia hora); o **Atualizar** da ficha busca na hora.
- **Onde assistir**: no Brasil, por assinatura, grátis, para alugar ou comprar. Dados da JustWatch, pelo TMDB. Num jogo, **Onde jogar**: as plataformas, pelo IGDB.
- **Notas**: o que a casa achou, quem indicou (até 2.000 letras). Sem conexão, o que você escreveu fica no aparelho e vai quando ela volta. Se duas pessoas escrevem na mesma nota, ficam os dois textos.
- **Atualizar** busca de novo no TMDB ou no IGDB (o app já atualiza sozinho: as séries que a casa vê ou quer ver e os jogos que ainda vão sair, uma vez por dia; o resto, uma vez por semana).
- **Apagar** (a lixeira do pé) tira o título da lista. O **Desfazer** do aviso põe de volta, com as notas e o episódio.

## Mídias e Concluídos

A aba **Mídias** tem os filmes, as séries, os jogos e os livros da casa, e filtra a lista pelo nome e, em **Filtros** (que fecha e abre), pelo tipo, pela situação (o que a casa quer, o que está em andamento, os jogos em **Acompanhando** e os concluídos), pela categoria (também **Sem categoria**; ativa depois de escolher Filmes, Séries ou Jogos, porque as categorias são de cada tipo), pela pessoa e, com algum dos **Streamings da casa** marcado, pelo que **Dá para ver agora** (os filmes e as séries que estão neles) e pela **Idade** (de Livre a 18: só até a escolhida; o título sem a idade indicada, os jogos e os livros ficam de fora). **Concluídos** mostra o que está salvo como visto, jogado ou lido, o mais recente primeiro, numa aba para cada tipo, também com o **Procurar**, e com a categoria em **Filtros** (que fecha e abre; em **Criar categorias…**, a tela das categorias). Fechado, o **Filtros** mostra ao lado o que está escolhido. O **Filtros** e o **Agrupar por** ficam num cartão só, embaixo da busca, um embaixo do outro. No celular, eles começam fechados, para a lista aparecer logo; no computador, abertos (o Filtros, só numa tela larga).

Nos dois, no cartão do alto, um embaixo do outro:
- **Agrupar por** (logo embaixo do Filtros): **Categoria** (na ordem das categorias; Sem categoria no fim), **Gênero** (o primeiro gênero de cada título) ou **Nenhum** (de início; a lista num cartão só, **Títulos** em Mídias e o nome do tipo em Concluídos). Cada grupo é um cartão, com o ícone (a categoria na cor dela), quantos títulos tem, e fecha num toque. O **Abrir tudo** e o **Fechar tudo**, ao lado do Procurar, abrem e fecham todos; o título Agrupar por fecha o bloco (com o escolhido ao lado). O aparelho lembra.
- **Ordenar por**: **Adicionado** (de início, o último que entrou na lista primeiro), **Nome**, **Ano** ou **Duração** (quando algum título tem a duração). Em Concluídos, a primeira é **Visto em**, **Jogado em** ou **Lido em**. A seta no escolhido mostra o lado da ordem, e o toque nele inverte. O título sem o ano ou sem a duração fica no fim. Vale dentro de cada grupo. Fecha como o Agrupar por, com o escolhido ao lado. O aparelho lembra.
- **Ver como**: **Capas** ou **Lista** (a lista menor, sem as capas, um título por linha). No computador, Capas mostra as capas grandes, lado a lado, com o nome embaixo; o botão da situação e o do próximo episódio ficam em cima da capa. Fecha como o Agrupar por, com o escolhido ao lado. O aparelho lembra.

Na lista:
- **A categoria em cada linha**, na cor dela: o toque abre só a escolha da categoria daquele título. Sem categoria, a linha não mostra nada; a categoria se escolhe na janela do título ou no **Selecionar**.
- **Quem**: a bolinha de cada pessoa, na cor dela (a mesma do placar dos Gráficos). Com a CronologIA instalada, a cor de cada pessoa é a que ela tem lá; quem não está lá fica com uma cor da ordem da casa na bolinha. Os botões das pessoas que estão na CronologIA (em **Quem**, **Quem recebe**, **Alterar** e no filtro **Quem** das Mídias) têm o pontinho na cor da pessoa e, escolhidos, o fundo clarinho nessa cor; os das outras ficam como antes.
- **Selecionar**: toque nos títulos (ou segure o dedo num) e **Alterar** muda de uma vez a **Situação** (Quero ver ou Visto, com o dia em que viu), a **Categoria** e **Quem**; cada campo começa em **Manter**. **Apagar** tira os títulos marcados da lista. Depois, o aviso tem o **Desfazer**, que volta cada um como estava, com o episódio. Uma seleção é de um tipo só (as categorias são de cada tipo). O Voltar do celular sai do Selecionar.

## Os livros

Ligue em **Configurações › Opções › O que controlar › Livros**. Os livros vêm do [Google Books](https://books.google.com) (pelo nome e pelo autor, com os em português na frente) e da [BrasilAPI](https://brasilapi.com.br) (pelo código de barras, nas editoras do Brasil), com a [Open Library](https://openlibrary.org) de reserva. Tudo de graça e sem conta.

No **+**, em **Livros**, escreva o nome, o autor ou o ISBN (o número embaixo do código de barras), toque em **Ler código de barras** e aponte a câmera para o código, ou em **Foto do código** e tire uma foto dele (ou escolha uma da galeria). Vêm a capa, a sinopse, o autor, o ano, as páginas e a editora.

A câmera ao vivo só abre com o Home Assistant num endereço seguro (https), como o do Home Assistant Cloud. Sem ele, o **+** mostra só a **Foto do código** (a câmera do celular abre do mesmo jeito) e a busca pelo número. Um livro que nenhuma das fontes tem não aparece na busca: use o **Escrever à mão**. Os livros não têm listas prontas nem coleções.

As situações são **Quero ler**, **Lendo** e **Lido**. Em **Lendo**, marque na ficha a página em que parou: ela mostra «página 120 de 240», quantas faltam e o anel com o quanto já foi lido (o total também se muda, se a edição da casa tem outro número de páginas); o **Agora** mostra o cartão **Continuar lendo**. O que a página anda conta nas **Páginas lidas por mês** dos Gráficos (passar a Lido conta o que faltava; voltar a página desconta).

**A chave do Google Books** é opcional, em **Configurações › Integrações › Livros (Google Books)**. Sem ela, vale a cota grátis do Google dividida com todo mundo, que costuma acabar cedo; aí a busca pelo nome vai à Open Library. Com a chave da casa (crie um projeto no [Google Cloud](https://console.cloud.google.com/apis/library/books.googleapis.com), ligue a Books API e crie uma chave de API), a cota é só da casa. A chave fica em /data, com acesso só do app; a tela só mostra o fim (••••1234).

## O que controlar

Em **Configurações › Opções › O que controlar**, ligue as séries, os filmes, os jogos e os livros (pelo menos um; os livros começam desligados). O que fica desligado some da tela e do CorrerIA (as ferramentas dele também saem da lista), não pede mais nada ao TMDB, ao IGDB ou à Open Library e, com os sensores ligados, tira os dele do Home Assistant (sem as séries, o das séries em andamento e o do próximo episódio; sem os jogos, o do próximo jogo); nada é apagado, e volta ao ligar de novo.

## Guardar o que foi concluído

Em **Configurações › Opções › Concluídos** (ligado de início). Ligado, o que a casa viu, jogou ou leu fica no **Concluídos**, nos gráficos e no relatório. Desligado, o OdisseIA serve só para o que está acontecendo agora: o título só está na lista, sem **Visto**, **Jogado** ou **Lido**. A ficha fica sem a **Situação** (a série anda pelo **Parou em**; o livro, pelo **Andamento**: **Quero ler** ou **Lendo**); terminou, a lixeira tira da lista («Terminou? Sai da lista.»), e o último episódio de uma série que acabou também tira ela da lista, com **Desfazer**. O **Concluídos** sai da barra de baixo e da lateral (na barra de baixo, os **Gráficos** ficam no lugar dele e saem do **Mais**), os concluídos saem da **Situação** dos filtros e o **Já vi** sai do **+**. Os gráficos, o relatório, a Conversa, o CorrerIA e os sensores também deixam de lado o que foi concluído (os Gráficos ficam sem o **Entraram e concluídos**; o `indicadores`, sem o `fila_mes`, o `entraram` e o `concluidos`). O que já estava concluído não é apagado: fica guardado e volta ao ligar de novo.

## Gráficos e Relatório

No **Mais** (no computador, na barra lateral):

- **Ordem dos cartões** (0.61.0): o botão no fim do **Agora**, dos **Gráficos** e do **Relatório** abre a lista dos cartões daquela tela. Arraste um pela alça para mudar a ordem; a chave **Mostrar** esconde ou mostra. Cada tela tem a sua ordem, que vale para todos da casa; a do Relatório vale também no PDF. **Voltar à ordem de sempre**, embaixo na janela (apagado na ordem de sempre), desfaz só a ordem.
- **Gráficos** (0.53.0): o que pede atenção. Cada gráfico tem uma frase que diz se está bom ou ruim (a bolinha vermelha, verde ou cinza). O **Resumo** (na lista, em Quero ver, concluídos, com o anel de quantos de quantos, e as séries e os livros em andamento); o aviso dos **Jogos sem plataforma** (os jogos com mais de uma plataforma e nenhuma escolhida); **Entraram e concluídos** (mês a mês, quantos entraram na lista e quantos foram concluídos: a fila cresceu, diminuiu ou ficou do mesmo tamanho; o que entrou já concluído não passou pela fila; sem nada no período, o cartão diz só quando o gráfico aparece; com o Guardar o que foi concluído desligado, ela some); **O que está parado** (as séries e os livros em andamento que não andam há mais de um mês, o mais parado primeiro); **Há quanto tempo esperam** (o que está em Quero, de «Até 1 mês» a «Mais de 1 ano»: ruim com a metade ou mais esperando há mais de 6 meses, bom com até um quarto; o que ainda não saiu não conta); **Por tipo**, **Episódios por mês** (0.58.0: os episódios marcados como vistos em cada mês) e **Páginas lidas por mês** (os livros em Lendo), os dois com a frase do último mês fechado contra o de antes (mais é bom, menos é ruim), os **Gêneros** de cada tipo («Gêneros dos filmes», «Gêneros dos livros»…) e, também de cada tipo, **quem vê** («Quem vê mais filmes», «Quem joga mais», «Quem lê mais»: o placar, com a bolinha de cada pessoa na cor dela e quem está na frente; com uma pessoa só, só ela e o número). Os cartões só mostram: dentro deles não há nada para tocar. Os gêneros e as plataformas vêm em português, e os iguais viram um (Adventure e Aventura; PC e Windows; PS5 e PlayStation 5). Em **Filtros** (que fecha e abre), o **Período** (Este mês, Mês passado, Últimos 3 meses, Este ano, Último ano, Tudo ou **Outro**, com o **De** e o **Até**; um título entra pela data em que foi concluído; no Quero ver, pela data em que entrou na lista; a fila mostra os meses dele, e o parado e a idade são de hoje) e o **Tipo**; com um tipo escolhido, só os cartões dele. No computador, em duas colunas.
- **Onde a casa joga ou assiste**: na janela do jogo, toque na plataforma em que a casa joga (num filme ou série, no serviço em que assiste; tocar de novo tira). O Relatório conta por ela, nunca por todas as plataformas em que o jogo saiu; com uma só, vale ela. Sem nenhuma, o título conta em **Sem plataforma** (jogos) ou **Sem serviço** (filmes e séries).
- **Relatório**: os mesmos gráficos (todos os dos Gráficos, também os que esperam ter histórico) e, só nele, **onde a casa assiste ou joga** («Onde assisto os filmes», «Plataformas dos jogos»; sem os livros) e as **Categorias**, com o cabeçalho dos relatórios dos apps e a marca da CorrerIA Code. No alto, o **Filtros** (o dos Gráficos, que fecha pelo título), com o **Período**, o **Tipo** (também com o **Outro**) e o **Mostrar itens** (desligado de início; o aparelho lembra: lista os títulos de cada tipo, com a situação e a data). Embaixo dele, sempre à vista, o **Baixar PDF** (o relatório igual ao da tela, com o período no alto, `relatorio-da-jornada-<data>.pdf`; com todos os cartões escondidos, ele fica apagado). Os cartões do relatório ficam sempre abertos, sem a seta. No fim, a **Ordem dos cartões** (0.87.0): com o **Mostrar itens** ligado, a lista de cada tipo é mais um cartão dela.

O **O que está parado** e o CorrerIA sabem quando cada série e cada livro andaram pelo `/data/andamento.json` (0.53.0): os episódios marcados e as páginas lidas de cada dia, dos últimos 400 dias, gravado de uma vez e só para o app. O que andou antes dele conta pela última mudança do título. Voltar um episódio, o **Já vi** de uma série pela metade e o **Lido** não contam.

## Streamings da casa

Em **Configurações › Opções › Streamings da casa**, marque os que a casa assina. Aparecem os mais comuns do Brasil e os que estão em algum título da lista. Com pelo menos um marcado:

- **O que ver hoje** sorteia só o que está neles, por assinatura ou de graça. O que é só para alugar ou comprar fica de fora.
- Em **Mídias**, o **Filtros** ganha **Dá para ver agora**. Jogos e livros não têm streaming: ficam de fora desse filtro.
- **Avisar no celular** (desligado de início) manda um aviso quando um título do **Quero ver** entra num dos marcados: uma vez por título e streaming, no **Horário** escolhido, no máximo um aviso por dia. O que já estava num streaming quando você o marcou não avisa.

A ficha de cada título continua mostrando todos os lugares. Sem nenhum marcado, nada muda.

**Com o GerencIA** 1.203.0 ou mais novo, as assinaturas ativas de lá já vêm marcadas, com **GerencIA** no botão. O GerencIA manda só os nomes, nunca valores, datas nem cartões, e o OdisseIA guarda só os que são streaming. O que você marcar ou desmarcar aqui vale mais. Uma assinatura nova entra marcada sozinha, e uma cancelada sai. O OdisseIA confere a cada dez minutos; com o GerencIA fechado, vale a última leitura.

## O que sai: o aviso no celular

Em **Configurações › Opções › O que sai**, o **Avisar no celular** (desligado de início) manda um aviso no dia em que sai um episódio, um filme ou um jogo da lista, com uma linha para cada um. É um aviso por dia, a partir do **Horário** escolhido; no dia em que nada sai, nenhum.

- **Quem recebe**: as pessoas da casa, nos celulares do app Home Assistant ligados a elas em Configurações › Pessoas. Com o **Marcar quem vê** ligado, cada pessoa recebe o que está marcado para ela e o que não tem ninguém marcado.
- **Testar no meu celular** manda um aviso de exemplo para quem está na tela.
- Se o Home Assistant não aceitar o aviso, o OdisseIA tenta de novo a cada meia hora, no mesmo dia.

## O que sai na agenda da casa

Com a [CronologIA](https://github.com/diegozapella63/cronologia-ha) 1.228.0 ou mais nova, os episódios, as estreias dos filmes e os lançamentos dos jogos dos próximos 30 dias aparecem na agenda, no dia em que saem, só para ler. Ligue na CronologIA, em **Mais › Configurações › Integrações › OdisseIA**. Aqui não há nada para ligar: o OdisseIA deixa a lista em `share/odisseia/integracao.json`, com os nomes de **Quem** só quando o **Marcar quem vê** está ligado.

## Novidades dos jogos

Em **Configurações › Opções › Novidades dos jogos** (desligada de início; aparece com o **Usar IA** e os **Jogos** ligados). Ligada, a IA procura na internet as novidades dos jogos que a casa acompanha: atualizações, temporadas, expansões, eventos, o fim dos servidores e anúncios, cada uma com um resumo curto, a data que a fonte diz (sem data, fica sem) e o link da fonte. Só as dos últimos 6 meses e as já anunciadas para a frente, até 4 por jogo. A busca vai pela IA **Para pesquisar na internet** (Integrações › IA) e conta no **Uso da IA**.

- **Quem é acompanhado**: os jogos em **Quero jogar** entram sozinhos. Na ficha de um jogo, **Deixar de fora** tira ele das conferências e **Acompanhar** põe de volta; um **Jogado** só entra com o **Acompanhar** e com o **Guardar o que foi concluído** ligado.
- **Mais › Pesquisas da IA**: os jogos acompanhados, primeiro os que têm novidade **Nova** (as que apareceram desde a última vez que você abriu o jogo); embaixo, os **Deixados de fora**. Tocar num jogo abre a ficha. No alto, o **Procurar** (pelo nome do jogo), com o **Abrir tudo** e o **Fechar tudo** dos cartões ao lado. Em **Conferir novidades**, **Os que faltam** procura de uma vez, até 8 jogos por vez, os mais antigos primeiro, e os conferidos há menos de 3 dias ficam para a próxima; **Todos** confere de novo também os de há pouco, ainda até 8 por vez. **Limpar** apaga as novidades achadas de todos os jogos (o Acompanhar e o Deixar de fora ficam).
- **Na ficha do jogo**, a seção **Novidades**: o que foi achado, **Buscar novidades** (ou **Buscar de novo**) e **Acompanhar** ou **Deixar de fora**.
- **Conferir a cada** (Só quando eu pedir, Todo dia, A cada 3 dias, Toda semana, A cada 15 dias, Todo mês ou **Outro**, de 1 a 365 dias; de início, Toda semana) e o **Horário**: a conferência sozinha dos jogos acompanhados.
- **Avisar no celular** (desligado de início): depois de cada conferência sozinha, um aviso só, com os jogos que tiveram novidade nova, uma linha de cada; tocar abre as **Pesquisas da IA**. **Avisar de**: **Grandes** (temporada nova, expansão e fim dos servidores; de início) ou **Todas**. **Quem recebe**: as pessoas da casa (os celulares de cada uma são os do app Home Assistant ligados a ela em Configurações › Pessoas); ninguém escolhido de início, e sem ninguém não há aviso (a conferência acontece). **Testar no meu celular** manda um aviso de exemplo para quem está na tela.

O que a IA achou fica em `/data/novidades.json`. Desligar as Novidades (ou o Usar IA, ou os Jogos) tira tudo isso da tela e do CorrerIA e não chama mais a IA; o que foi achado continua guardado.

## As lojas de jogos e o Menor preço

Em **Configurações › Integrações › Lojas de jogos**, com os **Jogos** ligados: as lojas num cartão só, cada uma com a sua chave (desligada de início). Desligada, a loja não é chamada: nada de laço, de ferramenta nem de busca lá fora. A senha nunca fica guardada; a chave ou a sessão de cada loja fica só em `/data/lojas.json` (só o app lê) e aparece só pelo fim (••••1234). As lojas só são lidas: o app nunca compra, muda ou instala nada.

- **Steam**: a biblioteca, as horas, as conquistas e a lista de desejos. Crie a chave grátis em [steamcommunity.com/dev/apikey](https://steamcommunity.com/dev/apikey) (em Domínio, `localhost`), cole aqui com o endereço do seu perfil (ou o número, que começa com 7656119) e toque em **Conectar**. O perfil precisa mostrar os jogos: em Privacidade, **Detalhes do jogo** como **Público**.
- **Epic**: a biblioteca e as horas (sem os DLCs nem os pacotes da Unreal). Toque em **Entrar na Epic**: o site da Epic abre numa aba nova e você entra com a sua conta (a senha fica lá). A página mostra um texto com o `authorizationCode`: copie tudo, cole aqui e toque em **Conectar** (o código vale por poucos minutos).
- **GOG**: a biblioteca e as horas do GOG Galaxy (sem os DLCs). Toque em **Entrar na GOG** e entre com a sua conta no site da GOG. No fim, a página fica em branco: copie o endereço dela (começa com `embed.gog.com/on_login_success`), cole aqui e toque em **Conectar**. As horas chegam aos poucos (20 jogos por leitura).
- **Xbox**: os jogos que você jogou (do Xbox e do PC), quando jogou, as conquistas e as horas. Toque em **Entrar na Microsoft** e entre com a conta do Xbox no site da Microsoft. No fim, a página fica em branco: copie o endereço dela (começa com `login.live.com/oauth20_desktop.srf`), cole aqui e toque em **Conectar**. O Xbox mostra o que foi jogado, não tudo o que a conta tem.
- **Amazon Games**: a biblioteca, também os jogos do Prime Gaming (a Amazon não dá as horas). Toque em **Entrar na Amazon** e entre com a sua conta no site da Amazon. No fim, a Amazon abre a página inicial: copie o endereço dela (tem `openid.oa2.authorization_code`), cole aqui e toque em **Conectar**. O app aparece na sua conta da Amazon como um aparelho do Amazon Games; **Desconectar** aqui esquece a sessão (para tirar o aparelho, use **Seus dispositivos** na Amazon).
- **EA**: a biblioteca (os jogos completos de PC) e as horas. Entre primeiro no site da EA (**ea.com**) no mesmo navegador. Depois, toque em **Pegar o acesso da EA**: a página mostra um texto com o `access_token`; copie tudo, cole aqui e toque em **Conectar**. A EA não dá um acesso que renove: ele vale poucas horas, e o app lê a biblioteca logo ao conectar. Depois disso, o cartão pede para entrar de novo (os jogos lidos ficam na Biblioteca); para ler de novo, repita.
- **Ubisoft**: a biblioteca (a Ubisoft não dá as horas). A Ubisoft não tem página que devolva um código, então o e-mail e a senha vão direto para a Ubisoft, só nesse pedido: não ficam guardados, não aparecem no Registro e o campo da senha some depois de conectar. Com a verificação em 2 etapas, a Ubisoft pede o código: ponha o código (do app autenticador ou do e-mail) e toque em **Conectar** de novo. Fica só o «lembrar de mim» da Ubisoft.

Na Epic, na GOG, no Xbox, na Amazon e na Ubisoft fica guardada só a sessão (renovada a cada leitura); se ela acabar, o cartão pede para entrar de novo.

Conectada, a loja é lida uma vez por dia (e com **Ler de novo**). Se a chave ou a sessão acabar, o cartão pede para conectar de novo; se a loja mudar o acesso, aparece «A Steam mudou o acesso» só nela, e o resto continua funcionando. **Desconectar** esquece a sessão e os jogos daquela loja (a lista não muda).

**Mais › Biblioteca de jogos** (com uma loja ligada): os jogos de todas as lojas, um por jogo (o mesmo nome ou o mesmo número da Steam viram um), com as lojas, as horas e quando jogou, os jogados por último primeiro; embaixo, a **Lista de desejos da Steam** com o preço. Nada entra sozinho na lista: tocar num jogo abre as horas de cada loja e o **Pôr na lista** (**Quero jogar**, **Jogando** ou **Jogado**; o jogo vem do IGDB pelo nome). O jogo que está em mais de uma loja mostra as horas somadas. O que já está na lista mostra onde está e **Abrir na lista**.

**Preços dos jogos**, também em Integrações:

- **Menor preço** (desligado de início): o melhor preço de agora e o menor de todos dos jogos em **Quero jogar** (sem os que a casa já tem numa loja nem os Jogando) e da lista de desejos da Steam (sem o que a casa já tem em outra loja). Com a chave grátis do [IsThereAnyDeal](https://isthereanydeal.com/apps/my/) (crie um app e copie a **API key**), as lojas do Brasil, em reais; sem ela, a [CheapShark](https://www.cheapshark.com), em dólar.
- **Conferir a cada** (Só quando eu pedir, Todo dia, A cada 3 dias, Toda semana ou **Outro**, de 1 a 365 dias; de início, Todo dia), o **Horário** e **Conferir agora**.
- **Avisar no celular** (desligado de início): depois da conferência sozinha, um aviso com os jogos que entraram em promoção (com desconto e até 10% acima do menor preço de todos), um aviso por queda. **Quem recebe** e **Testar no meu celular** como nas Novidades dos jogos.
- **Grátis na Epic** (desligado de início): os grátis da semana na Epic Games Store, no Agora, olhados de 6 em 6 horas. Com **Avisar no celular**, um aviso quando aparece um grátis novo, para quem estiver em **Quem recebe**.

Os jogos lidos ficam em `/data/biblioteca.json` e os preços em `/data/precos.json` (só o app lê); nenhum deles vai no Exportar.

## A IA: Conversa e Falar

Com uma IA no Home Assistant (uma tarefa de IA, como Google Gemini ou OpenAI, em **Configurações › Dispositivos e serviços**), o alto de toda tela tem a **Conversa** e o **Falar**:

- **Conversa**: pergunte sobre a lista da casa (o que ver ou jogar, em que episódio vocês pararam, o que vai sair, onde assistir) ou peça para pôr, marcar, mudar a categoria ou apagar um título. A IA lê a lista na hora; para mudar, ela mostra o que vai fazer e espera você tocar em **Sim** (em **Não**, nada muda; outra mensagem também descarta). Ela também pesquisa na internet o que a lista não tem (críticas, se vale a pena, quando sai a próxima temporada) e guarda na **Memória da IA** o que você pedir para lembrar ("a Ana não gosta de terror"). **Nova conversa** recomeça; o Voltar do celular fecha. Com a conversa vazia, aparecem 6 **perguntas prontas**: é só tocar; depois, o ✨ ao lado da caixa abre as mesmas. Em **Editar perguntas**, toque numa para mudar o texto, o ✕ tira e **Adicionar** põe outra; embaixo, as **Mais perguntas** trazem 20 modelos (um toque põe); **Padrão** volta às de início. Ficam guardadas no aparelho.

- **No celular**: o teclado só abre quando você toca num campo. Ouvindo (no **Falar** do alto ou na Conversa), o Voltar do celular só para de ouvir.
- **Escolher fotos** (o botão da foto, na Conversa): a foto de um pôster, de um print de um streaming, da capa de um jogo ou de uma lista escrita; a IA vê as fotos e propõe pôr os títulos na lista. Vão até 6 de uma vez; **Adicionar mais**, embaixo das fotos, escolhe outras. No computador, o **Ctrl+V** com uma foto copiada também anexa (o texto colado vai para a caixa, como sempre). No app do Home Assistant no Android, a galeria entrega uma foto por vez: escolha uma e toque em **Adicionar mais**. Com foto e a caixa vazia, o **Falar** fica ao lado do **Enviar**: o que você fala vai junto com as fotos.
- **Falar** (o microfone): abre a janela **Falar**, já ouvindo, com o microfone, o tempo e o nível do som. Fale o nome do filme, da série, do jogo ou do livro e toque em **Pronto** (ou no microfone). O que você falou vira texto pela fala para texto do Home Assistant e abre no **Adicionar**, na busca, para conferir. No computador, a janela é pequena (até 440 px de largura), no meio. O X, o toque fora e o Voltar fecham; ouvindo, o Voltar só para de ouvir. O microfone só funciona com o Home Assistant num endereço seguro (https), como o do Home Assistant Cloud. Bloqueado, libere no cadeado ao lado do endereço ou, no celular, nas permissões do app. Na **Conversa**, o microfone dela manda o que você falou para a IA.

Em **Mais › Configurações › Integrações**:

- **IA**: **Usar IA** (desligado, a Conversa e o Falar somem em todos os aparelhos) e a IA de cada uso: **Para conversar**, **Para ler fotos** e **Para pesquisar na internet** (a de fotos e a de pesquisar vazias são a de conversar; para pesquisar, a IA precisa da busca na web ligada no Home Assistant). Com **Usar com o CorrerIA** ligado e as chaves do Claude ou do Gemini postas no CorrerIA (com **Dividir com os outros apps**), **Para conversar** e **Para ler fotos** mostram também **Claude pelo CorrerIA** e **Gemini pelo CorrerIA** (0.59.0): a chave fica só no CorrerIA, e o limite de cada app é o de **Chaves para os apps** de lá; pelo CorrerIA vão até 5 fotos por mensagem. **Para pesquisar na internet** também mostra os dois quando o CorrerIA pesquisa na internet (0.64.0): o Claude com a busca na web e o Gemini com a Busca do Google. Com o CorrerIA de antes, que não pesquisa, ela não tem os dois: com a de conversar pelo CorrerIA, escolha nela uma do Home Assistant. Se a escolhida sair do CorrerIA (a chave saiu de lá ou o **Usar com o CorrerIA** foi desligado aqui), ela continua escolhida, só com o nome, e o alto do cartão diz por quê; nenhuma outra IA entra no lugar. Quando o CorrerIA não responde, o erro termina com «Tente de novo.»; quando o limite do dia acaba, diz quando tentar de novo. Uma foto para a IA do Home Assistant passa pela pasta de mídia dele: se o app não consegue gravar lá, o erro pede para conferir o espaço livre e reiniciar o OdisseIA.
- **Memória da IA**: uma memória só, da casa, compartilhada por todos os apps: o que você escreve aqui a IA lembra em toda conversa, em qualquer um deles.
- **Falar**: quem transforma a fala em texto. Em **Fala para texto**, **Automático** (o do Home Assistant Cloud, senão o primeiro que entende o microfone) ou um dos motores do Home Assistant; se o escolhido sumir, o app usa o automático e avisa. Com o **CorrerIA** ligado e a chave do Gemini lá, a **Fala para texto** tem também o **Gemini pelo CorrerIA**. O áudio vai para o Google; no nível grátis, o Google usa o áudio para melhorar os produtos dele. Sem nenhum, o **Como configurar**: com o Home Assistant Cloud, a fala para texto já vem pronta; sem ele, instale o app Whisper e aceite a integração que o Home Assistant oferecer.
- **Uso da IA**: quantas vezes o app usou a IA, dia a dia, nesta ordem (a do CorrerIA). Primeiro, os números: os pedidos de **Hoje**, dos **7 dias** e **Este mês**. Embaixo, as barras dos 7 dias: um toque numa barra mostra o dia na linha de baixo («Hoje: 3 pedidos.»). O **Custo pelo CorrerIA** só aparece quando há custo: os quadros de hoje, dos 7 dias e do mês e a lista do mês por tipo, cada linha com o nome do app («OdisseIA: Conversa»). Os tokens são estimados; os do Claude e do Gemini pelo CorrerIA são os de verdade, com o custo estimado lá (0.59.0), e o limite do dia de lá conta como recusado pelo limite. Em seguida, a dobra **Onde ver o consumo e o saldo**, fechada de início, com as notas de cada IA em uso: com todas pelo CorrerIA, só a nota do CorrerIA (o consumo e o custo no Uso da IA do CorrerIA; o limite de cada app, em Chaves para os apps); a nota do Gemini, do Claude ou da OpenAI só para a IA que o app chama pelo Home Assistant. No fim, **Últimos pedidos**, recolhidos, cada um com o tipo (Conversa por chat, Conversa por chat com foto, Conversa por chat e pesquisa na internet, Novidades dos jogos) e o motivo de cada erro. No computador, o cartão ocupa a largura toda: o histórico à esquerda e os **Últimos pedidos** à direita, já abertos (0.73.0).
- **Sensores no Home Assistant** (desligados de início; não dependem da IA): para usar em painéis e automações. `sensor.odisseia_quero_ver` (quantos em Quero ver, por tipo), `sensor.odisseia_em_andamento` (as séries em andamento e onde cada uma parou), `sensor.odisseia_proximo_episodio` (a data do próximo episódio de uma série da lista, também das que estão em Concluídos, com a série e o episódio), `sensor.odisseia_proximo_jogo` (a data do próximo jogo em Quero jogar), `sensor.odisseia_concluidos_no_mes` (quantos foram vistos ou jogados neste mês), `sensor.odisseia_sai_hoje` (0.63.0: quantos episódios, filmes e jogos da lista saem hoje, unidade `itens`; no atributo `itens`, até 30, cada um com `titulo`, `episodio` e `tipo`, `serie`, `filme` ou `jogo`) e `binary_sensor.odisseia_promocao` (0.63.0, com o **Menor preço** ligado: liga quando um jogo de Quero jogar ou da lista de desejos da Steam está em promoção, os mesmos do aviso; atributos `quantidade` e `itens`, o maior desconto primeiro, cada um com `nome`, `loja`, `preco`, `moeda` e `desconto`). Mudam a cada gravação e vão de novo a cada 15 minutos; quando o Home Assistant reinicia, ele esquece os sensores, e o OdisseIA confere a cada 5 minutos e manda todos de novo. Desligar tira os sensores do Home Assistant.

  Um exemplo: às 19:00, se sai alguma coisa hoje, o celular de Ana avisa.

  ```yaml
  triggers:
    - trigger: time
      at: "19:00:00"
  conditions:
    - condition: numeric_state
      entity_id: sensor.odisseia_sai_hoje
      above: 0
  actions:
    - action: notify.mobile_app_celular_da_ana
      data:
        title: "OdisseIA · Sai hoje"
        message: "{{ state_attr('sensor.odisseia_sai_hoje', 'itens') | map(attribute='titulo') | join(', ') }}"
  ```

## Pelo CorrerIA

Com **Configurações › Integrações › CorrerIA › Usar com o CorrerIA** ligado, você vê e muda a lista da casa pela Conversa do CorrerIA, pelo WhatsApp ou por outra IA. O cartão mostra o último uso; ligado e sem nenhum, «Nenhum pedido. Faça um pedido na Conversa do CorrerIA.». O CorrerIA pode perguntar o que a casa está vendo e jogando, adicionar um filme, uma série ou um jogo pelo nome (também uma série inteira já vista), uma coleção inteira (de filmes ou de jogos), marcar o próximo episódio, a categoria, a situação e quem vê (também de vários de uma vez), dizer onde assistir e em que plataformas jogar, achar o que a lista tem num serviço (Netflix, Max…) ou o que dá para ver agora nos streamings da casa e contar quantos títulos de cada assinatura, mostrar as listas prontas, dizer os episódios e os jogos que vão sair e criar, renomear e apagar as categorias.

No CorrerIA, o **Adicionar** (ao lado do **Tela cheia**) abre por cima da Conversa a janela do **+** daqui, já no tipo escolhido (Filme, Série, Jogo ou Livro). O título entra com **Quero ver** ou **Já vi** na capa, ou tocando na capa: ela entra em Quero ver e a ficha abre; fechar a ficha termina. A lista mostra só os tipos ligados em **O que controlar** que têm de onde vir: os filmes e as séries com a chave do TMDB, os jogos com a conta do IGDB e os livros. Para abrir a janela, o CorrerIA precisa do endereço da tela daqui, que ele aprende quando alguém abre o OdisseIA pelo Home Assistant; antes disso, o Adicionar leva ao OdisseIA com o **+** aberto.

Nos livros: procurar um livro sem pôr na lista (pelo nome ou pelo ISBN), adicionar pelo ISBN, marcar a página em que parou e perguntar o que a casa está lendo.

O CorrerIA só recebe as ferramentas dos tipos ligados (0.51.0) e fica sabendo o que está ligado pelo `recursos` do `share/odisseia/correria.json`:

| `recursos` | A chave daqui |
|---|---|
| `filmes`, `series`, `jogos`, `livros` | **Opções › O que controlar** |
| `historico` | **Opções › Concluídos › Guardar o que foi concluído** (a chave guardada se chama `historico`; não muda de nome) |
| `ia` | **Integrações › Usar IA** |
| `novidades` | **Opções › Novidades dos jogos** (vale `true` só com o Usar IA e os jogos ligados) |
| `biblioteca` | Uma loja ligada em **Integrações** (com os jogos ligados) |
| `precos` | **Integrações › Preços dos jogos**: o Menor preço ou o Grátis na Epic (com os jogos ligados) |

Com as Novidades dos jogos ligadas, a ferramenta `novidades` mostra o que a IA achou (as novas desde a última olhada, a data e a fonte), de quanto em quanto tempo confere, o horário, quem recebe o aviso e se só as grandes; com um jogo e `buscar`, procura as dele na hora (o que foi conferido há menos de 3 dias vale). Ela só lê: não muda a lista. Os jogos com novidade para ler vêm também no `agora`, o que o CorrerIA mostra dos apps.

Com uma loja ligada, a ferramenta `biblioteca` mostra os jogos das lojas (`busca` por parte do nome, `loja` para uma só), com as horas, quando jogou e onde está na lista; com o Menor preço ou o Grátis na Epic, a ferramenta `precos` mostra o menor preço dos jogos que a casa quer (os em promoção primeiro; `jogo` para um só) e os grátis de agora na Epic. As duas só leem o que já foi lido (não chamam a loja). Para pôr um jogo em Jogando, `marcar` com `jogando: true`.

Para uma análise («como estamos», «o que piorou»), a ferramenta `indicadores` (0.53.0; só lê) devolve, em JSON, `{app, em, itens, mensal, pessoas?, graficos?}`: os números que importam agora, cada um com o sinal (`ruim`, `bom` ou `neutro`), os 12 meses (desde o primeiro com algo) e, com o Marcar quem vê e mais de uma pessoa, os de cada pessoa (`fila`, `em_andamento`, `parados` e, guardando o que foi concluído, `feitas_30_dias`: o que cada um concluiu nos últimos 30 dias, que a Carga por pessoa do CorrerIA usa para dividir a carga). Com `graficos: true`, também `graficos: [{id, titulo, pergunta, sinal, serie}]`, os números de cada gráfico da tela Gráficos (`fila`, `parado`, `idade`, `tipos`, `episodios`, `paginas`, `quem_<tipo>`; até 24 pontos cada; tudo em menos de 6 KB). Ela segue o `recursos`: só os tipos ligados e, sem guardar o que foi concluído, nada concluído.

| `itens[].id` | O que é | Sinal |
|---|---|---|
| `fila` | O que espera em Quero (sem o que está em andamento), com o detalhe por tipo | neutro |
| `fila_mes` | Neste mês, os que entraram menos os concluídos (só com o Guardar o que foi concluído) | ruim se cresceu, bom se diminuiu |
| `em_andamento` | As séries e os livros em andamento | neutro |
| `parados` | Os em andamento parados há mais de um mês (o detalhe: os três mais parados) | ruim com algum, bom sem nenhum |
| `quero_velhos` | Os de Quero esperando há mais de 6 meses | o do gráfico Há quanto tempo esperam |
| `episodios_mes` | Episódios vistos no mês (do `andamento.json`; o detalhe: o mês passado) | neutro |
| `sem_plataforma` | Jogos com mais de uma plataforma e nenhuma escolhida | ruim com algum, bom sem nenhum |

No `mensal`, cada mês leva `entraram` e `concluidos` (com o Guardar o que foi concluído), `episodios` (com as séries), `paginas` (com os livros) e, no mês de agora, `parcial: true`.

Também dá para ver os números dos **Gráficos** (de um dos períodos da tela ou de uma data a outra), ver e mudar as **opções** (o que controlar, as Categorias únicas, o Marcar quem vê, os sensores, o Guardar o que foi concluído, as Novidades dos jogos, o aviso do que sai, os Streamings da casa e o aviso deles, o backup sozinho, de quantos em quantos dias conferir as novidades e os preços, a cor do app e a Cor do dia), mudar a cor de uma categoria, **atualizar** os dados de um título (o próximo episódio, onde assistir, a capa), **desfazer** um apagar feito pela conversa (até 30 minutos depois, como estava) e **fazer um backup** na pasta share.

## Dados

Em **Configurações › Dados**, nesta ordem:

- **Exportar**: **Planilha (Excel)** baixa a lista com o nome, o tipo, a situação, quem, a categoria e o dia em que foi concluído, para abrir no Excel ou no Google Planilhas. O **Baixar ZIP** é o que serve para o Importar: a lista, as categorias e as capas. As chaves do TMDB e do IGDB, as sessões das lojas, a Biblioteca e os preços não vão junto.
- **Backup na pasta share**: **Criar backup** grava em `share/odisseia/backups` (ficam os 10 últimos). **Ver backups** abre a lista deles, cada um com **Restaurar**. **Criar backup sozinho** (0.87.0, ligado de início) cria um por semana, quando não há outro dos últimos 7 dias; com a lista vazia, nenhum. Com menos de 2 GB livres no Home Assistant, ele espera, e um recado aparece embaixo dos botões; o **Criar backup** continua valendo. Se o app não consegue gravar na pasta, o erro pede para conferir o espaço livre e reiniciar o OdisseIA em Configurações › Aplicativos do Home Assistant.
- **Importar o que já vi** (0.90.0): o que a casa viu nos streamings, com o dia. Precisa da chave do TMDB e do **Guardar o que foi concluído** ligado.
  - **Netflix**: em [netflix.com/settings/viewed](https://www.netflix.com/settings/viewed), no perfil certo, toque em **Baixar tudo**. É um arquivo por perfil.
  - **Prime Video**: na hora, com o [exportador da comunidade](https://github.com/caret-collective/watch-history-exporter-for-amazon-prime-video) (CSV ou JSON), que não é da Amazon. Ou pedindo à Amazon, em **Conta › Dados e privacidade › Solicitar meus dados**: o .zip chega em 1 a 3 dias. Dá também para copiar a página do [Histórico de exibição](https://www.primevideo.com/settings/watch-history) e colar na janela.
  - **Outro**: uma planilha CSV ou uma lista colada, um título por linha, com o dia ou sem ele. Serve para o Disney+, a HBO Max, o Globoplay e a Apple TV, que não têm um arquivo para baixar. Numa série, escreva o episódio assim: «Vale Cinza T1E5».
  - **De quem é o histórico**: com o **Marcar quem vê** ligado, as pessoas marcadas entram em Quem. Um perfil dividido pode ter mais de uma.
  - **A conferência**: **Certos** já vêm marcados, **Dúvidas** pedem que você escolha o título, e **Não achei** mostra os nomes que o TMDB não tem. Nada entra na lista antes do **Importar**.
  - **O que entra**: o filme, como Visto, no dia em que foi visto. A série com todos os episódios, como Vista; pela metade, em Continuar vendo, no episódio em que parou. Sem o dia, o título fica sem a data.
  - **O que já está na lista** ganha só o dia, quem viu ou o episódio mais à frente. Nada volta para trás. O filme posto em Quero ver depois daquele dia continua lá, e o que é também de outra pessoa não muda.
  - **Desfazer** tira tudo o que a última importação pôs. O que a casa mudou depois fica como está.
  - O arquivo não fica guardado. Só os nomes dos títulos vão ao TMDB, para a procura. A lista vai até 3.000 títulos.
- **Importar**: o arquivo de um Exportar ou de um backup, até 90 MB. Troca tudo o que há agora. O arquivo que não serve diz o porquê e o próximo passo, com os textos de todos os apps: «Este arquivo não é um backup do OdisseIA. Escolha o arquivo de um Exportar ou de um backup.», «O arquivo está danificado. Exporte de novo e tente outra vez.», «O arquivo está incompleto ou não é um backup. Baixe de novo e tente outra vez.» e «O arquivo passa de 90 MB, o máximo para importar.».
- **Importar**, **Versões anteriores**, **Ver backups** e **Começar do zero** são só de quem administra o Home Assistant. Para as outras pessoas da casa, eles não aparecem.
- **Versões anteriores**: uma cópia a cada 10 minutos de uso e antes de importar, restaurar ou começar do zero; ficam as 3 automáticas e as 3 de antes mais recentes (uma cópia automática nunca tira a de antes de uma mudança). **Ver versões** abre a lista, cada uma com **Restaurar**.
- **Se o arquivo dos dados estragar** (falta de luz, cartão de memória com defeito), o app volta sozinho à última versão boa, e um cartão no **Agora** diz de quando ela é. Se nenhuma abre, nada é apagado: o app pede para restaurar um backup ou importar um arquivo.
- **Onde ficam os dados**.
- **Começar do zero**: **Apagar tudo** apaga tudo, menos as configurações: os títulos, as capas e a Conversa. Ficam as categorias, as chaves e as opções. Antes, uma confirmação; uma cópia fica em **Versões anteriores**, e restaurar põe os títulos de volta (as capas são baixadas de novo).

## Novidades da versão

Em **Mais › Sobre**, o que mudou na versão que está rodando. **Versões anteriores** abre as cinco de antes.

## Créditos

Este app usa a API do TMDB, mas não é endossado nem certificado pelo TMDB. Onde assistir: dados da [JustWatch](https://www.justwatch.com/br). Os jogos: dados do [IGDB](https://www.igdb.com/). Os livros: dados do [Google Books](https://books.google.com), da [BrasilAPI](https://brasilapi.com.br) e da [Open Library](https://openlibrary.org). Os preços: [IsThereAnyDeal](https://isthereanydeal.com) e [CheapShark](https://www.cheapshark.com). Os jogos das lojas: a Steam Web API (powered by Steam).

**Atalhos no computador**: o **F2** abre o Adicionar; o **F4** toca no botão verde (o **Salvar**, o **Adicionar**) da janela aberta ou, sem janela, no do cartão onde você está. Passando o mouse no botão, ele mostra a tecla. O **F1** põe o cursor no **Procurar** da janela aberta ou da tela; a tecla **/** faz o mesmo na tela e, sem o campo ali, abre as **Mídias**; o **F3** abre a Conversa e, com ela aberta, fecha; o **Ctrl+>** é o **Abrir tudo**, o **Ctrl+<** é o **Fechar tudo** e o **F6** faz o que o botão diz. No computador, o clique numa aba já põe o cursor no **Procurar** dela. O Tab passa pelos campos e botões, mas não pelo **Abrir tudo**, pelo **Fechar tudo**, pelo X das janelas (o **Esc** fecha) nem pela lixeira de uma linha.

**Os botões de uma janela** (o **Salvar**, o **Adicionar**, a lixeira) ficam presos no fim dela (0.87.0): numa janela comprida, não precisa rolar até eles.

**Campo obrigatório**: o nome de uma categoria tem a borda na cor do app. Tocar em **Salvar** com ele vazio deixa a borda vermelha até você escrever; no computador, o cursor vai para ele; no celular, o teclado não abre sozinho.

**Abrir tudo e Fechar tudo**: na linha do campo de busca das Configurações (e das Categorias, das Pesquisas da IA e da Biblioteca de jogos), à direita, um toque fecha todos os cartões abertos, de todas as abas (**Fechar tudo**), ou abre todos (**Abrir tudo**); o aparelho lembra, como no toque em cada um. Nas janelas com dois campos que fecham ou mais, o mesmo fica logo abaixo do título, à direita.

**Aba nova pela barra lateral**: no computador, o botão do meio do mouse (ou Ctrl + clique) numa linha da barra lateral abre aquela tela, ou aquela categoria, numa aba nova do navegador, dentro do Home Assistant.

## Segurança

O Home Assistant só deixa o OdisseIA abrir as pastas dele (`/data`, `share/odisseia` e `media/odisseia`), a Memória da IA (`share/familia`) e os avisos que os outros apps deixam em `share`. Nenhum outro programa roda dentro do app.
