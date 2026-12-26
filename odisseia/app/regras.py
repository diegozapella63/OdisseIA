"""As regras dos títulos, as mesmas para a tela e para as ferramentas do CorrerIA: limpar o que chega, achar um título,
criar com os detalhes do TMDB (filmes e séries) ou do IGDB (jogos), mudar a situação, quem, a categoria e o episódio, e o próximo episódio. Só mexem no dicionário
dos dados; quem grava é o server.py."""
import re
import secrets
import unicodedata
from datetime import date, datetime

import streamings as ST

# 0.3.0 (o dono: "pode tirar a opção de vendo, só vou controlar visto e quero ver"): duas situações; o Vendo e o Abandonado
# de antes viram Quero ver (a série continua com o episódio em que parou)
SITUACOES = {"quero": "Quero ver", "visto": "Visto"}
# 0.4.0 (o dono: "cadê os jogos?"): num jogo, as mesmas duas situações com os nomes de jogo
SIT_JOGO = {"quero": "Quero jogar", "visto": "Jogado"}
# 0.16.0 (o dono: "Livros… Ótima ideia controlar os livros também, pode adicionar"): num livro, Quero ler e Lido
SIT_LIVRO = {"quero": "Quero ler", "visto": "Lido"}
MAX_CATEGORIAS = 40
CAT_RE = re.compile(r"^c[0-9a-f]{6}$")
TIPOS = {"filme": "Filme", "serie": "Série", "jogo": "Jogo", "livro": "Livro"}
IDADES = ("L", "6", "10", "12", "14", "16", "18")  # 0.89.0: a idade indicada no Brasil, da livre para a de 18
PLURAIS = {"filme": "filmes", "serie": "séries", "jogo": "jogos", "livro": "livros"}
TIPOS_NOVOS = ("livro",)  # um tipo que chegou depois começa desligado (Opções › O que controlar)
FONTES = {"filme": "tmdb", "serie": "tmdb", "jogo": "igdb", "livro": "ol"}
NOME_FONTE = {"tmdb": "TMDB", "igdb": "IGDB", "ol": "Open Library", "gb": "Google Books"}
# 0.4.0 (o dono: "colocar cor, fazer no mesmo padrão dos outros apps"): cada categoria tem uma cor da paleta da família
CORES = ["vermelho", "coral", "laranja", "ouro", "verde", "menta", "turquesa", "azul", "indigo", "lilas", "rosa", "grafite"]


def cor_livre(lista):
    """A cor de uma categoria nova: a primeira da paleta (sem o Grafite) que nenhuma da lista usa; todas usadas, a seguinte."""
    usadas = {c.get("cor") for c in lista}
    return next((c for c in CORES[:-1] if c not in usadas), CORES[len(lista) % (len(CORES) - 1)])
CAPA_IGDB_RE = re.compile(r"^[a-z0-9]{2,40}$")
GB_RE = re.compile(r"^[A-Za-z0-9_-]{6,20}$")  # 0.50.0: o id de um livro no Google Books
CAPA_LIVRO_RE = re.compile(r"^(?:\d{1,12}|gb-[A-Za-z0-9_-]{6,20}|isbn-\d{13})$")  # a da Open Library, a do Google Books ou a do ISBN
MES_RE = re.compile(r"^\d{4}-\d{2}$")
# 0.50.0 (o dono: "Criar cards separados dos gêneros…"; nada em inglês na tela): os gêneros dos jogos (do IGDB) e dos livros
# (do Google Books e da Open Library) em português; o mesmo gênero nas duas línguas («Adventure» e «Aventura») conta como um
GENEROS_PT = {
    "adventure": "Aventura", "action": "Ação", "action & adventure": "Ação e aventura", "racing": "Corrida", "shooter": "Tiro",
    "arcade": "Fliperama", "strategy": "Estratégia", "real time strategy (rts)": "Estratégia", "turn-based strategy (tbs)": "Estratégia",
    "tactical": "Tática", "role-playing (rpg)": "RPG", "role-playing": "RPG", "sport": "Esportes", "sports": "Esportes", "fighting": "Luta",
    "platform": "Plataforma", "puzzle": "Quebra-cabeça", "simulator": "Simulação", "simulation": "Simulação", "indie": "Indie",
    "casual": "Casual", "family": "Família", "music": "Música", "point-and-click": "Apontar e clicar", "hack and slash/beat 'em up": "Pancadaria",
    "quiz/trivia": "Perguntas", "pinball": "Pinball", "visual novel": "Romance visual", "card & board game": "Cartas e tabuleiro",
    "moba": "MOBA", "horror": "Terror", "survival": "Sobrevivência", "open world": "Mundo aberto", "sandbox": "Mundo aberto",
    "fiction": "Ficção", "fiction, general": "Ficção", "general": "Geral", "juvenile fiction": "Infantojuvenil", "juvenile nonfiction": "Infantojuvenil",
    "young adult fiction": "Jovem adulto", "children's fiction": "Infantil", "biography & autobiography": "Biografia", "history": "História",
    "science": "Ciência", "computers": "Computação", "business & economics": "Negócios", "cooking": "Culinária", "religion": "Religião",
    "poetry": "Poesia", "drama": "Drama", "comics & graphic novels": "Quadrinhos", "self-help": "Autoajuda", "psychology": "Psicologia",
    "philosophy": "Filosofia", "art": "Arte", "education": "Educação", "health & fitness": "Saúde", "literary criticism": "Crítica literária",
    "political science": "Política", "social science": "Ciências sociais", "travel": "Viagem", "literary collections": "Coletâneas",
    "true crime": "Crime real", "humor": "Humor", "mystery": "Mistério", "detective and mystery stories": "Mistério", "romance": "Romance",
    "love stories": "Romance", "fantasy": "Fantasia", "science fiction": "Ficção científica", "thriller": "Suspense", "crime": "Crime",
    "war": "Guerra", "family & relationships": "Família", "nature": "Natureza", "sports & recreation": "Esportes", "law": "Direito",
    "medical": "Medicina", "mathematics": "Matemática", "technology & engineering": "Tecnologia", "games & activities": "Jogos",
    "body, mind & spirit": "Espiritualidade", "pets": "Animais", "house & home": "Casa", "crafts & hobbies": "Artesanato",
    "photography": "Fotografia", "architecture": "Arquitetura", "performing arts": "Artes cênicas", "reference": "Referência",
    "short stories": "Contos", "adventure stories": "Aventura", "literature": "Literatura", "sea stories": "Mar", "ocean": "Mar",
}
GENEROS_FORA = {"accessible book", "protected daisy", "in library", "lending library", "large type books", "open library staff picks", "overdrive"}
# 0.50.0 (o dono: "Mesma coisa do plataforma"): os nomes das plataformas e dos serviços, um só para cada (PC e Windows, PS5 e
# PlayStation 5, HBO Max e Max)
PLATAFORMAS_PT = {
    "pc (microsoft windows)": "PC", "microsoft windows": "PC", "windows": "PC", "pc": "PC", "web browser": "Navegador",
    "playstation 5": "PlayStation 5", "ps5": "PlayStation 5", "playstation 4": "PlayStation 4", "ps4": "PlayStation 4",
    "playstation 3": "PlayStation 3", "ps3": "PlayStation 3", "playstation 2": "PlayStation 2", "ps2": "PlayStation 2",
    "playstation portable": "PSP", "playstation vita": "PS Vita", "xbox series x|s": "Xbox Series", "xbox series x": "Xbox Series",
    "xbox series s": "Xbox Series", "nintendo switch": "Switch", "nintendo switch 2": "Switch 2", "nintendo 3ds": "3DS",
    "nintendo ds": "DS", "macos": "Mac", "google stadia": "Stadia", "meta quest 2": "Meta Quest", "meta quest 3": "Meta Quest",
    "amazon prime video": "Prime Video", "amazon prime video with ads": "Prime Video", "disney plus": "Disney+", "star plus": "Disney+",
    "apple tv plus": "Apple TV+", "paramount plus": "Paramount+", "hbo max": "Max", "netflix basic with ads": "Netflix",
    "netflix standard with ads": "Netflix",
}
MAX_TITULOS = 3000
MAX_NOTAS = 2000
# 0.61.0: a Ordem dos cartões: os ids dos cartões (resumo, o k de cada gráfico e de cada alerta e, no Relatório, o itens_<tipo>)
CARTAO_RE = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
MAX_CARTOES = 60


def cartoes(v):
    """Uma lista de cartões guardada: só os ids que valem, sem repetir, até MAX_CARTOES."""
    out = []
    for x in v if isinstance(v, list) else []:
        if isinstance(x, str) and CARTAO_RE.match(x) and x not in out:
            out.append(x)
    return out[:MAX_CARTOES]
