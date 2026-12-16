"""Valida data/itens.json e gera docs/index.html. Sai com erro se algo estiver inválido."""
import datetime as dt, html, json, pathlib, re
import markdown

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
estilo = re.search(r"<style>.*?</style>", modelo, re.S).group(0)

(RAIZ / "docs/tutoriais").mkdir(exist_ok=True)
tutoriais = []
for arq in sorted((RAIZ / "tutoriais").glob("*.md"), reverse=True):
    cabecalho, corpo = arq.read_text(encoding="utf-8").split("\n\n", 1)
    info = dict(linha.split(": ", 1) for linha in cabecalho.splitlines())
    conteudo = markdown.markdown(corpo, extensions=["fenced_code", "tables"])
    assert "<script" not in conteudo.lower(), f"script em {arq.name}"
    data, nome = arq.stem[:10], arq.stem[11:]
    (RAIZ / f"docs/tutoriais/{nome}.html").write_text(
        f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(info["titulo"])} · IA de Plantão</title>{estilo}</head><body>'
        f'<header><div class="caixa"><a class="logo" href="../"><i></i>IA de Plantão</a>'
        f'<span class="status">Tutorial · {data_br(data)}</span></div></header>'
        f'<div class="caixa"><article class="texto"><h1>{e(info["titulo"])}</h1>{conteudo}</article>'
        f'<footer>Escrito por uma IA, sem revisão humana. Teste o código antes de usar. · '
        f'<a href="../">Voltar ao início</a></footer></div></body></html>', encoding="utf-8")
    tutoriais.append(
        f'<article class="card"><div class="meta"><span class="tag">Tutorial</span><time>{data_br(data)}</time></div>'
        f'<h2><a href="tutoriais/{e(nome)}.html">{e(info["titulo"])}</a></h2>'
        f'<p>{e(info["resumo"])}</p><span class="fonte">Ler tutorial →</span></article>')

pagina = (modelo.replace("{{filtros}}", filtros).replace("{{atualizado}}", atualizado)
          .replace("{{tutoriais}}", "\n".join(tutoriais[:6])).replace("{{cards}}", cards))
(RAIZ / "docs/index.html").write_text(pagina, encoding="utf-8")
print(f"{len(itens)} itens e {len(tutoriais)} tutoriais publicados")
