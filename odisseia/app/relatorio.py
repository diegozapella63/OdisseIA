"""Os Gráficos e o Relatório da jornada (0.49.0; antes «Relatório do OdisseIA»; o dono: "No odisseia tem que ter daí aba de gráficos e de relatório"): a
mesma conta para a tela Gráficos, a tela Relatório, o PDF (o Baixar PDF: o app do Home Assistant no Android não imprime) e a
ferramenta graficos do CorrerIA. Só os títulos à vista (os tipos ligados e, sem o Guardar o que foi concluído, nada do que
foi concluído). O PDF é o do pdf.py, o mesmo dos outros apps em Python (tools/iguais.py)."""
import math
import re
from datetime import date, datetime, timedelta

import pdf
import regras as R

# o período: um título entra pela data dele, a de quando foi concluído (visto) ou, no Quero ver, a de quando entrou na lista
PERIODOS = {"tudo": "Tudo", "mes": "Este mês", "90d": "Últimos 3 meses", "ano": "Este ano", "12m": "Últimos 12 meses"}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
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
ORDEM = ["serie", "filme", "jogo", "livro"]  # a ordem dos tipos da tela (Opções › O que controlar)
# a cor de cada categoria no PDF: a da paleta da família que se lê no branco (o ink do PALETA do app.js)
CORES = {"vermelho": "#C42A1F", "coral": "#C2410C", "laranja": "#B45309", "ouro": "#8A6100", "verde": "#3F7A17", "menta": "#0E7A57",
         "turquesa": "#0B7285", "azul": "#0B67A8", "indigo": "#3D4BC2", "lilas": "#6D3FD6", "rosa": "#BE185D", "grafite": "#4E5560"}


def inicio(periodo, hoje):
    """O primeiro dia do período (AAAA-MM-DD), ou None (Tudo)."""
    if periodo == "mes":
        return hoje.replace(day=1).isoformat()
    if periodo == "90d":
        return (hoje - timedelta(days=89)).isoformat()
    if periodo == "ano":
        return date(hoje.year, 1, 1).isoformat()
    if periodo == "12m":
        a, m = divmod(hoje.year * 12 + hoje.month - 1 - 11, 12)
        return date(a, m + 1, 1).isoformat()
    return None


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


def _meses(ini, hoje):
    """Os meses do gráfico Concluídos por mês: os do período, até 12 (Tudo: os 12 últimos)."""
    fim = hoje.year * 12 + hoje.month - 1
    primeiro = fim - 11 if not ini else max(fim - 11, int(ini[:4]) * 12 + int(ini[5:7]) - 1)
    return [f"{k // 12:04d}-{k % 12 + 1:02d}" for k in range(primeiro, fim + 1)]


