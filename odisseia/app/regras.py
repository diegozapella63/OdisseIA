"""As regras dos títulos, as mesmas para a tela e para as ferramentas do CorrerIA: limpar o que chega, achar um título,
criar com os detalhes do TMDB (filmes e séries) ou do IGDB (jogos), mudar a situação, quem, a categoria e o episódio, e o próximo episódio. Só mexem no dicionário
dos dados; quem grava é o server.py."""
import re
import secrets
import unicodedata
from datetime import date, datetime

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
PLURAIS = {"filme": "filmes", "serie": "séries", "jogo": "jogos", "livro": "livros"}
TIPOS_NOVOS = ("livro",)  # um tipo que chegou depois começa desligado (Opções › O que controlar)
FONTES = {"filme": "tmdb", "serie": "tmdb", "jogo": "igdb", "livro": "ol"}
NOME_FONTE = {"tmdb": "TMDB", "igdb": "IGDB", "ol": "Open Library"}
# 0.4.0 (o dono: "colocar cor, fazer no mesmo padrão dos outros apps"): cada categoria tem uma cor da paleta da família
CORES = ["vermelho", "coral", "laranja", "ouro", "verde", "menta", "turquesa", "azul", "indigo", "lilas", "rosa", "grafite"]


def cor_livre(lista):
    """A cor de uma categoria nova: a primeira da paleta (sem o Grafite) que nenhuma da lista usa; todas usadas, a seguinte."""
    usadas = {c.get("cor") for c in lista}
    return next((c for c in CORES[:-1] if c not in usadas), CORES[len(lista) % (len(CORES) - 1)])
CAPA_IGDB_RE = re.compile(r"^[a-z0-9]{2,40}$")
MAX_TITULOS = 3000
MAX_NOTAS = 2000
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