ID_RE = re.compile(r"^t[0-9a-f]{8}$")
DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PESSOA_RE = re.compile(r"^person\.[a-z0-9_]{1,60}$")


class ErroRegra(ValueError):
    """Um pedido que não vale, com a frase que diz o que vale."""


def novo_id(usados=()):
    while True:
        i = "t" + secrets.token_hex(4)
        if i not in usados:
            return i


def sem_acento(s):
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())


def _txt(v, n):
    return " ".join(str(v or "").split())[:n]


def _int(v, minimo=0, maximo=10 ** 6, padrao=0):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return padrao
    return max(minimo, min(maximo, n))


def _nomes(v, n=12):
    return [_txt(x, 60) for x in (v if isinstance(v, list) else []) if _txt(x, 60)][:n]


def nome_genero(n):
    """O gênero em português (o que não está no dicionário fica como veio); "" para o que não é gênero (os da Open Library
    como «Accessible book»)."""
    k = " ".join(str(n or "").split())[:60]
    if k.lower() in GENEROS_FORA or ":" in k:
        return ""
    return GENEROS_PT.get(k.lower(), k)


def generos_pt(v, n=6):
    return list(dict.fromkeys(g for g in (nome_genero(x) for x in (v if isinstance(v, list) else [])) if g))[:n]


def nome_plataforma(n):
    k = " ".join(str(n or "").split())[:60]
    return PLATAFORMAS_PT.get(k.lower(), k)


def plataformas_pt(v, n=12):
    return list(dict.fromkeys(p for p in (nome_plataforma(x) for x in (v if isinstance(v, list) else [])) if p))[:n]


def assinaturas_pt(v):
    """0.88.0: os serviços por assinatura: o mesmo serviço com outro nome («Apple TV», «Claro video») fica com um só."""
    return list(dict.fromkeys(ST.nome_servico(n) for n in plataformas_pt(v)))


def nos_da_casa(t, casa):
    """0.88.0: em quais dos streamings da casa dá para ver o título agora, sem alugar nem comprar. O livro e o jogo, em nenhum."""
    return [n for n in opcoes_onde(t) if n in casa] if t["tipo"] in ("filme", "serie") else []


def idade_txt(i):
    return "Livre" if i == "L" else f"{i} anos" if i else ""


def cabe_na_idade(t, ate):
    """0.89.0: o título serve até essa idade? Sem a idade indicada (e no jogo e no livro, que não têm), não."""
    i = t.get("idade")
    return i in IDADES and IDADES.index(i) <= IDADES.index(ate)


def opcoes_onde(t):
    """0.50.0: onde a casa pode jogar ou assistir: as plataformas do jogo; os serviços (assinatura e grátis) do filme e da série."""
    if t["tipo"] == "jogo":
        return list(t.get("plataformas") or [])
    o = t.get("onde") or {}
    return list(dict.fromkeys(list(o.get("assinatura") or []) + list(o.get("gratis") or []))) if t["tipo"] != "livro" else []


def onde_vejo(t):
    """Onde a casa joga ou assiste: a escolhida na ficha; sem ela, a única que há; senão, "" (nunca todas onde saiu)."""
    if t.get("plataforma"):
        return t["plataforma"]
    ops = opcoes_onde(t)
    return ops[0] if len(ops) == 1 else ""


def _ep(v):
    if not isinstance(v, dict):
        return None
    e = {"data": str(v.get("data") or "")[:10], "temp": _int(v.get("temp"), 0, 999), "ep": _int(v.get("ep"), 0, 9999), "nome": _txt(v.get("nome"), 120)}
    if _int(v.get("min"), 0, 600):  # 0.85.0: quanto dura, em minutos
        e["min"] = _int(v.get("min"), 0, 600)
    return e if e["temp"] >= 1 and e["ep"] >= 1 else None


def limpar_titulo(t):
    """Um título como o app guarda (o que vem de um arquivo importado passa por aqui), ou None."""
    if not isinstance(t, dict) or not ID_RE.match(str(t.get("id") or "")) or t.get("tipo") not in TIPOS:
        return None
    nome = _txt(t.get("nome"), 160)
    if not nome:
        return None
    o = {"id": t["id"], "tipo": t["tipo"], "tmdb": _int(t.get("tmdb"), 0, 10 ** 9) or None if t["tipo"] in ("filme", "serie") else None, "nome": nome, "original": _txt(t.get("original"), 160),
         "ano": _int(t.get("ano"), 0, 3000) or None, "capa": str(t.get("capa") or "") if re.match(r"^t[0-9a-f]{8}\.(jpg|png)$", str(t.get("capa") or "")) else "",
         "capa_tmdb": str(t.get("capa_tmdb") or "")[:90], "sinopse": _txt(t.get("sinopse"), 1200), "generos": generos_pt(_nomes(t.get("generos"), 12)),
         "situacao": "visto" if t.get("situacao") == "visto" else "quero",
         "quem": [p for p in (t.get("quem") if isinstance(t.get("quem"), list) else []) if isinstance(p, str) and PESSOA_RE.match(p)][:12],
         "categoria": str(t.get("categoria") or "") if CAT_RE.match(str(t.get("categoria") or "")) else "", "notas": str(t.get("notas") or "")[:MAX_NOTAS],
         "criado": str(t.get("criado") or "")[:25], "atualizado": str(t.get("atualizado") or "")[:25],
         "visto_em": str(t.get("visto_em") or "") if DATA_RE.match(str(t.get("visto_em") or "")) else None,
         "tmdb_em": str(t.get("tmdb_em") or "")[:25]}
    w = t.get("onde") if isinstance(t.get("onde"), dict) else {}
    o["onde"] = {k: (assinaturas_pt if k == "assinatura" else plataformas_pt)(_nomes(w.get(k))) for k in ("assinatura", "gratis", "alugar", "comprar")}
    if o["tipo"] in ("filme", "serie"):  # 0.89.0: None, falta perguntar ao TMDB; "", ele não diz a do Brasil
        o["idade"] = t.get("idade") if t.get("idade") in IDADES + ("",) else None
    o["plataforma"] = nome_plataforma(_txt(t.get("plataforma"), 60)) if o["tipo"] != "livro" else ""  # 0.50.0: onde a casa joga ou assiste
    if o["tipo"] in ("filme", "serie") and ST.nome_servico(o["plataforma"]) in o["onde"]["assinatura"]:
        o["plataforma"] = ST.nome_servico(o["plataforma"])
    o["onde"]["link"] = str(w.get("link") or "")[:300] if str(w.get("link") or "").startswith("https://") else ""
    if o["tipo"] == "livro":  # 0.16.0: da Open Library: a obra (ol), a capa, os autores, as páginas e o ISBN
        o["ol"] = _int(t.get("ol"), 0, 10 ** 12) or None
        o["gb"] = str(t.get("gb") or "") if GB_RE.match(str(t.get("gb") or "")) else ""  # 0.50.0: ou do Google Books (ou só o ISBN)
        o["capa_ol"] = str(t.get("capa_ol") or "") if CAPA_LIVRO_RE.match(str(t.get("capa_ol") or "")) else ""
        o["editora"] = _txt(t.get("editora"), 80)
        o["pagina"] = _int(t.get("pagina"), 0, 20000) if o["situacao"] == "quero" else 0  # 0.50.0: Lendo, na página tal
        pm = t.get("paginas_mes") if isinstance(t.get("paginas_mes"), dict) else {}
        o["paginas_mes"] = dict(sorted((k, _int(v, 0, 10 ** 6)) for k, v in pm.items() if MES_RE.match(str(k)) and _int(v, 0, 10 ** 6))[-36:])
        o["ol_em"] = str(t.get("ol_em") or "")[:25]
        o["autores"] = _nomes(t.get("autores"), 4)
        o["paginas"] = _int(t.get("paginas"), 0, 20000) or None
        if t.get("paginas_casa") is True and o["paginas"]:  # 0.74.0: o total que a casa pôs (a edição dela)
            o["paginas_casa"] = True
        o["isbn"] = str(t.get("isbn") or "") if re.match(r"^[0-9Xx]{10,13}$", str(t.get("isbn") or "")) else ""
        o["link"] = str(t.get("link") or "")[:300] if str(t.get("link") or "").startswith("https://") else ""
        del o["onde"], o["capa_tmdb"], o["tmdb_em"], o["plataforma"]
    elif o["tipo"] == "jogo":
        o["igdb"] = _int(t.get("igdb"), 0, 10 ** 9) or None
        o["capa_igdb"] = str(t.get("capa_igdb") or "") if CAPA_IGDB_RE.match(str(t.get("capa_igdb") or "")) else ""
        o["igdb_em"] = str(t.get("igdb_em") or "")[:25]
        o["data"] = str(t.get("data") or "") if DATA_RE.match(str(t.get("data") or "")) else ""
        o["plataformas"] = plataformas_pt(_nomes(t.get("plataformas")))
        o["link"] = str(t.get("link") or "")[:300] if str(t.get("link") or "").startswith("https://") else ""
        c = t.get("colecao") if isinstance(t.get("colecao"), dict) else {}
        o["colecao"] = {"id": _int(c.get("id"), 1, 10 ** 9), "nome": _txt(c.get("nome"), 160), "capa": str(c.get("capa") or "")[:40]} if _int(c.get("id"), 0, 10 ** 9) else None
        o["jogando"] = t.get("jogando") is True and o["situacao"] == "quero"  # 0.54.0: Jogando (um jogo em Quero jogar)
        o["acompanhando"] = t.get("acompanhando") is True and o["situacao"] == "quero" and not o["jogando"]  # 0.67.0: zerado, aguardando atualizações/expansões
        del o["onde"], o["capa_tmdb"], o["tmdb_em"]
    elif o["tipo"] == "filme":
        o["duracao"] = _int(t.get("duracao"), 0, 2000) or None
        o["data"] = str(t.get("data") or "") if DATA_RE.match(str(t.get("data") or "")) else ""  # 0.85.0: a estreia
        c = t.get("colecao") if isinstance(t.get("colecao"), dict) else {}
        o["colecao"] = {"id": _int(c.get("id"), 1, 10 ** 9), "nome": _txt(c.get("nome"), 160), "capa": str(c.get("capa") or "")[:90]} if _int(c.get("id"), 0, 10 ** 9) else None
    else:
        temps = []
        for s in t.get("temporadas") if isinstance(t.get("temporadas"), list) else []:
            if isinstance(s, dict) and _int(s.get("n"), 0, 999) >= 1 and _int(s.get("episodios"), 0, 9999) >= 1:
                temps.append({"n": _int(s.get("n"), 1, 999), "episodios": _int(s.get("episodios"), 1, 9999)})
        o["temporadas"] = sorted({s["n"]: s for s in temps}.values(), key=lambda s: s["n"])[:60]
        o["temp"], o["ep"] = _int(t.get("temp"), 0, 999), _int(t.get("ep"), 0, 9999)
        if not o["temp"] or not o["ep"]:
            o["temp"] = o["ep"] = 0
        if isinstance(t.get("cada"), dict):  # 0.86.0: o Cada um no seu (só com ele ligado): {pessoa: {temp, ep}}
            o["cada"] = {p: _parada(e) for p, e in list(t["cada"].items())[:24] if isinstance(p, str) and PESSOA_RE.match(p)}
        o["proximo"], o["ultimo"] = _ep(t.get("proximo")), _ep(t.get("ultimo"))
        o["fim"] = t.get("fim") is True
    return o


