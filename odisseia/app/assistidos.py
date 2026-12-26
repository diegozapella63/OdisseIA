"""0.90.0 (a ideia OD-N02): Importar o que já vi. Lê o histórico da Netflix, o do Prime Video (o arquivo que a Amazon manda ou o do
exportador da comunidade) e uma lista qualquer (CSV, JSON, .zip ou texto colado), junta os episódios de cada série e diz em que episódio a casa
parou; a Procura acha cada um no TMDB, três pedidos por vez, e o por() e o tirar() põem e tiram da lista. Quem grava é o server.py. O arquivo
nunca vai para o disco."""
import csv
import io
import json
import re
import secrets
import threading
import time
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone

import regras as R
import tmdb as T

FONTES = {"netflix": "Netflix", "prime": "Prime Video", "outro": "Outro"}
MAX_ARQUIVO = 30 * 1024 * 1024  # o que se manda, e cada planilha de dentro de um .zip
MAX_ABERTO = 60 * 1024 * 1024  # as planilhas de um .zip somadas: um .zip pequeno que abre em gigas para aqui
MAX_NO_ZIP = 3000
MAX_PLANILHAS = 40
MAX_LINHAS = 60000
NAO_LI = "Não achei títulos neste arquivo. Escolha a planilha do histórico (CSV, JSON ou o .zip)."
VARIOS_PERFIS = "Este arquivo mistura os perfis da casa. Baixe o de um perfil só."
EH_HISTORICO = re.compile(r"viewinghistory|viewingactivity|watchhistory|historico|assistid")
MESES = {m: i for i, l in enumerate(("jan", "fev feb", "mar", "abr apr", "mai may", "jun", "jul", "ago aug", "set sep", "out oct", "nov", "dez dec"), 1) for m in l.split()}
NUMEROS = {n: i for i, l in enumerate(("um one", "dois two", "tres three", "quatro four", "cinco five", "seis six", "sete seven", "oito eight", "nove nine", "dez ten"), 1) for n in l.split()}
_NUM = r"(\d{1,3}|" + "|".join(NUMEROS) + ")"
# «Temporada 2», «Parte 1», «Season One», «Minissérie»: o pedaço do nome que diz a temporada
TEMPORADA = re.compile(r"^(?:(\d{1,3})[aª]? temporada|(?:temporada|season|series|parte|part|volume|vol\.?|livro|book|colecao|collection|t) ?" + _NUM + r"|minisserie|limited series|miniseries|serie limitada|temporada unica)$")
NO_FIM = re.compile(r"^(.*?\S)(\s*[-–—:,|]\s*|\s+)\(?((?:temporada|season)\s+\w+|\d{1,3}[ªa]\s+temporada)\)?$", re.I)
SELOS = re.compile(r"\s*[\[(](?:dublad[oa]|legendad[oa]|dubbed|subtitled|4k(?: uhd)?|uhd|hd)[\])]\s*$", re.I)
EPISODIO = re.compile(r"^(?:episodio|episode|capitulo|chapter|ep\.?|parte|part|aula) ?" + _NUM + r"\b")
TEMP_EP = re.compile(r"^(.*?)[\s,:|–—-]*\b(?:[st](\d{1,2})\s*[:x.,-]?\s*e(?:p\.?)?\s*(\d{1,3})|(\d{1,2})x(\d{1,3}))\b[\s,:|–—-]*(.*)$", re.I)
COM_ANO = re.compile(r"^(.*\S)\s*[\[(]((?:19|20)\d\d)[\])]$")
RUIDO = re.compile(r"^(?:episodios? assistidos?|episodes? watched|excluir .*historico.*|remover .*historico.*|delete .*history.*|remove .*history.*|ocultar .*|historico de exibicao|watch history)$")


def so_letras(s):
    """O nome para comparar: sem acento, maiúscula, pontuação nem espaço."""
    return re.sub(r"[^a-z0-9]", "", R.sem_acento(str(s or "").replace("&", " e ")))


# ---------------------------------------------------------------- o arquivo

def textos(dado):
    """Os textos de um arquivo: o dele, ou os das planilhas de dentro do .zip (lidas na memória, com limite)."""
    if dado[:2] != b"PK":
        return [_texto(dado)]
    out, soma = [], 0
    try:
        with zipfile.ZipFile(io.BytesIO(dado)) as z:
            todos = [i for i in z.infolist()[:MAX_NO_ZIP] if re.search(r"\.(?:csv|json)$", i.filename, re.I)]
            for i in ([i for i in todos if EH_HISTORICO.search(so_letras(i.filename))] or todos)[:MAX_PLANILHAS]:
                with z.open(i) as f:
                    b = f.read(MAX_ARQUIVO + 1)
                soma += len(b)
                if len(b) > MAX_ARQUIVO or soma > MAX_ABERTO:
                    raise ValueError("Uma planilha de dentro do .zip é grande demais. Mande só a do histórico.")
                out.append(_texto(b))
    except (RuntimeError, NotImplementedError) as e:  # a senha, ou uma compressão que o zipfile não lê
        raise ValueError("Não consegui abrir este .zip. Abra no computador e mande a planilha do histórico.") from e
    except (zipfile.BadZipFile, zlib.error, EOFError, OSError) as e:
        raise ValueError("O arquivo está danificado ou incompleto. Baixe de novo e tente outra vez.") from e
    if not out:
        raise ValueError(NAO_LI)
    return out


