"""0.88.0 (a ideia OD-N03, aprovada pelo dono em 26/12): os streamings que a casa assina.

O GerencIA diz os nomes das assinaturas de agora (share/gerencia/integracao.json e a rota /api/integracao/assinaturas: só os
nomes, nunca valor, data, cartão ou quem paga), e daqui sai qual streaming é cada uma. O que a pessoa marca ou desmarca nas
Opções manda sobre o que veio de lá: os ajustes guardam a decisão dela (`servicos`) e, à parte, a última leitura
(`servicos_gerencia`), e uma assinatura nova entra marcada sozinha. Só biblioteca padrão; quem grava é o server.py."""
import http.client
import json
import re
import unicodedata
import urllib.request

# os do Brasil que a JustWatch conhece por assinatura, com o nome da tela e o que os denuncia no nome de uma assinatura
SERVICOS = (
    ("Netflix", r"\bnetflix\b"), ("Prime Video", r"\bprime video\b|\bamazon prime\b"), ("Disney+", r"\bdisney"), ("HBO Max", r"\bhbo\b"),
    ("Globoplay", r"\bglobo ?play\b"), ("Apple TV+", r"\bapple ?tv\b|\bapple one\b"), ("Paramount+", r"\bparamount"),
    ("Crunchyroll", r"\bcrunchy ?roll\b"), ("Telecine", r"\btelecine\b"), ("MUBI", r"\bmubi\b"), ("Looke", r"\blooke\b"),
    ("Claro tv+", r"\bclaro ?(?:tv|video)\b"),
)
CONHECIDOS = tuple(n for n, _ in SERVICOS)
# o mesmo serviço com outro nome na JustWatch, só entre as assinaturas («Apple TV» para alugar é a loja, e não o Apple TV+)
IGUAIS = {"max": "HBO Max", "apple tv": "Apple TV+", "claro video": "Claro tv+", "netflix kids": "Netflix", "paramount plus premium": "Paramount+", "telecine play": "Telecine"}
# o que sobra do nome depois delas: «Max anual» e «Plano Max» são a HBO Max; «Claude Max» não é
GENERICAS = {"a", "anual", "anuncios", "assinatura", "basico", "casa", "com", "da", "de", "do", "familia", "mensal", "o", "padrao", "plano", "platinum",
             "premium", "sem", "standard", "streaming", "tv", "ultimate"}
SOZINHOS = {"max": "HBO Max", "prime": "Prime Video"}
MAX_SERVICOS = 60


def palavras(n):
    """Minúsculas, sem acento, só letras e números; o + vira plus («Disney+» e «Disney Plus» ficam iguais)."""
    s = unicodedata.normalize("NFKD", str(n or "").lower().replace("+", " plus "))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).split())


def nome_servico(n):
    return IGUAIS.get(palavras(n), n)


def de_assinaturas(nomes, outros=()):
    """Os serviços que essas assinaturas pagam: os conhecidos, pelo que os denuncia, e os outros (os dos títulos da casa), pelo nome
    inteiro. «Combo Disney+ e HBO Max» são dois."""
    achou = []
    for n in nomes:
        p = palavras(n)
        achou += [s for s, r in SERVICOS if re.search(r, p)]
        resto = " ".join(x for x in p.split() if x not in GENERICAS)
        if resto in SOZINHOS:
            achou.append(SOZINHOS[resto])
        achou += [s for s in outros if len(palavras(s)) > 3 and f" {palavras(s)} " in f" {p} "]
    achou = set(achou)
    return [s for s in dict.fromkeys(list(CONHECIDOS) + sorted(outros)) if s in achou]


def limpar_decisoes(v):
    """{serviço: true (a pessoa marcou) ou false (desmarcou)}, só o que ela tocou."""
    out = {}
    for n, on in (v.items() if isinstance(v, dict) else ()):
        n = nome_servico(" ".join(str(n).split())[:60])
        if n and isinstance(on, bool):
            out[n] = on
    return dict(list(out.items())[:MAX_SERVICOS])


def limpar_nomes(v):
    nomes = [nome_servico(" ".join(x.split())[:60]) for x in (v if isinstance(v, list) else []) if isinstance(x, str) and x.strip()]
    return list(dict.fromkeys(nomes))[:MAX_SERVICOS]


def da_casa(ajustes):
    """Os marcados: o que a pessoa decidiu e, no que ela não tocou, o que o GerencIA diz."""
    decididos, gerencia = ajustes.get("servicos") or {}, ajustes.get("servicos_gerencia") or []
    return [n for n in dict.fromkeys(list(CONHECIDOS) + list(gerencia) + list(decididos)) if decididos.get(n, n in gerencia)]


def todos(ajustes, titulos):
    """Os botões das Opções: os conhecidos do Brasil e, em ordem alfabética, os outros dos títulos da casa, do GerencIA e das decisões."""
    outros = {n for t in titulos for k in ("assinatura", "gratis") for n in (t.get("onde") or {}).get(k) or []}
    outros |= set(ajustes.get("servicos_gerencia") or []) | {n for n, on in (ajustes.get("servicos") or {}).items() if on}
    return (list(CONHECIDOS) + sorted(outros - set(CONHECIDOS), key=palavras))[:MAX_SERVICOS]


def conexao(arq):
    """O integracao.json do GerencIA, ou None: sem ele, sem a chave ou de uma versão que não diz as assinaturas (antes da 1.203.0)."""
    try:
        with open(arq, encoding="utf-8") as f:
            c = json.load(f)
    except (OSError, ValueError):
        return None
    certo = isinstance(c, dict) and c.get("chave") and str(c.get("assinaturas") or "").startswith("/api/integracao/") and (c.get("url") or c.get("ip_url"))
    return c if certo else None


def ler_assinaturas(c, timeout=10):
    """Os nomes das assinaturas de agora no GerencIA. Fechado, desligado ou com outra resposta, o erro (quem chama fica com a última)."""
    erro = OSError("sem endereço")
    for base in [x for x in (c.get("url"), c.get("ip_url")) if x]:
        req = urllib.request.Request(str(base).rstrip("/") + str(c["assinaturas"]), headers={"Authorization": f"Bearer {c['chave']}", "X-App": "OdisseIA"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read(1_000_000))
            nomes = d.get("assinaturas") if isinstance(d, dict) else None
            if not isinstance(nomes, list):
                raise ValueError("resposta sem as assinaturas")
            return [n for n in nomes if isinstance(n, str)]
        except (OSError, ValueError, http.client.HTTPException) as e:  # tenta o outro endereço
            erro = e
    raise erro