def _parada(e):
    """{temp, ep} de uma pessoa; faltando um dos dois, nenhum episódio."""
    e = e if isinstance(e, dict) else {}
    temp, ep = _int(e.get("temp"), 0, 999), _int(e.get("ep"), 0, 9999)
    return {"temp": temp, "ep": ep} if temp and ep else {"temp": 0, "ep": 0}


def _juntar_categorias(categorias, titulos):
    """Uma lista só: as de todos os tipos, na ordem, e as de mesmo nome viram uma (os títulos vão para a que ficou)."""
    juntas, por_nome, troca = [], {}, {}
    for k in TIPOS:
        for c in categorias.get(k) or []:
            if any(x["id"] == c["id"] for x in juntas):
                continue
            mesma = por_nome.get(sem_acento(c["nome"]))
            if mesma:
                troca[c["id"]] = mesma["id"]
            else:
                juntas.append(c)
                por_nome[sem_acento(c["nome"])] = c
    juntas = juntas[:MAX_CATEGORIAS]
    for t in titulos:
        if t.get("categoria") in troca:
            t["categoria"] = troca[t["categoria"]]
    for k in TIPOS:
        categorias[k] = [dict(c) for c in juntas]


def categorias_unicas(d, liga):
    """0.17.0 (o dono: "Criar opção para marcar categorias únicas… uma categoria vai valer para todos"): liga (junta as de
    todos os tipos numa lista só) ou desliga (cada tipo fica com a sua cópia, com ids novos, e os títulos seguem a deles)."""
    liga = liga is True
    if d["ajustes"].get("cat_unicas") is liga:
        return
    d["ajustes"]["cat_unicas"] = liga
    if liga:
        _juntar_categorias(d["categorias"], d["titulos"])
        return
    usados = {c["id"] for k in d["categorias"] for c in d["categorias"][k]}
    for k in list(TIPOS)[1:]:  # o primeiro tipo fica com os ids; os outros ganham os deles
        troca = {}
        for c in d["categorias"][k]:
            novo = next(i for i in ("c" + secrets.token_hex(3) for _ in range(99)) if i not in usados)
            usados.add(novo)
            troca[c["id"]], c["id"] = novo, novo
        for t in d["titulos"]:
            if t["tipo"] == k and t.get("categoria") in troca:
                t["categoria"] = troca[t["categoria"]]


def _espelhar_categorias(d, tipo):
    """Com as Categorias únicas, o que mudou na lista de um tipo vale em todos."""
    if d["ajustes"].get("cat_unicas") is True:
        for k in TIPOS:
            if k != tipo:
                d["categorias"][k] = [dict(c) for c in d["categorias"][tipo]]