def _texto(b):
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return b.decode("utf-16", "replace")
    if b"\0" in b or b[:200].lstrip().lower().startswith((b"<!doctype", b"<html", b"%pdf")):  # uma foto, um PDF, a página salva
        raise ValueError(NAO_LI)
    try:
        return b.decode("utf-8-sig")
    except UnicodeDecodeError:
        return b.decode("cp1252", "replace")


# ---------------------------------------------------------------- as colunas

def _coluna(nome):
    """O que uma coluna guarda, pelo nome dela em português ou em inglês: (papel, força) ou None."""
    n = so_letras(nome)
    if not n or len(n) > 40 or re.search(r"identif|identif|url|path|image|asin|duration|duracao|update|zone|country|pais$|bookmark", n):
        return None
    if re.search(r"^(?:profile|perfil)", n):
        return "perfil", 1
    if n in ("year", "ano", "releaseyear", "anodelancamento"):
        return "ano", 1
    if re.search(r"season|temporada", n) and not re.search(r"tit|nome|name", n):
        return "temp", 1
    if re.search(r"(?:episod|chapter|capitulo)", n):
        return ("nep", 1) if re.search(r"num|^n[ro]?ep", n) else ("ep", 2 if re.search(r"tit|nome|name", n) else 1)
    if re.search(r"^(?:tv)?(?:series|serie|show)(?:title|name|titulo|nome)?$|nomedaserie|titulodaserie", n):
        return "serie", 1
    if re.search(r"tit(?:le|ulo)", n):
        return "nome", 3 if n in ("title", "titulo") else 2
    if n in ("nome", "name", "filme", "movie", "programa", "video", "oque", "conteudo"):
        return "nome", 1
    if n in ("tipo", "type", "contenttype", "tipodeconteudo", "kind"):
        return "tipo", 1
    if re.search(r"date|^data|time|hora|^dia$|^day$|quando|^created|^criado|(?:watched|viewed|assistido|visto)(?:at|on|em)?$", n):
        return "data", 3 if re.search(r"watch|view|assist|visto|start|inicio", n) else 2 if re.search(r"^dat[ae]$|^dia$", n) else 1
    return None


def _cabecalho(cels):
    """{papel: índice} da linha dos nomes das colunas, ou None quando nenhuma é a do título."""
    achou = {}
    if any(_data(c) for c in cels):  # uma linha com um dia já é do histórico: o «Movie» dela é o tipo, não o nome da coluna
        return None
    for i, c in enumerate(cels):
        p = _coluna(c) if isinstance(c, str) else None
        if p and p[1] > achou.get(p[0], (0, 0))[0]:
            achou[p[0]] = (p[1], i)
    if "nome" not in achou and "serie" in achou:
        achou["nome"] = achou.pop("serie")
    if "nome" not in achou:
        return None
    col = {k: i for k, (_, i) in achou.items()}
    col["utc"] = "data" in col and bool(re.search(r"utc|gmt", R.sem_acento(cels[col["data"]])))
    return col


def _adivinhar(linhas):
    """Sem os nomes das colunas (ou com nomes que ninguém conhece), pelo que há dentro: a do dia e a dos títulos."""
    n = max(len(x) for x in linhas)
    amostra = linhas[:400]
    cols = [[str(x[i]).strip() for x in amostra if len(x) > i and str(x[i]).strip()] for i in range(n)]
    datas = [sum(1 for v in c if _data(v)) / len(c) if c else 0 for c in cols]
    dia = max(range(n), key=lambda i: datas[i])
    if datas[dia] < .6:
        dia = None
    ep = next((i for i, c in enumerate(cols) if c and sum(1 for v in c if EPISODIO.match(R.sem_acento(v))) > len(c) * .6), None)

    def titulos(i):
        c = cols[i]
        letras = [v for v in c if re.search(r"[^\W\d_]{2}", v) and not re.match(r"^(?:https?:|/|amzn|[A-Z0-9._-]{9,}$)", v)]
        tipos = sum(1 for v in c if so_letras(v) in ("series", "serie", "movie", "filme", "movies", "tv", "episode", "episodio", "show"))
        return 0 if i in (dia, ep) or len(letras) < len(c) * .6 or tipos > len(c) * .5 or (len(c) > 8 and len(set(c)) < 4) else len(letras)
    nome = max(range(n), key=titulos)  # a primeira que serve
    return {"nome": nome, "utc": False, **({"data": dia} if dia is not None else {}), **({"ep": ep} if ep is not None else {})} if titulos(nome) else None


def _tabela(texto):
    """As linhas de um CSV com o separador que mais combina (vírgula, ponto e vírgula, tab ou barra), ou None num texto solto."""
    melhor = None
    for sep in ",;\t|":
        try:
            ls = [x for x in csv.reader(io.StringIO(texto.replace("\0", "")), delimiter=sep) if any(c.strip() for c in x)][:MAX_LINHAS + 10]
        except csv.Error:
            continue
        if not ls:
            continue
        tams = {}
        for x in ls[:500]:
            tams[len(x)] = tams.get(len(x), 0) + 1
        n, k = max(tams.items(), key=lambda p: (p[1] if p[0] > 1 else 0))
        cab = next((i for i, x in enumerate(ls[:10]) if _cabecalho(x)), None)
        if n < 2 and cab is None:
            continue
        nota = (cab is not None and len(ls[cab]) > 1, k / min(500, len(ls)), n)
        if melhor is None or nota > melhor[0]:
            melhor = nota, ls, cab
    return melhor


