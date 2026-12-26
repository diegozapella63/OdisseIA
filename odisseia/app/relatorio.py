"""Os Gráficos e o Relatório da jornada (0.49.0; antes «Relatório do OdisseIA»; o dono: "No odisseia tem que ter daí aba de gráficos e de relatório"): a
mesma conta para a tela Gráficos, a tela Relatório, o PDF (o Baixar PDF: o app do Home Assistant no Android não imprime) e a
ferramenta graficos do CorrerIA. Só os títulos à vista (os tipos ligados e, sem o Guardar o que foi concluído, nada do que
foi concluído). O PDF é o do pdf.py, o mesmo dos outros apps em Python (tools/iguais.py)."""
import math
import re
from datetime import date, datetime, timedelta
from itertools import groupby

import pdf
import regras as R

# o período: um título entra pela data dele, a de quando foi concluído (visto) ou, no Quero ver, a de quando entrou na lista
# 0.75.0 (o dono: "filtros por data também precisam de um Outro"): as opções do Período da família, na ordem de todos os apps, e
# o Outro, com as duas datas escolhidas (de e ate)
PERIODOS = {"mes": "Este mês", "mes-passado": "Mês passado", "90d": "Últimos 3 meses", "ano": "Este ano", "12m": "Último ano",
            "tudo": "Tudo", "outro": "Outro"}
DATAS = "Diga o começo e o fim do período em de e ate (AAAA-MM-DD); sem o ate, vale até hoje."
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_LONGOS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
TOP = 10  # as linhas de um gráfico (os gêneros, as plataformas)
TIPO_IC = {"serie": "tv", "filme": "film", "jogo": "gamepad", "livro": "book-open"}
NOMES = {"serie": "Séries", "filme": "Filmes", "jogo": "Jogos", "livro": "Livros"}
# 0.50.0 (o dono: "Criar cards separados dos gêneros…", "Mesma coisa do plataforma", "Separar quem vê mais bonito"): um
# cartão de cada tipo
DOS = {"serie": "das séries", "filme": "dos filmes", "jogo": "dos jogos", "livro": "dos livros"}
ONDE_TIT = {"serie": "Onde assisto as séries", "filme": "Onde assisto os filmes", "jogo": "Plataformas dos jogos"}
QUEM_TIT = {"serie": "Quem vê mais séries", "filme": "Quem vê mais filmes", "jogo": "Quem joga mais", "livro": "Quem lê mais"}
QUEM_UM = {"serie": "Quem vê as séries", "filme": "Quem vê os filmes", "jogo": "Quem joga", "livro": "Quem lê"}
COR_PESSOA = ["azul", "rosa", "verde", "laranja", "lilas", "turquesa", "ouro", "coral", "menta", "indigo", "vermelho"]  # pela ordem da casa
UNIDADE = {"serie": ["série", "séries"], "filme": ["filme", "filmes"], "jogo": ["jogo", "jogos"], "livro": ["livro", "livros"]}
ORDEM = list(R.TIPOS)  # a ordem dos tipos da tela (0.74.0: filmes, séries, jogos e livros, a mesma em todas)
# a cor de cada categoria no PDF: a da paleta da família que se lê no branco (o ink do PALETA do app.js)
CORES = {"vermelho": "#C42A1F", "coral": "#B23909", "laranja": "#A34A07", "ouro": "#8A6100", "verde": "#3F7A17", "menta": "#0E7A57",
         "turquesa": "#0B7285", "azul": "#0B67A8", "indigo": "#3D4BC2", "lilas": "#6D3FD6", "rosa": "#BE185D", "grafite": "#4E5560"}


def data_iso(v):
    """A data escrita AAAA-MM-DD, ou None."""
    try:
        return date.fromisoformat(v) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(v or "")) else None
    except ValueError:
        return None


def limites(periodo, hoje, de="", ate=""):
    """O primeiro e o último dia do período (AAAA-MM-DD). None: sem começo (o Tudo) ou até hoje. No Outro (0.75.0), as duas
    datas escolhidas: sem o ate, ou com um depois de hoje, até hoje."""
    if periodo == "mes":
        return hoje.replace(day=1).isoformat(), None
    if periodo == "mes-passado":
        fim = hoje.replace(day=1) - timedelta(days=1)
        return fim.replace(day=1).isoformat(), fim.isoformat()
    if periodo == "90d":
        return (hoje - timedelta(days=89)).isoformat(), None
    if periodo == "ano":
        return date(hoje.year, 1, 1).isoformat(), None
    if periodo == "12m":
        a, m = divmod(hoje.year * 12 + hoje.month - 1 - 11, 12)
        return date(a, m + 1, 1).isoformat(), None
    if periodo == "outro":
        ini, fim = data_iso(de), data_iso(ate) if ate else hoje
        if not ini or not fim:
            raise ValueError(DATAS)
        fim = min(fim, hoje)
        if ini > fim:
            raise ValueError("O começo do período (de) precisa ser antes do fim (ate) e até hoje.")
        return ini.isoformat(), fim.isoformat()
    return None, None


def datas_texto(de, ate, hoje):
    """0.75.0: o Outro pelo nome das datas, como na tela (o datasTexto do app.js): «1 a 15 de dez», «23 dez a 5 jan»; um dia só,
    «15 de dez»; com o ano quando não é o de agora."""
    a, b = date.fromisoformat(de), date.fromisoformat(ate)
    ano = lambda x, antes: "" if x.year == hoje.year else f"{antes}{x.year}"  # noqa: E731
    if (a.year, a.month) == (b.year, b.month):
        return f"{a.day}{'' if a == b else f' a {b.day}'} de {MESES[b.month - 1]}{ano(b, ' de ')}"
    return " a ".join(f"{x.day} {MESES[x.month - 1]}{ano(x, ' ')}" for x in (a, b))


def data_de(t):
    """A data do título para o período: a de quando foi concluído; no Quero ver (ou sem ela), a de quando entrou."""
    return (t.get("visto_em") if t["situacao"] == "visto" else "") or str(t.get("criado") or "")[:10]