def limpar_dados(d):
    """O arquivo inteiro como o app guarda: o que não vale sai (um título repetido pelo id também)."""
    d = d if isinstance(d, dict) else {}
    vistos, titulos = set(), []
    for t in d.get("titulos") if isinstance(d.get("titulos"), list) else []:
        o = limpar_titulo(t)
        if o and o["id"] not in vistos:
            vistos.add(o["id"])
            titulos.append(o)
    aj = d.get("ajustes") if isinstance(d.get("ajustes"), dict) else {}
    cats = d.get("categorias") if isinstance(d.get("categorias"), dict) else {}
    categorias = {}
    for k in TIPOS:
        vistos, lista = set(), []
        for c in cats.get(k) if isinstance(cats.get(k), list) else []:
            if isinstance(c, dict) and CAT_RE.match(str(c.get("id") or "")) and _txt(c.get("nome"), 40) and c["id"] not in vistos:
                vistos.add(c["id"])
                lista.append({"id": c["id"], "nome": _txt(c.get("nome"), 40), "cor": c.get("cor") if c.get("cor") in CORES else cor_livre(lista)})
        categorias[k] = lista[:MAX_CATEGORIAS]
    # 0.17.0: com as Categorias únicas, uma lista só vale para todos os tipos (a mesma em cada um)
    unicas = aj.get("cat_unicas") is True
    if unicas:
        _juntar_categorias(categorias, titulos)
    validas = {c["id"] for k in categorias for c in categorias[k]}
    for t in titulos:
        if t["categoria"] not in validas or t["categoria"] not in {c["id"] for c in categorias[t["tipo"]]}:
            t["categoria"] = ""
    tipos = aj.get("tipos") if isinstance(aj.get("tipos"), dict) else {}
    tipos = {k: tipos.get(k) is True if k in TIPOS_NOVOS else tipos.get(k) is not False for k in TIPOS}
    if not any(tipos.values()):
        tipos = {k: k not in TIPOS_NOVOS for k in TIPOS}
    ajustes = {"cor": aj.get("cor") if isinstance(aj.get("cor"), str) and re.match(r"^[a-z]{2,12}$", aj["cor"]) else "lilas",
               "cor_dia": aj.get("cor_dia") is not False, "quem": aj.get("quem") is not False, "correria": aj.get("correria") is True,
               "tipos": tipos, "cat_unicas": unicas,
               # 0.7.0: a IA (Configurações › Integrações › IA): ligada de início; a de cada uso, uma tarefa de IA do Home
               # Assistant ("": a padrão de lá; a de fotos e a de pesquisar vazias são a de conversar)
               "ia": aj.get("ia") is not False,
               **{k: aj[k] if isinstance(aj.get(k), str) and IA_CENTRAL_RE.match(aj[k]) else "" for k in ("ia_conversa", "ia_fotos")},
               # 0.59.0: o Claude e o Gemini do CorrerIA para conversar e ler fotos; para pesquisar, não (não buscam na web)
               "ia_pesquisa": aj["ia_pesquisa"] if isinstance(aj.get("ia_pesquisa"), str) and IA_CENTRAL_RE.match(aj["ia_pesquisa"]) else "",  # 0.64.0
               # 0.9.0: a Fala para texto (Integrações › Falar; "": o automático) e os sensores no Home Assistant (desligados de início)
               "fala": aj["fala"] if isinstance(aj.get("fala"), str) and STT_RE.match(aj["fala"]) else "",
               "sensores": aj.get("sensores") is True,
               # 0.49.0: Opções › Guardar o que foi concluído (ligado de início; a casa que já usava fica como estava)
               "historico": aj.get("historico") is not False,
               # 0.52.0: Opções › Novidades dos jogos (desligadas de início): o Conferir a cada (dias; 0, só pedindo), o Horário,
               # o Avisar no celular, Quem recebe (ninguém de início) e o Só as grandes
               "novidades": aj.get("novidades") is True,
               "nov_cada": aj["nov_cada"] if cada_vale(aj.get("nov_cada")) else 7,
               "nov_hora": aj["nov_hora"] if isinstance(aj.get("nov_hora"), str) and NOV_HORA_RE.match(aj["nov_hora"]) else "10:00",
               "nov_aviso": aj.get("nov_aviso") is True,
               "nov_para": pessoas_validas(aj.get("nov_para")),
               "nov_grandes": aj.get("nov_grandes") is not False,
               # 0.54.0: as bibliotecas das lojas (uma chave por loja), o Menor preço (o Conferir a cada, o Horário, o
               # Avisar no celular e Quem recebe) e o Grátis na Epic (com o aviso), tudo desligado de início
               **{"loja_" + k: aj.get("loja_" + k) is True for k in LOJAS},
               "precos": aj.get("precos") is True,
               "pre_cada": aj["pre_cada"] if cada_vale(aj.get("pre_cada")) else 1,
               "pre_hora": aj["pre_hora"] if isinstance(aj.get("pre_hora"), str) and NOV_HORA_RE.match(aj["pre_hora"]) else "10:00",
               "pre_aviso": aj.get("pre_aviso") is True,
               "pre_para": pessoas_validas(aj.get("pre_para")),
               "gratis": aj.get("gratis") is True,
               "gra_aviso": aj.get("gra_aviso") is True,
               "gra_para": pessoas_validas(aj.get("gra_para")),
               # 0.61.0: a Ordem dos cartões dos Gráficos (a ordem e os escondidos, para a casa toda; vazias, a de sempre)
               "graficos_ordem": cartoes(aj.get("graficos_ordem")), "graficos_ocultos": cartoes(aj.get("graficos_ocultos")),
               "agora_ordem": cartoes(aj.get("agora_ordem")), "agora_ocultos": cartoes(aj.get("agora_ocultos")),
               "relatorio_ordem": cartoes(aj.get("relatorio_ordem")), "relatorio_ocultos": cartoes(aj.get("relatorio_ocultos")),
               # 0.87.0: Dados › Criar backup sozinho (um por semana), ligado de início
               "backup_auto": aj.get("backup_auto") is not False,
               # 0.85.0 (a ideia OD-R43): o aviso do que sai (o Horário e Quem recebe), desligado de início
               "sai_aviso": aj.get("sai_aviso") is True,
               "sai_hora": aj["sai_hora"] if isinstance(aj.get("sai_hora"), str) and NOV_HORA_RE.match(aj["sai_hora"]) else "10:00",
               "sai_para": pessoas_validas(aj.get("sai_para")),  # 0.74.0
               # 0.88.0 (a ideia OD-N03): os Streamings da casa: o que a pessoa marcou ou desmarcou, a última leitura do GerencIA e o
               # aviso de um título do Quero ver que entra num deles (o Horário e Quem recebe), desligado de início
               "servicos": ST.limpar_decisoes(aj.get("servicos")), "servicos_gerencia": ST.limpar_nomes(aj.get("servicos_gerencia")),
               "ser_aviso": aj.get("ser_aviso") is True,
               "ser_hora": aj["ser_hora"] if isinstance(aj.get("ser_hora"), str) and NOV_HORA_RE.match(aj["ser_hora"]) else "10:00",
               "ser_para": pessoas_validas(aj.get("ser_para"))}
    return {"versao": 1, "rev": _int(d.get("rev"), 0, 10 ** 12), "titulos": titulos[:MAX_TITULOS], "categorias": categorias, "ajustes": ajustes}


def ep_txt(temp, ep):
    return f"T{temp} E{ep}"


def eps_entre(temporadas, a, b):
    """0.53.0: quantos episódios de a (temp, ep) até b, pelo tamanho das temporadas (sem ele, os da temporada de b); 0 se b
    não vem depois de a."""
    if tuple(b) <= tuple(a):
        return 0
    if a[0] == b[0]:
        return b[1] - a[1]
    tam = {s.get("n"): s.get("episodios") or 0 for s in temporadas or [] if isinstance(s, dict)}
    resto = max(0, tam.get(a[0], a[1]) - a[1]) if a[0] else 0
    return resto + sum(tam.get(k, 0) for k in range(max(a[0] + 1, 1), b[0])) + b[1]


def achar(d, ref):
    """Um título pelo id ou pelo nome (sem acento nem maiúsculas: o igual, senão o único que contém o texto)."""
    ref = str(ref or "").strip()
    if not ref:
        raise ErroRegra("Diga qual título (o id ou o nome).")
    for t in d["titulos"]:
        if t["id"] == ref:
            return t
    alvo = sem_acento(ref)
    iguais = [t for t in d["titulos"] if alvo in (sem_acento(t["nome"]), sem_acento(t["original"]))]
    if len(iguais) == 1:
        return iguais[0]
    parecidos = iguais or [t for t in d["titulos"] if alvo in sem_acento(t["nome"]) or alvo in sem_acento(t["original"])]
    if len(parecidos) == 1:
        return parecidos[0]
    if not parecidos:
        raise ErroRegra(f"Nenhum título com «{ref}» na lista da casa.")
    raise ErroRegra("Mais de um título com «" + ref + "»: " + "; ".join(f"{t['nome']}" + (f" ({t['ano']})" if t["ano"] else "") + f" [{t['id']}]" for t in parecidos[:8]) + ". Use o id.")


def fonte(tipo):
    """De onde vem o título: o número do IGDB num jogo, o do TMDB num filme ou numa série."""
    return FONTES.get(tipo, "tmdb")


def ref(r):
    """O número da fonte de um título ou de um resultado: o do TMDB, o do IGDB ou, num livro, o da Open Library (um
    número), «gb:<id>» (Google Books) ou «isbn:<ISBN-13>» (o que a BrasilAPI achou pelo ISBN)."""
    if r.get("tipo") != "livro":
        return r.get(fonte(r.get("tipo")))
    if r.get("ol"):
        return r["ol"]
    if r.get("gb"):
        return "gb:" + str(r["gb"])
    return "isbn:" + str(r["isbn"]) if r.get("isbn") else None


def ref_livro(n):
    """Um número de livro que vale (o da Open Library, gb:<id> ou isbn:<ISBN-13>), ou None."""
    if isinstance(n, int) and not isinstance(n, bool):
        return n if n > 0 else None
    k, _, v = str(n or "").partition(":")
    return n if (k == "gb" and GB_RE.match(v)) or (k == "isbn" and re.match(r"^97[89]\d{10}$", v)) else None


def mesmo_livro(t, r):
    """0.50.0: o mesmo livro, pelo número de qualquer fonte ou pelo ISBN (o que veio da Open Library e depois pelo código
    de barras é um só)."""
    return any(r.get(k) and t.get(k) == r[k] for k in ("ol", "gb", "isbn"))


def de_fonte(d, tipo, n):
    """O título da lista com este número do TMDB (filme ou série), do IGDB (jogo) ou da fonte do livro (o ref)."""
    if tipo == "livro" and n:
        k, _, v = str(n).partition(":")
        r = {"ol": n} if isinstance(n, int) else {k: v}
        return next((t for t in d["titulos"] if t["tipo"] == "livro" and mesmo_livro(t, r)), None)
    k = fonte(tipo)
    return next((t for t in d["titulos"] if t["tipo"] == tipo and t.get(k) == n), None) if n else None


def ja_na_lista(d, r):
    """O título da lista que é este resultado da busca (ou estes detalhes), ou None."""
    return achar_livro(d, r) if r.get("tipo") == "livro" else de_fonte(d, r.get("tipo"), r.get(fonte(r.get("tipo"))))