def _registros(texto):
    """As linhas de um texto: [{nome, ep?, temp?, nep?, tipo?, data, utc}]. O data vem como está escrito."""
    t = texto.strip()
    if t[:1] in "[{" and t:
        try:
            return _de_json(json.loads(t))
        except (ValueError, RecursionError):
            pass  # um texto que só começa assim
    tab = _tabela(t)
    if tab:
        nota, ls, cab = tab
        if cab is not None:
            col, ls = _cabecalho(ls[cab]), ls[cab + 1:]
        else:
            col = _adivinhar(ls) if nota[1] >= .8 else None
            if col and "data" in col and len(ls) > 1 and not _data(ls[0][col["data"]] if len(ls[0]) > col["data"] else ""):
                ls = ls[1:]  # os nomes das colunas, com palavras que ninguém conhece
                col = _adivinhar(ls)
            if col and "data" not in col and nota[2] == 2:  # «O Rei, a Lua» numa lista colada: a vírgula é do nome
                col = None
        if col:
            return _das_colunas(ls, col)
    return _soltos(t)


def _das_colunas(ls, col):
    if "perfil" in col and len({x[col["perfil"]] for x in ls if len(x) > col["perfil"]}) > 1:
        raise ValueError(VARIOS_PERFIS)
    pega = {k: i for k, i in col.items() if k not in ("utc", "perfil")}
    return [dict({k: x[i] for k, i in pega.items() if len(x) > i}, utc=col["utc"]) for x in ls[:MAX_LINHAS]]


def _de_json(j):
    """As listas de objetos de um JSON, em qualquer altura: as que têm um título."""
    out, fila = [], [(j, 0)]
    while fila and len(out) < MAX_LINHAS:
        x, n = fila.pop(0)
        if isinstance(x, list) and any(isinstance(i, dict) for i in x):
            nomes = list(dict.fromkeys(k for i in x[:200] if isinstance(i, dict) for k in i))
            col = _cabecalho(nomes)
            if col:
                out += _das_colunas([[i.get(k) if isinstance(i.get(k), (str, int, float)) else "" for k in nomes] for i in x if isinstance(i, dict)], col)
                continue
        if n < 6 and isinstance(x, (list, dict)):
            fila += [(i, n + 1) for i in (x.values() if isinstance(x, dict) else x[:2000]) if isinstance(i, (list, dict))]
    return out[:MAX_LINHAS]


_DATA_SOLTA = r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/.]\d{1,2}[-/.](?:\d{4}|\d{2})|\d{1,2}º? (?:de )?[^\W\d_]{3,9}\.?,? (?:de )?\d{4}|[^\W\d_]{3,9}\.? \d{1,2},? \d{4}"
_NA_FRENTE = re.compile(rf"^(?:[^\W\d_]+(?:-feira)?, )?({_DATA_SOLTA})(?:\s*[-–—:,;|\t]\s*|\s+|$)(.*)$")
_NO_FIM = re.compile(rf"^(.*?)(?:\s*[-–—:,;|\t(]\s*|\s+)({_DATA_SOLTA})\)?$")


def _soltos(texto):
    """Uma lista colada: um título por linha, com o dia na frente, no fim ou numa linha só dele, que vale para as de baixo (assim sai o
    texto copiado da página do Prime Video, com os episódios embaixo de cada série)."""
    out, dia, serie = [], "", None
    for bruta in texto.splitlines()[:MAX_LINHAS]:
        ln = " ".join(bruta.replace('""', '"').strip().strip('"').split())
        if not ln or RUIDO.match(R.sem_acento(ln)) or (not out and _cabecalho([ln])):
            continue
        nome, data = ln, ""
        for m, g in ((_NA_FRENTE.match(ln), (2, 1)), (_NO_FIM.match(ln), (1, 2))):
            if m and _data(m[g[1]]):
                nome, data = m[g[0]].strip().strip('"'), m[g[1]]
                break
        if not nome:
            dia, serie = data, None
            continue
        if serie and EPISODIO.match(R.sem_acento(nome)):
            if serie.get("ep"):
                serie = dict(serie)
                out.append(serie)
            serie.update(ep=nome, data=data or serie["data"])
            continue
        serie = {"nome": nome, "data": data or dia, "utc": False}
        out.append(serie)
    return out


# ---------------------------------------------------------------- as datas