def _ep(v):
    if not isinstance(v, dict):
        return None
    e = {"data": str(v.get("data") or "")[:10], "temp": _int(v.get("temp"), 0, 999), "ep": _int(v.get("ep"), 0, 9999), "nome": _txt(v.get("nome"), 120)}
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
         "capa_tmdb": str(t.get("capa_tmdb") or "")[:90], "sinopse": _txt(t.get("sinopse"), 1200), "generos": _nomes(t.get("generos"), 6),
         "situacao": "visto" if t.get("situacao") == "visto" else "quero",
         "quem": [p for p in (t.get("quem") if isinstance(t.get("quem"), list) else []) if isinstance(p, str) and PESSOA_RE.match(p)][:12],
         "categoria": str(t.get("categoria") or "") if CAT_RE.match(str(t.get("categoria") or "")) else "", "notas": str(t.get("notas") or "")[:MAX_NOTAS],
         "criado": str(t.get("criado") or "")[:25], "atualizado": str(t.get("atualizado") or "")[:25],
         "visto_em": str(t.get("visto_em") or "") if DATA_RE.match(str(t.get("visto_em") or "")) else None,
         "tmdb_em": str(t.get("tmdb_em") or "")[:25]}
    w = t.get("onde") if isinstance(t.get("onde"), dict) else {}
    o["onde"] = {k: _nomes(w.get(k)) for k in ("assinatura", "gratis", "alugar", "comprar")}
    o["onde"]["link"] = str(w.get("link") or "")[:300] if str(w.get("link") or "").startswith("https://") else ""
    if o["tipo"] == "livro":  # 0.16.0: da Open Library: a obra (ol), a capa, os autores, as páginas e o ISBN
        o["ol"] = _int(t.get("ol"), 0, 10 ** 12) or None
        o["capa_ol"] = str(t.get("capa_ol") or "") if re.match(r"^\d{1,12}$", str(t.get("capa_ol") or "")) else ""
        o["ol_em"] = str(t.get("ol_em") or "")[:25]
        o["autores"] = _nomes(t.get("autores"), 4)
        o["paginas"] = _int(t.get("paginas"), 0, 20000) or None
        o["isbn"] = str(t.get("isbn") or "") if re.match(r"^[0-9Xx]{10,13}$", str(t.get("isbn") or "")) else ""
        o["link"] = str(t.get("link") or "")[:300] if str(t.get("link") or "").startswith("https://") else ""
        del o["onde"], o["capa_tmdb"], o["tmdb_em"]
    elif o["tipo"] == "jogo":
        o["igdb"] = _int(t.get("igdb"), 0, 10 ** 9) or None
        o["capa_igdb"] = str(t.get("capa_igdb") or "") if CAPA_IGDB_RE.match(str(t.get("capa_igdb") or "")) else ""
        o["igdb_em"] = str(t.get("igdb_em") or "")[:25]
        o["data"] = str(t.get("data") or "") if DATA_RE.match(str(t.get("data") or "")) else ""
        o["plataformas"] = _nomes(t.get("plataformas"))
        o["link"] = str(t.get("link") or "")[:300] if str(t.get("link") or "").startswith("https://") else ""
        c = t.get("colecao") if isinstance(t.get("colecao"), dict) else {}
        o["colecao"] = {"id": _int(c.get("id"), 1, 10 ** 9), "nome": _txt(c.get("nome"), 160), "capa": str(c.get("capa") or "")[:40]} if _int(c.get("id"), 0, 10 ** 9) else None
        del o["onde"], o["capa_tmdb"], o["tmdb_em"]
    elif o["tipo"] == "filme":
        o["duracao"] = _int(t.get("duracao"), 0, 2000) or None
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
        o["proximo"], o["ultimo"] = _ep(t.get("proximo")), _ep(t.get("ultimo"))
        o["fim"] = t.get("fim") is True
    return o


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
               **{k: aj[k] if isinstance(aj.get(k), str) and IA_RE.match(aj[k]) else "" for k in ("ia_conversa", "ia_fotos", "ia_pesquisa")},
               # 0.9.0: a Fala para texto (Integrações › Falar; "": o automático) e os sensores no Home Assistant (desligados de início)
               "fala": aj["fala"] if isinstance(aj.get("fala"), str) and STT_RE.match(aj["fala"]) else "",
               "sensores": aj.get("sensores") is True,
               # 0.49.0: Opções › Guardar o que foi concluído (ligado de início; a casa que já usava fica como estava)
               "historico": aj.get("historico") is not False}
    return {"versao": 1, "rev": _int(d.get("rev"), 0, 10 ** 12), "titulos": titulos[:MAX_TITULOS], "categorias": categorias, "ajustes": ajustes}


def ep_txt(temp, ep):
    return f"T{temp} E{ep}"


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


def de_fonte(d, tipo, n):
    """O título da lista com este número do TMDB (filme ou série) ou do IGDB (jogo)."""
    k = fonte(tipo)
    return next((t for t in d["titulos"] if t["tipo"] == tipo and t.get(k) == n), None) if n else None


de_tmdb = de_fonte


def nome_sit(tipo, s):
    return (SIT_JOGO if tipo == "jogo" else SIT_LIVRO if tipo == "livro" else SITUACOES)[s]