def achar_livro(d, r):
    """O livro da lista que é o mesmo deste resultado (por qualquer número ou pelo ISBN), ou None."""
    return next((t for t in d["titulos"] if t["tipo"] == "livro" and mesmo_livro(t, r)), None)


de_tmdb = de_fonte


def nome_sit(tipo, s):
    return (SIT_JOGO if tipo == "jogo" else SIT_LIVRO if tipo == "livro" else SITUACOES)[s]


def nome_situacao(t):
    """0.84.0: a situação de agora com o nome da tela (Vendo, Jogando, Acompanhando, Lendo; senão, a do nome_sit)."""
    return "Vendo" if em_andamento(t) else "Lendo" if lendo(t) else "Jogando" if jogando(t) else "Acompanhando" if acompanhando(t) else nome_sit(t["tipo"], t["situacao"])


def data_de_visto(v, hoje):
    """0.84.0: a data em que viu, jogou ou leu: um dia que existe, até hoje."""
    try:
        ok = isinstance(v, str) and DATA_RE.match(v) and date.fromisoformat(v)
    except ValueError:
        ok = None
    if not ok:
        raise ErroRegra("A data vai no formato AAAA-MM-DD.")
    if v > hoje:
        raise ErroRegra("A data vai até hoje.")
    return v


def aplicar_detalhes(t, det, agora):
    """O que vem do TMDB ou do IGDB por cima do título (o que é da casa, como a situação, quem, a categoria e o
    episódio, fica)."""
    proprios = {"jogo": ("plataformas", "data", "link"), "livro": ("autores", "paginas", "isbn", "link", "editora"), "filme": ("onde", "data")}.get(t["tipo"], ("onde",))
    for k in ("nome", "original", "ano", "sinopse", "generos") + proprios:
        if k == "paginas" and t.get("paginas_casa"):
            continue
        if det.get(k) not in (None, "") or k in ("generos", "onde", "plataformas", "autores", "data"):  # 0.85.0: a data que a fonte tirou (adiado) sai daqui
            t[k] = det.get(k) if det.get(k) is not None else t.get(k)
    t["generos"] = generos_pt(t.get("generos"))  # 0.50.0: em português, sem repetir
    if t["tipo"] == "jogo":
        t["plataformas"] = plataformas_pt(t.get("plataformas"))
    elif t["tipo"] != "livro" and isinstance(t.get("onde"), dict):
        t["onde"] = dict(t["onde"], **{k: (assinaturas_pt if k == "assinatura" else plataformas_pt)(t["onde"].get(k)) for k in ("assinatura", "gratis", "alugar", "comprar")})
    if t["tipo"] == "livro":
        t["capa_ol"] = det.get("capa") or t.get("capa_ol", "")
        t["ol_em"] = agora
        for k in ("ol", "gb"):  # 0.50.0: o livro que veio pelo ISBN ganha o número da fonte que o achou
            t[k] = t.get(k) or det.get(k) or t.get(k)
        return t
    if t["tipo"] == "jogo":
        t["capa_igdb"] = det.get("capa") or t.get("capa_igdb", "")
        t["colecao"] = det.get("colecao") if "colecao" in det else t.get("colecao")
        t["igdb_em"] = agora
        return t
    t["capa_tmdb"] = det.get("capa") or t.get("capa_tmdb", "")
    t["idade"] = det["idade"] if det.get("idade") in IDADES + ("",) else t.get("idade")  # 0.89.0
    if t["tipo"] == "filme":
        t["duracao"] = det.get("duracao") or t.get("duracao")
        t["colecao"] = det.get("colecao") if "colecao" in det else t.get("colecao")
    else:
        t["temporadas"] = det.get("temporadas") or t.get("temporadas") or []
        t["proximo"], t["ultimo"], t["fim"] = det.get("proximo"), det.get("ultimo"), det.get("fim") is True
    t["tmdb_em"] = agora
    return t


def criar(d, det, situacao="quero", quem=(), agora=None):
    """Um título novo com os detalhes do TMDB ou do IGDB. Já na lista (o mesmo número e o mesmo tipo): devolve o que já
    existe e False."""
    agora = agora or datetime.now().isoformat(timespec="seconds")
    if det.get("tipo") not in TIPOS:
        raise ErroRegra("O tipo precisa ser filme, serie, jogo ou livro.")
    ja = achar_livro(d, det) if det["tipo"] == "livro" else de_fonte(d, det["tipo"], det.get(fonte(det["tipo"])))
    if ja:
        return ja, False
    if len(d["titulos"]) >= MAX_TITULOS:
        raise ErroRegra(f"A lista chegou a {MAX_TITULOS} títulos.")
    if situacao not in SITUACOES:
        raise ErroRegra("A situação vale quero ou visto.")
    t = {"id": novo_id({x["id"] for x in d["titulos"]}), "tipo": det["tipo"], "tmdb": det.get("tmdb") if det["tipo"] in ("filme", "serie") else None, "nome": det.get("nome") or "Sem nome",
         "original": det.get("original") or "", "ano": det.get("ano"), "capa": "", "capa_tmdb": "", "sinopse": "", "generos": [],
         "situacao": "quero", "quem": [], "categoria": "", "notas": "", "criado": agora, "atualizado": agora, "visto_em": None, "tmdb_em": "",
         "onde": {"assinatura": [], "gratis": [], "alugar": [], "comprar": [], "link": ""}, "plataforma": ""}
    if t["tipo"] == "livro":
        t.update(ol=det.get("ol"), gb=det.get("gb") or "", capa_ol="", ol_em="", autores=[], paginas=None, isbn="", link="", editora="", pagina=0, paginas_mes={})
        del t["onde"], t["capa_tmdb"], t["tmdb_em"], t["plataforma"]
    elif t["tipo"] == "jogo":
        t.update(igdb=det.get("igdb"), capa_igdb="", igdb_em="", data="", plataformas=[], link="", colecao=None, jogando=False)
        del t["onde"], t["capa_tmdb"], t["tmdb_em"]
    elif t["tipo"] == "filme":
        t.update(duracao=None, colecao=None, data="")
    else:
        t.update(temporadas=[], temp=0, ep=0, proximo=None, ultimo=None, fim=False)
    aplicar_detalhes(t, det, agora)
    mudar(t, {"situacao": situacao, "quem": list(quem)}, None, agora)
    d["titulos"].insert(0, t)
    return t, True


def escrever(d, c, quem, agora):
    """0.78.0: o título escrito pela casa, sem TMDB, IGDB nem fonte de livros. Com o id, muda um que a casa escreveu. Devolve (título, é novo)."""
    t = next((x for x in d["titulos"] if x["id"] == c.get("id")), None) if c.get("id") else None
    if c.get("id") and not t:
        raise ErroRegra("Esse título não está mais na lista.")
    if t and ref(t):
        raise ErroRegra("Os dados desse título vêm de uma busca.")
    tipo = t["tipo"] if t else c.get("tipo")
    if not t:
        if not isinstance(tipo, str) or tipo not in TIPOS:
            raise ErroRegra("Escolha o tipo.")
        conferir_tipo(d, tipo)
    lista = lambda k, n: _nomes([x.strip() for x in str(c.get(k) or "").split(",")], n)  # noqa: E731
    nome, ano = _txt(c.get("nome"), 160), _int(c.get("ano"), 0, 3000) or None
    if not nome:
        raise ErroRegra("Escreva o nome.")
    if any(x is not t and x["tipo"] == tipo and sem_acento(x["nome"]) == sem_acento(nome) and (x.get("ano") or None) == ano for x in visiveis(d)):
        raise ErroRegra(f"{nome} já está na lista.")
    novo = not t
    if novo:
        t, _ = criar(d, {"tipo": tipo, "nome": nome}, "quero", quem, agora)
    t.update(nome=nome, ano=ano, sinopse=_txt(c.get("sinopse"), 1200), generos=generos_pt(lista("generos", 12)), atualizado=agora)
    if tipo == "livro":
        t.update(autores=lista("autores", 4), paginas=_int(c.get("paginas"), 0, 20000) or None)
    elif tipo == "jogo":
        t["plataformas"] = plataformas_pt(lista("plataformas", 12))
    elif tipo == "filme":
        t["duracao"] = _int(c.get("duracao"), 0, 2000) or None
    else:
        n, eps = _int(c.get("temporadas"), 0, 60), _int(c.get("episodios"), 0, 9999)
        t["temporadas"] = [{"n": i, "episodios": eps} for i in range(1, n + 1)] if n and eps else []
        if t["temp"] > n or t["ep"] > eps:  # menos temporadas ou episódios do que a casa já viu: a casa marca de novo
            t["temp"] = t["ep"] = 0
        for e in (t.get("cada") or {}).values():
            if e["temp"] > n or e["ep"] > eps:
                e.update(temp=0, ep=0)
        _juntar_cada(t)
    return t, novo