def _data(v, utc=False):
    """Uma data do arquivo: date, ou (a, b, ano) quando o dia e o mês podem estar trocados, ou None."""
    if isinstance(v, bool) or v is None:
        return None
    s = str(int(v)) if isinstance(v, float) and v == v and abs(v) < 1e15 else str(v).strip()
    try:
        if re.match(r"^\d{10}$|^\d{12,13}$", s):  # os segundos ou os milissegundos desde 1970
            return datetime.fromtimestamp(int(s) / (1000 if len(s) > 10 else 1)).date()
        m = re.match(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::\d{2}(?:[.,]\d+)?)?\s*(Z|UTC|\+00:?00)?)?(?=\D|$)", s)
        if m:
            d = date(int(m[1]), int(m[2]), int(m[3]))
            if m[4] and (m[6] or utc):  # a hora de Londres vira a de casa: 01:00 de lá é a véspera no Brasil
                return datetime(d.year, d.month, d.day, int(m[4]), int(m[5]), tzinfo=timezone.utc).astimezone().date()
            return d
        m = re.match(r"^(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4}|\d{2})(?!\d)", s)
        if m:
            a, b, ano = int(m[1]), int(m[2]), int(m[3]) + (2000 if len(m[3]) == 2 else 0)
            return (a, b, ano) if 1 <= min(a, b) and min(a, b) <= 12 and max(a, b) <= 31 else None
        t = R.sem_acento(s)
        m = re.match(r"^(?:[a-z-]+, )?(\d{1,2})o?(?: de |[ /.-])([a-z]{3,9})\.?,?(?: de |[ /.-]+)(\d{4}|\d{2})(?!\d)", t)
        dia, mes, ano = (m[1], m[2], m[3]) if m else (None,) * 3
        if not m:
            m = re.match(r"^(?:[a-z-]+,? )?([a-z]{3,9})\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})(?!\d)", t)
            dia, mes, ano = (m[2], m[1], m[3]) if m else (None,) * 3
        if m and mes[:3] in MESES:
            return date(int(ano) + (2000 if len(ano) == 2 else 0), MESES[mes[:3]], int(dia))
    except (ValueError, OverflowError, OSError):
        pass
    return None


def _trocada(x, ordem):
    a, b, ano = x
    try:
        return date(ano, b, a) if ordem == "dma" else date(ano, a, b)
    except ValueError:
        return None


def ordem_das_datas(xs, hoje):
    """Dia ou mês na frente? "dma", "mda" ou None (dá nos dois: quem sabe é a pessoa). Um número acima de 12 decide pelo arquivo inteiro; e
    ninguém viu nada amanhã: a ordem que põe um dia no futuro não é."""
    dma, mda = sum(1 for a, b, _ in xs if a > 12), sum(1 for a, b, _ in xs if b > 12)
    if dma or mda or all(a == b for a, b, _ in xs):
        return "mda" if mda > dma else "dma"
    futuro = {o: any((_trocada(x, o) or hoje) > hoje for x in xs) for o in ("dma", "mda")}
    return None if futuro["dma"] == futuro["mda"] else "mda" if futuro["dma"] else "dma"


# ---------------------------------------------------------------- os nomes

def _numero(s):
    s = R.sem_acento(str(s if s is not None else "")).strip()
    m = re.search(r"\d+", s)
    return int(m[0]) if m and int(m[0]) < 1000 else NUMEROS.get(s.split(" ")[-1] if s else "")


def _temporada(s):
    """O número da temporada de «Temporada 2», «Parte 1», «Minissérie» (1) ou None quando o pedaço não é uma temporada."""
    m = TEMPORADA.match(R.sem_acento(s).strip())
    return (_numero(m[1] or m[2]) if m[1] or m[2] else 1) if m else None


def partir(r):
    """Uma linha do arquivo → (nome, temporada ou None, episódio ou "", é série? (True, False ou None)). A Netflix junta tudo no nome («Série:
    Temporada 1: Episódio»); o Prime põe a temporada no fim do nome; numa lista vale também «Série T1E5» e «Série 1x05»."""
    nome = SELOS.sub("", " ".join(str(r.get("nome") or "").split()))
    ep, temp = " ".join(str(r.get("ep") or "").split()), _numero(r.get("temp"))
    if r.get("serie"):  # a coluna da série e a do episódio, cada uma na sua
        nome, ep = " ".join(str(r["serie"]).split()), ep or nome
    if not ep and _numero(r.get("nep")):
        ep = f"Episódio {_numero(r['nep'])}"
    tipo = so_letras(r.get("tipo"))
    serie = True if ep or re.search(r"serie|tv|show|episod", tipo) else False if re.search(r"movie|filme|film", tipo) else None
    m = TEMP_EP.match(nome) if not ep and serie is not False else None
    if m and m[1].strip():
        return m[1].strip(), int(m[2] or m[4]), f"Episódio {int(m[3] or m[5])}" + (f": {m[6]}" if m[6] else ""), True
    partes = nome.split(": ")
    for i in range(1, len(partes)):
        n = _temporada(partes[i])
        # «Kill Bill: Volume 2» é um filme: a temporada tem um episódio depois dela
        if n is not None and (i < len(partes) - 1 or serie):
            return ": ".join(partes[:i]), n, ep or ": ".join(partes[i + 1:]), True
    m = NO_FIM.match(nome) if serie is not False else None
    # «Open Season 2» é um filme: em inglês, sem o traço, só quando o arquivo diz que é uma série
    if m and _temporada(m[3]) is not None and (serie or m[2].strip() or "temporada" in m[3].lower()):
        return m[1], _temporada(m[3]), ep, True
    return nome, temp, ep, True if temp else serie


def numero_do_ep(nome):
    m = EPISODIO.match(R.sem_acento(nome))
    return _numero(m[1]) if m else None