def aplicar_detalhes(t, det, agora):
    """O que vem do TMDB ou do IGDB por cima do título (o que é da casa, como a situação, quem, a categoria e o
    episódio, fica)."""
    proprios = {"jogo": ("plataformas", "data", "link"), "livro": ("autores", "paginas", "isbn", "link")}.get(t["tipo"], ("onde",))
    for k in ("nome", "original", "ano", "sinopse", "generos") + proprios:
        if det.get(k) not in (None, "") or k in ("generos", "onde", "plataformas", "autores"):
            t[k] = det.get(k) if det.get(k) is not None else t.get(k)
    if t["tipo"] == "livro":
        t["capa_ol"] = det.get("capa") or t.get("capa_ol", "")
        t["ol_em"] = agora
        return t
    if t["tipo"] == "jogo":
        t["capa_igdb"] = det.get("capa") or t.get("capa_igdb", "")
        t["colecao"] = det.get("colecao") if "colecao" in det else t.get("colecao")
        t["igdb_em"] = agora
        return t
    t["capa_tmdb"] = det.get("capa") or t.get("capa_tmdb", "")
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
    ja = de_fonte(d, det["tipo"], det.get(fonte(det["tipo"])))
    if ja:
        return ja, False
    if len(d["titulos"]) >= MAX_TITULOS:
        raise ErroRegra(f"A lista chegou a {MAX_TITULOS} títulos.")
    if situacao not in SITUACOES:
        raise ErroRegra("A situação vale quero ou visto.")
    t = {"id": novo_id({x["id"] for x in d["titulos"]}), "tipo": det["tipo"], "tmdb": det.get("tmdb") if det["tipo"] in ("filme", "serie") else None, "nome": det.get("nome") or "Sem nome",
         "original": det.get("original") or "", "ano": det.get("ano"), "capa": "", "capa_tmdb": "", "sinopse": "", "generos": [],
         "situacao": "quero", "quem": [], "categoria": "", "notas": "", "criado": agora, "atualizado": agora, "visto_em": None, "tmdb_em": "",
         "onde": {"assinatura": [], "gratis": [], "alugar": [], "comprar": [], "link": ""}}
    if t["tipo"] == "livro":
        t.update(ol=det.get("ol"), capa_ol="", ol_em="", autores=[], paginas=None, isbn="", link="")
        del t["onde"], t["capa_tmdb"], t["tmdb_em"]
    elif t["tipo"] == "jogo":
        t.update(igdb=det.get("igdb"), capa_igdb="", igdb_em="", data="", plataformas=[], link="", colecao=None)
        del t["onde"], t["capa_tmdb"], t["tmdb_em"]
    elif t["tipo"] == "filme":
        t.update(duracao=None, colecao=None)
    else:
        t.update(temporadas=[], temp=0, ep=0, proximo=None, ultimo=None, fim=False)
    aplicar_detalhes(t, det, agora)
    mudar(t, {"situacao": situacao, "quem": list(quem)}, None, agora)
    d["titulos"].insert(0, t)
    return t, True


def episodios_ate(t, temp, ep):
    """Quantos episódios há do começo até temp/ep (inclusive), pelas temporadas que o TMDB conhece."""
    n = 0
    for s in t.get("temporadas") or []:
        if s["n"] < temp:
            n += s["episodios"]
        elif s["n"] == temp:
            n += min(ep, s["episodios"])
    return n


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
    if "quem" in campos:
        q = campos["quem"] if isinstance(campos["quem"], list) else []
        if any(not isinstance(p, str) or not PESSOA_RE.match(p) for p in q):
            raise ErroRegra("Quem: os ids das pessoas (person.…).")
        if pessoas is not None:
            fora = [p for p in q if p not in pessoas]
            if fora:
                raise ErroRegra("Pessoa que não está na casa: " + ", ".join(fora) + ".")
        t["quem"] = list(dict.fromkeys(q))[:12]
    if "categoria" in campos:
        c = campos["categoria"] or ""
        if c and (not isinstance(c, str) or (categorias is not None and c not in {x["id"] for x in categorias})):
            raise ErroRegra("Categoria desconhecida" + (": valem " + ", ".join(x["nome"] for x in categorias) if categorias else "") + ".")
        t["categoria"] = c
    if "notas" in campos:
        t["notas"] = str(campos["notas"] or "")[:MAX_NOTAS]
    if "temp" in campos or "ep" in campos:
        if t["tipo"] != "serie":
            raise ErroRegra("Episódio só numa série.")
        temp, ep = campos.get("temp", t["temp"]), campos.get("ep", t["ep"])
        if not isinstance(temp, int) or not isinstance(ep, int) or isinstance(temp, bool) or isinstance(ep, bool):
            raise ErroRegra("A temporada e o episódio são números.")
        if temp == 0 or ep == 0:
            t["temp"] = t["ep"] = 0
        else:
            s = next((s for s in t.get("temporadas") or [] if s["n"] == temp), None)
            if t.get("temporadas") and not s:
                raise ErroRegra(f"Essa série não tem a temporada {temp}.")
            if s and not 1 <= ep <= s["episodios"]:
                raise ErroRegra(f"A temporada {temp} tem {s['episodios']} episódios.")
            t["temp"], t["ep"] = temp, ep
    if "situacao" in campos:
        s = campos["situacao"]
        if not isinstance(s, str) or s not in SITUACOES:  # a revisão: uma lista dava TypeError (a conexão caía sem resposta)
            raise ErroRegra("A situação vale quero ou visto.")
        antes = t["situacao"]
        t["situacao"] = s
        if s == "visto" and antes != "visto":
            t["visto_em"] = hoje
            if t["tipo"] == "serie" and "temp" not in campos and "ep" not in campos:
                u = t.get("ultimo") or ({"temp": t["temporadas"][-1]["n"], "ep": t["temporadas"][-1]["episodios"]} if t.get("temporadas") else None)
                if u:
                    t["temp"], t["ep"] = u["temp"], u["ep"]
        elif s != "visto":
            t["visto_em"] = None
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
        campos = {k: v for k, v in campos.items() if k in ("categoria", "quem", "situacao")}
        mudar(t, campos, pessoas | set(t["quem"]) if pessoas is not None else None, agora, d["categorias"][t["tipo"]])
        mudados.append(t)
    return mudados