def episodios_ate(t, temp, ep):
    """Quantos episódios há do começo até temp/ep (inclusive), pelas temporadas que o TMDB conhece."""
    n = 0
    for s in t.get("temporadas") or []:
        if s["n"] < temp:
            n += s["episodios"]
        elif s["n"] == temp:
            n += min(ep, s["episodios"])
    return n


def cada_um(t, d=None):
    """0.86.0 (a ideia OD-R46): as pessoas de Quem de uma série com o «Cada um no seu» ligado, cada uma com o seu episódio em t["cada"];
    sem ele, com uma pessoa só ou (com d) sem o Marcar quem vê, []. temp e ep do título são os de quem está mais à frente."""
    liga = t["tipo"] == "serie" and t.get("cada") is not None and len(t["quem"]) > 1
    return list(t["quem"]) if liga and (d is None or (d.get("ajustes") or {}).get("quem")) else []


def onde_parou(t, pessoa=None):
    """(temp, ep): o da pessoa, com o «Cada um no seu»; sem ele, ou fora de Quem, o da casa."""
    e = (t["cada"].get(pessoa) or _parada(None)) if pessoa in cada_um(t) else t
    return e.get("temp", 0), e.get("ep", 0)


def vista(t, pessoa=None):
    """O título como a pessoa o vê: com o episódio em que ela parou."""
    temp, ep = onde_parou(t, pessoa)
    return dict(t, temp=temp, ep=ep)


def _juntar_cada(t):
    if t.get("cada") is not None and t["quem"]:
        t["temp"], t["ep"] = max((e["temp"], e["ep"]) for e in (t["cada"].get(p) or _parada(None) for p in t["quem"]))


def _todos_em(t, temp, ep):
    """O episódio da casa: com o «Cada um no seu», o de cada pessoa de Quem também."""
    t["temp"], t["ep"] = temp, ep
    if t.get("cada") is not None:
        t["cada"].update({p: {"temp": temp, "ep": ep} for p in t["quem"]})


def faltam(t):
    """Quantos episódios já saíram e ainda não foram vistos (None num filme ou sem o último episódio)."""
    if t["tipo"] != "serie" or not t.get("ultimo"):
        return None
    u = t["ultimo"]
    return max(0, episodios_ate(t, u["temp"], u["ep"]) - (episodios_ate(t, t["temp"], t["ep"]) if t["temp"] else 0))


def seguinte(t):
    """O episódio depois do último visto: (temp, ep), ou None se não há."""
    temps = t.get("temporadas") or []
    if not temps:
        return None
    if not t["temp"]:
        return (temps[0]["n"], 1)
    for i, s in enumerate(temps):
        if s["n"] == t["temp"]:
            if t["ep"] < s["episodios"]:
                return (s["n"], t["ep"] + 1)
            return (temps[i + 1]["n"], 1) if i + 1 < len(temps) else None
    depois = [s for s in temps if s["n"] > t["temp"]]
    return (depois[0]["n"], 1) if depois else None


def episodio_de(t, hoje):
    """0.85.0: o episódio que vai sair, também o de hoje: no dia, o TMDB já pode contar o de hoje como o último que saiu."""
    u = t.get("ultimo")
    return u if u and u.get("data") == hoje else t.get("proximo")


def sai_em(t, hoje):
    """0.85.0 (a ideia OD-R42): o dia (de hoje em diante) em que sai algo do título, ou "": o episódio da série; a estreia do filme
    e o lançamento do jogo que a casa quer. A mesma conta do Agora, do sensor, das ferramentas e do aviso."""
    if t["tipo"] == "serie":
        data = (episodio_de(t, hoje) or {}).get("data")
    else:
        data = t.get("data") if t["tipo"] in ("filme", "jogo") and t["situacao"] == "quero" else ""
    return data if data and data >= hoje else ""


def saem(d, hoje, ate=None, tipos=("serie", "filme", "jogo")):
    """O que sai da lista da casa, de hoje até um dia (sem ele, só hoje): [(o dia, o título)], na ordem."""
    return sorted(((x, t) for t in visiveis(d) if t["tipo"] in tipos for x in [sai_em(t, hoje)] if x and x <= (ate or hoje)),
                  key=lambda p: (p[0], tipos.index(p[1]["tipo"]), sem_acento(p[1]["nome"])))


def cabe(t, minutos):
    """0.85.0 (a ideia OD-R03): o filme inteiro, ou um episódio da série, cabe nesse tempo? Sem saber quanto dura, o filme não entra
    e o episódio conta como 1 hora. Sem o tempo (0), tudo cabe."""
    if not minutos:
        return True
    dura = (t.get("duracao") or 0) if t["tipo"] == "filme" else (t.get("ultimo") or {}).get("min") or (t.get("proximo") or {}).get("min") or 60
    return 0 < dura <= minutos


def ja_saiu(t, temp, ep, hoje=None):
    """O episódio já saiu? (pelo último que saiu; sem essa informação, vale). A revisão: o próximo com a data de hoje (ou
    de antes) também já saiu: o laço só lê o TMDB de novo em até 20 horas, e o Próximo episódio recusava o de hoje."""
    u, p = t.get("ultimo"), t.get("proximo")
    if p and hoje and str(p.get("data") or "9")[:10] <= hoje and (temp, ep) <= (p["temp"], p["ep"]):
        return True
    return not u or (temp, ep) <= (u["temp"], u["ep"])


