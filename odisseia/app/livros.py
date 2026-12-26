"""Os livros, pela Open Library (openlibrary.org, do Internet Archive): a busca pelo nome ou pelo ISBN (o número do código
de barras), os detalhes de uma obra e as capas. Só biblioteca padrão, sem conta nem chave. 0.50.0: também pelo Google Books
(a busca pelo nome, em português na frente; a chave é opcional) e pela BrasilAPI (o ISBN, pelas editoras do Brasil).

A Open Library pede que os apps se identifiquem no User-Agent e não passem de um pedido por segundo (a página dos
desenvolvedores dela): o app se identifica pelo nome e pelo repositório, e os pedidos saem um de cada vez, com um
intervalo. Uma obra é a OL<número>W: o número é o que o app guarda (ol). Nada aqui grava: o server.py guarda o que vier."""
import html
import http.client
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://openlibrary.org"
IMG = "https://covers.openlibrary.org"
UA = "OdisseIA (app do Home Assistant; https://github.com/diegozapella63/OdisseIA)"
CAMPOS = "key,title,author_name,first_publish_year,cover_i,number_of_pages_median,isbn,subject,editions,editions.title,editions.language"
TAMANHOS = ("ol_S", "ol_M", "ol_L")
MAX_IMG = 3 * 1024 * 1024
INTERVALO = 1.0  # segundos entre dois pedidos (o limite de quem não tem cadastro)
ISBN_RE = re.compile(r"^(?:\d{9}[\dXx]|\d{13})$")
GB_API = "https://www.googleapis.com/books/v1"
GB_IMG = "https://books.google.com/books/content"
BRASILAPI = "https://brasilapi.com.br/api"
GB_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,20}$")  # o id de um volume do Google Books
CAPA_RE = re.compile(r"^(?:\d{1,12}|gb-[A-Za-z0-9_-]{6,20}|isbn-\d{13})$")  # a capa de um livro: Open Library, Google Books ou pelo ISBN
_TRAVA = threading.Lock()
_ULTIMO = [0.0]


class ErroLivros(Exception):
    """Um erro para mostrar na tela, já em português."""


def isbn_de(texto):
    """O ISBN (10 ou 13 dígitos) de um texto que é só ele, com ou sem traços e espaços; "" se não é um."""
    t = re.sub(r"[\s-]", "", str(texto or ""))
    return t.upper() if ISBN_RE.match(t) else ""


def _digito13(doze):
    return str((10 - sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(doze)) % 10) % 10)


def isbn13(texto):
    """O ISBN-13 de um ISBN (o de 10 dígitos vira o de 13), se o dígito do fim confere; "" se não é um ISBN."""
    t = isbn_de(texto)
    if len(t) == 10:
        soma = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(t))
        if "X" in t[:9] or soma % 11:
            return ""
        return "978" + t[:9] + _digito13("978" + t[:9])
    return t if len(t) == 13 and t.isdigit() and _digito13(t[:12]) == t[12] else ""


def numero(chave):
    """O número de uma obra: «/works/OL45804W» → 45804 (0 se não é uma obra)."""
    m = re.search(r"OL(\d{1,12})W$", str(chave or ""))
    return int(m.group(1)) if m else 0


def _texto(v, n):
    if isinstance(v, dict):
        v = v.get("value")
    return " ".join(str(v or "").split())[:n]


def _nomes(v, n=6):
    out = []
    for x in v if isinstance(v, list) else []:
        t = " ".join(str(x or "").split())[:60]
        if t and t.lower() not in (y.lower() for y in out):
            out.append(t)
    return out[:n]