def proximo_ep(t, agora=None):
    """Marca o episódio seguinte como visto. No último que saiu de uma série que acabou, vira Visto."""
    if t["tipo"] != "serie":
        raise ErroRegra("Episódio só numa série.")
    s = seguinte(t)
    if not s or not ja_saiu(t, *s, (agora or datetime.now().isoformat())[:10]):
        raise ErroRegra("Você já viu todos os episódios que saíram" + (f" (o próximo sai em {data_br(t['proximo']['data'])})." if t.get("proximo") else "."))
    mudar(t, {"temp": s[0], "ep": s[1]}, None, agora)
    if t.get("fim") and not seguinte(t) or t.get("fim") and t.get("ultimo") and (t["temp"], t["ep"]) >= (t["ultimo"]["temp"], t["ultimo"]["ep"]):
        mudar(t, {"situacao": "visto"}, None, agora)
    return t


def data_br(iso):
    try:
        d = date.fromisoformat(str(iso)[:10])
    except ValueError:
        return str(iso or "")
    return d.strftime("%d/%m/%Y")


IA_RE = re.compile(r"^(?:ai_task\.[a-z0-9_]{1,80})?$")
STT_RE = re.compile(r"^(?:stt\.[a-z0-9_]{1,80})?$")


def tipos_ligados(d):
    """Os tipos que a casa controla (Opções › O que controlar): os outros somem da tela e do CorrerIA, sem apagar nada."""
    return [k for k in TIPOS if d["ajustes"]["tipos"].get(k)]


def guarda_concluidos(d):
    """0.49.0 (o dono: "Criar parâmetro para desligar o recurso de histórico, quando isso acontece daí só serve o odisseia
    para o que está acontecendo agora… o concluir simplesmente some com ele"): Opções › Guardar o que foi concluído."""
    return d["ajustes"].get("historico") is not False


def visiveis(d):
    """Os títulos à vista na tela, nos Gráficos, no Relatório, na IA e no CorrerIA: os dos tipos ligados e, com o Guardar o
    que foi concluído desligado, só os que não foram concluídos (os de antes ficam guardados, escondidos, e voltam ao ligar)."""
    lig, guarda = tipos_ligados(d), guarda_concluidos(d)
    return [t for t in d["titulos"] if t["tipo"] in lig and (guarda or t["situacao"] != "visto")]


def conferir_tipo(d, tipo):
    if tipo in TIPOS and tipo not in tipos_ligados(d):
        raise ErroRegra(f"{PLURAIS[tipo].capitalize()} estão desligados em Opções › O que controlar.")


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