def juntar(regs, ordem, hoje):
    """As linhas viram títulos: [{k, nome, ano, serie (True, False ou None), dia, dia1, temps: {temporada ou 0: {episódio: (nome, dia)}}}], o visto
    por último primeiro. Uma série é um título só, com os episódios de cada temporada; um filme visto duas vezes, também."""
    lidos = []
    for r in regs:
        nome, temp, ep, serie = partir(r)
        if len(so_letras(nome)) < 1 or len(nome) > 200:
            continue
        ano = COM_ANO.match(nome)
        x = _data(r.get("data"), r.get("utc"))
        d = _trocada(x, ordem) if isinstance(x, tuple) else x
        lidos.append([ano[1] if ano else nome, temp, ep, serie, d.isoformat() if d and date(1990, 1, 1) <= d <= hoje else None,
                      int(ano[2]) if ano else int(r["ano"]) if re.match(r"^(?:19|20)\d\d$", str(r.get("ano") or "").strip()) else None])
    # «Vale Cinza: Vale Cinza 2: O Farol»: sem a palavra temporada; o mesmo começo em mais de uma linha de três pedaços é uma série
    series = {so_letras(x[0]) for x in lidos if x[3]}
    comeco = {}
    for x in lidos:
        p = x[0].split(": ")
        if x[3] is None and len(p) > 2:
            comeco.setdefault(so_letras(p[0]), set()).add(x[0])
    for x in lidos:
        p = x[0].split(": ")
        c = so_letras(p[0])
        if x[3] is None and len(p) > 2 and (c in series or len(comeco[c]) > 1):
            n = re.search(r"(\d{1,2})$", p[1]) if so_letras(p[1]).startswith(c) else None
            x[:4] = p[0], int(n[1]) if n else 1 if so_letras(p[1]) == c else None, ": ".join(p[2:]), True
    out = {}
    for nome, temp, ep, serie, dia, ano in lidos:
        t = out.setdefault((so_letras(nome) or nome, bool(serie), ano), {"nome": nome, "ano": ano, "serie": serie, "dia": None, "dia1": None, "temps": {}})
        if dia:
            t["dia"], t["dia1"] = max(t["dia"] or dia, dia), min(t["dia1"] or dia, dia)
        if serie and ep:
            eps = t["temps"].setdefault(temp or 0, {})
            k = numero_do_ep(ep) or so_letras(ep) or ep
            era = eps.get(k)
            eps[k] = (ep, max(filter(None, (dia, era and era[1])), default=None))
        elif serie and temp:
            t["temps"].setdefault(temp, {})
    itens = sorted(out.values(), key=lambda t: t["dia"] or "", reverse=True)
    return [dict(t, k=i) for i, t in enumerate(itens)]


def ler(dado, ordem, hoje):
    """O arquivo inteiro → {itens, linhas} ou, quando o dia e o mês se confundem, {pergunta: {texto, nome, dma, mda}}."""
    regs = [r for t in textos(dado) for r in _registros(t)][:MAX_LINHAS]
    regs = [r for r in regs if str(r.get("nome") or r.get("serie") or "").strip()]
    if not regs:
        raise ValueError(NAO_LI)
    trocadas = [(x, r) for r in regs for x in [_data(r.get("data"), r.get("utc"))] if isinstance(x, tuple)]
    if trocadas and ordem not in ("dma", "mda"):
        ordem = ordem_das_datas([x for x, _ in trocadas], hoje)
        if not ordem:
            x, r = next(p for p in trocadas if p[0][0] != p[0][1])
            return {"pergunta": {"texto": str(r["data"]).strip().split(" ")[0], "nome": partir(r)[0][:80], **{o: _trocada(x, o).isoformat() for o in ("dma", "mda")}}}
    return {"itens": juntar(regs, ordem, hoje), "linhas": len(regs)}


# ---------------------------------------------------------------- o TMDB

def procuras(t):
    """Os pedidos a fazer por um título, até achar: [(nome, tipo)]. No máximo dois."""
    tipo = "serie" if t["serie"] else "filme" if t["serie"] is False else ""
    out = [(t["nome"][:120], tipo)]
    if ": " in t["nome"]:
        out.append((t["nome"].split(": ")[0] if t["serie"] is None else t["nome"].replace(": ", " "), "serie" if t["serie"] is None else tipo))
    return out


def escolher(t, rs, primeira=True, filme_antes=False):
    """(o certo ou None, as opções) entre os resultados do TMDB. Certo: o nome igual (o daqui ou o original), de um ano que já tinha chegado, e
    um só, ou um muito mais conhecido que os outros. filme_antes: na Netflix, o que não diz a temporada é um filme."""
    ano = int((t["dia"] or "9999")[:4])
    rs = [r for r in rs if not r.get("ano") or (abs(r["ano"] - t["ano"]) < 2 if t.get("ano") else r["ano"] <= ano)]
    alvo = so_letras(t["nome"])
    iguais = sorted((r for r in rs if alvo in (so_letras(r["nome"]), so_letras(r["original"]))), key=lambda r: -r["votos"]) if primeira and alvo else []
    if filme_antes and t["serie"] is None:
        iguais = [r for r in iguais if r["tipo"] == "filme"] or iguais
    certo = iguais[0] if iguais and (len(iguais) == 1 or iguais[0]["votos"] >= 10 * max(1, iguais[1]["votos"])) else None
    return certo, ([certo] if certo else []) + [r for r in iguais + [r for r in rs if r not in iguais] if r is not certo][:5]


def saidos(det):
    """Quantos episódios de cada temporada já saíram: {temporada: episódios}."""
    u = det.get("ultimo")
    return {s["n"]: min(s["episodios"], u["ep"]) if u and s["n"] == u["temp"] else s["episodios"] for s in det.get("temporadas") or [] if not u or s["n"] <= u["temp"]}