def do_doc(d):
    """Um resultado da busca como o app usa (ou None): o nome da edição em português quando a busca trouxe uma."""
    n = numero(d.get("key")) if isinstance(d, dict) else 0
    nome = _texto(d.get("title"), 160) if n else ""
    if not nome:
        return None
    eds = (d.get("editions") or {}).get("docs") if isinstance(d.get("editions"), dict) else None
    ed = next((e for e in eds if isinstance(e, dict) and "por" in (e.get("language") or []) and _texto(e.get("title"), 160)), None) if isinstance(eds, list) else None
    ano = d.get("first_publish_year")
    pag = d.get("number_of_pages_median")
    capa = d.get("cover_i")
    isbns = [str(x) for x in d.get("isbn") or [] if isbn_de(x)] if isinstance(d.get("isbn"), list) else []
    return {"tipo": "livro", "ol": n, "nome": _texto(ed["title"], 160) if ed else nome, "original": nome if ed and _texto(ed["title"], 160) != nome else "",
            "ano": ano if isinstance(ano, int) and not isinstance(ano, bool) and 0 < ano < 3000 else None,
            "capa": str(capa) if isinstance(capa, int) and not isinstance(capa, bool) and capa > 0 else "",
            "autores": _nomes(d.get("author_name"), 4), "paginas": pag if isinstance(pag, int) and not isinstance(pag, bool) and 0 < pag < 20000 else None,
            "generos": _nomes(d.get("subject"), 6), "isbn": next((x for x in isbns if len(x) == 13), isbns[0] if isbns else ""), "sinopse": "", "saiu": True}


class Livros:
    def __init__(self, api=API, img=IMG, timeout=12, intervalo=INTERVALO):
        self.api, self.img, self.timeout, self.intervalo = api.rstrip("/"), img.rstrip("/"), timeout, intervalo

    def _pedir(self, caminho, params=None):
        url = self.api + caminho + ("?" + urllib.parse.urlencode(params) if params else "")
        with _TRAVA:  # um pedido de cada vez, com o intervalo que a Open Library pede
            espera = _ULTIMO[0] + self.intervalo - time.time()
            if espera > 0:
                time.sleep(min(espera, self.intervalo))
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return json.loads(r.read(4 * 1024 * 1024).decode("utf-8", "replace"))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    raise ErroLivros("A Open Library não tem esse livro.") from None
                if e.code in (403, 429):
                    raise ErroLivros("A Open Library pediu para esperar um pouco: tente de novo daqui a um minuto.") from None
                raise ErroLivros(f"A Open Library respondeu com erro ({e.code}).") from None
            except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
                raise ErroLivros("Sem resposta da Open Library: confira a internet.") from None
            finally:
                _ULTIMO[0] = time.time()

    def buscar(self, q, limite=20):
        """Os livros com esse nome (ou autor), ou o livro desse ISBN."""
        q = " ".join(str(q or "").split())[:120]
        if not q:
            return []
        isbn = isbn_de(q)
        d = self._pedir("/search.json", {"q": "isbn:" + isbn if isbn else q, "fields": CAMPOS, "limit": limite, "lang": "pt"})
        out, vistos = [], set()
        for x in d.get("docs") if isinstance(d, dict) and isinstance(d.get("docs"), list) else []:
            r = do_doc(x)
            if r and r["ol"] not in vistos:
                vistos.add(r["ol"])
                out.append(r)
        return out

    def detalhes(self, n):
        """Os detalhes de uma obra pelo número: o que a busca diz dela e a sinopse da página da obra."""
        if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
            raise ErroLivros("Esse livro não veio da Open Library.")
        d = self._pedir("/search.json", {"q": f"key:/works/OL{n}W", "fields": CAMPOS, "limit": 1, "lang": "pt"})
        docs = d.get("docs") if isinstance(d, dict) and isinstance(d.get("docs"), list) else []
        r = next((x for x in (do_doc(y) for y in docs) if x and x["ol"] == n), None)
        if not r:
            raise ErroLivros("A Open Library não tem esse livro.")
        try:
            obra = self._pedir(f"/works/OL{n}W.json")
            r["sinopse"] = _texto(obra.get("description"), 1200) if isinstance(obra, dict) else ""
        except ErroLivros:
            pass  # sem a sinopse, o resto vale
        r["link"] = f"https://openlibrary.org/works/OL{n}W"
        return r

    def imagem(self, capa, tamanho="ol_M"):
        """Os bytes da capa (JPEG), ou None. A capa é o número da Open Library ou, 0.50.0, isbn-<ISBN-13> (a do ISBN)."""
        capa = str(capa or "")
        if tamanho not in TAMANHOS or not re.match(r"^(?:\d{1,12}|isbn-\d{13})$", capa):
            return None
        return _jpeg(f"{self.img}/b/{'isbn/' + capa[5:] if capa.startswith('isbn-') else 'id/' + capa}-{tamanho[3:]}.jpg?default=false", self.timeout)