def mudar(t, campos, pessoas, agora=None, categorias=None):
    """Muda a situação, quem, a categoria, o episódio e as notas. pessoas: os ids que valem (None: não confere);
    categorias: as do tipo do título (None: não confere)."""
    agora = agora or datetime.now().isoformat(timespec="seconds")
    hoje = agora[:10]
    if not isinstance(campos, dict):
        raise ErroRegra("Mande os campos num objeto.")
    # 0.74.0: a ficha manda só quem entrou ou saiu (quem_poe, quem_tira): duas pessoas marcando ao mesmo tempo não se apagam
    if "quem_poe" in campos or "quem_tira" in campos:
        poe, tira = (campos.get(k) if isinstance(campos.get(k), list) else [] for k in ("quem_poe", "quem_tira"))
        campos = dict(campos, quem=[p for p in t["quem"] if p not in tira] + [p for p in poe if p not in t["quem"]])
    if "quem" in campos:
        q = campos["quem"] if isinstance(campos["quem"], list) else []
        if any(not isinstance(p, str) or not PESSOA_RE.match(p) for p in q):
            raise ErroRegra("Quem: os ids das pessoas (person.…).")
        if pessoas is not None:
            fora = [p for p in q if p not in pessoas]
            if fora:
                raise ErroRegra("Pessoa que não está na casa: " + ", ".join(fora) + ".")
        t["quem"] = list(dict.fromkeys(q))[:12]
        if t.get("cada") is not None and t["quem"]:  # 0.86.0: quem sai e volta segue de onde parou
            if any(p in t["cada"] for p in t["quem"]):
                _juntar_cada(t)
            else:
                _todos_em(t, t["temp"], t["ep"])
    if "cada" in campos:  # 0.86.0: o Cada um no seu: todos começam onde a casa parou
        if t["tipo"] != "serie":
            raise ErroRegra("O Cada um no seu é só numa série.")
        if not campos["cada"]:
            t.pop("cada", None)
        elif len(t["quem"]) < 2:
            raise ErroRegra("Marque em Quem pelo menos duas pessoas.")
        elif t.get("cada") is None:
            t["cada"] = {}
            _todos_em(t, t["temp"], t["ep"])
    if "categoria" in campos:
        c = campos["categoria"] or ""
        if c and (not isinstance(c, str) or (categorias is not None and c not in {x["id"] for x in categorias})):
            raise ErroRegra("Categoria desconhecida" + (": valem " + ", ".join(x["nome"] for x in categorias) if categorias else "") + ".")
        t["categoria"] = c
    if "notas" in campos:
        nota, era = str(campos["notas"] or ""), campos.get("notas_antes")
        if isinstance(era, str) and era != t["notas"] and nota != t["notas"] and t["notas"].strip():
            # 0.74.0: outra pessoa escreveu no meio: ficam os dois textos (o dela em cima), nunca só o último
            nota = t["notas"] if nota.strip() in t["notas"] else t["notas"].rstrip() + "\n\n" + nota.strip()
        if len(nota) > MAX_NOTAS:  # antes, o que passava sumia calado
            raise ErroRegra(f"As notas vão até {MAX_NOTAS} letras, e o texto tem {len(nota)}. Encurte um pouco.")
        t["notas"] = nota
    if "plataforma" in campos:  # 0.50.0: onde a casa joga ou assiste (uma das do título; vazio tira)
        p = nome_plataforma(campos["plataforma"]) if isinstance(campos["plataforma"], str) else None
        ops = opcoes_onde(t)
        if t["tipo"] == "livro" or p is None or (p and p not in ops):
            raise ErroRegra(("Escolha uma destas: " + ", ".join(ops) if ops else "Esse título não tem onde escolher") + ".")
        t["plataforma"] = p
    if "temp" in campos or "ep" in campos:
        if t["tipo"] != "serie":
            raise ErroRegra("Episódio só numa série.")
        de = campos.get("pessoa") or None  # 0.86.0: de quem é o episódio, com o Cada um no seu
        if de and de not in cada_um(t):
            raise ErroRegra("Essa pessoa não está em Quem, com o Cada um no seu ligado.")
        era = onde_parou(t, de)
        temp, ep = campos.get("temp", era[0]), campos.get("ep", era[1])
        if not isinstance(temp, int) or not isinstance(ep, int) or isinstance(temp, bool) or isinstance(ep, bool):
            raise ErroRegra("A temporada e o episódio são números.")
        if temp == 0 or ep == 0:
            temp = ep = 0
        else:
            s = next((s for s in t.get("temporadas") or [] if s["n"] == temp), None)
            if t.get("temporadas") and not s:
                raise ErroRegra(f"Essa série não tem a temporada {temp}.")
            if s and not 1 <= ep <= s["episodios"]:
                raise ErroRegra(f"A temporada {temp} tem {s['episodios']} episódios.")
        if de:
            t["cada"][de] = {"temp": temp, "ep": ep}
            _juntar_cada(t)
        else:
            _todos_em(t, temp, ep)
    if "paginas" in campos:  # 0.74.0: o total da edição da casa (a fonte diz o de outra); o Atualizar não troca mais
        n = campos["paginas"]
        if t["tipo"] != "livro":
            raise ErroRegra("Página só num livro.")
        if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 20000:
            raise ErroRegra("O total de páginas é um número.")
        if "pagina" not in campos and (t.get("pagina") or 0) > n:
            raise ErroRegra(f"A página marcada é a {t['pagina']}: o total não pode ser menor.")
        if n != t.get("paginas"):
            t["paginas"], t["paginas_casa"] = n, True
    if "pagina" in campos:  # 0.50.0: Lendo, na página tal (num livro em Quero ler)
        p = campos["pagina"]
        if t["tipo"] != "livro":
            raise ErroRegra("Página só num livro.")
        if not isinstance(p, int) or isinstance(p, bool) or not 0 <= p <= 20000:
            raise ErroRegra("A página é um número.")
        if t.get("paginas") and p > t["paginas"]:
            raise ErroRegra(f"Esse livro tem {t['paginas']} páginas. Se a sua edição tem mais, mude o total.")
        if p and t["situacao"] == "visto" and "situacao" not in campos:
            campos = dict(campos, situacao="quero")  # a página de um Lido: lendo de novo
        ler_paginas(t, p - (t.get("pagina") or 0), hoje[:7])
        t["pagina"] = p
    if "jogando" in campos:  # 0.54.0: Jogando, um jogo em Quero jogar que a casa está jogando (como o Lendo do livro)
        if t["tipo"] != "jogo" or not isinstance(campos["jogando"], bool):
            raise ErroRegra("Jogando só num jogo: ligado ou desligado.")
        if campos["jogando"] and t["situacao"] == "visto" and "situacao" not in campos:
            campos = dict(campos, situacao="quero")  # jogando de novo um Jogado
        t["jogando"] = campos["jogando"]
        if campos["jogando"]:
            t["acompanhando"] = False
    if "acompanhando" in campos:  # 0.67.0: fase antes de concluir (zerado, de olho em atualizações/expansões)
        if t["tipo"] != "jogo" or not isinstance(campos["acompanhando"], bool):
            raise ErroRegra("Acompanhando só num jogo: ligado ou desligado.")
        if campos["acompanhando"] and t["situacao"] == "visto" and "situacao" not in campos:
            campos = dict(campos, situacao="quero")
        t["acompanhando"] = campos["acompanhando"]
        if campos["acompanhando"]:
            t["jogando"] = False
    quando = data_de_visto(campos["visto_em"], hoje) if "visto_em" in campos else None  # 0.84.0: a data em que viu
    if "situacao" in campos:
        s = campos["situacao"]
        if not isinstance(s, str) or s not in SITUACOES:  # a revisão: uma lista dava TypeError (a conexão caía sem resposta)
            raise ErroRegra("A situação vale quero ou visto.")
        antes = t["situacao"]
        t["situacao"] = s
        if s == "visto" and t["tipo"] == "jogo":
            t["jogando"] = False
            t["acompanhando"] = False
        if s == "visto" and antes != "visto":
            t["visto_em"] = quando or hoje
            if t["tipo"] == "livro":  # o que faltava ler conta no mês; o Lido não tem página
                if t.get("pagina") and t.get("paginas"):
                    ler_paginas(t, t["paginas"] - t["pagina"], t["visto_em"][:7])
                t["pagina"] = 0
            if t["tipo"] == "serie" and "temp" not in campos and "ep" not in campos:
                u = t.get("ultimo") or ({"temp": t["temporadas"][-1]["n"], "ep": t["temporadas"][-1]["episodios"]} if t.get("temporadas") else None)
                if u:
                    _todos_em(t, u["temp"], u["ep"])
        elif s != "visto":
            t["visto_em"] = None
    if quando:
        if t["situacao"] != "visto":
            raise ErroRegra("A data é só do que já foi concluído.")
        t["visto_em"] = quando
    t["atualizado"] = agora
    return t


def lote(d, itens, pessoas, agora=None):
    """Muda vários títulos de uma vez (o Alterar do Selecionar e o marcar_varios do CorrerIA): [{id, campos}], com as
    mesmas regras do mudar (a categoria é a do tipo de cada título). Tudo ou nada: um que não vale para tudo."""
    if not isinstance(itens, list) or not itens or len(itens) > MAX_TITULOS:
        raise ErroRegra("Mande os títulos e o que mudar.")
    por_id = {t["id"]: t for t in d["titulos"]}
    mudados = []
    for it in itens:
        t = por_id.get(it.get("id")) if isinstance(it, dict) else None
        if not t:
            raise ErroRegra("Um dos títulos não está mais na lista.")
        campos = it.get("campos") if isinstance(it.get("campos"), dict) else {}
        campos = {k: v for k, v in campos.items() if k in ("categoria", "quem", "situacao", "visto_em")}
        mudar(t, campos, pessoas | set(t["quem"]) if pessoas is not None else None, agora, d["categorias"][t["tipo"]])
        mudados.append(t)
    return mudados


def proximo_ep(t, agora=None, pessoa=None):
    """Marca o episódio seguinte como visto (com o «Cada um no seu», o da pessoa). No último que saiu de uma série que acabou, vira
    Visto, quando todos chegaram lá."""
    if t["tipo"] != "serie":
        raise ErroRegra("Episódio só numa série.")
    s = seguinte(vista(t, pessoa))
    if not s or not ja_saiu(t, *s, (agora or datetime.now().isoformat())[:10]):
        raise ErroRegra("Você já viu todos os episódios que saíram" + (f" (o próximo sai em {data_br(t['proximo']['data'])})." if t.get("proximo") else "."))
    mudar(t, {"temp": s[0], "ep": s[1], "pessoa": pessoa if pessoa in cada_um(t) else None}, None, agora)
    u = t.get("ultimo")
    if t.get("fim") and all(not seguinte(v) or u and (v["temp"], v["ep"]) >= (u["temp"], u["ep"]) for v in (vista(t, p) for p in cada_um(t) or [None])):
        mudar(t, {"situacao": "visto"}, None, agora)
    return t


def dia_de(iso):
    """A data de um texto AAAA-MM-DD, ou None."""
    try:
        return date.fromisoformat(str(iso or "")[:10])
    except ValueError:
        return None


def data_br(iso):
    try:
        d = date.fromisoformat(str(iso)[:10])
    except ValueError:
        return str(iso or "")
    return d.strftime("%d/%m/%Y")