def temporada_a_ler(t, det):
    """A temporada de que falta saber o número dos episódios (os nomes vêm num pedido à parte), ou None quando não precisa."""
    sai = saidos(det)
    if not t["temps"] or sum(map(len, t["temps"].values())) >= sum(sai.values()):
        return None
    n = max(t["temps"]) or (next(iter(sai)) if len(sai) == 1 else 0)
    eps = t["temps"].get(n) or t["temps"].get(0) or {}
    return n if n in sai and eps and not any(isinstance(k, int) for k in eps) and len(eps) < sai[n] else None


def onde_parou(t, det, nomes=None):
    """(temporada, episódio, viu tudo?) de uma série. nomes: {nome do episódio: número} da temporada que o temporada_a_ler pediu."""
    sai = saidos(det)
    fim = max(sai) if sai else 0
    if not sai:
        return 0, 0, not t["temps"]
    vistos = sum(map(len, t["temps"].values()))
    if not t["temps"] or vistos >= sum(sai.values()):  # sem os episódios («Mar Alto», numa lista): a série inteira
        return fim, sai[fim], True
    n = max(t["temps"]) or (fim if len(sai) == 1 else 0)
    if n in sai:
        eps = t["temps"].get(n) or t["temps"].get(0) or {}
        nums = [k if isinstance(k, int) else (nomes or {}).get(so_letras(re.sub(r"^\w+ \d+: ", "", nome))) for k, (nome, _) in eps.items()]
        nums = [x for x in nums if x and x <= sai[n]]
        ep = max(nums) if nums else min(max(1, len(eps)), sai[n])
    else:  # a Netflix reparte as temporadas de outro jeito: pela conta dos episódios
        falta, n, ep = max(1, vistos), min(sai), 1
        for n in sorted(sai):
            ep = min(falta, sai[n])
            falta -= ep
            if falta <= 0:
                break
    return n, ep, (n, ep) == (fim, sai[fim])


# ---------------------------------------------------------------- na lista da casa

def indice(d):
    """Os filmes e as séries da lista, pelo número do TMDB; os escritos à mão, pelo nome."""
    return {(t["tipo"], t.get("tmdb") or so_letras(t["nome"])): t for t in d["titulos"] if t["tipo"] in ("filme", "serie")}


def na_lista(tem, o):
    return tem.get((o["tipo"], o["tmdb"])) or tem.get((o["tipo"], so_letras(o["nome"])))


def o_que_muda(ja, t, parou, quem):
    """O que a importação faz com um título: "novo", "visto", "ep", "dia", "quem" ou "nada". O que já está na lista nunca volta para trás
    nem perde nada, e o que é também de outra pessoa fica como ela deixou. quem: de quem é o histórico (um perfil pode ser de dois)."""
    if not ja:
        return "novo"
    falta = set(quem) - set(ja["quem"])
    if ja["situacao"] == "visto":
        return "dia" if t["dia"] and not ja.get("visto_em") else "quem" if falta else "nada"
    if ja.get("cada") is not None:  # o «Cada um no seu»: só o episódio de quem viu (sem dizer quem, ninguém sabe de quem é)
        return "ep" if atrasados(ja, parou, quem) else "nada"
    if quem and set(ja["quem"]) - set(quem):
        return "nada"
    if ja["tipo"] == "filme":
        # posto em Quero ver depois de já ter visto: a casa quer ver de novo
        return "visto" if not t["dia"] or t["dia"] >= str(ja.get("criado") or "")[:10] else "nada"
    return "visto" if parou[2] else "ep" if parou[:2] > (ja.get("temp") or 0, ja.get("ep") or 0) else "nada"


def atrasados(ja, parou, quem):
    """Quem, dos do histórico, está antes deste episódio numa série com o «Cada um no seu»."""
    return [p for p in quem if p in ja["quem"] and parou[:2] > tuple(R.onde_parou(ja, p))]


MEXE = ("situacao", "visto_em", "temp", "ep", "cada", "quem", "atualizado")


def _campos(t):
    return json.loads(json.dumps({k: t[k] for k in MEXE if k in t}))


def _novo(ids, det, t, parou, quem, agora):
    """O título que entra, com o dia em que foi visto (e não o de hoje: 300 filmes de uma vez não são a fila que cresceu este mês)."""
    while True:
        x, _ = R.criar({"titulos": []}, det, "quero", quem, agora)
        if x["id"] not in ids:
            break
    if x["tipo"] == "filme" or parou[2]:
        R.mudar(x, {"situacao": "visto", **({"visto_em": t["dia"]} if t["dia"] else {})}, None, agora)
        if not t["dia"]:
            x["visto_em"] = None
    elif parou[0]:
        R.mudar(x, {"temp": parou[0], "ep": parou[1]}, None, agora)
    x.update(criado=t["dia1"] + "T12:00:00" if t["dia1"] else agora, atualizado=t["dia"] + "T12:00:00" if t["dia"] else agora)
    if x["capa_tmdb"]:
        x["capa"] = x["id"] + ".jpg"  # a imagem chega depois; se não chegar, o laço das capas busca
    return x


