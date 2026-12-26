"""As ferramentas do CorrerIA (o WhatsApp, qualquer IA com MCP e a conversa do CorrerIA): ler e mudar os títulos com as
mesmas regras da tela (regras.py). O contrato é o mesmo de todos os apps da família: GET /api/integracao/ferramentas dá a
lista e POST {nome, argumentos, pessoa, cliente} chama uma; um argumento que não vale volta como erro (400) com a frase
do que vale, para a IA tentar de novo."""
import json
from datetime import date, datetime, timedelta

import igdb as G
import regras as R
import streamings as ST
import tmdb as T

INSTRUCOES = ("OdisseIA: os filmes, as séries, os jogos e os livros da casa: o que cada pessoa quer ver ou já viu (as duas situações, "
              "quero e visto; num jogo, quero é Quero jogar e visto é Jogado; num livro, Quero ler e Lido), o episódio em que parou numa série (em "
              "andamento: em Quero ver, com algum episódio visto), a categoria (as da casa, uma lista para cada tipo), "
              "onde assistir no Brasil (dados da JustWatch) e as plataformas de um jogo. Os ids dos títulos "
              "começam com t. Para marcar o episódio seguinte ao último visto, use proximo_episodio; para um episódio "
              "certo, marcar com temporada e episodio. Para pôr um título novo, adicionar procura pelo nome (filmes e "
              "séries no TMDB, jogos no IGDB, livros no Google Books, também pelo autor, ou pelo ISBN na BrasilAPI; diga o tipo; os livros "
              "não têm listas prontas nem coleções; para só procurar um livro, buscar_livro); uma série inteira já vista é adicionar com situacao visto "
              "(marca até o último episódio que saiu). Uma coleção inteira de uma vez (uma saga de filmes ou uma série "
              "de jogos): adicionar_colecao. Num livro, Lendo é Quero ler com a página em que parou: marcar com pagina "
              "(0 volta para Quero ler); o que a casa está lendo, lendo. Num jogo, Jogando é Quero jogar marcado como jogando: "
              "marcar com jogando true (false volta para Quero jogar).")
SIT = list(R.SITUACOES)
# 0.49.0: com Opções › Guardar o que foi concluído desligado, o que vale também (no GET das ferramentas e na Conversa)
SEM_HISTORICO = (" O Guardar o que foi concluído está desligado na casa: o app serve só para o que está acontecendo agora, e o "
                 "título só está na lista (sem situação: nada de Visto, Jogado ou Lido). Terminou um título: apagar tira da lista "
                 "(o desfazer_apagar traz de volta). O que foi concluído antes não aparece nas ferramentas.")
# 0.51.2 (o dono: «Não faz sentido mostrar a situação [se] eu desliguei o recurso de concluídos»): sem guardar o que foi
# concluído, os textos não falam das situações e as ferramentas não têm a situacao (o livro continua com a página: Lendo)
SEM_HISTORICO_TROCA = [
    ("o que cada pessoa quer ver ou já viu (as duas situações, quero e visto; num jogo, quero é Quero jogar e visto é Jogado; num "
     "livro, Quero ler e Lido)", "o que a casa quer ver, jogar e ler (o que está na lista agora)"),
    ("; uma série inteira já vista é adicionar com situacao visto (marca até o último episódio que saiu)", ""),
]
SEM_SITUACAO = ("buscar", "adicionar", "adicionar_colecao", "marcar", "marcar_varios")
SEM_HISTORICO_DESC = {
    "resumo": ("Quantos títulos há em cada situação", "Quantos títulos de cada tipo há na lista"),
    "adicionar_colecao": (" Com situacao visto, só os que já saíram, e os que já estavam na lista viram Visto (num jogo, Jogado).", ""),
    "marcar": ("Muda a situação (quero ou visto), a categoria,", "Muda a categoria,"),
    "marcar_varios": ("a categoria, quem vê e a situação de vários títulos", "a categoria e quem vê de vários títulos"),
    "proximo_episodio": ("Marca como visto o episódio seguinte ao último visto de uma série.",
                         "Marca o episódio seguinte ao último assistido de uma série (no último de uma série que acabou, ela sai da lista)."),
    "graficos": ("em Quero ver, concluídos e em andamento; quantos entraram e quantos foram concluídos por mês,", "em Quero ver e em andamento;"),
    "indicadores": (", quantos entraram na lista e quantos foram concluídos (e a fila do mês)", ""),
}


def instrucoes(d):
    if R.guarda_concluidos(d):
        return INSTRUCOES
    txt = INSTRUCOES
    for a, b in SEM_HISTORICO_TROCA:
        txt = txt.replace(a, b)
    return txt + SEM_HISTORICO
TIPOS = list(R.TIPOS)


def _f(nome, titulo, descricao, props=None, obrig=(), grava=False, apaga=False):
    return {"nome": nome, "titulo": titulo, "descricao": descricao, "grava": grava, "apaga": apaga,
            "entrada": {"type": "object", "properties": props or {}, "required": list(obrig), "additionalProperties": False}}


