"""Valida data/itens.json e gera docs/index.html. Sai com erro se algo estiver inválido."""
import datetime as dt, html, json, pathlib

RAIZ = pathlib.Path(__file__).parent
CATEGORIAS = {"Modelos", "Ferramentas", "Pesquisa", "Mercado"}

itens = json.loads((RAIZ / "data/itens.json").read_text(encoding="utf-8"))
links = set()
for i in itens:
    for campo in ("data", "titulo", "resumo", "categoria", "fonte", "link"):
        assert i.get(campo), f"campo vazio: {campo} em {i}"
    assert i["categoria"] in CATEGORIAS, f"categoria inválida: {i['categoria']}"
    assert i["link"].startswith("https://"), f"link inválido: {i['link']}"
    assert "releasebot.io" not in i["link"], f"agregador não é fonte: {i['link']}"
    chave = (i["link"], i["titulo"])
    assert chave not in links, f"item repetido: {i['titulo']}"
    links.add(chave)

e = html.escape
itens.sort(key=lambda i: i["data"], reverse=True)
itens_pagina = itens[:100]


def data_br(d):
    return f"{dt.date.fromisoformat(d):%d/%m/%Y}"


def card(i, destaque=False):
    return (f'<article class="card{" destaque" if destaque else ""}" data-cat="{e(i["categoria"])}">'
            f'<div class="meta"><span class="tag {e(i["categoria"])}">{e(i["categoria"])}</span>'
            f'<time datetime="{e(i["data"])}">{data_br(i["data"])}</time></div>'
            f'<h2><a href="{e(i["link"])}">{e(i["titulo"])}</a></h2><p>{e(i["resumo"])}</p>'
            f'<span class="fonte">{"Via imprensa: " if i.get("imprensa") else ""}{e(i["fonte"])} ↗</span></article>')


cards = "\n".join(card(i, n == 0) for n, i in enumerate(itens_pagina))
filtros = "".join(
    f'<button type="button" aria-pressed="{"true" if c == "Tudo" else "false"}" data-f="{c}">{c}</button>'
    for c in ["Tudo"] + [c for c in ("Modelos", "Ferramentas", "Pesquisa", "Mercado")
                         if any(i["categoria"] == c for i in itens_pagina)])
atualizado = data_br(itens_pagina[0]["data"]) if itens_pagina else "-"
modelo = (RAIZ / "template.html").read_text(encoding="utf-8")
pagina = modelo.replace("{{filtros}}", filtros).replace("{{atualizado}}", atualizado).replace("{{cards}}", cards)
(RAIZ / "docs/index.html").write_text(pagina, encoding="utf-8")
print(f"{len(itens)} itens publicados")