# ---------------------------------------------------------------- 0.50.0: o Google Books e a BrasilAPI

def _sem_html(v, n):
    return _texto(html.unescape(re.sub(r"<[^>]+>", " ", str(v or ""))), n)


def _ano(v):
    m = re.match(r"^(\d{4})", str(v or ""))
    return int(m.group(1)) if m and 0 < int(m.group(1)) < 3000 else None


def _paginas(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and 0 < v < 20000 else None


def do_volume(it):
    """Um volume do Google Books como o app usa (ou None)."""
    v = it.get("volumeInfo") if isinstance(it, dict) and isinstance(it.get("volumeInfo"), dict) else {}
    vid = str(it.get("id") or "") if isinstance(it, dict) else ""
    nome = _texto(v.get("title"), 160)
    if not GB_ID_RE.match(vid) or not nome:
        return None
    ids = {x.get("type"): x.get("identifier") for x in v.get("industryIdentifiers") or [] if isinstance(x, dict)} if isinstance(v.get("industryIdentifiers"), list) else {}
    capas = v.get("imageLinks") if isinstance(v.get("imageLinks"), dict) else {}
    cats = [str(c).split(" / ")[0] for c in v.get("categories")] if isinstance(v.get("categories"), list) else []
    link = str(v.get("canonicalVolumeLink") or "")
    return {"tipo": "livro", "gb": vid, "nome": nome, "original": "", "ano": _ano(v.get("publishedDate")),
            "capa": "gb-" + vid if capas.get("thumbnail") or capas.get("smallThumbnail") else "", "autores": _nomes(v.get("authors"), 4),
            "paginas": _paginas(v.get("pageCount")), "generos": _nomes(cats, 6), "isbn": isbn13(ids.get("ISBN_13")) or isbn13(ids.get("ISBN_10")),
            "editora": _texto(v.get("publisher"), 80), "sinopse": _sem_html(v.get("description"), 1200), "idioma": _texto(v.get("language"), 8),
            "link": link[:300] if link.startswith("https://") else "https://books.google.com/books?id=" + vid, "saiu": True}


def do_isbn(d, isbn):
    """O livro que a BrasilAPI achou pelo ISBN como o app usa (ou None). A capa é a do ISBN (Open Library ou Google Books)."""
    nome = _texto(d.get("title"), 160) if isinstance(d, dict) else ""
    if not nome:
        return None
    return {"tipo": "livro", "isbn": isbn, "nome": nome, "original": "", "ano": _ano(d.get("year")), "capa": "isbn-" + isbn,
            "autores": _nomes(d.get("authors"), 4), "paginas": _paginas(d.get("page_count")), "generos": _nomes(d.get("subjects"), 6),
            "editora": _texto(d.get("publisher"), 80), "sinopse": _texto(d.get("synopsis"), 1200), "link": "", "saiu": True}


def _jpeg(url, timeout):
    """Os bytes de uma capa JPEG, ou None (a imagem de «sem capa» do Google é PNG: fica de fora)."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
            dado = r.read(MAX_IMG + 1)
            if r.length:  # 0.87.5: chegou pela metade (com um limite, o read não reclama)
                return None
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
        return None
    return dado if 100 < len(dado) <= MAX_IMG and dado[:2] == b"\xff\xd8" else None


class GoogleBooks:
    """A busca pelo nome (em português na frente), os detalhes de um volume e as capas. A chave da casa é opcional: sem
    ela vale a cota sem chave, dividida com todo mundo (e que acaba cedo)."""

    def __init__(self, chave="", api=GB_API, img=GB_IMG, timeout=12):
        self.chave, self.api, self.img, self.timeout = chave, api.rstrip("/"), img.rstrip("/"), timeout

    def _pedir(self, caminho, params):
        cab = {"User-Agent": UA, "Accept": "application/json"}
        if self.chave:
            cab["X-Goog-Api-Key"] = self.chave  # no cabeçalho, não no endereço
        try:
            req = urllib.request.Request(self.api + caminho + "?" + urllib.parse.urlencode(params), headers=cab)
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read(4 * 1024 * 1024).decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise ErroLivros("O Google Books não tem esse livro.") from None
            if e.code == 429:
                raise ErroLivros("A cota do Google Books acabou por hoje" + (
                    "." if self.chave else ": sem a chave, ela é dividida com todo mundo. Ponha uma chave grátis em Configurações › Integrações.")) from None
            if e.code in (400, 401, 403) and self.chave:
                raise ErroLivros("O Google Books recusou a chave: confira em Configurações › Integrações.") from None
            raise ErroLivros(f"O Google Books respondeu com erro ({e.code}).") from None
        except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
            raise ErroLivros("Sem resposta do Google Books: confira a internet.") from None

    def buscar(self, q, limite=20):
        """Os livros com esse nome (ou autor): primeiro os em português; poucos, os de outras línguas depois. Ou o do ISBN."""
        q = " ".join(str(q or "").split())[:120]
        if not q:
            return []
        isbn = isbn13(q)
        base = {"q": "isbn:" + isbn if isbn else q, "printType": "books", "maxResults": limite, "country": "BR"}
        out, vistos = [], set()
        for extra in [{}] if isbn else [{"langRestrict": "pt"}, {}]:
            d = self._pedir("/volumes", dict(base, **extra))
            for it in d.get("items") if isinstance(d, dict) and isinstance(d.get("items"), list) else []:
                r = do_volume(it)
                if r and r["gb"] not in vistos:
                    vistos.add(r["gb"])
                    out.append(r)
            if len(out) >= 5:
                break
        return out[:limite]

    def detalhes(self, vid):
        if not GB_ID_RE.match(str(vid or "")):
            raise ErroLivros("Esse livro não veio do Google Books.")
        r = do_volume(self._pedir("/volumes/" + vid, {"country": "BR"}))
        if not r:
            raise ErroLivros("O Google Books não tem esse livro.")
        return r

    def testar(self):
        self._pedir("/volumes", {"q": "livro", "maxResults": 1})

    def imagem(self, vid):
        return _jpeg(f"{self.img}?id={vid}&printsec=frontcover&img=1&zoom=1", self.timeout) if GB_ID_RE.match(str(vid or "")) else None

    def imagem_isbn(self, isbn):
        return _jpeg(f"{self.img}?vid=ISBN{isbn}&printsec=frontcover&img=1&zoom=1", self.timeout) if isbn13(isbn) == isbn else None


class BrasilAPI:
    """O livro de um ISBN pela BrasilAPI (brasilapi.com.br: a CBL e o Mercado Editorial, que conhecem as editoras do Brasil)."""

    def __init__(self, api=BRASILAPI, timeout=12):
        self.api, self.timeout = api.rstrip("/"), timeout

    def isbn(self, isbn):
        """O livro desse ISBN-13, ou None (a BrasilAPI não conhece)."""
        try:
            req = urllib.request.Request(f"{self.api}/isbn/v1/{isbn}", headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                d = json.loads(r.read(1024 * 1024).decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            raise ErroLivros(f"A BrasilAPI respondeu com erro ({e.code}).") from None
        except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
            raise ErroLivros("Sem resposta da BrasilAPI: confira a internet.") from None
        return do_isbn(d, isbn)