_TIT = {"type": "string", "description": "O id do título (t…) ou o nome."}
_QUEM = {"type": "array", "items": {"type": "string"}, "description": "Os nomes das pessoas da casa (troca a lista); «todos» põe a casa toda."}
_DE_QUEM = {"type": "string", "description": "Numa série com o Cada um no seu: o nome de quem viu o episódio («todos» vale para a casa toda). Sem ele, quem pede."}
_CAT = {"type": "string", "description": "O nome de uma categoria da casa (as do tipo do título); vazio tira."}
_DATA = {"type": "string", "description": "O dia em que viu, jogou ou leu (AAAA-MM-DD, até hoje). Sem a data, ao concluir, vale hoje."}
_SIT = {"type": "string", "enum": SIT, "description": "quero (Quero ver; num jogo, Quero jogar; num livro, Quero ler) ou visto (num jogo, Jogado; num livro, Lido)."}
_IDADE = {"type": "string", "enum": list(R.IDADES), "description": "Só os filmes e as séries com a idade indicada no Brasil até essa (L: só os livres). Quem não tem a idade fica de fora."}
FERRAMENTAS = [
    _f("resumo", "Resumo", "Quantos títulos há em cada situação, as séries em andamento (com o episódio e quantos faltam), "
       "os episódios que vão sair nos próximos 14 dias, os filmes e os jogos da lista que saem nos próximos 30 dias e as categorias da casa."),
    _f("agora", "O que vale agora", "Em poucas linhas, o que vale agora: os episódios, os filmes e os jogos que saem hoje, as séries com episódio "
       "para ver, os jogos com novidade para ler e os episódios dos próximos 7 dias. Para os detalhes e os ids, use odisseia_resumo ou odisseia_buscar."),
    _f("buscar", "Buscar na lista", "Os títulos da lista da casa, com filtros. Sem filtro, os mais recentes. Com onde, só os que estão "
       "num serviço (Netflix, HBO Max, Prime Video…) por assinatura ou de graça, pelo que a JustWatch sabe; com por_servico, em vez da "
       "lista, quantos títulos de cada assinatura (dos filtrados): para saber que serviço a casa usa e qual sobra.",
       {"texto": {"type": "string", "description": "Parte do nome."}, "tipo": {"type": "string", "enum": TIPOS},
        "situacao": _SIT, "pessoa": {"type": "string", "description": "O nome de quem vê ou viu."},
        "categoria": {"type": "string", "description": "O nome de uma categoria da casa."},
        "onde": {"type": "string", "description": "O nome de um serviço (parte do nome vale: netflix, prime)."},
        "da_para_ver_agora": {"type": "boolean", "description": "true: só os filmes e as séries que estão num dos streamings que a casa assina (os marcados nas Opções)."},
        "por_servico": {"type": "boolean", "description": "true: quantos títulos de cada assinatura, no lugar da lista."},
        "idade_ate": _IDADE,
        "limite": {"type": "integer", "minimum": 1, "maximum": 50}}),
    _f("ver", "Ver um título", "Tudo de um título: a sinopse, os gêneros, a idade indicada, as temporadas, o episódio, a categoria, as notas, "
       "onde assistir no Brasil e, num jogo, as plataformas.", {"titulo": _TIT}, ["titulo"]),
    _f("lista_pronta", "Lista pronta", "Uma lista pronta (filmes e séries do TMDB, jogos do IGDB): em alta, mais populares "
       "(num jogo, os mais jogados), mais bem avaliados, coleções ou estreias (os filmes nos cinemas do Brasil, as séries "
       "no ar, os jogos lançados nos últimos 90 dias), com o que já está na lista da casa. Para sugerir o que ver ou jogar.",
       {"lista": {"type": "string", "enum": list(T.LISTAS)}, "tipo": {"type": "string", "enum": TIPOS}}, ["lista"]),
    _f("adicionar", "Adicionar", "Procura o filme, a série (no TMDB), o jogo (no IGDB) ou o livro (no Google Books; com tipo livro, o nome pode ser o "
       "título, o autor ou o ISBN, o número do código de barras, que vai na BrasilAPI) e põe na lista da casa (o que combina com o tipo e o ano). "
       "Se já está na lista, diz.",
       {"nome": {"type": "string"}, "tipo": {"type": "string", "enum": TIPOS},
        "ano": {"type": "integer", "minimum": 1880, "maximum": 2100}, "situacao": _SIT, "quem": _QUEM, "categoria": _CAT},
       ["nome"], grava=True),
    _f("adicionar_colecao", "Adicionar uma coleção", "Procura uma coleção pelo nome (uma saga de filmes no TMDB ou uma série "
       "de jogos no IGDB) e põe tudo dela na lista. Com situacao visto, só os que já saíram, e os que já estavam na lista "
       "viram Visto (num jogo, Jogado).",
       {"nome": {"type": "string"}, "tipo": {"type": "string", "enum": ["filme", "jogo"], "description": "filme (de início) ou jogo."},
        "situacao": _SIT, "categoria": {"type": "string", "description": "O nome de uma categoria da casa (as do tipo): vale para todos; vazio tira."}}, ["nome"], grava=True),
    # 0.15.0 (o dono: "pode adicionar esses também"): o que ver ou jogar hoje
    _f("sugerir", "O que ver hoje", "Sugere o que ver ou jogar da lista da casa, sem pesquisar nada: primeiro as séries em andamento "
       "com episódio para ver, depois o que está em Quero ver numa assinatura ou de graça e combina com os gêneros que a casa "
       "mais viu. Com os streamings da casa marcados nas Opções, os filmes e as séries são só os que estão neles. Dá para filtrar pelo tipo, por "
       "quem, por um serviço, pelo tempo que há e pela idade indicada (com criança na sala).",
       {"tipo": {"type": "string", "enum": TIPOS}, "quem": _QUEM,
        "servico": {"type": "string", "description": "Só o que está nesse serviço (o nome ou parte dele)."},
        "minutos": {"type": "integer", "minimum": 10, "maximum": 600, "description": "Só o que cabe nesse tempo: o filme inteiro ou um episódio da série."},
        "idade_ate": _IDADE,
        "quantos": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Padrão: 5."}}),
    _f("marcar", "Marcar", "Muda a situação (quero ou visto), a categoria, o episódio (temporada e episodio, numa série), "
       "a página (num livro: põe em Lendo), o jogando (num jogo: põe em Jogando), onde a casa joga ou assiste (plataforma), quem "
       "vê e as notas de um título.",
       {"titulo": _TIT, "situacao": _SIT, "data": _DATA, "categoria": _CAT,
        "temporada": {"type": "integer", "minimum": 0}, "episodio": {"type": "integer", "minimum": 0}, "de_quem": _DE_QUEM,
        "cada_um": {"type": "boolean", "description": "Numa série com duas pessoas ou mais em quem: true liga o Cada um no seu (cada pessoa marca onde parou); false desliga."},
        "pagina": {"type": "integer", "minimum": 0, "description": "Num livro, a página em que parou (Lendo); 0 volta para Quero ler."},
        "jogando": {"type": "boolean", "description": "Num jogo, true põe em Jogando; false volta para Quero jogar."},
        "acompanhando": {"type": "boolean", "description": "Num jogo, true põe em Acompanhando (zerado, aguardando atualizações/expansões); false tira."},
        "plataforma": {"type": "string", "description": "Num jogo, a plataforma onde a casa joga; num filme ou série, o serviço onde assiste (uma das do título; vazio tira)."},
        "quem": _QUEM,
        "notas": {"type": "string"}}, ["titulo"], grava=True),
    _f("marcar_varios", "Marcar vários", "Muda de uma vez a categoria, quem vê e a situação de vários títulos (os ids ou os "
       "nomes). A categoria vale para os títulos do tipo dela.",
       {"titulos": {"type": "array", "items": {"type": "string"}, "description": "Os ids (t…) ou os nomes."}, "situacao": _SIT, "data": _DATA,
        "categoria": _CAT, "quem": _QUEM}, ["titulos"], grava=True),
    # 0.50.0 (o dono: «Google Books» e «brasilapi ISBN também»): os livros
    _f("lendo", "O que estou lendo", "Os livros que a casa está lendo (Lendo: em Quero ler, com a página), com a página em que "
       "parou, de quantas, e quem lê."),
    _f("buscar_livro", "Buscar um livro", "Procura um livro pelo nome ou pelo autor (no Google Books, os em português primeiro) "
       "ou pelo ISBN (o número do código de barras, na BrasilAPI), sem pôr na lista: o autor, as páginas, a editora e se já "
       "está na lista. Para pôr, adicionar com tipo livro.",
       {"nome": {"type": "string", "description": "O título, o autor ou o ISBN."}}, ["nome"]),
    _f("proximo_episodio", "Próximo episódio", "Marca como visto o episódio seguinte ao último visto de uma série.",
       {"titulo": _TIT, "de_quem": _DE_QUEM}, ["titulo"], grava=True),
    # 0.6.0 (o dono: "todas", das que faltavam): as categorias, como em Mais › Categorias
    _f("categoria", "Criar, renomear ou apagar categoria", "As categorias da casa (as de agora estão no resumo): de cada tipo "
       "(diga o tipo) ou, com as Categorias únicas ligadas na casa, uma lista só para todos (sem o tipo): "
       "nova (com o nome e, se quiser, a cor), renomear ou mudar (o nome e o novo_nome e/ou a cor) ou apagar (os títulos dela ficam "
       "sem categoria). Sem a cor, a nova vem com a menos usada.",
       {"acao": {"type": "string", "enum": ["nova", "renomear", "mudar", "apagar"]}, "tipo": {"type": "string", "enum": TIPOS},
        "nome": {"type": "string"}, "novo_nome": {"type": "string"}, "cor": {"type": "string", "enum": R.CORES}}, ["acao", "nome"], grava=True),
    # 0.14.0 (o dono, às ferramentas que faltavam: "pode seguir em todas"): o Apagar do Selecionar
    _f("apagar_varios", "Apagar vários", "Tira de uma vez vários títulos da lista da casa (os ids ou os nomes). Se um deles não "
       "é achado, nenhum sai.",
       {"titulos": {"type": "array", "items": {"type": "string"}, "description": "Os ids (t…) ou os nomes."}}, ["titulos"],
       grava=True, apaga=True),
    _f("apagar", "Apagar", "Tira um título da lista da casa.", {"titulo": _TIT}, ["titulo"], grava=True, apaga=True),
    # 0.18.0 (a auditoria da tela contra as ferramentas; o dono: "Segue"): o que só a tela fazia
    _f("opcoes", "Opções do app", "As opções de agora do OdisseIA: o que a casa controla (filmes, séries, jogos e livros), as "
       "Categorias únicas, o Marcar quem vê, os sensores, o Guardar o que foi concluído, as Novidades dos jogos e se o TMDB e o "
       "IGDB estão ligados, as lojas das bibliotecas de jogos (ligada e conectada), o Menor preço e o Grátis na Epic; "
       "avisar_o_que_sai é o aviso no celular no dia em que sai algo da lista; streamings_da_casa são os serviços que a casa assina (os do "
       "GerencIA vêm em streamings_do_gerencia) e avisar_quando_entra é o aviso de um título do Quero ver que entra num deles; backup_sozinho é um backup por semana na pasta share, sem "
       "ninguém tocar; novidades_a_cada e menor_preco_a_cada são os dias entre uma conferência sozinha e outra (0: só quando pedir). Mude com "
       "odisseia_mudar_opcoes."),
    _f("mudar_opcoes", "Mudar opções", "Muda opções (só o que for mandado): o que controlar (filmes, series, jogos, livros; pelo "
       "menos um ligado), categorias_unicas (uma lista de categorias para todos os tipos), marcar_quem_ve, sensores e "
       "guardar_concluidos (desligado, concluir tira o título da lista e o que foi concluído antes fica guardado, escondido, até "
       "ligar de novo), novidades_dos_jogos (a IA procura na internet as novidades dos jogos acompanhados; precisa do Usar IA e "
       "dos jogos), menor_preco (o menor preço dos jogos que a casa quer, com o aviso de promoção), novidades_a_cada e "
       "menor_preco_a_cada (de quantos em quantos dias o app confere sozinho, de 1 a 365; 0: só quando pedir), gratis_na_epic (os jogos "
       "grátis da Epic), avisar_o_que_sai (um aviso no celular no dia em que sai um episódio, um filme ou um jogo da lista; Quem recebe se "
       "escolhe na tela), marcar_streamings e desmarcar_streamings (os serviços que a casa assina: o sugerir usa só o que está neles), "
       "avisar_quando_entra (um aviso no celular quando um título do Quero ver entra num deles; Quem recebe se escolhe na tela), backup_sozinho (um backup por semana na pasta share, sem ninguém tocar), a cor do app e a cor_do_dia (uma cor "
       "por dia, a mesma em todos os apps). As lojas (Steam e as outras) só "
       "se conectam pela tela.",
       {**{k: {"type": "boolean"} for k in ("filmes", "series", "jogos", "livros", "categorias_unicas", "marcar_quem_ve", "sensores", "guardar_concluidos",
                                            "novidades_dos_jogos", "menor_preco", "gratis_na_epic", "avisar_o_que_sai", "avisar_quando_entra", "backup_sozinho", "cor_do_dia")},
         **{k: {"type": "array", "items": {"type": "string"}, "description": "Os nomes: Netflix, Prime Video, Max…"} for k in ("marcar_streamings", "desmarcar_streamings")},
         **{k: {"type": "integer", "minimum": 0, "maximum": R.CADA_MAX} for k in ("novidades_a_cada", "menor_preco_a_cada")},
        "cor": {"type": "string", "enum": list(R.CORES), "description": "A cor do app (Aparência), da paleta; desliga a Cor do dia."}}, grava=True),
    # 0.49.0 (o dono: "No odisseia tem que ter daí aba de gráficos e de relatório"): o que a tela Gráficos mostra
    # 0.53.0 (o estudo dos gráficos; o dono: «gráficos que realmente importam, que tragam coisas boas ou ruins»)
    _f("graficos", "Gráficos", "Os números e os gráficos da tela Gráficos e do Relatório, em texto: quantos na lista, "
       "em Quero ver, concluídos e em andamento; quantos entraram e quantos foram concluídos por mês, o que está parado e há quanto tempo a lista espera (cada um "
       "com a frase do bom ou do ruim); os jogos sem plataforma; por tipo; de cada tipo, os gêneros, onde a casa assiste ou joga "
       "(o serviço ou a plataforma escolhida, nunca todas onde saiu) e quem vê mais; as categorias e as páginas lidas por mês (os "
       "livros em Lendo). Num período e num tipo. Para uma análise, use indicadores.",
       {"periodo": {"type": "string", "enum": ["mes", "mes-passado", "90d", "ano", "12m", "tudo", "outro"],
                    "description": "mes: este mês; 90d: os últimos 3 meses; 12m: o último ano; outro: as datas de de e ate. Sem ele, tudo."},
        "de": {"type": "string", "description": "No outro: o primeiro dia (AAAA-MM-DD)."},
        "ate": {"type": "string", "description": "No outro: o último dia (AAAA-MM-DD); sem ele, até hoje."},
        "tipo": {"type": "string", "enum": TIPOS}}),
    # 0.53.0: o CorrerIA monta os gráficos da casa com os dos apps e, a pedido, a Conversa analisa
    _f("indicadores", "Indicadores e gráficos", "A fonte para os pedidos de análise, «como estamos», «o que piorou» e «o que "
       "melhorou» no que a casa vê, joga e lê, sem IA, em JSON: os números que importam agora, cada um com o sinal (ruim, bom ou "
       "neutro): a fila (o que espera em Quero), o que está em andamento, o que está parado há mais de um mês, o que espera há "
       "mais de 6 meses, os episódios assistidos no mês e os jogos sem plataforma; e, mês a mês (12 meses), os episódios e as "
       "páginas, quantos entraram na lista e quantos foram concluídos (e a fila do mês), mais quem da casa tem o quê. Com "
       "graficos: true, também os números de cada gráfico da tela Gráficos, para escrever a análise.",
       {"graficos": {"type": "boolean", "description": "true: junta os números de cada gráfico (para uma análise)."}}),
    _f("cotas", "Cotas das integrações", "Quanto da cota gratuita das APIs configuradas no OdisseIA já foi usado (Google Books)."),
    # 0.52.0 (o dono: «Criar opção para novidades para que a IA veja as novidades do jogo…»): só lê (e, pedindo, busca um jogo)
    _f("novidades", "Novidades dos jogos", "As novidades dos jogos acompanhados que a IA achou na internet (atualizações, "
       "temporadas, expansões, eventos, fim dos servidores, anúncios), com a data, a fonte e as novas desde a última olhada, e as "
       "opções delas (de quanto em quanto tempo confere, o horário, quem recebe o aviso no celular e se só as grandes). Com jogo, "
       "só as dele; com buscar: true, procura agora as desse jogo na internet (o que foi conferido nos últimos 3 dias vale). Não "
       "muda a lista.",
       {"jogo": {"type": "string", "description": "O id do jogo (t…) ou o nome."},
        "buscar": {"type": "boolean", "description": "Procurar agora na internet as novidades do jogo (só com jogo)."}}),
    # 0.54.0 (o dono: «puxar os jogos das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»): só leem o que
    # já foi lido (nada sai daqui para as lojas)
    _f("biblioteca", "Biblioteca de jogos", "Os jogos que a casa tem nas lojas conectadas (Steam e as outras), um por jogo: as "
       "lojas, as horas jogadas, o dia em que jogou por último, as conquistas e se já está na lista da casa (Quero jogar, "
       "Jogando, Jogado). A Biblioteca não é a lista: para pôr um jogo nela, adicionar; para Jogando, marcar com jogando. Com "
       "busca, os que têm o texto no nome; com loja, os de uma loja.",
       {"busca": {"type": "string", "description": "Um pedaço do nome do jogo."},
        "loja": {"type": "string", "enum": list(R.LOJAS), "description": "Só os jogos desta loja."}}),
    _f("precos", "Menor preço e grátis", "O menor preço de agora e o menor de todos dos jogos em Quero jogar e na lista de "
       "desejos da Steam (pelo IsThereAnyDeal, no Brasil, ou pela CheapShark, em dólar), os em promoção primeiro (com desconto "
       "e até 10% acima do menor de todos), e os jogos grátis agora na Epic, com a data de fim. Com jogo, só os com o nome.",
       {"jogo": {"type": "string", "description": "Um pedaço do nome do jogo."}}),
    _f("atualizar_titulo", "Atualizar os dados de um título", "Busca de novo no TMDB, no IGDB ou na Open Library os dados de um "
       "título (o próximo episódio, onde assistir, as plataformas, a capa), como o Atualizar da ficha.", {"titulo": _TIT}, ["titulo"], grava=True),
    _f("desfazer_apagar", "Desfazer o apagar", "Traz de volta, como estavam (com o episódio, quem viu e a categoria), os títulos "
       "apagados agora há pouco pela conversa (até 30 minutos depois).", grava=True),
    _f("fazer_backup", "Fazer backup", "Salva um backup do OdisseIA (os títulos, as categorias e as capas) na pasta share do Home "
       "Assistant (o Backup de Mais › Configurações › Dados). Restaurar, importar e começar do zero, só pela tela.", grava=True),
]
SO_DO_SERVIDOR = ("opcoes", "mudar_opcoes", "atualizar_titulo", "desfazer_apagar", "fazer_backup", "graficos", "buscar_livro", "novidades", "indicadores",
                  "biblioteca", "precos", "cotas")  # 0.18.0: rodam no server.py
POR_NOME = {f["nome"]: f for f in FERRAMENTAS}


class ErroFerramenta(ValueError):
    pass


# 0.51.0 (a revisão das configurações, o dono: «Sim, todos»): as ferramentas que só valem com um dos tipos ligados
SO_COM_TIPO = {"lendo": ("livro",), "buscar_livro": ("livro",), "proximo_episodio": ("serie",),
               "lista_pronta": ("filme", "serie", "jogo"), "adicionar_colecao": ("filme", "jogo")}


def ligada(nome, d):
    """0.51.0: a ferramenta vale com o que está ligado (Opções › O que controlar)."""
    if nome == "novidades":  # 0.52.0: com a chave delas, o Usar IA e os jogos
        return R.novidades_ligadas(d)
    if nome == "biblioteca":  # 0.54.0: com uma loja ligada
        return bool(R.lojas_ligadas(d))
    if nome == "precos":  # 0.54.0: com o Menor preço ou o Grátis na Epic ligado
        return R.precos_ligados(d) or R.gratis_ligado(d)
    so = SO_COM_TIPO.get(nome)
    return not so or any(t in R.tipos_ligados(d) for t in so)


def desligada(nome):
    if nome == "novidades":
        return ("As Novidades dos jogos estão desligadas no OdisseIA (Opções › Novidades dos jogos; precisam do Usar IA e dos "
                "jogos ligados; ligue com odisseia_mudar_opcoes).")
    if nome == "biblioteca":
        return "Nenhuma loja ligada no OdisseIA (Configurações › Integrações: Steam e as outras; conecta-se pela tela)."
    if nome == "precos":
        return "O Menor preço e o Grátis na Epic estão desligados no OdisseIA (ligue com odisseia_mudar_opcoes)."
    tipos = " ou ".join(R.PLURAIS[t] for t in SO_COM_TIPO[nome])
    return f"Os {tipos} estão desligados no OdisseIA (Opções › O que controlar; ligue com odisseia_mudar_opcoes)."


def lista(d=None):
    """0.51.0 (a revisão das configurações, o dono: «Sim, todos»): a lista segue o que está ligado, como o toolList(on) do
    ResolvIA: sem o tipo, a ferramenta só dele sai e o tipo sai dos enums; sem o Guardar o que foi concluído, o buscar não
    filtra por visto (nada concluído fica). A recusa na hora continua (o ligada e o R.conferir_tipo). Sem d, todas."""
    if d is None:
        return [dict(f) for f in FERRAMENTAS]
    lig, guarda = R.tipos_ligados(d), R.guarda_concluidos(d)
    out = []
    for f in FERRAMENTAS:
        if not ligada(f["nome"], d):
            continue
        props = {}
        for k, p in f["entrada"]["properties"].items():
            if k == "tipo" and "enum" in p:
                p = dict(p, enum=[t for t in p["enum"] if t in lig])
            elif k in ("situacao", "data") and f["nome"] in SEM_SITUACAO and not guarda:
                continue  # 0.51.2: sem guardar o que foi concluído, sem a situacao (só sobraria o quero)
            props[k] = p
        g = dict(f, entrada=dict(f["entrada"], properties=props))
        if not guarda and f["nome"] in SEM_HISTORICO_DESC:
            g["descricao"] = f["descricao"].replace(*SEM_HISTORICO_DESC[f["nome"]])
        out.append(g)
    return out


def conferir(nome, args):
    """Os argumentos valem pelo esquema da ferramenta (os que não existem, os obrigatórios e os tipos)."""
    f = POR_NOME[nome]
    args = args if isinstance(args, dict) else {}
    props = f["entrada"]["properties"]
    sobra = [k for k in args if k not in props]
    if sobra:
        raise ErroFerramenta(f"Argumento desconhecido: {', '.join(sobra)}. Valem: {', '.join(props) or 'nenhum'}.")
    falta = [k for k in f["entrada"]["required"] if args.get(k) in (None, "")]
    if falta:
        raise ErroFerramenta("Falta: " + ", ".join(falta) + ".")
    for k, v in args.items():
        p = props[k]
        if p["type"] == "integer" and (not isinstance(v, int) or isinstance(v, bool)):
            raise ErroFerramenta(f"{k} é um número inteiro.")
        if p["type"] == "string" and not isinstance(v, str):
            raise ErroFerramenta(f"{k} é um texto.")
        if p["type"] == "array" and (not isinstance(v, list) or any(not isinstance(x, str) for x in v)):
            raise ErroFerramenta(f"{k} é uma lista de nomes.")
        if "enum" in p and v not in p["enum"]:
            raise ErroFerramenta(f"{k} vale: {', '.join(p['enum'])}.")
        if p["type"] == "integer" and ("minimum" in p and v < p["minimum"] or "maximum" in p and v > p["maximum"]):
            raise ErroFerramenta(f"{k} vai de {p['minimum']} a {p['maximum']}." if "maximum" in p else f"{k} é {p['minimum']} ou mais.")
    return args


def ids_de(nomes, pessoas):
    """Os ids das pessoas pelos nomes (o primeiro nome basta, sem acento nem maiúsculas); «todos» é a casa toda."""
    if any(R.sem_acento(n) in ("todos", "todas", "a casa toda") for n in nomes):
        return [p["id"] for p in pessoas]
    out = []
    for n in nomes:
        alvo = R.sem_acento(n)
        p = next((p for p in pessoas if alvo in (R.sem_acento(p["nome"]), R.sem_acento(p["nome"]).split(" ")[0], p["id"])), None)
        if not p:
            raise ErroFerramenta(f"«{n}» não é uma pessoa da casa. Valem: {', '.join(x['nome'] for x in pessoas) or 'nenhuma'}.")
        out.append(p["id"])
    return out


def nomes_de(ids, pessoas):
    m = {p["id"]: p["nome"] for p in pessoas}
    return [m.get(i, i.split(".", 1)[-1].replace("_", " ").title()) for i in ids]


def _de_quem(t, a, d, pessoas, pessoa):
    """0.86.0: de quem é o episódio, com o «Cada um no seu»: o dito em de_quem ou quem pede; sem saber, pergunta. Sem ele, None."""
    cada = [] if a.get("cada_um") is False else R.cada_um(t, d) or (t["quem"] if a.get("cada_um") and len(t["quem"]) > 1 else [])
    ditos = ids_de([a["de_quem"]], pessoas) if a.get("de_quem") else []
    if len(ditos) > 1:
        return None  # todos: o episódio da casa
    dito = ditos[0] if ditos else pessoa if pessoa in cada else None
    if dito and dito not in cada:
        raise ErroFerramenta(f"{nomes_de([dito], pessoas)[0]} não está em Quem de «{t['nome']}», ou o Cada um no seu está desligado.")
    if cada and not dito:
        raise ErroFerramenta("Diga de quem é o episódio (de_quem): " + " ou ".join(nomes_de(cada, pessoas)) + ".")
    return dito


def _parou(t, pessoa, nome=""):
    v = R.vista(t, pessoa)
    falta = R.faltam(v)
    return (nome + " " if nome else "") + (f"parou em {R.ep_txt(v['temp'], v['ep'])}" if v["temp"] else "não começou") + (f" (faltam {falta})" if nome and falta else f" · faltam {falta}" if falta else "")


def linha(t, pessoas, d=None):
    sem = d is not None and not R.guarda_concluidos(d)  # 0.51.2: sem guardar o que foi concluído, só está na lista
    sit = "lendo" if R.lendo(t) else "jogando" if R.jogando(t) else "acompanhando" if R.acompanhando(t) else "" if sem else R.nome_sit(t['tipo'], t['situacao']).lower()
    s = f"{t['id']} | {t['nome']}" + (f" ({t['ano']})" if t["ano"] else "") + f" · {R.TIPOS[t['tipo']].lower()}" + (f" · {sit}" if sit else "")
    if t["situacao"] == "visto" and t.get("visto_em") and not sem:  # 0.84.0: a data em que viu
        s += " em " + R.data_br(t["visto_em"])
    if t["tipo"] == "livro" and t.get("autores"):
        s += " · " + t["autores"][0]
    if R.lendo(t):
        s += " · " + R.pagina_txt(t)
    if t["tipo"] == "serie" and t["temp"]:
        cada = R.cada_um(t, d)
        s += " · " + (", ".join(_parou(t, p, n) for p, n in zip(cada, nomes_de(cada, pessoas))) if cada else _parou(t, None))
    cat = R.nome_categoria(d, t) if d else ""
    if cat:
        s += f" · {cat}"
    if t["quem"]:
        s += " · " + ", ".join(nomes_de(t["quem"], pessoas))
    return s


def _onde(t):
    o = t.get("onde") or {}
    partes = [f"{n}: {', '.join(o[k])}" for k, n in (("assinatura", "assinatura"), ("gratis", "grátis"), ("alugar", "alugar"), ("comprar", "comprar")) if o.get(k)]
    return ("Onde assistir no Brasil (JustWatch): " + "; ".join(partes) + ".") if partes else "Onde assistir: nada no Brasil, pelo que a JustWatch sabe."


def streaming_de(d, nome):
    """0.88.0: o streaming de um nome dito («prime», «hbo max»), entre os que dá para marcar nas Opções."""
    todos = ST.todos(d["ajustes"], d["titulos"])
    alvo = ST.palavras(R.nome_plataforma(nome))
    achou = [n for n in todos if ST.palavras(n) == alvo] or ST.de_assinaturas([nome], todos)
    if len(achou) != 1:
        raise ErroFerramenta(f"Não conheço o streaming «{nome}». Os que dá para marcar: " + ", ".join(todos) + ".")
    return achou[0]


def casa_de(d):
    return ST.da_casa(d.get("ajustes") or {})


def texto_sugestoes(d, a, pessoas, agora):
    """0.15.0: o que ver ou jogar hoje, da lista: as séries em andamento com episódio para ver, depois o Quero ver, o que está
    numa assinatura ou de graça na frente e, entre eles, o que combina com os gêneros que a casa mais viu."""
    quantos = max(1, min(10, int(a.get("quantos") or 5)))
    hoje = agora[:10]
    ts = [t for t in d["titulos"] if t["situacao"] == "quero" and (not a.get("tipo") or t["tipo"] == a["tipo"])]
    ts = [t for t in ts if t["tipo"] == "serie" or R.sai_em(t, hoje) <= hoje]  # o jogo e (0.85.0) o filme que ainda não saíram
    if a.get("minutos"):  # 0.85.0 (a ideia OD-R03): só filme e série têm quanto dura
        ts = [t for t in ts if t["tipo"] in ("filme", "serie") and R.cabe(t, int(a["minutos"]))]
    if a.get("idade_ate"):  # 0.89.0
        ts = [t for t in ts if R.cabe_na_idade(t, a["idade_ate"])]
    if a.get("quem"):
        quem = set(ids_de(a["quem"], pessoas))
        ts = [t for t in ts if not t["quem"] or quem & set(t["quem"])]
    serv = R.sem_acento(a.get("servico") or "")

    def onde(t):
        o = t.get("onde") or {}
        return [n for n in list(o.get("assinatura") or []) + list(o.get("gratis") or []) if not serv or serv in R.sem_acento(n)]
    casa = [] if serv else casa_de(d)
    if serv:
        ts = [t for t in ts if onde(t)]
    elif casa:  # 0.88.0: como o Sortear da tela; o jogo e o livro não têm streaming e continuam
        ts = [t for t in ts if t["tipo"] in ("jogo", "livro") or R.nos_da_casa(t, casa)]
    gosto = {}
    for t in d["titulos"]:
        if t["situacao"] == "visto":
            for g in t.get("generos") or []:
                gosto[g] = gosto.get(g, 0) + 1

    so = next(iter(quem)) if a.get("quem") and len(quem) == 1 and (d.get("ajustes") or {}).get("quem") else None  # 0.86.0: o Cada um no seu, para uma pessoa só

    def vendo_ja(t):
        v = R.vista(t, so) if t["tipo"] == "serie" else t
        return R.em_andamento(v) and bool(R.faltam(v))

    def nota(t):
        vendo = vendo_ja(t) or R.lendo(t)
        return (0 if vendo else 1, 0 if (onde(t) or t["tipo"] in ("jogo", "livro")) else 1, -sum(gosto.get(g, 0) for g in t.get("generos") or []), R.sem_acento(t["nome"]))
    ts.sort(key=nota)
    if not ts:
        return "Nada na lista para sugerir com esses filtros" + (f", só nos streamings da casa ({', '.join(casa)})." if casa else ".")
    linhas = [f"{min(quantos, len(ts))} de {len(ts)} {'título' if len(ts) == 1 else 'títulos'} para hoje:"]
    for t in ts[:quantos]:
        porque = []
        if vendo_ja(t):
            porque.append(f"em andamento, parou em {R.ep_txt(*R.onde_parou(t, so))}")
        if R.lendo(t):
            porque.append("lendo, " + R.pagina_txt(t))
        if onde(t):
            porque.append("em " + ", ".join(dict.fromkeys(onde(t))))
        elif t["tipo"] in ("filme", "serie"):
            porque.append("em nenhuma assinatura")
        comuns = [g for g in t.get("generos") or [] if gosto.get(g)]
        if comuns:
            porque.append("a casa já viu bastante " + ", ".join(comuns[:2]).lower())
        linhas.append(f"- {t['id']} | {t['nome']}" + (f" ({t['ano']})" if t["ano"] else "") + f" · {R.TIPOS[t['tipo']].lower()}" + (" · " + R.idade_txt(t["idade"]).lower() if t.get("idade") else "") + (": " + "; ".join(porque) if porque else ""))
    return "\n".join(linhas)


def texto_servicos(ts, a):
    """0.13.0: quantos títulos de cada assinatura (por_servico do buscar), o que mais tem primeiro, e os que não estão em nenhuma."""
    conta, exemplos = {}, {}
    fora = 0
    for t in ts:
        nomes = list(dict.fromkeys((t.get("onde") or {}).get("assinatura") or []))
        if not nomes:
            fora += 1
        for n in nomes:
            conta[n] = conta.get(n, 0) + 1
            exemplos.setdefault(n, []).append(t["nome"])
    if not ts:
        return "Nenhum título com esses filtros."
    filtro = R.nome_sit(a["tipo"], a["situacao"]).lower() if a.get("tipo") and a.get("situacao") else ""
    out = [f"{len(ts)} títulos" + (f" ({filtro})" if filtro else "") + ", por assinatura (pelo que a JustWatch sabe):"]
    for n, k in sorted(conta.items(), key=lambda x: (-x[1], R.sem_acento(x[0]))):
        out.append(f"- {n}: {k} " + ("título" if k == 1 else "títulos") + " (" + ", ".join(exemplos[n][:4]) + (", …" if k > 4 else "") + ")")
    if fora:
        out.append(f"- Em nenhuma assinatura: {fora}")
    return "\n".join(out)


def resumo(d, pessoas, hoje=None):
    hoje = hoje or date.today()
    ts = d["titulos"]
    if not ts:
        return "A lista da casa está vazia."
    if R.guarda_concluidos(d):
        cont = "; ".join(f"{R.PLURAIS[tp]}: " + ", ".join(f"{sum(1 for t in ts if t['tipo'] == tp and t['situacao'] == k)} {R.nome_sit(tp, k).lower()}" for k in R.SITUACOES)
                         for tp in R.TIPOS if any(t["tipo"] == tp for t in ts))
    else:  # 0.49.0: sem guardar o que foi concluído, só o que está na lista (0.51.2: sem o nome da situação)
        cont = "; ".join(f"{R.PLURAIS[tp]}: {sum(1 for t in ts if t['tipo'] == tp)}" for tp in R.TIPOS if any(t["tipo"] == tp for t in ts))
    out = [f"{len(ts)} títulos ({cont})."]
    vendo = [t for t in ts if R.em_andamento(t)]
    if vendo:
        out.append("Séries em andamento:")
        out += ["- " + linha(t, pessoas, d) for t in vendo[:12]]
    lendo = [t for t in ts if R.lendo(t)]
    if lendo:
        out.append("Livros que a casa está lendo:")
        out += ["- " + linha(t, pessoas, d) for t in lendo[:12]]
    ate = (hoje + timedelta(days=14)).isoformat()
    prox = [R.episodio_de(t, hoje.isoformat()) | {"serie": t["nome"]} for _, t in R.saem(d, hoje.isoformat(), ate, ("serie",))]
    if prox:
        out.append("Episódios que saem nos próximos 14 dias:")
        out += [f"- {R.data_br(p['data'])}: {p['serie']} {R.ep_txt(p['temp'], p['ep'])}" for p in prox[:12]]
    # 0.9.0: os jogos em Quero jogar que saem nos próximos 30 dias (a etapa Vão sair das rondas do CorrerIA 1.37.0)
    ate_j = (hoje + timedelta(days=30)).isoformat()
    filmes, jogos = ([t for _, t in R.saem(d, hoje.isoformat(), ate_j, (k,))] for k in ("filme", "jogo"))
    if filmes:  # 0.85.0 (a ideia OD-R42)
        out.append("Filmes que estreiam nos próximos 30 dias:")
        out += [f"- {R.data_br(t['data'])}: {t['nome']}" for t in filmes[:12]]
    if jogos:
        out.append("Jogos que saem nos próximos 30 dias:")
        out += [f"- {R.data_br(t['data'])}: {t['nome']}" + (f" ({', '.join(t['plataformas'][:3])})" if t.get("plataformas") else "") for t in jogos[:12]]
    cats = [f"{R.PLURAIS[k]}: {', '.join(c['nome'] for c in d['categorias'][k])}" for k in R.TIPOS if d.get("categorias", {}).get(k)]
    if d.get("ajustes", {}).get("cat_unicas") is True and cats:  # uma lista só, de todos os tipos
        cats = ["de todos os tipos: " + cats[0].split(": ", 1)[1]]
    if cats:
        out.append("Categorias da casa: " + "; ".join(cats) + ".")
    return "\n".join(out)


AGORA_MAX = 40  # 0.19.0: as linhas do agora (0.87.6: eram 8, e um quadro do CorrerIA dizia que não havia nada do que ficou de fora)
AGORA_DIAS = 7


def texto_agora(d, hoje, novas=None):
    """0.19.0 (o dono, no CorrerIA: "colocar algumas coisas do tipo agora com os dados da tela cheia, para que o correria vire
    uma centralzinha de infos"): o que vale agora, em linhas curtas, para o Agora do CorrerIA: {linhas: [{texto, detalhe?,
    tom?: hoje}], total}. Primeiro o que sai hoje (o episódio de uma série da lista, o filme e o jogo que a casa quer), depois as séries
    com episódio para ver (o Continuar vendo do Agora daqui), as novidades dos jogos que ninguém leu ainda (0.75.0; novas:
    {id: quantas}, o cartão Novidades para ler) e, por último, os episódios dos próximos dias."""
    h, ate = hoje.isoformat(), (hoje + timedelta(days=AGORA_DIAS)).isoformat()
    itens = []
    for t in d["titulos"]:
        p = R.episodio_de(t, h) if t["tipo"] == "serie" else None
        if p and p.get("data") == h:
            itens.append((0, h, {"texto": t["nome"], "detalhe": f"sai hoje: {R.ep_txt(p['temp'], p['ep'])}", "tom": "hoje", "tipo": "serie"}))
        elif p and h < str(p.get("data")) <= ate:
            itens.append((3, p["data"], {"texto": t["nome"], "detalhe": f"sai {R.data_br(p['data'])[:5]}: {R.ep_txt(p['temp'], p['ep'])}", "tipo": "serie"}))
        if t["tipo"] != "serie" and R.sai_em(t, h) == h:  # 0.85.0: o filme que estreia hoje também
            itens.append((0, h, {"texto": t["nome"], "detalhe": "sai hoje", "tom": "hoje", "tipo": t["tipo"]}))
        n = R.faltam(t) if R.em_andamento(t) else None
        if n:
            itens.append((1, t.get("visto_em") or "", {"texto": t["nome"], "detalhe": f"{n} {'episódio' if n == 1 else 'episódios'} para ver", "tipo": "serie"}))
        if R.lendo(t):  # 0.50.0: o Continuar lendo
            itens.append((1, "", {"texto": t["nome"], "detalhe": "lendo: " + R.pagina_txt(t), "tipo": "livro"}))
        ler = (novas or {}).get(t["id"])
        if ler:
            itens.append((2, "", {"texto": t["nome"], "detalhe": f"{ler} {'novidade' if ler == 1 else 'novidades'} para ler", "tipo": "jogo"}))
    itens.sort(key=lambda x: (x[0], x[1]))
    return json.dumps({"linhas": [x[2] for x in itens[:AGORA_MAX]], "total": len(itens)}, ensure_ascii=False)


def chamar(nome, args, d, pessoas, pessoa=None, det=None, agora=None, novas=None):
    """(texto, mudou). det: os detalhes do TMDB que o server.py já procurou (só no adicionar); novas: as novidades por ler de
    cada jogo (só no agora)."""
    if nome not in POR_NOME:
        raise KeyError(nome)
    a = conferir(nome, args)
    agora = agora or datetime.now().isoformat(timespec="seconds")
    try:
        if nome == "resumo":
            return resumo(d, pessoas, date.fromisoformat(agora[:10])), False
        if nome == "agora":
            return texto_agora(d, date.fromisoformat(agora[:10]), novas), False
        if nome == "sugerir":
            return texto_sugestoes(d, a, pessoas, agora), False
        if nome == "buscar":
            ts = d["titulos"]
            if a.get("texto"):
                alvo = R.sem_acento(a["texto"])
                ts = [t for t in ts if alvo in R.sem_acento(t["nome"]) or alvo in R.sem_acento(t["original"])]
            if a.get("tipo"):
                ts = [t for t in ts if t["tipo"] == a["tipo"]]
            if a.get("situacao"):
                ts = [t for t in ts if t["situacao"] == a["situacao"]]
            if a.get("pessoa"):
                pid = ids_de([a["pessoa"]], pessoas)[0]
                ts = [t for t in ts if pid in t["quem"]]
            if a.get("categoria"):
                alvo = R.sem_acento(a["categoria"])
                ts = [t for t in ts if R.sem_acento(R.nome_categoria(d, t)) == alvo]
            if a.get("onde"):  # 0.13.0: por assinatura ou de graça, num serviço
                alvo = R.sem_acento(a["onde"])
                ts = [t for t in ts if any(alvo in R.sem_acento(n) for k in ("assinatura", "gratis") for n in (t.get("onde") or {}).get(k) or [])]
            if a.get("da_para_ver_agora") is True:  # 0.88.0
                if not casa_de(d):
                    raise ErroFerramenta("Nenhum streaming da casa marcado: marque em Configurações › Opções ou com odisseia_mudar_opcoes (marcar_streamings).")
                ts = [t for t in ts if R.nos_da_casa(t, casa_de(d))]
            if a.get("idade_ate"):  # 0.89.0
                ts = [t for t in ts if R.cabe_na_idade(t, a["idade_ate"])]
            if a.get("por_servico") is True:
                return texto_servicos(ts, a), False
            ts = sorted(ts, key=lambda t: t["atualizado"], reverse=True)
            lim = a.get("limite") or 20
            if not ts:
                return "Nenhum título com esses filtros.", False
            com_onde = bool(a.get("onde") or a.get("da_para_ver_agora"))
            return "\n".join([f"{len(ts)} títulos" + (f" (os {lim} mais recentes)" if len(ts) > lim else "") + ":"]
                              + ["- " + linha(t, pessoas, d) + (" · " + R.idade_txt(t["idade"]).lower() if a.get("idade_ate") else "") + (" · " + _onde(t) if com_onde else "") for t in ts[:lim]]), False
        t = R.achar(d, a.get("titulo")) if "titulo" in a else None
        if nome == "ver":
            out = [linha(t, pessoas, d)]
            if t["generos"]:
                out.append("Gêneros: " + ", ".join(t["generos"]) + ".")
            if t["tipo"] == "filme" and t.get("duracao"):
                out.append(f"Duração: {t['duracao']} min.")
            if t["tipo"] in ("filme", "serie") and t.get("idade") is not None:  # 0.89.0
                out.append("Idade indicada no Brasil: " + (R.idade_txt(t["idade"]).lower() or "sem") + ".")
            if t["tipo"] == "livro":
                if t.get("autores"):
                    out.append(("Autores: " if len(t["autores"]) > 1 else "Autor: ") + ", ".join(t["autores"]) + ".")
                if t.get("paginas"):
                    out.append(f"Páginas: {t['paginas']}.")
                if R.lendo(t):
                    out.append("Lendo: " + R.pagina_txt(t) + ".")
                if t.get("editora"):
                    out.append(f"Editora: {t['editora']}.")
                if t.get("isbn"):
                    out.append(f"ISBN: {t['isbn']}.")
            if t["tipo"] == "jogo":
                if t.get("plataformas"):
                    out.append("Plataformas: " + ", ".join(t["plataformas"]) + ".")
            if t["tipo"] in ("filme", "jogo") and t.get("data"):  # 0.85.0: a estreia do filme também
                out.append(("Sai em " if t["data"] > agora[:10] else "Saiu em ") + R.data_br(t["data"]) + ".")
            if t.get("plataforma"):  # 0.50.0: onde a casa joga ou assiste
                out.append(("Onde a casa joga: " if t["tipo"] == "jogo" else "Onde a casa assiste: ") + t["plataforma"] + ".")
            if t["tipo"] in ("filme", "jogo") and t.get("colecao"):
                out.append(f"Coleção: {t['colecao']['nome']}.")
            if t["tipo"] == "serie":
                if t["temporadas"]:
                    out.append("Temporadas: " + ", ".join(f"T{s['n']} ({s['episodios']} ep.)" for s in t["temporadas"]) + (" · terminou" if t["fim"] else "") + ".")
                if t.get("ultimo"):
                    out.append(f"Último que saiu: {R.ep_txt(t['ultimo']['temp'], t['ultimo']['ep'])}" + (f" em {R.data_br(t['ultimo']['data'])}" if t["ultimo"]["data"] else "") + ".")
                if t.get("proximo"):
                    out.append(f"Próximo: {R.ep_txt(t['proximo']['temp'], t['proximo']['ep'])} em {R.data_br(t['proximo']['data'])}.")
            if t["tipo"] in ("filme", "serie"):
                out.append(_onde(t))
                if casa_de(d):  # 0.88.0
                    nos = R.nos_da_casa(t, casa_de(d))
                    out.append("Nos streamings da casa: " + (", ".join(nos) if nos else "em nenhum") + ".")
            if t["sinopse"]:
                out.append("Sinopse: " + t["sinopse"])
            if t["notas"]:
                out.append("Notas da casa: " + t["notas"])
            return "\n".join(out), False
        if nome == "adicionar":
            if not det:
                onde = "IGDB" if a.get("tipo") == "jogo" else "Google Books nem na BrasilAPI" if a.get("tipo") == "livro" else "TMDB" if a.get("tipo") or "jogo" not in R.tipos_ligados(d) else "TMDB nem no IGDB"
                link = " Mande o link da página do jogo no IGDB (igdb.com/games/…)." if onde.endswith("IGDB") else ""
                raise ErroFerramenta(f"Não achei «{a['nome']}» no {onde}.{link}")
            quem = ids_de(a["quem"], pessoas) if "quem" in a else ([pessoa] if pessoa and pessoa in {p["id"] for p in pessoas} else [])
            cat = R.achar_categoria(d, det["tipo"], a["categoria"]) if a.get("categoria") else ""
            if a.get("situacao") == "visto" and not R.guarda_concluidos(d) and not R.ja_na_lista(d, det):
                raise ErroFerramenta("O Guardar o que foi concluído está desligado: o que já foi visto não entra na lista.")
            novo, criou = R.criar(d, det, a.get("situacao") or "quero", quem, agora)
            if not criou:
                return f"Já está na lista: {linha(novo, pessoas, d)}", False
            if cat:
                novo["categoria"] = cat
            return f"Adicionado: {linha(novo, pessoas, d)}", True
        if nome == "marcar":
            campos = {k: a[k] for k in ("situacao", "notas", "pagina", "plataforma", "jogando", "acompanhando") if k in a}
            if "data" in a:
                campos["visto_em"] = a["data"]
            if "categoria" in a:
                campos["categoria"] = R.achar_categoria(d, t["tipo"], a["categoria"])
            if "temporada" in a or "episodio" in a:
                # a revisão: outra temporada sem o episódio ficava com o episódio da temporada de antes (T3 E7 de quem viu T2 E7)
                de = _de_quem(t, a, d, pessoas, pessoa)
                era = R.onde_parou(t, de)
                if t["tipo"] == "serie" and "episodio" not in a and a["temporada"] and a["temporada"] != era[0]:
                    raise ErroFerramenta(f"Diga também o episódio da temporada {a['temporada']} (o último visto).")
                campos.update(temp=a.get("temporada", era[0]), ep=a.get("episodio", era[1]), pessoa=de)
            if "cada_um" in a:
                if not d["ajustes"]["quem"]:
                    raise ErroFerramenta("O Marcar quem vê está desligado no OdisseIA (Mais › Configurações › Opções).")
                campos["cada"] = a["cada_um"]
            if "quem" in a:
                campos["quem"] = ids_de(a["quem"], pessoas)
            if not campos:
                raise ErroFerramenta("Diga o que mudar: situacao, data, categoria, temporada e episodio, pagina, jogando, quem ou notas.")
            R.mudar(t, campos, {p["id"] for p in pessoas}, agora)
            return f"Feito: {linha(t, pessoas, d)}", True
        if nome == "marcar_varios":
            ts = list({id(t): t for t in (R.achar(d, x) for x in a["titulos"])}.values())
            if not ts:
                raise ErroFerramenta("Diga quais títulos.")
            base = {c: a[k] for k, c in (("situacao", "situacao"), ("data", "visto_em")) if k in a}
            if "quem" in a:
                base["quem"] = ids_de(a["quem"], pessoas)
            if not base and "categoria" not in a:
                raise ErroFerramenta("Diga o que mudar: situacao, data, categoria ou quem.")
            itens = []
            for t in ts:
                c = dict(base)
                if "categoria" in a:
                    c["categoria"] = R.achar_categoria(d, t["tipo"], a["categoria"])
                itens.append({"id": t["id"], "campos": c})
            R.lote(d, itens, {p["id"] for p in pessoas}, agora)
            return "\n".join([f"Feito em {len(ts)} {'título' if len(ts) == 1 else 'títulos'}:"] + ["- " + linha(t, pessoas, d) for t in ts]), True
        if nome == "lendo":
            return texto_lendo(d, pessoas), False
        if nome == "proximo_episodio":
            de = _de_quem(t, a, d, pessoas, pessoa)
            R.proximo_ep(t, agora, de)
            fim = " A série acabou: ficou como Visto." if R.guarda_concluidos(d) else " A série acabou e sai da lista."  # 0.51.2
            por = f" por {nomes_de([de], pessoas)[0]}" if de else ""
            return f"Feito: {t['nome']} {R.ep_txt(*R.onde_parou(t, de))} visto{por}." + (fim if t["situacao"] == "visto" else ""), True
        if nome == "categoria":
            unicas = d["ajustes"].get("cat_unicas") is True
            tipo, acao = a.get("tipo") or (R.tipos_ligados(d)[0] if unicas else None), a["acao"]
            if not tipo:
                raise ErroFerramenta("Falta: tipo (filme, serie, jogo ou livro).")
            if tipo not in R.tipos_ligados(d):
                raise ErroFerramenta(f"Os {R.PLURAIS[tipo]} estão desligados (Mais › Configurações › Opções › O que controlar).")
            if acao == "nova":
                c = R.mudar_categorias(d, {"acao": "nova", "tipo": tipo, "nome": a["nome"], **({"cor": a["cor"]} if a.get("cor") else {})})
                return (f"Categoria criada: {c['nome']}." if unicas else f"Categoria criada nos {R.PLURAIS[tipo]}: {c['nome']}."), True
            cid = R.achar_categoria(d, tipo, a["nome"])
            velho = R.nome_categoria(d, {"tipo": tipo, "categoria": cid})
            if acao in ("renomear", "mudar"):  # 0.49.0: também a cor (a janela da categoria tem o nome e a cor)
                if not str(a.get("novo_nome") or "").strip() and not a.get("cor"):
                    raise ErroFerramenta("Falta: novo_nome ou cor.")
                c = R.mudar_categorias(d, {"acao": "editar", "id": cid, **({"nome": a["novo_nome"]} if str(a.get("novo_nome") or "").strip() else {}),
                                           **({"cor": a["cor"]} if a.get("cor") else {})})
                return (f"Categoria renomeada: {velho} → {c['nome']}." if c["nome"] != velho else f"Categoria {c['nome']}:") + (f" cor {c['cor']}." if a.get("cor") else ""), True
            n = sum(1 for t in d["titulos"] if t.get("categoria") == cid)
            R.mudar_categorias(d, {"acao": "apagar", "id": cid})
            return f"Categoria apagada: {velho}." + (f" {n} {'título ficou' if n == 1 else 'títulos ficaram'} sem categoria." if n else ""), True
        if nome == "apagar_varios":
            ts = list({id(t): t for t in (R.achar(d, x) for x in a["titulos"])}.values())
            if not ts:
                raise ErroFerramenta("Diga quais títulos.")
            fora = {t["id"] for t in ts}
            d["titulos"] = [x for x in d["titulos"] if x["id"] not in fora]
            return "\n".join([f"{'Apagado' if len(ts) == 1 else 'Apagados'} {len(ts)} {'título' if len(ts) == 1 else 'títulos'}:"] + ["- " + t["nome"] for t in ts]), True
        if nome == "apagar":  # a última: o nome já foi conferido
            d["titulos"] = [x for x in d["titulos"] if x["id"] != t["id"]]
            return f"Apagado: {t['nome']}.", True
    except R.ErroRegra as e:
        raise ErroFerramenta(str(e))


def texto_lendo(d, pessoas):
    """0.50.0: os livros em Lendo, o que andou por último primeiro."""
    ts = sorted((t for t in d["titulos"] if R.lendo(t)), key=lambda t: t.get("atualizado") or "", reverse=True)
    if not ts:
        n = sum(1 for t in d["titulos"] if t["tipo"] == "livro" and t["situacao"] == "quero")
        return "Nenhum livro em leitura agora" + (f" ({n} em Quero ler; marque a página com marcar e pagina)." if n else ".")
    out = [f"{len(ts)} {'livro' if len(ts) == 1 else 'livros'} em leitura:"]
    for t in ts:
        pct = f" ({round(100 * t['pagina'] / t['paginas'])}%)" if t.get("paginas") else ""
        out.append(f"- {t['id']} | {t['nome']}" + (" · " + t["autores"][0] if t.get("autores") else "") + " · " + R.pagina_txt(t) + pct
                   + (" · " + ", ".join(nomes_de(t["quem"], pessoas)) if t["quem"] else ""))
    return "\n".join(out)


def texto_livros(rs):
    """0.50.0: o que a busca de livros achou (o buscar_livro), com o que já está na lista."""
    if not rs:
        return "Nenhum livro com esse nome ou ISBN."
    out = [f"{len(rs)} {'livro' if len(rs) == 1 else 'livros'}:"]
    for r in rs[:10]:
        partes = [r["nome"] + (f" ({r['ano']})" if r.get("ano") else "")]
        partes += [", ".join(r["autores"][:2])] if r.get("autores") else []
        partes += [f"{r['paginas']} páginas"] if r.get("paginas") else []
        partes += [r["editora"]] if r.get("editora") else []
        partes += [f"ISBN {r['isbn']}"] if r.get("isbn") else []
        partes += [f"já na lista ({r['ja']}, {R.nome_sit('livro', r['situacao']).lower()})"] if r.get("ja") else []
        out.append("- " + " · ".join(partes))
    return "\n".join(out + ["Para pôr na lista: adicionar com tipo livro e o nome ou o ISBN."])


def melhor(resultados, nome, tipo=None, ano=None):
    """O resultado da busca do TMDB que combina com o pedido: o tipo e o ano mandam; depois o nome igual; senão o primeiro."""
    rs = [r for r in resultados if not tipo or r["tipo"] == tipo]
    if ano:
        rs = [r for r in rs if r.get("ano") in (ano, ano - 1, ano + 1)] or rs
    alvo = R.sem_acento(nome)
    iguais = [r for r in rs if alvo in (R.sem_acento(r["nome"]), R.sem_acento(r["original"]))]
    return (iguais or rs or [None])[0]


def texto_colecao(res, situacao):
    """O que adicionar uma coleção fez, numa frase."""
    jogo = res.get("tipo") == "jogo"
    sit, visto = R.nome_sit(res.get("tipo") or "filme", situacao), R.nome_sit(res.get("tipo") or "filme", "visto")
    partes = []
    if res["novos"]:
        um, varios = ("jogo posto", "jogos postos") if jogo else ("filme posto", "filmes postos")
        partes.append(f"{res['novos']} {um if res['novos'] == 1 else varios} na lista como {sit}")
    if res["marcados"]:
        partes.append(f"{res['marcados']} {'marcado' if res['marcados'] == 1 else 'marcados'} como {visto}")
    if res["ja"]:
        partes.append(f"{res['ja']} já {'estava' if res['ja'] == 1 else 'estavam'} na lista")
    if res["fora"]:
        partes.append(f"{res['fora']} ainda não {'saiu' if res['fora'] == 1 else 'saíram'}")
    cat = f" Categoria de todos: {res['categoria'] or 'nenhuma'}." if "categoria" in res else ""
    return f"{res['nome']}: " + (", ".join(partes) if partes else "nada a mudar") + "." + cat


COLECOES = {"colecao": "coleção de filmes", "colecao_jogos": "coleção de jogos"}


def texto_lista(nome, rs, tipo=""):
    """Uma lista pronta em linhas, dizendo o que a casa já tem."""
    titulo = (G.LISTAS if tipo == "jogo" else T.LISTAS)[nome]
    if not rs:
        return f"{titulo}: nada agora."
    fontes = sorted({"IGDB" if r["tipo"] in ("jogo", "colecao_jogos") else "TMDB" for r in rs}, reverse=True)
    out = [f"{titulo} ({' e '.join(fontes)}):"]
    for r in rs:
        s = f"- {r['nome']}" + (f" ({r['ano']})" if r["ano"] else "") + f" · {COLECOES.get(r['tipo']) or R.TIPOS[r['tipo']].lower()}"
        if r.get("situacao"):
            s += f" · na lista: {R.nome_sit(r['tipo'], r['situacao']).lower()}"
        out.append(s)
    return "\n".join(out)
