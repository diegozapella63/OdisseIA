# OdisseIA para Home Assistant

![OdisseIA](odisseia/logo.png)

Um app (add-on) do Home Assistant para os filmes, as séries, os jogos e os livros da casa, da família de apps da CorrerIA Code.

<p align="center">
  <img src="docs/agora.png" width="24%" alt="Agora: o ingresso com o próximo que vai sair, continuar vendo e o que vai sair">
  <img src="docs/adicionar.png" width="24%" alt="Adicionar: as listas prontas em capas, com Quero ver e Já vi">
  <img src="docs/titulo.png" width="24%" alt="Um título: a situação, onde parou, a categoria e quem vê">
  <img src="docs/concluidos.png" width="24%" alt="Concluídos: as séries vistas, em capas ou em lista">
</p>

## O que tem

- **Agora**: um ingresso de cinema com o que sai hoje, ou o próximo que vai sair; o que a casa está vendo, o episódio em que cada um parou, os episódios, os filmes e os jogos que vão sair e o que quer ver, jogar ou ler. **O que ver hoje** sorteia um título para quem está em casa e o tempo que há. A **Ordem dos cartões** muda a ordem e esconde os que a casa não usa.
- **Adicionar** pelo nome, pelas listas prontas (em alta, mais populares, mais bem avaliados, estreias e coleções) ou escrevendo à mão, com a capa: filmes e séries em português (TMDB), jogos (IGDB); uma série ou uma coleção inteira de uma vez. O **Falar** do alto adiciona pela voz.
- **Livros** (opcional): pelo nome ou pelo autor no Google Books, pelo código de barras (a câmera ou uma foto) na BrasilAPI, com a capa, a sinopse e o autor; Quero ler, Lendo (com a página e o anel) e Lido.
- **Situação, episódio, categoria (com cor), quem vê, onde assistir no Brasil** (dados da JustWatch) e **onde jogar**.
- **Idade indicada** no Brasil, na capa e na ficha dos filmes e das séries, com o filtro e o sorteio até a idade que você escolher.
- **Streamings da casa** (opcional): marque os que a casa assina (com o GerencIA, já vêm marcados), e O que ver hoje sorteia só o que dá para ver agora; um aviso no celular diz quando um título da lista entra num deles.
- **Cada um no seu** (opcional): numa série, cada pessoa marca o episódio em que parou.
- **Categorias** com cor, uma lista para cada tipo ou uma só para tudo (**Categorias únicas**); no computador, também na barra lateral.
- **Gráficos** e **Relatório da jornada** (com o PDF): o resumo, quantos entraram e quantos foram concluídos por mês, o que está parado, há quanto tempo a lista espera e os jogos sem plataforma, cada um dizendo se está bom ou ruim; os tipos e quem vê; no Relatório, também os gêneros, as plataformas e as categorias.
- **Mídias** e **Concluídos**, em capas ou em lista, agrupados por categoria ou gênero e na ordem que você escolher, com o Selecionar para marcar como visto, mudar ou apagar vários de uma vez.
- **O que controlar**: ligue só o que a casa usa (séries, filmes, jogos, livros). O resto some da tela, sem apagar nada.
- **IA**: a **Conversa** no alto de toda tela, com a IA do Home Assistant ou com o Claude e o Gemini pelo CorrerIA (as chaves ficam só lá). Pergunte o que ver ou peça para pôr um título; a mudança espera o **Sim**. Mande a foto de um pôster ou de um print e a IA acha os títulos. Ela também pesquisa na internet e usa a Memória da IA da casa. O Uso da IA mostra as chamadas.
- **As lojas de jogos** (opcional): as bibliotecas da Steam (com as horas e as conquistas), da Epic, da GOG, do Xbox, da Amazon Games, da EA e da Ubisoft, juntas em **Biblioteca de jogos**; você escolhe o que vai para Quero jogar ou Jogando. O **Menor preço** (IsThereAnyDeal ou CheapShark) dos jogos que vocês querem, com o aviso de promoção, e o **Grátis na Epic**.
- **Novidades dos jogos** (opcional, com a IA): a IA procura na internet as atualizações, as temporadas, as expansões e os eventos dos jogos acompanhados, em **Pesquisas da IA** e na ficha do jogo; o que ninguém leu ainda aparece no **Agora**; confere sozinha de tempos em tempos e pode avisar no celular.
- **Aviso no celular** (opcional) no dia em que sai um episódio, um filme ou um jogo da lista, para cada pessoa só o que é dela.
- **Na agenda da casa**: com a [CronologIA](https://github.com/diegozapella63/cronologia-ha), o que sai nos próximos 30 dias aparece no calendário.
- **Pelo CorrerIA**: na Conversa do CorrerIA, no WhatsApp, em outra IA, na Ronda do lazer e nos Gráficos e quadros do CorrerIA (os episódios, os filmes e os jogos que saem hoje).
- **Sensores no Home Assistant**: Quero ver, as séries em andamento, o próximo episódio, o próximo jogo, o que foi concluído no mês, o que sai hoje e os jogos em promoção.
- **Importar o que já vi**: o histórico da Netflix, do Prime Video ou uma lista de qualquer serviço, com o dia de cada título.
- **Dados**: exportar (também em planilha), backup na pasta share (sozinho, toda semana), importar, versões anteriores e começar do zero; tema claro e escuro e a cor da casa.

## Instalação

Precisa do Home Assistant 2025.8 ou mais novo.

1. No Home Assistant: **Configurações → Aplicativos → Loja de aplicativos**.
2. No menu **⋮ → Repositórios**, adicione:
   ```
   https://github.com/diegozapella63/OdisseIA
   ```
3. Procure **OdisseIA** na loja, toque em **Instalar** e depois em **Iniciar**.
4. Ative **Mostrar na barra lateral** e ponha a chave grátis do TMDB em **Mais › Configurações › Integrações** (o passo a passo está na aba **Documentação**).

[![Adicionar o repositório ao Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fdiegozapella63%2FOdisseIA)

## Estrutura

```
repository.yaml               repositório de apps
odisseia/                     o app (config, Dockerfile, ícone, documentação)
odisseia/app/server.py        servidor (só biblioteca padrão do Python)
odisseia/app/regras.py        os títulos, as situações, as categorias e as opções
odisseia/app/tmdb.py          filmes e séries (TMDB)
odisseia/app/igdb.py          jogos (IGDB)
odisseia/app/livros.py        livros (Google Books, BrasilAPI e Open Library)
odisseia/app/lojas.py         as bibliotecas das lojas de jogos
odisseia/app/precos.py        o Menor preço e o Grátis na Epic
odisseia/app/novidades_jogos.py  as novidades dos jogos, pela IA
odisseia/app/novidades.py     as novidades da versão, no Sobre
odisseia/app/relatorio.py     os números dos Gráficos, o Relatório e o PDF
odisseia/app/ferramentas.py   as ferramentas do CorrerIA
odisseia/app/www/             interface (HTML, CSS e JavaScript, sem etapa de build)
docs/                         telas de exemplo do README (tools/prints_readme.py refaz)
dev/                          para rodar sem o Home Assistant
tests/                        testes: tests/run.sh (servidor e tela)
```

## Desenvolvimento

```
python3 dev/rodar.py            # http://127.0.0.1:8099, com um TMDB e um IGDB de mentira (títulos e jogos inventados)
tests/run.sh                    # os testes (a tela precisa do playwright)
python3 tools/prints_readme.py  # refaz as capturas deste README (docs/*.png)
```

As instruções para quem mexe no código (pessoas ou IAs) estão em [AGENTS.md](AGENTS.md).

## Créditos

Este app usa a API do TMDB, mas não é endossado nem certificado pelo TMDB. Onde assistir: dados da JustWatch. Os jogos: dados do IGDB. Os livros: dados do Google Books, da BrasilAPI e da Open Library. Os preços: IsThereAnyDeal e CheapShark.

Ícones [Lucide](https://lucide.dev) (ISC), fontes [Barlow](https://fonts.google.com/specimen/Barlow) e [Barlow Condensed](https://fonts.google.com/specimen/Barlow+Condensed) (SIL Open Font License). Licença do app: [MIT](LICENSE).