def dados(d, periodo="tudo", tipo="", pessoas=(), hoje=None, itens=False, agora=None):
    """O que os Gráficos e o Relatório mostram. pessoas: [{id, nome}] da casa; itens: a lista dos títulos (o Mostrar itens)."""
    hoje = hoje or date.today()
    periodo = periodo if periodo in PERIODOS else "tudo"
    lig = [k for k in ORDEM if k in R.tipos_ligados(d)]
    tipo = tipo if tipo in lig else ""
    guarda = R.guarda_concluidos(d)
    ini = inicio(periodo, hoje)
    ts = [t for t in R.visiveis(d) if (not tipo or t["tipo"] == tipo) and (not ini or data_de(t) >= ini)]
    um = tipo or (lig[0] if len(lig) == 1 else "")
    nome_sit = (lambda k: R.nome_sit(um, k)) if um else (lambda k: {"quero": "Quero ver", "visto": "Concluídos"}[k])
    quero = [t for t in ts if t["situacao"] == "quero"]
    vistos = [t for t in ts if t["situacao"] == "visto"]
    vendo = [t for t in ts if R.em_andamento(t)]
    lendo = [t for t in ts if R.lendo(t)]  # 0.50.0: os livros em Lendo também estão em andamento
    meses = _meses(ini, hoje)
    pags = {m: sum((t.get("paginas_mes") or {}).get(m, 0) for t in R.visiveis(d) if t["tipo"] == "livro") for m in meses} if tipo in ("", "livro") else {}
    # de cada número, o nome em cima e, embaixo, uma linha curta (quanto de cada tipo está no gráfico Por tipo)
    numeros = [{"k": "lista", "icone": "list", "nome": "Na lista", "valor": len(ts), "sub": "" if periodo == "tudo" else PERIODOS[periodo].lower()},
               {"k": "quero", "icone": "bookmark", "nome": nome_sit("quero"), "valor": len(quero),
                "sub": plural(len(vendo) + len(lendo), "em andamento", "em andamento") if vendo or lendo else ""}]
    if guarda:  # sem guardar o que foi concluído, nada do que foi concluído aparece
        numeros.append({"k": "concluidos", "icone": "visto", "nome": "Concluídos" if not um else R.nome_sit(um, "visto"), "valor": len(vistos),
                        "sub": f"de {plural(len(ts), 'título', 'títulos')}", "de": len(ts), "parte": parte(len(vistos), len(ts))})
    if tipo == "livro":  # 0.50.0: num livro, o Lendo e as páginas lidas no período
        lidas = sum(pags.values())
        numeros.append({"k": "andamento", "icone": "book-open", "nome": "Lendo", "valor": len(lendo),
                        "sub": plural(lidas, "página lida", "páginas lidas") if lidas else ""})
    elif ("serie" in lig or "livro" in lig) and tipo in ("", "serie"):
        falta = sum(R.faltam(t) or 0 for t in vendo)
        numeros.append({"k": "andamento", "icone": "play", "nome": "Em andamento", "valor": len(vendo) + (len(lendo) if not tipo else 0),
                        "sub": plural(falta, "episódio para ver", "episódios para ver") if falta else ""})
    graficos = []

    def grafico(k, icone, titulo, linhas, **extra):
        if linhas:
            graficos.append(dict({"k": k, "icone": icone, "titulo": titulo, "linhas": linhas, "total": len(ts)}, **extra))
    if not tipo and len(lig) > 1:
        grafico("tipos", "layers", "Por tipo", [{"nome": NOMES[k], "n": n, "icone": TIPO_IC[k], "tipo": k}
                                               for k in lig for n in [sum(1 for t in ts if t["tipo"] == k)] if n])
    if guarda:
        cont = {m: sum(1 for t in vistos if (t.get("visto_em") or "")[:7] == m) for m in meses}
        if any(cont.values()):
            graficos.append({"k": "meses", "icone": "calendar", "titulo": "Concluídos por mês", "total": len(vistos),
                             "colunas": [{"mes": m, "rotulo": MESES[int(m[5:7]) - 1], "ano": m[:4], "n": cont[m]} for m in meses]})
    if any(pags.values()):  # 0.50.0: o quanto a página andou nos livros em Lendo, mês a mês
        graficos.append({"k": "paginas", "icone": "book-open", "titulo": "Páginas lidas por mês", "total": sum(pags.values()),
                         "colunas": [{"mes": m, "rotulo": MESES[int(m[5:7]) - 1], "ano": m[:4], "n": pags[m]} for m in meses]})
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
        cor = {p["id"]: COR_PESSOA[i % len(COR_PESSOA)] for i, p in enumerate(pessoas)}
        for k, xs in por_tipo.items():
            linhas = [{"nome": nomes[x["nome"]], "id": x["nome"], "n": x["n"], "pcor": cor[x["nome"]]} for x in _contar(q for t in xs for q in dict.fromkeys(t.get("quem") or []) if q in nomes)]
            mx = max([x["n"] for x in linhas] or [0])
            for x in linhas:
                x["lider"] = len(linhas) > 1 and x["n"] == mx and sum(1 for y in linhas if y["n"] == mx) < len(linhas)
            grafico("quem_" + k, TIPO_IC[k], QUEM_TIT[k] if len(linhas) > 1 else QUEM_UM[k], linhas, total=len(xs), placar=True, unidade=UNIDADE[k])
    for g in graficos:  # a parte de cada linha, a mesma na tela e no PDF
        for x in g.get("linhas", []):
            x["parte"] = parte(x["n"], g["total"])
    agora = agora or datetime.now()
    out = {"periodo": periodo, "periodo_nome": PERIODOS[periodo], "inicio": ini, "tipo": tipo, "tipos": lig, "historico": guarda,
           "contagem": plural(len(ts), "título", "títulos") + ("" if periodo == "tudo" else f" · {PERIODOS[periodo].lower()}"),
           "quando": agora.strftime("%d/%m/%Y às %H:%M"), "dia": agora.strftime("%Y-%m-%d"), "numeros": numeros, "graficos": graficos}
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
    for g in r["graficos"]:
        if "colunas" in g:
            linhas.append(f"{g['titulo']}: " + ", ".join(f"{c['rotulo']}/{c['ano'][2:]} {c['n']}" for c in g["colunas"]))
        else:
            linhas.append(f"{g['titulo']}: " + ", ".join(f"{x['nome']} {x['n']}" for x in g["linhas"]))
    return "\n".join(linhas)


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
}
RAIO = [(13, 2), (3, 14), (12, 14), (11, 22), (21, 10), (12, 10)]  # o raio da CorrerIA Code
LIN_G = 24  # a altura de cada linha de um gráfico de barras