def plural(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def parte(v, t):
    """A parte do total como na tela: 37%, 4,5%."""
    p = (v / t * 100) if t > 0 else 0
    if p >= 10 or p == 0:
        return f"{round(p)}%"
    return f"{p:.1f}".rstrip("0").rstrip(".").replace(".", ",") + "%"


def _br(iso):
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if iso and len(iso) >= 10 else ""


def _contar(pares):
    """[(nome, extra)] → as linhas do mais comum para o menos (no empate, pelo nome), cada uma {nome, n}."""
    c = {}
    for nome in pares:
        c[nome] = c.get(nome, 0) + 1
    return [{"nome": k, "n": v} for k, v in sorted(c.items(), key=lambda kv: (-kv[1], R.sem_acento(kv[0])))]


def _meses(ini, ate):
    """Os meses dos gráficos de um mês a mês: os do período, até 12 (Tudo: os 12 últimos). ate: o último dia (uma data)."""
    fim = ate.year * 12 + ate.month - 1
    primeiro = fim - 11 if not ini else max(fim - 11, int(ini[:4]) * 12 + int(ini[5:7]) - 1)
    return [f"{k // 12:04d}-{k % 12 + 1:02d}" for k in range(primeiro, fim + 1)]


# 0.53.0 (o estudo dos gráficos dos apps; o dono: «gráficos que realmente importam, que tragam coisas boas ou ruins»): os
# Gráficos dizem o que pede atenção, cada um com a frase do bom ou do ruim: a fila cresce ou diminui, o que está parado, há
# quanto tempo a lista Quero espera e o aviso dos jogos sem plataforma. As plataformas e as categorias ficam só
# no Relatório da jornada (o rel de cada gráfico; 0.78.0: os gêneros, nos dois). O andamento de cada dia vem do log do server.py (/data/andamento.json)
PARADO = 30  # sem andar há 30 dias: parado
VELHO = 183  # na lista há mais de 6 meses
FAIXAS = [(30, "Até 1 mês"), (91, "1 a 3 meses"), (183, "3 a 6 meses"), (365, "6 meses a 1 ano"), (None, "Mais de 1 ano")]
SO_RELATORIO = ("plataformas_", "categorias")
FILA = "Entraram e concluídos"
MAX_PARADOS = 8  # as linhas do cartão (a frase conta todos)


def _dias(iso, hoje):
    try:
        return max(0, (hoje - date.fromisoformat(str(iso)[:10])).days)
    except ValueError:
        return 0


def tempo_txt(n):
    """45 → «45 dias»; 75 → «2 meses»; 400 → «1 ano»."""
    if n < 60:
        return plural(n, "dia", "dias")
    if n < 365:
        return f"{n // 30} meses"
    return plural(n // 365, "ano", "anos")


def _log_dias(prog):
    dias = (prog or {}).get("dias")
    return {k: v for k, v in dias.items() if isinstance(v, dict)} if isinstance(dias, dict) else {}


def ultimo_avanco(prog):
    """O log do andamento ({dias: {AAAA-MM-DD: {ep: {id: n}, pg: {id: n}}}}) → {id: o último dia em que andou}."""
    out = {}
    for dia, v in sorted(_log_dias(prog).items()):
        for k in ("ep", "pg"):
            out.update(dict.fromkeys(v.get(k) if isinstance(v.get(k), dict) else {}, dia))
    return out


def _cabe(dia, corta):
    """0.75.0: o dia está no período do Outro? (corta: as duas datas; None: nos outros períodos, os meses contam inteiros)"""
    return not corta or corta[0] <= dia <= corta[1]


def cortados(corta, hoje):
    """0.75.0: os meses que as datas do Outro não pegam inteiros (AAAA-MM)."""
    if not corta:
        return set()
    de, ate = (date.fromisoformat(x) for x in corta)
    return ({corta[0][:7]} if de.day > 1 else set()) | ({corta[1][:7]} if ate != hoje and (ate + timedelta(days=1)).day > 1 else set())


def paginas_por_mes(livros, prog, meses, corta=None, hoje=None):
    """{AAAA-MM: as páginas lidas no mês}, pelo paginas_mes de cada livro; o mês que as datas do Outro cortam, só com os dias
    delas (o log do andamento)."""
    out = {m: sum((t.get("paginas_mes") or {}).get(m, 0) for t in livros) for m in meses}
    ids, corte = {t["id"] for t in livros}, cortados(corta, hoje) & set(meses)
    out.update(dict.fromkeys(corte, 0))
    for dia, v in _log_dias(prog).items() if corte else ():
        if dia[:7] in corte and _cabe(dia, corta):
            pg = v.get("pg") if isinstance(v.get("pg"), dict) else {}
            out[dia[:7]] += sum(n for i, n in pg.items() if i in ids and isinstance(n, int) and not isinstance(n, bool))
    return out


def episodios_por_mes(prog, corta=None):
    """{AAAA-MM: os episódios vistos no mês}, pelo log do andamento."""
    out = {}
    for dia, v in _log_dias(prog).items():
        if not _cabe(dia, corta):
            continue
        ep = v.get("ep") if isinstance(v.get("ep"), dict) else {}
        out[dia[:7]] = out.get(dia[:7], 0) + sum(n for n in ep.values() if isinstance(n, int) and not isinstance(n, bool))
    return out


AINDA_FILA = "O gráfico aparece quando um título entrar na lista ou for concluído."
NADA_NO_PERIODO = "Nada nesse período."  # 0.75.0: num período que já acabou, não há o que esperar


def ainda(k, icone, titulo, texto):
    """0.58.0: o gráfico ainda sem dados, com a frase de quando aparece no lugar do desenho."""
    return {"k": k, "icone": icone, "titulo": titulo, "vazio": texto, "linhas": [], "total": 0, "sinal": "neutro"}


def mes_a_mes(k, icone, titulo, por_mes, meses, unidade, ainda_txt, abertos):
    """0.58.0: as colunas de um mês a mês (os episódios, as páginas) com o sinal de subir ou cair: o último mês fechado
    contra o de antes (subiu: bom; caiu: ruim). Sem nada no período, a frase de quando aparece. abertos (0.75.0): os meses que
    ainda não fecharam (o de agora) ou que as datas do Outro cortam: ficam fora da comparação."""
    cols = [{"mes": m, "rotulo": MESES[int(m[5:7]) - 1], "ano": m[:4], "n": por_mes.get(m, 0)} for m in meses]
    if not any(c["n"] for c in cols):
        return ainda(k, icone, titulo, ainda_txt)
    g = {"k": k, "icone": icone, "titulo": titulo, "total": sum(c["n"] for c in cols), "colunas": cols, "sinal": "neutro"}
    fechados = [c for c in cols if c["mes"] not in abertos]
    if len(fechados) >= 2:
        a, b = fechados[-1], fechados[-2]
        dif = a["n"] - b["n"]
        nome = f"{MESES_LONGOS[int(a['mes'][5:7]) - 1]}"
        g["frase"] = f"Em {nome}, {plural(a['n'], *unidade)}: " + (
            f"{dif} a mais que no mês antes." if dif > 0 else f"{-dif} a menos que no mês antes." if dif < 0 else "o mesmo do mês antes.")
        g["sinal"] = "bom" if dif > 0 else "ruim" if dif < 0 else "neutro"
    return g


def cores_pessoas(pessoas):
    """0.74.0: {id: a cor}: a da pessoa na CronologIA (a mesma da bolinha dela na lista) ou, sem ela, a da ordem da casa entre
    as que ninguém de lá tem (a conta do corPessoa do app.js)."""
    usadas = {p["cor"] for p in pessoas if p.get("cor") in CORES}
    livres = [c for c in COR_PESSOA if c not in usadas] or COR_PESSOA
    sem = [p["id"] for p in pessoas if p.get("cor") not in CORES]
    return {p["id"]: p["cor"] if p.get("cor") in CORES else livres[sem.index(p["id"]) % len(livres)] for p in pessoas}


def fila(base, meses, corta=None, vazio=AINDA_FILA):
    """Entraram e concluídos (até a 0.73, Fila × concluídos): de cada mês, quantos entraram na lista e quantos foram
    concluídos. O que entrou já concluído (no mesmo dia) não passou pela fila. A frase: a fila cresceu (ruim), diminuiu (bom)
    ou ficou igual."""
    ent, sai = dict.fromkeys(meses, 0), dict.fromkeys(meses, 0)
    for t in base:
        c = str(t.get("criado") or "")[:10]
        v = str(t.get("visto_em") or "") if t["situacao"] == "visto" else ""
        if t["situacao"] == "visto" and (not v or v == c):  # 0.90.0: sem o dia (a lista colada no Importar o que já vi) também não passou
            continue
        if c[:7] in ent and _cabe(c, corta):
            ent[c[:7]] += 1
        if v[:7] in sai and _cabe(v, corta):
            sai[v[:7]] += 1
    e, s = sum(ent.values()), sum(sai.values())
    if not e and not s:  # 0.58.0: sem nada no período, a frase de quando aparece (antes, o gráfico sumia)
        return ainda("fila", "calendar-days", FILA, vazio)
    dif = e - s
    frase = f"{plural(e, 'entrou', 'entraram')} e {plural(s, 'foi concluído', 'foram concluídos')}: " + (
        f"a fila cresceu {dif}." if dif > 0 else f"a fila diminuiu {-dif}." if dif < 0 else "a fila ficou do mesmo tamanho.")
    return {"k": "fila", "icone": "calendar-days", "titulo": FILA, "total": s, "entraram": e, "dupla": True,
            "frase": frase, "sinal": "ruim" if dif > 0 else "bom" if dif < 0 else "neutro",
            "colunas": [{"mes": m, "rotulo": MESES[int(m[5:7]) - 1], "ano": m[:4], "n": sai[m], "entrou": ent[m]} for m in meses]}


def parados(base, prog, hoje):
    """As séries e os livros em andamento sem andar há PARADO dias ou mais, o mais parado primeiro; e quantos estão em
    andamento. O último avanço é o do log do andamento; antes dele, a última mudança do título (ou quando entrou)."""
    ult = ultimo_avanco(prog)
    andando = [t for t in base if R.em_andamento(t) or R.lendo(t)]
    xs = []
    for t in andando:
        n = _dias(ult.get(t["id"]) or str(t.get("atualizado") or t.get("criado") or "")[:10], hoje)
        if n >= PARADO:
            xs.append({"id": t["id"], "nome": t["nome"], "tipo": t["tipo"], "icone": TIPO_IC[t["tipo"]], "dias": n, "ha": tempo_txt(n),
                       "onde": R.ep_txt(t["temp"], t["ep"]) if t["tipo"] == "serie" else f"p. {t['pagina']}"})
    xs.sort(key=lambda x: (-x["dias"], R.sem_acento(x["nome"])))
    return xs, len(andando)


def parado(base, prog, hoje):
    """O que está parado: a frase (ruim se algum não anda há mais de um mês) e os mais parados."""
    xs, a = parados(base, prog, hoje)
    if not a:
        return None
    n = len(xs)
    if not n:
        frase = "O que está em andamento andou no último mês." if a == 1 else f"Os {a} em andamento andaram no último mês."
    else:
        quem = ("O que está em andamento não anda" if a == 1 else f"Os {a} em andamento não andam" if n == a
                else f"{n} de {a} em andamento não {'anda' if n == 1 else 'andam'}")
        frase = quem + " há mais de um mês: continue ou largue."
    return {"k": "parado", "icone": "clock", "titulo": "O que está parado", "total": a, "n": n, "parados": xs[:MAX_PARADOS],
            "frase": frase, "sinal": "ruim" if n else "bom"}


def idade(base, hoje, um=""):
    """Há quanto tempo a lista Quero espera: o que está em Quero (sem o que está em andamento e o que ainda não saiu), por
    faixa desde que entrou. A frase: metade ou mais há mais de 6 meses (ruim); até um quarto (bom)."""
    hj = hoje.isoformat()
    xs = [t for t in base if t["situacao"] == "quero" and not R.em_andamento(t) and not R.lendo(t) and not str(t.get("data") or "") > hj]
    if not xs:
        return None
    cont, velhos = [0] * len(FAIXAS), 0
    for t in xs:
        n = _dias(t.get("criado"), hoje)
        velhos += n > VELHO
        cont[next(i for i, (lim, _r) in enumerate(FAIXAS) if lim is None or n <= lim)] += 1
    total = len(xs)
    esperam = f"{velhos} de {total} {'espera' if velhos == 1 else 'esperam'} há mais de 6 meses"
    if velhos * 2 >= total:
        frase, sinal = esperam + ": veja se ainda interessam.", "ruim"
    elif velhos * 4 <= total:
        frase, sinal = ("Nenhum espera há mais de 6 meses." if not velhos else f"Só {esperam}."), "bom"
    else:
        frase, sinal = esperam + ".", "neutro"
    return {"k": "idade", "icone": "hourglass", "titulo": "Há quanto tempo esperam",
            "total": total, "velhos": velhos, "frase": frase, "sinal": sinal,
            "linhas": [dict({"nome": rot, "n": cont[i]}, **({"cor": "laranja"} if lim is None or lim > VELHO else {}))
                       for i, (lim, rot) in enumerate(FAIXAS)]}


def dados(d, periodo="tudo", tipo="", pessoas=(), hoje=None, itens=False, agora=None, prog=None, de="", ate=""):
    """O que os Gráficos e o Relatório mostram. pessoas: [{id, nome}] da casa; itens: a lista dos títulos (o Mostrar itens);
    prog: o log do andamento (o O que está parado); de e ate: as datas do Outro."""
    hoje = hoje or date.today()
    periodo = periodo if periodo in PERIODOS else "tudo"
    lig = [k for k in ORDEM if k in R.tipos_ligados(d)]
    tipo = tipo if tipo in lig else ""
    guarda = R.guarda_concluidos(d)
    ini, fim = limites(periodo, hoje, de, ate)
    nome_per = datas_texto(ini, fim, hoje) if periodo == "outro" else PERIODOS[periodo]
    ts = [t for t in R.visiveis(d) if (not tipo or t["tipo"] == tipo) and (not ini or data_de(t) >= ini) and (not fim or data_de(t) <= fim)]
    um = tipo or (lig[0] if len(lig) == 1 else "")
    nome_sit = (lambda k: R.nome_sit(um, k)) if um else (lambda k: {"quero": "Quero", "visto": "Concluídos"}[k])
    quero = [t for t in ts if t["situacao"] == "quero"]
    vistos = [t for t in ts if t["situacao"] == "visto"]
    vendo = [t for t in ts if R.em_andamento(t)]
    lendo = [t for t in ts if R.lendo(t)]  # 0.50.0: os livros em Lendo também estão em andamento
    jogando = [t for t in ts if R.jogando(t)]  # 0.74.0: e os jogos em Jogando
    andam = len(vendo) + len(lendo) + len(jogando)
    meses = _meses(ini, date.fromisoformat(fim) if fim else hoje)
    corta = (ini, fim) if periodo == "outro" else None
    abertos = cortados(corta, hoje) | {hoje.isoformat()[:7]}
    acabou = bool(fim) and fim < hoje.isoformat()
    pags = paginas_por_mes([t for t in R.visiveis(d) if t["tipo"] == "livro"], prog, meses, corta, hoje) if tipo in ("", "livro") else {}
    # de cada número, o nome em cima e, embaixo, uma linha curta (quanto de cada tipo está no gráfico Por tipo)
    numeros = [{"k": "lista", "icone": "list", "nome": "Na lista", "valor": len(ts), "sub": "" if periodo == "tudo" else nome_per.lower()},
               {"k": "quero", "icone": "bookmark", "nome": nome_sit("quero"), "valor": len(quero),
                "sub": plural(andam, "em andamento", "em andamento") if andam else ""}]
    if guarda:  # sem guardar o que foi concluído, nada do que foi concluído aparece
        numeros.append({"k": "concluidos", "icone": "visto", "nome": "Concluídos" if not um else R.nome_sit(um, "visto"), "valor": len(vistos),
                        "sub": f"de {plural(len(ts), 'título', 'títulos')}", "de": len(ts), "parte": parte(len(vistos), len(ts))})
    if tipo == "livro":  # 0.50.0: num livro, o Lendo e as páginas lidas no período
        lidas = sum(pags.values())
        numeros.append({"k": "andamento", "icone": "book-open", "nome": "Lendo", "valor": len(lendo),
                        "sub": plural(lidas, "página lida", "páginas lidas") if lidas else ""})
    elif tipo == "jogo":
        numeros.append({"k": "andamento", "icone": "play", "nome": "Jogando", "valor": len(jogando), "sub": ""})
    elif set(lig) & {"serie", "livro", "jogo"} and tipo in ("", "serie"):
        falta = sum(R.faltam(t) or 0 for t in vendo)
        numeros.append({"k": "andamento", "icone": "play", "nome": "Em andamento", "valor": andam,
                        "sub": plural(falta, "episódio para ver", "episódios para ver") if falta else ""})
    graficos = []

    def grafico(k, icone, titulo, linhas, **extra):
        if linhas:
            graficos.append(dict({"k": k, "icone": icone, "titulo": titulo, "linhas": linhas, "total": len(ts)}, **extra))
    base = [t for t in R.visiveis(d) if not tipo or t["tipo"] == tipo]  # 0.53.0: os sinais de agora, sem o período
    for g in (fila(base, meses, corta, NADA_NO_PERIODO if acabou else AINDA_FILA) if guarda else None, parado(base, prog, hoje), idade(base, hoje, um)):
        if g:  # a fila precisa do que foi concluído: sem guardar, não aparece (o PADROES.md, «Opção desligada some de tudo»)
            graficos.append(g)
    if "serie" in lig and tipo in ("", "serie"):  # 0.58.0: os episódios vistos em cada mês (pelo log do andamento)
        graficos.append(mes_a_mes("episodios", "tv", "Episódios por mês", episodios_por_mes(prog, corta), meses, ("episódio", "episódios"),
                                  NADA_NO_PERIODO if acabou else "O gráfico aparece quando um episódio for marcado como visto.", abertos))
    if not tipo and len(lig) > 1:
        grafico("tipos", "layers", "Por tipo", [{"nome": NOMES[k], "n": n, "icone": TIPO_IC[k], "tipo": k}
                                               for k in lig for n in [sum(1 for t in ts if t["tipo"] == k)] if n])
    if any(pags.values()):  # 0.50.0: o quanto a página andou nos livros em Lendo, mês a mês; 0.58.0: com o sinal
        graficos.append(mes_a_mes("paginas", "book-open", "Páginas lidas por mês", pags, meses, ("página", "páginas"), "", abertos))
    por_tipo = {k: [t for t in ts if t["tipo"] == k] for k in lig if not tipo or k == tipo}
    for k, xs in por_tipo.items():  # os gêneros, um cartão de cada tipo (em português: o regras.generos_pt)
        grafico("generos_" + k, TIPO_IC[k], "Gêneros " + DOS[k], _contar(g for t in xs for g in dict.fromkeys(t.get("generos") or []))[:TOP], total=len(xs))
    for k, xs in por_tipo.items():  # onde a casa joga ou assiste (a escolhida na ficha; sem ela, a única que há), nunca onde saiu
        onde = [R.onde_vejo(t) for t in xs] if k != "livro" else []
        if any(onde):
            sem = sum(1 for o in onde if not o)
            grafico("plataformas_" + k, TIPO_IC[k], ONDE_TIT[k], _contar(o for o in onde if o)[:TOP]
                    + ([{"nome": "Sem plataforma" if k == "jogo" else "Sem serviço", "n": sem, "cor": ""}] if sem else []), total=len(xs))
    cats = {c["id"]: c for k in d["categorias"] for c in d["categorias"][k]}
    if cats:
        com = _contar(t["categoria"] for t in ts if t.get("categoria") in cats)
        linhas = sorted(({"nome": cats[x["nome"]]["nome"], "n": x["n"], "cor": cats[x["nome"]]["cor"]} for x in com), key=lambda l: (-l["n"], R.sem_acento(l["nome"])))
        sem = sum(1 for t in ts if t.get("categoria") not in cats)
        if linhas:
            grafico("categorias", "tag", "Categorias", linhas + ([{"nome": "Sem categoria", "n": sem, "cor": ""}] if sem else []))
    if d["ajustes"].get("quem") is not False and len(pessoas) > 1:  # quem vê mais, de cada tipo (o placar; uma pessoa só, sem placar)
        nomes = {p["id"]: p["nome"].split(" ")[0] for p in pessoas}
        cor = cores_pessoas(pessoas)
        for k, xs in por_tipo.items():
            linhas = [{"nome": nomes[x["nome"]], "id": x["nome"], "n": x["n"], "pcor": cor[x["nome"]]} for x in _contar(q for t in xs for q in dict.fromkeys(t.get("quem") or []) if q in nomes)]
            mx = max([x["n"] for x in linhas] or [0])
            for x in linhas:
                x["lider"] = len(linhas) > 1 and x["n"] == mx and sum(1 for y in linhas if y["n"] == mx) < len(linhas)
            grafico("quem_" + k, TIPO_IC[k], QUEM_TIT[k] if len(linhas) > 1 else QUEM_UM[k], linhas, total=len(xs), placar=True, unidade=UNIDADE[k])
    for g in graficos:  # a parte de cada linha, a mesma na tela e no PDF; 0.53.0: os que ficam só no Relatório
        g["rel"] = g["k"].startswith(SO_RELATORIO)
        for x in g.get("linhas", []):
            x["parte"] = parte(x["n"], g["total"])
    alertas = []  # 0.53.0: os jogos sem plataforma (com mais de uma para escolher): a ficha diz onde a casa joga
    sem = sorted((t for t in base if t["tipo"] == "jogo" and not R.onde_vejo(t) and len(R.opcoes_onde(t)) > 1), key=lambda t: R.sem_acento(t["nome"]))
    if sem:
        alertas.append({"k": "sem_plataforma", "icone": "gamepad", "titulo": "Jogos sem plataforma", "n": len(sem),
                        "texto": f"{plural(len(sem), 'jogo sem plataforma', 'jogos sem plataforma')}: diga na ficha onde a casa joga.",
                        "titulos": [{"id": t["id"], "nome": t["nome"]} for t in sem[:MAX_PARADOS]]})
    agora = agora or datetime.now()
    # de e ate (0.75.0): as datas do que está na tela, com que o Outro abre (no Tudo, do título mais antigo até hoje)
    out = {"periodo": periodo, "periodo_nome": nome_per, "inicio": ini, "tipo": tipo, "tipos": lig, "historico": guarda,
           "de": ini or min([x for x in map(data_de, ts) if data_iso(x)] + [hoje.isoformat()]), "ate": fim or hoje.isoformat(),
           "contagem": plural(len(ts), "título", "títulos") + ("" if periodo == "tudo" else f" · {nome_per.lower()}"),
           "quando": agora.strftime("%d/%m/%Y às %H:%M"), "dia": agora.strftime("%Y-%m-%d"), "numeros": numeros, "graficos": graficos,
           "alertas": alertas}
    if itens:
        nome_cat = {c["id"]: (c["nome"], c["cor"]) for c in cats.values()}
        out["itens"] = []
        for k in lig:
            xs = sorted((t for t in ts if t["tipo"] == k), key=lambda t: (t["situacao"] != "quero", R.sem_acento(t["nome"])))
            if xs:
                out["itens"].append({"tipo": k, "nome": NOMES[k], "icone": TIPO_IC[k], "titulos": [{
                    "id": t["id"], "nome": t["nome"], "ano": t.get("ano") or "", "situacao": "Lendo" if R.lendo(t) else R.nome_sit(k, t["situacao"]),
                    "visto": t["situacao"] == "visto",
                    "ep": R.ep_txt(t["temp"], t["ep"]) if R.em_andamento(t) else f"p. {t['pagina']}" + (f"/{t['paginas']}" if t.get("paginas") else "") if R.lendo(t) else "",
                    "categoria": nome_cat.get(t.get("categoria"), ("", ""))[0], "cor": nome_cat.get(t.get("categoria"), ("", ""))[1],
                    "data": _br(data_de(t))} for t in xs]})
    return out


def texto(r):
    """Os números e os gráficos em texto (a ferramenta graficos do CorrerIA)."""
    linhas = [f"OdisseIA em números ({r['periodo_nome'].lower()}{', ' + NOMES[r['tipo']].lower() if r['tipo'] else ''}): {r['contagem'].split(' · ')[0]}."]
    for n in r["numeros"]:
        linhas.append(f"- {n['nome']}: {n['valor']}" + (f" ({n['sub']})" if n.get("sub") else ""))
    for a in r.get("alertas") or []:
        linhas.append(f"Atenção: {a['texto']} ({', '.join(x['nome'] for x in a['titulos'])})")
    for g in r["graficos"]:
        if g.get("vazio"):  # 0.58.0: o gráfico ainda sem dados fica só na tela (nada para a IA ler)
            continue
        if g.get("dupla"):
            linhas.append(f"{g['titulo']} (entraram/concluídos): " + ", ".join(f"{c['rotulo']}/{c['ano'][2:]} {c['entrou']}/{c['n']}" for c in g["colunas"]))
        elif "colunas" in g:
            linhas.append(f"{g['titulo']}: " + ", ".join(f"{c['rotulo']}/{c['ano'][2:]} {c['n']}" for c in g["colunas"]))
        elif "parados" in g:
            linhas.append(f"{g['titulo']}: " + ("; ".join(f"{x['nome']} ({x['onde']}, há {x['ha']})" for x in g["parados"]) or "nada"))
        else:
            linhas.append(f"{g['titulo']}: " + ", ".join(f"{x['nome']} {x['n']}" for x in g["linhas"]))
        if g.get("frase"):
            linhas[-1] += f" — {g['frase']}"
    return "\n".join(linhas)


# 0.53.0: a ferramenta indicadores do CorrerIA (o CorrerIA monta os gráficos da casa e, a pedido, a Conversa analisa)
PERGUNTAS = {"fila": "Se a lista cresce ou diminui: quantos títulos entraram e quantos foram concluídos em cada mês",
             "parado": "O que está em andamento (séries e livros) e não anda há mais de um mês, e há quantos dias",
             "idade": "Há quanto tempo os títulos da lista esperam, por faixa (o que espera há mais de 6 meses talvez não interesse mais)",
             "tipos": "Quantos títulos de cada tipo há na lista", "paginas": "Quantas páginas a casa leu em cada mês",
             "episodios": "Quantos episódios a casa viu em cada mês",
             "generos": "Quantos títulos há de cada gênero, em cada tipo (os maiores)",
             "quem": "Quem da casa vê, joga ou lê mais"}


def _por_tipo(ts):
    return ", ".join(plural(n, *UNIDADE[k]) for k in ORDEM for n in [sum(1 for t in ts if t["tipo"] == k)] if n) or "nenhum"


def graficos_compactos(r):
    """Os números de cada gráfico dos Gráficos (sem os do Relatório), curtos (até 24 pontos), para a Conversa analisar."""
    out = []
    for g in r["graficos"]:
        if g["rel"] or g.get("vazio"):
            continue
        if g.get("dupla"):
            serie = [{"mes": c["mes"], "entraram": c["entrou"], "concluidos": c["n"]} for c in g["colunas"]]
        elif "parados" in g:
            serie = [{"titulo": x["nome"], "tipo": x["tipo"], "onde": x["onde"], "dias": x["dias"]} for x in g["parados"]]
        elif "colunas" in g:
            serie = [{"mes": c["mes"], "n": c["n"]} for c in g["colunas"]]
        else:
            serie = [{"pessoa" if g.get("placar") else "nome": x["nome"], "n": x["n"]} for x in g["linhas"]]
        out.append({"id": g["k"], "titulo": g["titulo"], "pergunta": PERGUNTAS.get(g["k"].split("_")[0], g["titulo"]),
                    "sinal": g.get("sinal", "neutro"), "serie": serie[:24]})
    return out


def indicadores(d, pessoas=(), hoje=None, prog=None, com_graficos=False):
    """{app, em, itens, mensal[, pessoas][, graficos]}: os sinais de agora (ruim, bom ou neutro), os 12 meses e, com graficos,
    os números de cada gráfico dos Gráficos. Só o que está à vista: os tipos ligados e, sem guardar o que foi concluído,
    nada concluído (nem a fila, que precisa dele)."""
    hoje = hoje or date.today()
    r = dados(d, "12m", "", pessoas, hoje, prog=prog)
    g = {x["k"]: x for x in r["graficos"]}
    lig, guarda = r["tipos"], r["historico"]
    base = R.visiveis(d)
    andando = [t for t in base if R.em_andamento(t) or R.lendo(t)]
    ids_andando = {t["id"] for t in andando}
    quero = [t for t in base if t["situacao"] == "quero" and t["id"] not in ids_andando]
    xs, _a = parados(base, prog, hoje)
    itens = [{"id": "fila", "titulo": "Na fila", "valor": len(quero), "unidade": "títulos", "sinal": "neutro", "detalhe": _por_tipo(quero)}]
    mes = hoje.isoformat()[:7]
    f = g.get("fila")
    if guarda:
        c = f["colunas"][-1] if f.get("colunas") else {"entrou": 0, "n": 0}
        dif = c["entrou"] - c["n"]
        itens.append({"id": "fila_mes", "titulo": "A fila neste mês", "valor": dif, "unidade": "títulos",
                      "sinal": "ruim" if dif > 0 else "bom" if dif < 0 else "neutro",
                      "detalhe": f"{plural(c['entrou'], 'entrou', 'entraram')} e {plural(c['n'], 'foi concluído', 'foram concluídos')}"})
    if "serie" in lig or "livro" in lig:
        itens.append({"id": "em_andamento", "titulo": "Em andamento", "valor": len(andando), "unidade": "títulos", "sinal": "neutro",
                      "detalhe": _por_tipo(andando)})
        itens.append({"id": "parados", "titulo": "Parados há mais de um mês", "valor": len(xs), "unidade": "títulos",
                      "sinal": "ruim" if xs else "bom", "detalhe": ", ".join(f"{x['nome']} ({x['ha']})" for x in xs[:3]) or "nada parado"})
    if "idade" in g:
        i = g["idade"]
        itens.append({"id": "quero_velhos", "titulo": "Esperando há mais de 6 meses", "valor": i["velhos"], "unidade": "títulos",
                      "sinal": i["sinal"], "detalhe": f"de {i['total']} na lista"})
    eps = episodios_por_mes(prog)
    if "serie" in lig:
        ant = _meses(None, hoje)[-2]
        itens.append({"id": "episodios_mes", "titulo": "Episódios vistos no mês", "valor": eps.get(mes, 0), "unidade": "episódios",
                      "sinal": "neutro", "detalhe": f"{eps.get(ant, 0)} no mês passado"})
    if "jogo" in lig:
        a = next((x for x in r["alertas"] if x["k"] == "sem_plataforma"), None)
        itens.append({"id": "sem_plataforma", "titulo": "Jogos sem plataforma", "valor": a["n"] if a else 0, "unidade": "jogos",
                      "sinal": "ruim" if a else "bom", "detalhe": ", ".join(x["nome"] for x in a["titulos"][:3]) if a else "todos com plataforma"})
    pags = {}
    for t in base:
        if t["tipo"] == "livro":
            for m, n in (t.get("paginas_mes") or {}).items():
                pags[m] = pags.get(m, 0) + n
    mensal = []
    for m in _meses(None, hoje):
        x = {"mes": m}
        if guarda:
            c = next((c for c in f.get("colunas") or [] if c["mes"] == m), None)
            x.update(entraram=c["entrou"] if c else 0, concluidos=c["n"] if c else 0)
        if "serie" in lig:
            x["episodios"] = eps.get(m, 0)
        if "livro" in lig:
            x["paginas"] = pags.get(m, 0)
        if m == mes:
            x["parcial"] = True
        mensal.append(x)
    while len(mensal) > 1 and not any(v for k, v in mensal[0].items() if k != "mes"):
        mensal.pop(0)  # os meses antes do app
    out = {"app": "odisseia", "em": hoje.isoformat(), "itens": itens, "mensal": mensal}
    if d["ajustes"].get("quem") is not False and len(pessoas) > 1:
        nomes = {p["id"]: p["nome"].split(" ")[0] for p in pessoas}
        parado_ids = {x["id"] for x in xs}
        # 0.58.0: o feitas_30_dias (o que cada um concluiu nos últimos 30 dias) divide a Carga por pessoa do CorrerIA;
        # sem guardar o que foi concluído, não vai
        out["pessoas"] = {n: dict({"fila": 0, "em_andamento": 0, "parados": 0}, **({"feitas_30_dias": 0} if guarda else {})) for n in nomes.values()}
        desde = (hoje - timedelta(days=30)).isoformat()
        for t in base:
            for q in dict.fromkeys(t.get("quem") or []):
                if q in nomes:
                    p = out["pessoas"][nomes[q]]
                    p["fila"] += t["situacao"] == "quero" and t["id"] not in ids_andando
                    p["em_andamento"] += t["id"] in ids_andando
                    p["parados"] += t["id"] in parado_ids
                    if guarda:
                        p["feitas_30_dias"] += t["situacao"] == "visto" and (t.get("visto_em") or "") >= desde
    if com_graficos:
        out["graficos"] = graficos_compactos(r)
    return out


def nome_arquivo(r):
    return f"relatorio-da-jornada-{r['dia']}.pdf"


# os ícones da tela (os do IC do app.js), para o PDF ficar igual (o PADROES.md, «Os números do resumo»)
ICONES = {
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "bookmark": '<path d="M19 21l-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    "visto": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "play": '<path d="M7 4.5v15a1 1 0 0 0 1.5.9l12-7.5a1 1 0 0 0 0-1.8l-12-7.5A1 1 0 0 0 7 4.5z"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    "calendar": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/>',
    "sparkles": '<path d="M11 3.5 12.8 9l5.7 1.8-5.7 1.8L11 18.3l-1.8-5.7-5.7-1.8L9.2 9z"/><path d="M19 3v4M17 5h4"/>',
    "tv": '<rect x="2" y="7" width="20" height="15" rx="2"/><path d="m17 2-5 5-5-5"/>',
    "tag": '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "film": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 3v18M17 3v18M3 7.5h4M3 12h18M3 16.5h4M17 7.5h4M17 16.5h4"/>',
    "gamepad": '<path d="M6 11h4M8 9v4"/><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.41.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.55-.6-6.58-.7-7.26A4 4 0 0 0 17.32 5z"/>',
    "book-open": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "hourglass": '<path d="M5 22h14M5 2h14"/><path d="M17 22v-4.2a2 2 0 0 0-.6-1.4L12 12l-4.4 4.4a2 2 0 0 0-.6 1.4V22"/><path d="M7 2v4.2a2 2 0 0 0 .6 1.4L12 12l4.4-4.4a2 2 0 0 0 .6-1.4V2"/>',
    "calendar-days": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
}
SINAL = {"ruim": "#C42A1F", "bom": "#3F7A17"}  # 0.53.0: a cor da frase de cada gráfico (o neutro, a cinza)
RAIO = [(13, 2), (3, 14), (12, 14), (11, 22), (21, 10), (12, 10)]  # o raio da CorrerIA Code
LIN_G = 24  # a altura de cada linha de um gráfico de barras


def _tom(cor, k):
    """A cor misturada com o branco (k = quanto da cor fica)."""
    return tuple(1 - (1 - c) * k for c in cor)


LIN_F = 11  # 0.53.0: a altura de cada linha da frase


def frase_pdf(g, iw):
    """As linhas da frase do gráfico no PDF (até 3)."""
    return pdf.quebrar(g["frase"], iw, 8.5)[:3] if g.get("frase") else []


def altura(g, iw=203.5):
    """A altura do cartão de um gráfico no PDF (iw: a largura de dentro do cartão)."""
    f = len(frase_pdf(g, iw)) * LIN_F + (4 if g.get("frase") else 0)
    if g.get("vazio"):
        return 34 + len(pdf.quebrar(g["vazio"], iw, 8.5)[:3]) * LIN_F + 8
    if "colunas" in g:
        return 34 + f + 104 + 6 + (14 if g.get("dupla") else 0)
    if "parados" in g:
        return 34 + f + len(g["parados"]) * LIN_G + (14 if g["n"] > len(g["parados"]) else 0) + 4
    return 34 + f + len(g["linhas"]) * LIN_G + 4


def mosaico(alturas, topo, fim, inicio_, vao=12):
    """Onde vai cada cartão dos gráficos, em duas colunas (o mosaico do relatório do InventarIA): cada um na coluna mais
    curta; o que não cabe vai para a página seguinte; no fim de cada página, o último de cada coluna estica até o do lado.
    Devolve [(página, coluna, y, altura)]."""
    pos, ys, pag = [], [topo, topo], [0]

    def fecha():
        ult = {}
        for k, (p, c, _y, _h) in enumerate(pos):
            if p == pag[0]:
                ult[c] = k
        if len(ult) == 2:
            fundo = max(pos[k][2] + pos[k][3] for k in ult.values())
            for k in ult.values():
                p, c, y, _h = pos[k]
                pos[k] = (p, c, y, fundo - y)
    for h in alturas:
        c = 0 if ys[0] <= ys[1] else 1
        if ys[c] + h > fim and ys[c] > inicio_:
            fecha()
            pag[0] += 1
            ys, c = [inicio_, inicio_], 0
        pos.append((pag[0], c, ys[c], h))
        ys[c] += h + vao
    fecha()
    return pos


def ordenar_cartoes(ids, salvo):
    """0.87.0: os cartões na ordem guardada, como o ordenarCartoes do app.js: um que ela não tem entra no lugar de sempre."""
    pos = {k: i for i, k in enumerate(salvo)}
    out = sorted((k for k in ids if k in pos), key=pos.get)
    for i, k in enumerate(ids):
        if k not in pos:
            out.insert(min(i, len(out)), k)
    return out


def gerar_pdf(r, cor="#B99BFF", tinta=None, ordem=(), ocultos=()):
    """O PDF do relatório (o mesmo da tela): o cabeçalho e os cartões, os números, os avisos, os gráficos e, com o Mostrar itens, os
    títulos de cada tipo. cor: a cor do app (#rrggbb); tinta: a cor do app que se lê no branco. 0.87.0: ordem e ocultos, os da Ordem
    dos cartões do Relatório."""
    A = pdf.cor_rgb(cor if re.fullmatch(r"#[0-9a-fA-F]{6}", cor or "") else "#B99BFF")
    T = pdf.cor_rgb(tinta) if re.fullmatch(r"#[0-9a-fA-F]{6}", tinta or "") else tuple(c * 0.55 for c in A)
    FG, MUT, LIN, LIN2, CARD = pdf.cor_rgb("#141a22"), pdf.cor_rgb("#5b6573"), pdf.cor_rgb("#e3e7ec"), pdf.cor_rgb("#eef1f4"), pdf.cor_rgb("#f6f7f9")
    titulo = "Relatório"  # 0.62.2 (o dono: «nesses titulos chamar só de Relatório, vale para todos os apps»)
    doc = pdf.Documento(titulo + " · OdisseIA", "OdisseIA")
    M = 40
    W = doc.largura_pagina - 2 * M
    FIM = doc.altura_pagina - 64  # o pé: uma linha e a marca da CorrerIA Code
    y = [M]
    claro = _tom(A, 0.16)

    def icone_app(x, top, s):
        """O ícone do app: o quadrado de cantos redondos na cor do app, um pouco virado, com o play escuro."""
        c0, u, ang = (x + s / 2, top + s / 2), s / 64, math.radians(-8)

        def gira(px, py):
            dx, dy = (px - 32) * u, (py - 32) * u
            return (c0[0] + dx * math.cos(ang) - dy * math.sin(ang), c0[1] + dx * math.sin(ang) + dy * math.cos(ang))
        quad = []
        for cx, cy, a0 in ((43, 43, 0), (21, 43, 90), (21, 21, 180), (43, 21, 270)):
            for j in range(7):
                t = math.radians(a0 + j * 15)
                quad.append(gira(cx + 13 * math.cos(t), cy + 13 * math.sin(t)))
        doc.poligono(quad, A)
        doc.poligono([(x + 26 * u, top + 20 * u), (x + 46 * u, top + 32 * u), (x + 26 * u, top + 44 * u)], pdf.cor_rgb("#1a1206"))

    def novo():
        doc.nova_pagina()
        y[0] = M
        doc.texto(M, y[0] + 10, titulo + " · OdisseIA", 9, False, MUT)
        y[0] += 26

    def cabe(h):
        if y[0] + h > FIM:
            novo()

    # o cabeçalho dos relatórios dos apps: a faixa na cor do app, o ícone, o app, o título, a contagem e quando
    h = 88
    doc.retangulo(M, y[0], W, h, borda=LIN, fundo=CARD, raio=10)
    doc.retangulo(M, y[0], 5, h, fundo=A)
    icone_app(M + 18, y[0] + 18, 52)
    tx = M + 84
    w1 = pdf.largura("Odisse", 15, True)
    doc.texto(tx, y[0] + 24, "Odisse", 15, True, FG)
    doc.texto(tx + w1, y[0] + 24, "IA", 15, True, T)
    doc.texto(tx + w1 + pdf.largura("IA", 15, True) + 6, y[0] + 24, "· filmes, séries, jogos e livros", 10, False, MUT)
    doc.texto(tx, y[0] + 52, titulo, 22, True, FG)
    doc.texto(tx, y[0] + 72, f"{r['contagem']} · {r['quando']}", 10, False, MUT)
    y[0] += h + 14

    def numeros(ns):
        """Os números: o ícone num quadrado na cor do app e o nome em cima, o número embaixo (como na tela)."""
        cabe(66)
        gap = 10
        tw = (W - gap * (len(ns) - 1)) / len(ns)
        for k, n in enumerate(ns):
            x = M + k * (tw + gap)
            doc.retangulo(x, y[0], tw, 66, borda=LIN, raio=8)
            doc.icone_quadro(x + 10, y[0] + 9, 17, ICONES[n["icone"]], T, claro)
            doc.texto(x + 33, y[0] + 21, pdf.cortar(n["nome"], tw - 43, 9), 9, False, MUT)
            doc.texto(x + 12, y[0] + 45, str(n["valor"]), 17, True, FG)
            if n.get("de"):  # quantos de quantos: a barra fina do feito sobre o total
                bx, bw = x + 12 + pdf.largura(str(n["valor"]), 17, True) + 10, tw - 34 - pdf.largura(str(n["valor"]), 17, True)
                doc.retangulo(bx, y[0] + 38, bw, 4, fundo=LIN2, raio=2)
                doc.retangulo(bx, y[0] + 38, max(2, bw * n["valor"] / n["de"]), 4, fundo=A, raio=2)
            if n.get("sub"):
                doc.texto(x + 12, y[0] + 58, pdf.cortar(n["sub"], tw - 24, 7.5), 7.5, False, MUT)
        y[0] += 80

    def grafico(g, x, top, w, h):
        doc.retangulo(x, top, w, h, borda=LIN, raio=8)
        ix, iw = x + 12, w - 24
        doc.icone_quadro(ix, top + 7, 17, ICONES[g["icone"]], T, claro)
        doc.texto(ix + 24, top + 20, pdf.cortar(g["titulo"], iw - 24, 12.5, True), 12.5, True, FG)
        cy = top + 32
        linhas_f = frase_pdf(g, iw)
        for j, ln in enumerate(linhas_f):  # 0.53.0: a frase do bom ou do ruim, na cor do sinal
            doc.texto(ix, cy + 8 + j * LIN_F, ln, 8.5, g["sinal"] != "neutro", pdf.cor_rgb(SINAL[g["sinal"]]) if g["sinal"] in SINAL else MUT)
        cy += len(linhas_f) * LIN_F + (4 if linhas_f else 0)
        if g.get("vazio"):  # 0.58.0: o gráfico ainda sem dados
            for j, ln in enumerate(pdf.quebrar(g["vazio"], iw, 8.5)[:3]):
                doc.texto(ix, cy + 8 + j * LIN_F, ln, 8.5, False, MUT)
            return
        if "parados" in g:  # 0.53.0: o que está parado, o mais parado primeiro
            for x in g["parados"]:
                lado = f"{x['onde']} · há {x['ha']}"
                lw = pdf.largura(lado, 8.5) + 10
                doc.texto(ix, cy + 13, pdf.cortar(x["nome"], iw - lw, 9.5, True), 9.5, True, FG)
                doc.texto(ix + iw, cy + 13, lado, 8.5, False, MUT, "direita")
                doc.linha(ix, cy + LIN_G - 2, ix + iw, cy + LIN_G - 2, LIN2, 0.6)
                cy += LIN_G
            if g["n"] > len(g["parados"]):
                doc.texto(ix, cy + 10, f"e mais {g['n'] - len(g['parados'])}", 8, False, MUT)
            return
        if g.get("dupla"):  # 0.53.0: a fila × concluídos, as duas barras de cada mês e a legenda
            cs = g["colunas"]
            mx = max([c["n"] for c in cs] + [c["entrou"] for c in cs] + [1])
            cw = iw / len(cs)
            base = cy + 82
            ENT = _tom(MUT, 0.45)
            for k, c in enumerate(cs):
                bw = cw * 0.3
                for j, (v, cl) in enumerate(((c["entrou"], ENT), (c["n"], A))):
                    bx = ix + k * cw + cw * 0.17 + j * (bw + cw * 0.06)
                    doc.retangulo(bx, cy + 20, bw, 62, fundo=LIN2, raio=2)
                    if v:
                        doc.retangulo(bx, base - v / mx * 62, bw, v / mx * 62, fundo=cl, raio=2)
                doc.texto(ix + k * cw + cw / 2, base + 12, c["rotulo"], 7.5, False, MUT, "centro")
            lx = ix
            for nome, v, cl in (("Entraram", g["entraram"], ENT), ("Concluídos", g["total"], A)):
                doc.retangulo(lx, base + 21, 8, 8, fundo=cl, raio=2)
                t = f"{nome} {v}"
                doc.texto(lx + 12, base + 28, t, 8, False, FG)
                lx += 12 + pdf.largura(t, 8) + 14
            return
        if "colunas" in g:
            cs = g["colunas"]
            mx = max([c["n"] for c in cs] + [1])
            cw = iw / len(cs)
            base = cy + 82
            for k, c in enumerate(cs):
                bx, bw = ix + k * cw + cw * 0.2, cw * 0.6
                bh = (c["n"] / mx) * 62 if c["n"] else 0
                doc.retangulo(bx, cy + 20, bw, 62, fundo=LIN2, raio=3)
                if bh:
                    doc.retangulo(bx, base - bh, bw, bh, fundo=A, raio=3)
                if c["n"]:
                    doc.texto(bx + bw / 2, cy + 13, str(c["n"]), 9, True, FG, "centro")
                doc.texto(bx + bw / 2, base + 12, c["rotulo"], 7.5, False, MUT, "centro")
            return
        mx = max([l["n"] for l in g["linhas"]] + [1])
        if g.get("placar"):  # 0.50.0: quem vê mais, a bolinha na cor da pessoa com a inicial, a conta e a barra; o da frente marcado
            for l in g["linhas"]:
                cl = pdf.cor_rgb(CORES[l["pcor"]])
                doc.retangulo(ix, cy + 1, 16, 16, fundo=cl, raio=8)
                doc.texto(ix + 8, cy + 12.5, l["nome"][:1].upper(), 8.5, True, (1, 1, 1), "centro")
                val = plural(l["n"], *g["unidade"])
                nw = pdf.largura(pdf.cortar(l["nome"], iw - 120, 9.5, True), 9.5, True)
                doc.texto(ix + 22, cy + 9, pdf.cortar(l["nome"], iw - 120, 9.5, True), 9.5, True, FG)
                if l.get("lider"):
                    doc.texto(ix + 28 + nw, cy + 9, "na frente", 7.5, True, T)
                doc.texto(ix + iw, cy + 9, val, 9.5, True, FG, "direita")
                if len(g["linhas"]) > 1:
                    doc.retangulo(ix + 22, cy + 13.5, iw - 22, 4, fundo=LIN2, raio=2)
                    doc.retangulo(ix + 22, cy + 13.5, max(2, (iw - 22) * l["n"] / mx), 4, fundo=cl, raio=2)
                cy += LIN_G
            return
        for l in g["linhas"]:
            val, pv = str(l["n"]), l["parte"]
            vw = max(pdf.largura(val, 10, True), pdf.largura(pv, 7.5)) + 10
            doc.texto(ix, cy + 9, pdf.cortar(l["nome"], iw - vw - 4, 9.5, True), 9.5, True, FG)
            doc.texto(ix + iw, cy + 9, val, 10, True, FG, "direita")
            doc.texto(ix + iw, cy + 18.5, pv, 7, False, MUT, "direita")
            bw = iw - vw
            doc.retangulo(ix, cy + 13.5, bw, 4, fundo=LIN2, raio=2)
            cl = pdf.cor_rgb(CORES[l["cor"]]) if l.get("cor") in CORES else MUT if "cor" in l else A
            if l["n"]:  # 0.53.0: a faixa vazia (a idade da lista) fica sem barra
                doc.retangulo(ix, cy + 13.5, max(2, bw * l["n"] / mx), 4, fundo=cl, raio=2)
            cy += LIN_G

    INICIO = M + 26
    cw = (W - 12) / 2
    laranja = pdf.cor_rgb(CORES["laranja"])

    def alerta(a):
        """0.53.0: o aviso (os jogos sem plataforma), como na tela."""
        nomes = ", ".join(x["nome"] for x in a["titulos"]) + (", …" if a["n"] > len(a["titulos"]) else ".")
        txt = [(ln, True) for ln in pdf.quebrar(a["texto"], W - 24, 9.5, True)[:1]] + [(ln, False) for ln in pdf.quebrar(nomes, W - 24, 9)[:2]]
        hh = 12 + len(txt) * 13
        cabe(hh)
        doc.retangulo(M, y[0], W, hh, borda=laranja, fundo=_tom(laranja, 0.07), raio=8)
        for j, (ln, neg) in enumerate(txt):
            doc.texto(M + 12, y[0] + 19 + j * 13, ln, 9.5 if neg else 9, neg, FG if neg else MUT)
        y[0] += hh + 12

    def graficos(gs):
        """Os gráficos seguidos, em duas colunas (o mosaico); um sozinho entre dois cartões largos, na largura toda, como na tela."""
        if len(gs) == 1:
            h = altura(gs[0], W - 24)
            cabe(h)
            grafico(gs[0], M, y[0], W, h)
            y[0] += h + 18
            return
        pag, fundo = 0, y[0]
        for g, (p, c, top, h) in zip(gs, mosaico([altura(g, cw - 24) for g in gs], y[0], FIM, INICIO)):
            while pag < p:
                novo()
                pag, fundo = pag + 1, y[0]
            grafico(g, M + c * (cw + 12), top, cw, h)
            fundo = max(fundo, top + h + 12)
        y[0] = fundo + 6

    def lista(s):
        """Do Mostrar itens, os títulos de um tipo."""
        cabe(80)
        x_ano, x_sit, x_data = M + W - 250, M + W - 196, M + W

        def cabeca(cont=False):
            doc.icone_quadro(M, y[0], 18, ICONES[s["icone"]], T, claro)
            doc.texto(M + 26, y[0] + 14, s["nome"] + (" (continuação)" if cont else ""), 14, True, FG)
            doc.texto(M + W, y[0] + 14, plural(len(s["titulos"]), "título", "títulos"), 9, False, MUT, "direita")
            doc.linha(M, y[0] + 24, M + W, y[0] + 24, A, 1.5)
            y[0] += 32
            for xx, t, al in ((M, "TÍTULO", "esquerda"), (x_ano, "ANO", "esquerda"), (x_sit, "SITUAÇÃO", "esquerda"), (x_data, "DESDE", "direita")):
                doc.texto(xx, y[0] + 6, t, 7, True, MUT, al, espaco=0.6)
            y[0] += 10
        cabeca()
        for t in s["titulos"]:
            nome = pdf.quebrar(t["nome"], x_ano - M - 12, 10.5)[:2]
            hh = 10 + len(nome) * 13 + (10 if t["categoria"] else 0)
            if y[0] + hh > FIM:
                novo()
                cabeca(True)
            for j, ln in enumerate(nome):
                doc.texto(M, y[0] + 15 + j * 13, ln, 10.5, False, FG)
            if t["categoria"]:
                doc.retangulo(M, y[0] + 9 + len(nome) * 13, 5, 5, fundo=pdf.cor_rgb(CORES.get(t["cor"], "#5b6573")), raio=2.5)
                doc.texto(M + 9, y[0] + 14 + len(nome) * 13, t["categoria"], 8, False, MUT)
            doc.texto(x_ano, y[0] + 15, str(t["ano"]), 9.5, False, FG)
            doc.texto(x_sit, y[0] + 15, t["situacao"] + (f" · {t['ep']}" if t["ep"] else ""), 9.5, t["visto"], T if t["visto"] else FG)
            doc.texto(x_data, y[0] + 15, t["data"], 9, False, MUT, "direita")
            y[0] += hh
            doc.linha(M, y[0], M + W, y[0], LIN2, 0.6)
        y[0] += 18

    # 0.87.0 (o dono: "RELATORIOS DEIXAR TER ORDEM DOS CARTÕES EM TODOS OS APPS"): os cartões na ordem da casa, sem os escondidos, como na
    # tela; os gráficos seguidos ficam juntos no mosaico
    cartoes = {"resumo": (numeros, r["numeros"]), **{a["k"]: (alerta, a) for a in r.get("alertas") or []}, **{g["k"]: (graficos, g) for g in r["graficos"]},
               **{"itens_" + s["tipo"]: (lista, s) for s in r.get("itens") or []}}
    ids = [k for k in ordenar_cartoes(list(cartoes), ordem) if k not in ocultos]
    for desenha, grupo in groupby((cartoes[k] for k in ids), key=lambda c: c[0]):
        xs = [x for _f, x in grupo]
        if desenha is graficos:
            graficos(xs)
        else:
            for x in xs:
                desenha(x)
    vazio = not r.get("itens") and all(g.get("vazio") for g in r["graficos"])  # 0.58.0: só os gráficos ainda sem dados: o aviso também
    if vazio or not ids:
        doc.texto(M, y[0] + 12, "Nenhum título nesse período." if vazio else "Todos os cartões estão escondidos. Mostre algum em Ordem dos cartões.", 11, False, MUT)

    # no pé de cada página: a marca da CorrerIA Code (como no Mais › Sobre) e, com mais de uma, o número da página
    n = len(doc.paginas)
    oque = "DESENVOLVIMENTO DE SOFTWARES"
    bloco = 16 + 8 + max(pdf.largura("CorrerIA Code", 10.5, True), pdf.largura(oque, 6, True) + 0.9 * (len(oque) - 1))
    ang = math.radians(-8)
    for k in range(n):
        doc.ir_para(k)
        fy = doc.altura_pagina - 34
        doc.linha(M, fy - 16, M + W, fy - 16, LIN, 0.8)
        bx = doc.largura_pagina / 2 - bloco / 2
        cx, cy = bx + 8, fy + 1

        def gira(px, py):
            return (cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang))
        quad = []
        for ox, oy, a0 in ((4, 4, 0), (-4, 4, 90), (-4, -4, 180), (4, -4, 270)):
            for j in range(7):
                t = math.radians(a0 + j * 15)
                quad.append(gira(ox + 4 * math.cos(t), oy + 4 * math.sin(t)))
        doc.poligono(quad, A)
        doc.poligono([gira((px - 12) * 0.46, (py - 12) * 0.46) for px, py in RAIO], pdf.cor_rgb("#1a1210"))
        tx = bx + 24
        doc.texto(tx, fy, "Correr", 10.5, True, FG)
        doc.texto(tx + pdf.largura("Correr", 10.5, True), fy, "IA", 10.5, True, T)
        doc.texto(tx + pdf.largura("CorrerIA", 10.5, True), fy, " Code", 10.5, True, FG)
        doc.texto(tx, fy + 9, oque, 6, True, MUT, espaco=0.9)
        if n > 1:
            doc.texto(M + W, fy + 4, f"página {k + 1} de {n}", 8, False, MUT, "direita")
    return doc.bytes()
