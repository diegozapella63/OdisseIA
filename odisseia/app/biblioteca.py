"""A Biblioteca (0.54.0; o dono: «puxar os jogos das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»).

Os jogos das lojas não entram direto na lista da casa: ficam na Biblioteca, juntos (o mesmo jogo em duas lojas é um só,
pelo nome sem a edição e, na Steam, pelo número), com as lojas, as horas e o dia em que jogou por último. A pessoa escolhe
o que vai para o Quero jogar ou o Jogando; o que já está na lista mostra isso, no lugar de oferecer de novo.

Aqui, só as regras (sem ler nem gravar nada). Só biblioteca padrão."""
from precos import norm

NOMES = {"steam": "Steam", "epic": "Epic", "gog": "GOG", "xbox": "Xbox", "amazon": "Amazon", "ea": "EA", "ubisoft": "Ubisoft"}
SIT = {"quero": "Quero jogar", "jogando": "Jogando", "acompanhando": "Acompanhando", "visto": "Jogado"}


def na_lista(titulos):
    """{nome normalizado: o jogo da lista} (o nome e o original)."""
    out = {}
    for t in titulos:
        if t.get("tipo") == "jogo":
            for n in (t.get("nome"), t.get("original")):
                if norm(n):
                    out.setdefault(norm(n), t)
    return out


def situacao(t):
    if not t:
        return ""
    return "visto" if t["situacao"] == "visto" else "jogando" if t.get("jogando") else "acompanhando" if t.get("acompanhando") else "quero"


def juntar(por_loja, titulos, ordem=tuple(NOMES)):
    """Os jogos de todas as lojas, um por jogo: [{k, nome, lojas, por: {loja: {min, ult, conq}}, min, ult, conq, appid, tid,
    sit}], os jogados por último primeiro e depois pelo nome."""
    idx, out = {}, []
    lista = na_lista(titulos)
    for loja in ordem:
        for j in por_loja.get(loja) or []:
            n = norm(j.get("nome"))
            if not n:
                continue
            e = idx.get(n) or (idx.get(f"a{j['appid']}") if j.get("appid") else None)
            if e is None:
                e = {"k": n, "nome": j["nome"], "lojas": [], "por": {}, "min": None, "ult": "", "conq": None, "appid": None}
                out.append(e)
            idx[n] = e
            if j.get("appid"):
                e["appid"] = e["appid"] or j["appid"]
                idx[f"a{j['appid']}"] = e
            if loja not in e["lojas"]:
                e["lojas"].append(loja)
                e["por"][loja] = {"min": j.get("min"), "ult": j.get("ult") or "", "conq": j.get("conq")}
            if j.get("min") is not None:
                e["min"] = (e["min"] or 0) + j["min"]
            e["ult"] = max(e["ult"], j.get("ult") or "")
            if j.get("conq") and not e["conq"]:
                e["conq"] = j["conq"]
    for e in out:
        t = lista.get(e["k"])
        e["tid"], e["sit"] = (t["id"], situacao(t)) if t else ("", "")
    out.sort(key=lambda e: e["nome"].lower())
    out.sort(key=lambda e: e["ult"], reverse=True)  # estável: no mesmo dia (e sem dia, no fim), pelo nome
    return out


def horas_txt(m):
    if m is None:
        return ""
    if m < 60:
        return f"{m} min" if m else "não jogou"
    h = m / 60
    return f"{h:.0f} h" if h >= 10 else f"{h:.1f} h".replace(".", ",")


def linha(e):
    """«Rio de Pedra — Steam, Epic · 12 h · jogou em 2026-12-03 · 10 de 40 conquistas · na lista: Quero jogar»."""
    p = [", ".join(NOMES.get(x, x) for x in e["lojas"])]
    if horas_txt(e["min"]):
        p.append(horas_txt(e["min"]))
    if e["ult"]:
        p.append(f"jogou em {e['ult']}")
    if e["conq"]:
        p.append(f"{e['conq'][0]} de {e['conq'][1]} conquistas")
    if e["sit"]:
        p.append("na lista: " + SIT[e["sit"]])
    return f"{e['nome']} — " + " · ".join(p)


def texto(jogos, estados, busca="", loja="", limite=40):
    """A ferramenta biblioteca: o resumo de cada loja e os jogos (com busca, os que têm o texto; com loja, os dela)."""
    linhas = []
    for s in estados:
        if s["ligada"]:
            linhas.append(f"{s['nome']}: " + (f"{s['jogos']} jogos" if s["conectada"] else "não conectada") + (f" ({s['erro']})" if s.get("erro") else "")
                          + (f", atualizada em {s['em'][:10]}" if s.get("em") else ""))
    alvo = norm(busca)
    sel = [e for e in jogos if (not alvo or alvo in e["k"]) and (not loja or loja in e["lojas"])]
    linhas.append(f"{len(sel)} jogos" + (f" com «{busca}»" if busca else "") + (f" na {NOMES.get(loja, loja)}" if loja else "") + " na Biblioteca"
                  + (f" (os {limite} jogados por último):" if len(sel) > limite else ":"))
    linhas += [f"- {linha(e)}" for e in sel[:limite]]
    linhas.append("A Biblioteca não é a lista da casa: para pôr um jogo em Quero jogar, use adicionar; para Jogando, marcar com jogando.")
    return "\n".join(linhas)