def _tom(cor, k):
    """A cor misturada com o branco (k = quanto da cor fica)."""
    return tuple(1 - (1 - c) * k for c in cor)


def altura(g):
    """A altura do cartão de um gráfico no PDF."""
    return 34 + 104 + 6 if "colunas" in g else 34 + len(g["linhas"]) * LIN_G + 4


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


def gerar_pdf(r, cor="#B99BFF", tinta=None):
    """O PDF do relatório (o mesmo da tela): o cabeçalho, os números, os gráficos e, com o Mostrar itens, os títulos de cada
    tipo. cor: a cor do app (#rrggbb); tinta: a cor do app que se lê no branco."""
    A = pdf.cor_rgb(cor if re.fullmatch(r"#[0-9a-fA-F]{6}", cor or "") else "#B99BFF")
    T = pdf.cor_rgb(tinta) if re.fullmatch(r"#[0-9a-fA-F]{6}", tinta or "") else tuple(c * 0.55 for c in A)
    FG, MUT, LIN, LIN2, CARD = pdf.cor_rgb("#141a22"), pdf.cor_rgb("#5b6573"), pdf.cor_rgb("#e3e7ec"), pdf.cor_rgb("#eef1f4"), pdf.cor_rgb("#f6f7f9")
    titulo = "Relatório da jornada"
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

    # os números: o ícone num quadrado na cor do app e o nome em cima, o número embaixo (como na tela)
    ns = r["numeros"]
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
            doc.retangulo(ix, cy + 13.5, max(2, bw * l["n"] / mx), 4, fundo=cl, raio=2)
            cy += LIN_G

    INICIO = M + 26
    gs = r["graficos"]
    cw = (W - 12) / 2
    pag, fundo = 0, y[0]
    for g, (p, c, top, h) in zip(gs, mosaico([altura(g) for g in gs], y[0], FIM, INICIO)):
        while pag < p:
            novo()
            pag, fundo = pag + 1, y[0]
        grafico(g, M + c * (cw + 12), top, cw, h)
        fundo = max(fundo, top + h + 12)
    if gs:
        y[0] = fundo + 6
    elif not r.get("itens"):
        doc.texto(M, y[0] + 12, "Nenhum título nesse período.", 11, False, MUT)
        y[0] += 30

    # o Mostrar itens: os títulos de cada tipo, um tipo depois do outro
    for s in r.get("itens") or []:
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