def por(d, xs, quem, agora):
    """Põe na lista o que a pessoa conferiu: xs, [(título do arquivo, detalhes do TMDB)]. Devolve o que o Desfazer precisa: {novos: [ids],
    mudados: [{id, antes, depois}], dias: {dia: {id: episódios}}}."""
    tem, ids, novos, mudados, dias = indice(d), {t["id"] for t in d["titulos"]}, {}, {}, {}
    for t, det in xs:
        k, ja = (det["tipo"], det["tmdb"]), na_lista(tem, det)
        parou = onde_parou(t, ja if ja and ja.get("temporadas") else det, t.get("nomes")) if det["tipo"] == "serie" else (0, 0, True)
        o = o_que_muda(ja, t, parou, quem)
        if o == "nada" or (o == "novo" and det.get("so_o_nome")):  # apagado da lista enquanto a pessoa conferia
            continue
        era = _campos(ja) if ja else None
        eps = sorted((dia for x in t["temps"].values() for _, dia in x.values() if dia), reverse=True)
        if o == "novo":
            ja = tem[k] = _novo(ids, det, t, parou, quem, agora)
            novos[ja["id"]] = ja
            ids.add(ja["id"])
        else:
            campos = {"quem_poe": quem} if set(quem) - set(ja["quem"]) else {}
            if o in ("visto", "dia"):
                campos.update({"situacao": "visto"} if o == "visto" else {}, **({"visto_em": t["dia"]} if t["dia"] else {}))
            elif o == "ep" and ja.get("cada") is None:
                campos.update(temp=parou[0], ep=parou[1])
            elif o == "ep":
                for p in atrasados(ja, parou, quem):
                    R.mudar(ja, {"temp": parou[0], "ep": parou[1], "pessoa": p}, None, agora)
            R.mudar(ja, campos, None, agora)
            if o == "visto" and not t["dia"]:
                ja["visto_em"] = None
            ja["atualizado"] = max(era["atualizado"], (t["dia"] or "") + "T12:00:00") if t["dia"] else era["atualizado"]
            eps = eps[:R.eps_entre(ja.get("temporadas"), (era.get("temp") or 0, era.get("ep") or 0), (ja["temp"], ja["ep"])) or 0] if o in ("visto", "ep") and ja["tipo"] == "serie" else []
            if ja["id"] not in novos:
                mudados[ja["id"]] = {"id": ja["id"], "antes": mudados.get(ja["id"], {}).get("antes") or era, "depois": _campos(ja)}
        for dia in eps:
            x = dias.setdefault(dia, {})
            x[ja["id"]] = x.get(ja["id"], 0) + 1
    if len(d["titulos"]) + len(novos) > R.MAX_TITULOS:
        raise ValueError(f"A lista vai até {R.MAX_TITULOS} títulos: cabem mais {R.MAX_TITULOS - len(d['titulos'])}, e você marcou {len(novos)} novos. Desmarque alguns.")
    d["titulos"] = list(novos.values()) + d["titulos"]
    return {"novos": list(novos), "mudados": list(mudados.values()), "dias": dias}


def tirar(d, reg):
    """O Desfazer: saem os que entraram, e os que mudaram voltam ao que eram (menos o que a casa mexeu depois). Devolve (os que saíram,
    quantos voltaram, quantos ficaram como a casa deixou)."""
    novos = set(reg["novos"])
    saem = [t for t in d["titulos"] if t["id"] in novos]
    d["titulos"] = [t for t in d["titulos"] if t["id"] not in novos]
    por_id, voltaram = {t["id"]: t for t in d["titulos"]}, 0
    for m in reg["mudados"]:
        t = por_id.get(m["id"])
        if t and _campos(t) == m["depois"]:
            t.pop("cada", None)
            t.update(m["antes"])
            voltaram += 1
    return saem, voltaram, len(reg["mudados"]) - voltaram


# ---------------------------------------------------------------- a procura no TMDB

GRUPOS = ("certo", "duvida", "nada")
POR_PAGINA = 60
MAX_ITENS = R.MAX_TITULOS