IA_CENTRAL_RE = re.compile(r"^(?:ai_task\.[a-z0-9_]{1,80}|correria\.(?:claude|gemini))?$")  # 0.59.0: conversar e ler fotos; 0.64.0: e pesquisar
STT_RE = re.compile(r"^(?:stt\.[a-z0-9_]{1,80}|correria\.gemini)?$")
CADA_MAX = 365  # 0.75.0: o Conferir a cada (das Novidades dos jogos e do Menor preço), em dias
NOV_HORA_RE = re.compile(r"^(?:[01]\d|2[0-3]):(?:00|30)$")
PESSOA_RE = re.compile(r"^person\.[a-z0-9_]{1,80}$")


def cada_vale(v):
    """0.75.0 (o dono: "todos esses casos deve ter uma opção 'Outros' para que a pessoa tenha a libverdade total de indicar a
    cada quantos dias ela quer fazer"): 0 (só quando pedir) ou qualquer número de dias, de 1 a 365."""
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= CADA_MAX


def tipos_ligados(d):
    """Os tipos que a casa controla (Opções › O que controlar): os outros somem da tela e do CorrerIA, sem apagar nada."""
    return [k for k in TIPOS if d["ajustes"]["tipos"].get(k)]


def guarda_concluidos(d):
    """0.49.0 (o dono: "Criar parâmetro para desligar o recurso de histórico, quando isso acontece daí só serve o odisseia
    para o que está acontecendo agora… o concluir simplesmente some com ele"): Opções › Guardar o que foi concluído."""
    return d["ajustes"].get("historico") is not False


LOJAS = ("steam", "epic", "gog", "xbox", "amazon", "ea", "ubisoft")  # 0.54.0 (0.55.0: a Epic e a GOG; 0.56.0: o Xbox e a Amazon; 0.57.0: a EA e a Ubisoft): as lojas das bibliotecas de jogos, na ordem da tela (cada uma com a chave loja_<id>)


def loja_ligada(d, loja):
    """0.54.0: a loja vale com a chave dela (Integrações, desligada de início) e os jogos ligados."""
    return d["ajustes"].get("loja_" + loja) is True and "jogo" in tipos_ligados(d)


def lojas_ligadas(d):
    return [k for k in LOJAS if loja_ligada(d, k)]


def precos_ligados(d):
    """0.54.0: o Menor preço (Integrações › Preços dos jogos), com os jogos ligados."""
    return d["ajustes"].get("precos") is True and "jogo" in tipos_ligados(d)


def gratis_ligado(d):
    """0.54.0: o Grátis na Epic (Integrações), com os jogos ligados."""
    return d["ajustes"].get("gratis") is True and "jogo" in tipos_ligados(d)


def novidades_ligadas(d):
    """0.52.0: as Novidades dos jogos valem com a chave delas, o Usar IA e os jogos ligados."""
    a = d["ajustes"]
    return a.get("novidades") is True and a.get("ia") is not False and "jogo" in tipos_ligados(d)


def pessoas_validas(v):
    """Uma lista de pessoas do Home Assistant (person.*), sem repetir."""
    return list(dict.fromkeys(p for p in v if isinstance(p, str) and PESSOA_RE.match(p)))[:20] if isinstance(v, list) else []


def visiveis(d):
    """Os títulos à vista na tela, nos Gráficos, no Relatório, na IA e no CorrerIA: os dos tipos ligados e, com o Guardar o
    que foi concluído desligado, só os que não foram concluídos (os de antes ficam guardados, escondidos, e voltam ao ligar)."""
    lig, guarda = tipos_ligados(d), guarda_concluidos(d)
    return [t for t in d["titulos"] if t["tipo"] in lig and (guarda or t["situacao"] != "visto")]


def conferir_tipo(d, tipo):
    if tipo in TIPOS and tipo not in tipos_ligados(d):
        raise ErroRegra(f"{PLURAIS[tipo].capitalize()} estão desligados em Opções › O que controlar.")


def ler_paginas(t, n, mes):
    """0.50.0: as páginas lidas no mês (o gráfico Páginas lidas): o quanto a página andou; voltar a página desconta."""
    if n:
        pm = dict(t.get("paginas_mes") or {})
        pm[mes] = max(0, pm.get(mes, 0) + n)
        t["paginas_mes"] = dict(sorted((k, v) for k, v in pm.items() if v)[-36:])


def lendo(t):
    """0.50.0: um livro em Quero ler com a página posta: o que a casa está lendo."""
    return t["tipo"] == "livro" and t["situacao"] == "quero" and bool(t.get("pagina"))


def pagina_txt(t):
    """«página 120 de 320» (sem o total, se o livro não diz)."""
    return f"página {t.get('pagina') or 0}" + (f" de {t['paginas']}" if t.get("paginas") else "")


def jogando(t):
    """0.54.0: um jogo em Quero jogar marcado como Jogando (o Continuar jogando do Agora)."""
    return t["tipo"] == "jogo" and t["situacao"] == "quero" and t.get("jogando") is True


def acompanhando(t):
    """0.67.0: jogo zerado em que a casa segue de olho em novas atualizações e expansões antes de concluir."""
    return t["tipo"] == "jogo" and t["situacao"] == "quero" and t.get("acompanhando") is True


def em_andamento(t):
    """Uma série em Quero ver com algum episódio visto: a que a casa está vendo."""
    return t["tipo"] == "serie" and t["situacao"] == "quero" and bool(t.get("temp"))


def nome_categoria(d, t):
    return next((c["nome"] for c in d.get("categorias", {}).get(t["tipo"], []) if c["id"] == t.get("categoria")), "")


def achar_categoria(d, tipo, nome):
    """O id da categoria do tipo pelo nome (sem acento nem maiúsculas); "" tira."""
    if not str(nome or "").strip():
        return ""
    alvo = sem_acento(nome)
    c = next((c for c in d["categorias"][tipo] if sem_acento(c["nome"]) == alvo), None)
    if not c:
        valem = ", ".join(x["nome"] for x in d["categorias"][tipo])
        de = "da casa" if d.get("ajustes", {}).get("cat_unicas") is True else f"de {PLURAIS[tipo]}"
        raise ErroRegra(f"«{nome}» não é uma categoria {de}." + (f" Valem: {valem}." if valem else " Crie em Mais › Categorias."))
    return c["id"]


def mudar_categorias(d, corpo):
    """Mais › Categorias: {acao: nova, tipo, nome, cor?} | {acao: editar (ou renomear), id, nome?, cor?} | {acao: apagar,
    id}. Apagar tira a categoria dos títulos."""
    acao = corpo.get("acao")
    nome = _txt(corpo.get("nome"), 40)
    cor = corpo.get("cor")
    if cor is not None and cor not in CORES:
        raise ErroRegra("Cor desconhecida.")
    if acao == "nova":
        tipo = corpo.get("tipo")
        if d["ajustes"].get("cat_unicas") is True and tipo not in TIPOS:
            tipo = next(iter(TIPOS))  # uma lista só: o tipo não importa
        if tipo not in TIPOS:
            raise ErroRegra("O tipo vale filme, serie ou jogo.")
        if not nome:
            raise ErroRegra("Escreva o nome da categoria.")
        lista = d["categorias"][tipo]
        if any(sem_acento(c["nome"]) == sem_acento(nome) for c in lista):
            raise ErroRegra("Essa categoria já existe.")
        if len(lista) >= MAX_CATEGORIAS:
            raise ErroRegra(f"Até {MAX_CATEGORIAS} categorias por tipo.")
        usados = {c["id"] for k in d["categorias"] for c in d["categorias"][k]}
        c = {"id": next(i for i in ("c" + secrets.token_hex(3) for _ in range(99)) if i not in usados), "nome": nome, "cor": cor or cor_livre(lista)}
        lista.append(c)
        _espelhar_categorias(d, tipo)
        return c
    tipo, c = next(((k, c) for k in d["categorias"] for c in d["categorias"][k] if c["id"] == corpo.get("id")), (None, None))
    if not c:
        raise ErroRegra("Essa categoria não existe mais.")
    if acao in ("renomear", "editar"):
        if "nome" in corpo or acao == "renomear":
            if not nome:
                raise ErroRegra("Escreva o nome da categoria.")
            if any(sem_acento(x["nome"]) == sem_acento(nome) and x is not c for x in d["categorias"][tipo]):
                raise ErroRegra("Essa categoria já existe.")
            c["nome"] = nome
        if cor:
            c["cor"] = cor
        _espelhar_categorias(d, tipo)
        return c
    if acao == "apagar":
        d["categorias"][tipo] = [x for x in d["categorias"][tipo] if x is not c]
        for t in d["titulos"]:
            if t.get("categoria") == c["id"]:
                t["categoria"] = ""
        _espelhar_categorias(d, tipo)
        return c
    raise ErroRegra("Ação desconhecida.")
