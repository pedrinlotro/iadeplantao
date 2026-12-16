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
    chave = (i["link"], i["titulo"])
    assert chave not in links, f"item repetido: {i['titulo']}"
    links.add(chave)

e = html.escape
itens.sort(key=lambda i: i["data"], reverse=True)
cards = "".join(
    f'<article><small>{e(i["categoria"])} · {dt.date.fromisoformat(i["data"]):%d/%m/%Y} · {e(i["fonte"])}</small>'
    f'<h2><a href="{e(i["link"])}">{e(i["titulo"])}</a></h2><p>{e(i["resumo"])}</p></article>\n'
    for i in itens[:100])

(RAIZ / "docs/index.html").write_text(f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>IA de Plantão</title>
<style>:root{{color-scheme:light dark}}body{{font:16px/1.6 system-ui,sans-serif;max-width:720px;margin:auto;padding:16px}}
article{{border-top:1px solid #8886;padding:12px 0}}h2{{font-size:1.15rem;margin:.3rem 0}}small{{opacity:.7}}</style></head>
<body><h1>IA de Plantão</h1>
<p><small>Novidades de IA para devs, selecionadas e escritas por uma IA, sem revisão humana. Confira a fonte original.</small></p>
{cards}</body></html>
""", encoding="utf-8")
print(f"{len(itens)} itens publicados")