class Procura:
    """A procura de cada título no TMDB, no fundo, três por vez. Os estados: procurando, parado (pela pessoa ou por um erro), pronto e
    gravando. Fica só na memória."""
    ESPERA = 10  # segundos, quando o TMDB pede um tempo

    def __init__(self, itens, fonte, quem, tipos, tem, procurar, temporada, detalhes):
        self.id, self.fonte, self.quem, self.tem = secrets.token_hex(4), fonte, quem, tem
        self.fora = sum(1 for t in itens if (t["serie"] is True and "serie" not in tipos) or (t["serie"] is False and "filme" not in tipos))
        itens = [t for t in itens if t["serie"] is None or ("serie" if t["serie"] else "filme") in tipos]
        self.passou, self.itens = max(0, len(itens) - MAX_ITENS), itens[:MAX_ITENS]
        for t in self.itens:
            if t["serie"] is None and len(tipos) == 1:
                t["serie"] = "serie" in tipos
        self.procurar, self.temporada, self.detalhes = procurar, temporada, detalhes
        self.estado, self.erro, self.mexeu, self.gravados, self.gravar_n = "parado", "", time.time(), 0, 0
        self.trava, self.fio = threading.Lock(), None

    def comecar(self):
        with self.trava:
            if self.estado != "parado":
                return
            self.estado, self.erro, era = "procurando", "", self.fio
            self.fio = threading.Thread(target=self._rodar, args=(era,), daemon=True)
            self.fio.start()

    def parar(self, erro=""):
        with self.trava:
            if self.estado == "procurando":
                self.estado, self.erro = "parado", erro

    def _rodar(self, era):
        if era:
            era.join()  # os três de antes do Parar terminam primeiro
        with ThreadPoolExecutor(max_workers=3) as ex:
            list(ex.map(self._um, [t for t in self.itens if "r" not in t]))
        with self.trava:
            if self.estado == "procurando" and all("r" in t for t in self.itens):
                self.estado = "pronto"

    def pedir(self, fn, *args):
        """Um pedido ao TMDB: quando ele pede um tempo, espera e tenta de novo (até seis vezes)."""
        for n in range(6):
            try:
                return fn(*args)
            except T.Espera:
                if n == 5:
                    raise
                for _ in range(self.ESPERA * 5):
                    if self.estado not in ("procurando", "gravando"):
                        raise
                    time.sleep(.2)

    def _um(self, t):
        if self.estado != "procurando":
            return
        try:
            t["r"] = self._achar(t)
        except T.ErroTMDB as e:
            self.parar(str(e))
        except Exception as e:  # noqa: BLE001 (um título torto não para os outros: vai para os que não achei)
            t["r"] = {"g": "nada", "ops": [], "torto": type(e).__name__}

    def _achar(self, t):
        for n, (nome, tipo) in enumerate(procuras(t)):
            certo, ops = escolher(t, self.pedir(self.procurar, nome, tipo), n == 0, self.fonte == "netflix")
            if ops:
                for o in ops:
                    o["solto"] = n > 0 and t["serie"] is None and o["tipo"] == "serie"
                r = {"g": "certo" if certo else "duvida", "ops": ops}
                if certo:
                    r.update(self.ver(t, certo))
                return r
        return {"g": "nada", "ops": []}

    def ver(self, t, o):
        """O que a lista ganha com esta escolha: {parou, muda}. Numa série, lê os episódios que já saíram."""
        ja, parou = na_lista(self.tem, o), (0, 0, True)
        if o["tipo"] == "serie":
            det = ja if ja and ja.get("temporadas") else self.pedir(self.detalhes, "serie", o["tmdb"])
            x = do_jeito(t, o)
            s = temporada_a_ler(x, det)
            if s:
                try:
                    t["nomes"] = {so_letras(nome): n for n, nome in self.pedir(self.temporada, o["tmdb"], s)}
                except T.NaoAchou:
                    pass
            parou = onde_parou(x, det, t.get("nomes"))
        return {"parou": list(parou), "muda": o_que_muda(ja, t, parou, self.quem)}

    def preparar(self, t, o, tem):
        """(o título do arquivo, os detalhes) para o por(): só pede ao TMDB o que não está na lista."""
        ja = na_lista(tem, o)
        if o["tipo"] == "serie":
            self.ver(t, o)
        pouco = ja and (ja["tipo"] == "filme" or ja.get("temporadas"))
        return do_jeito(t, o), {"tipo": o["tipo"], "tmdb": o["tmdb"], "nome": o["nome"], "so_o_nome": True} if pouco else self.pedir(self.detalhes, o["tipo"], o["tmdb"])

    def resumo(self):
        self.mexeu = time.time()
        rs = [t["r"] for t in self.itens if "r" in t]
        iguais = sum(1 for r in rs if r.get("muda") == "nada")
        conta = {g: sum(1 for r in rs if r["g"] == g) for g in GRUPOS}
        return {"id": self.id, "estado": self.estado, "erro": self.erro, "fonte": self.fonte, "quem": self.quem, "total": len(self.itens), "feitos": len(rs),
                "certo": conta["certo"] - iguais, "duvida": conta["duvida"], "nada": conta["nada"], "iguais": iguais, "fora": self.fora, "passou": self.passou,
                "gravados": self.gravados, "gravar": self.gravar_n}

    def pagina(self, grupo, de):
        """Uma página de um grupo, para a tela: [{k, nome, dia, eps, ops, parou, muda}]."""
        xs = [t for t in self.itens if "r" in t and t["r"]["g"] == grupo and t["r"].get("muda") != "nada"]
        return {"itens": [{"k": t["k"], "nome": t["nome"], "dia": t["dia"], "eps": sum(map(len, t["temps"].values())), "parou": t["r"].get("parou"), "muda": t["r"].get("muda"),
                           "ops": [{c: o[c] for c in ("tipo", "tmdb", "nome", "original", "ano", "capa")} for o in t["r"]["ops"]]} for t in xs[de:de + POR_PAGINA]],
                "total": len(xs)}

    def escolhidos(self, escolhas, certos=True):
        """[(título, opção)]: os certos, menos os que a pessoa desmarcou, e os duvidosos em que ela escolheu um. escolhas: {k: índice da opção
        ou -1}; certos=False: ela desmarcou todos, e as escolhas dizem quais voltaram."""
        out = []
        for t in self.itens:
            r = t.get("r")
            if not r or r.get("muda") == "nada":
                continue
            n = escolhas.get(str(t["k"]), 0 if r["g"] == "certo" and certos else -1)
            if isinstance(n, int) and not isinstance(n, bool) and 0 <= n < len(r["ops"]):
                out.append((t, r["ops"][n]))
        return out


def do_jeito(t, o):
    """«Mundos: O Começo» sem a palavra temporada, escolhido como a série Mundos: um episódio dela, e não a série inteira."""
    return dict(t, temps={0: {so_letras(t["nome"]): (t["nome"].split(": ", 1)[-1], t["dia"])}}) if o.get("solto") else t
