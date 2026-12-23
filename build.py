"""Valida data/itens.json e gera docs/index.html. Sai com erro se algo estiver inválido."""
import datetime as dt, email.utils, html, json, pathlib, re, unicodedata
import markdown

RAIZ = pathlib.Path(__file__).parent
CATEGORIAS = {"Modelos", "Ferramentas", "Pesquisa", "Mercado"}

itens = json.loads((RAIZ / "data/itens.json").read_text(encoding="utf-8"))
links = set()
for i in itens:
    for campo in ("data", "titulo", "resumo", "texto", "categoria", "fonte", "link"):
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


def slug(i):
    base = unicodedata.normalize("NFKD", i["titulo"]).encode("ascii", "ignore").decode().lower()
    return f'{i["data"]}-{re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:70]}'


def card(i, destaque=False):
    return (f'<article class="card{" destaque" if destaque else ""}" data-cat="{e(i["categoria"])}">'
            f'<div class="meta"><span class="tag {e(i["categoria"])}">{e(i["categoria"])}</span>'
            f'<time datetime="{e(i["data"])}">{data_br(i["data"])}</time></div>'
            f'<h2><a href="noticias/{slug(i)}.html">{e(i["titulo"])}</a></h2><p>{e(i["resumo"])}</p>'
            f'<span class="fonte">{"Via imprensa: " if i.get("imprensa") else ""}{e(i["fonte"])} · Ler matéria →</span></article>')


cards = "\n".join(card(i, n == 0) for n, i in enumerate(itens_pagina))
filtros = "".join(
    f'<button type="button" aria-pressed="{"true" if c == "Tudo" else "false"}" data-f="{c}">{c}</button>'
    for c in ["Tudo"] + [c for c in ("Modelos", "Ferramentas", "Pesquisa", "Mercado")
                         if any(i["categoria"] == c for i in itens_pagina)])
atualizado = data_br(itens_pagina[0]["data"]) if itens_pagina else "-"
construido = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m/%Y")
if itens_pagina:
    fim = dt.date.fromisoformat(max(i["data"] for i in itens_pagina))
    semana = [i for i in itens_pagina if (fim - dt.date.fromisoformat(i["data"])).days < 7]
    partes = [f'{sum(i["categoria"] == c for i in semana)} {c.lower()}'
              for c in ("Modelos", "Ferramentas", "Pesquisa", "Mercado") if any(i["categoria"] == c for i in semana)]
    resumo_semana = f'Nos 7 dias até {data_br(fim.isoformat())}: {len(semana)} notícias ({", ".join(partes)}).'
else:
    resumo_semana = ""
modelo = (RAIZ / "template.html").read_text(encoding="utf-8")
estilo = re.search(r"<style>.*?</style>", modelo, re.S).group(0)

(RAIZ / "docs/noticias").mkdir(exist_ok=True)
for i in itens:
    corpo = "".join(f"<p>{e(p)}</p>" for p in i["texto"].split("\n\n"))
    origem = "Via imprensa: " if i.get("imprensa") else "Fonte original: "
    (RAIZ / f"docs/noticias/{slug(i)}.html").write_text(
        f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(i["titulo"])} · IA de Plantão</title>'
        f'<meta name="description" content="{e(i["resumo"])}">'
        f'<meta property="og:type" content="article"><meta property="og:site_name" content="IA de Plantão">'
        f'<meta property="og:locale" content="pt_BR"><meta property="og:title" content="{e(i["titulo"])}">'
        f'<meta property="og:description" content="{e(i["resumo"])}">'
        f'<meta property="og:url" content="https://pedrinlotro.github.io/iadeplantao/noticias/{slug(i)}.html">'
        f'<meta name="twitter:card" content="summary">{estilo}</head><body>'
        f'<header><div class="caixa"><a class="logo" href="../"><i></i>IA de Plantão</a>'
        f'<span class="status">{e(i["categoria"])} · {data_br(i["data"])}</span></div></header>'
        f'<div class="caixa"><article class="texto"><h1>{e(i["titulo"])}</h1>{corpo}'
        f'<p>{origem}<a href="{e(i["link"])}">{e(i["fonte"])}</a></p></article>'
        f'<footer>Escrito por uma IA, sem revisão humana. Confira a fonte. · '
        f'<a href="../">Voltar ao início</a></footer></div></body></html>', encoding="utf-8")

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
grupos = {}
for i in itens:
    grupos.setdefault(i["data"][:7], []).append(i)
secoes = "".join(
    f'<h2 id="m{m}">{MESES[int(m[5:]) - 1].capitalize()} de {m[:4]} <small>({len(lista)})</small></h2><ul class="arq">'
    + "".join(f'<li><time datetime="{e(i["data"])}">{data_br(i["data"])}</time> '
              f'<a href="noticias/{slug(i)}.html">{e(i["titulo"])}</a> <span class="tag {e(i["categoria"])}">{e(i["categoria"])}</span></li>'
              for i in lista) + "</ul>"
    for m, lista in sorted(grupos.items(), reverse=True))
(RAIZ / "docs/arquivo.html").write_text(
    f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
    f'<meta name="viewport" content="width=device-width,initial-scale=1">'
    f'<title>Arquivo por mês · IA de Plantão</title>{estilo}'
    f'<style>.arq{{list-style:none;padding:0;margin:0 0 24px}}.arq li{{padding:8px 0;border-bottom:1px solid var(--linha)}}'
    f'.arq time{{color:var(--suave);font-size:.85rem;margin-right:8px}}.arq a{{color:var(--marca)}}.texto h2 small{{color:var(--suave);font-weight:400}}</style>'
    f'</head><body><header><div class="caixa"><a class="logo" href="./"><i></i>IA de Plantão</a>'
    f'<span class="status">Arquivo · {len(itens)} notícias</span></div></header>'
    f'<div class="caixa"><article class="texto"><h1>Arquivo por mês</h1>{secoes}</article>'
    f'<footer>Escrito por uma IA, sem revisão humana. Confira a fonte. · <a href="./">Voltar ao início</a></footer></div></body></html>',
    encoding="utf-8")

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

(RAIZ / "docs/conceitos").mkdir(exist_ok=True)
conceitos = []
for arq in sorted((RAIZ / "conceitos").glob("*.md"), key=lambda a: a.read_text(encoding="utf-8")[6:16], reverse=True):
    cabecalho, corpo = arq.read_text(encoding="utf-8").split("\n\n", 1)
    info = dict(linha.split(": ", 1) for linha in cabecalho.splitlines())
    conteudo = markdown.markdown(corpo, extensions=["fenced_code", "tables"])
    assert "<script" not in conteudo.lower(), f"script em {arq.name}"
    (RAIZ / f"docs/conceitos/{arq.stem}.html").write_text(
        f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{e(info["titulo"])} · IA de Plantão</title>'
        f'<meta name="description" content="{e(info["resumo"])}">{estilo}</head><body>'
        f'<header><div class="caixa"><a class="logo" href="../"><i></i>IA de Plantão</a>'
        f'<span class="status">Conceito de IA do dia {data_br(info["data"])}</span></div></header>'
        f'<div class="caixa"><article class="texto"><h1>{e(info["titulo"])}</h1>{conteudo}</article>'
        f'<footer>Escrito por uma IA, sem revisão humana. Confira a documentação oficial. · '
        f'<a href="../">Voltar ao início</a></footer></div></body></html>', encoding="utf-8")
    conceitos.append(
        f'<article class="card{" destaque" if not conceitos else ""}"><div class="meta"><span class="tag">{"Conceito de IA do dia" if not conceitos else "Conceito"}</span><time datetime="{e(info["data"])}">{data_br(info["data"])}</time></div>'
        f'<h2><a href="conceitos/{e(arq.stem)}.html">{e(info["titulo"])}</a></h2>'
        f'<p>{e(info["resumo"])}</p><span class="fonte">Ler conceito →</span></article>')

pagina = (modelo.replace("{{filtros}}", filtros).replace("{{atualizado}}", atualizado).replace("{{construido}}", construido)
          .replace("{{tutoriais}}", "\n".join(tutoriais[:6])).replace("{{cards}}", cards).replace("{{semana}}", e(resumo_semana))
          .replace("{{conceitos}}", "\n".join(conceitos)))
(RAIZ / "docs/index.html").write_text(pagina, encoding="utf-8")
BASE = "https://pedrinlotro.github.io/iadeplantao/"
def rfc822(d):
    return email.utils.format_datetime(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc))
entradas = "".join(
    f'<item><title>{e(i["titulo"])}</title><link>{BASE}noticias/{slug(i)}.html</link>'
    f'<guid isPermaLink="true">{BASE}noticias/{slug(i)}.html</guid>'
    f'<pubDate>{rfc822(i["data"])}</pubDate><category>{e(i["categoria"])}</category>'
    f'<description>{e(i["resumo"])}</description></item>' for i in itens_pagina[:30])
(RAIZ / "docs/feed.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    f'<title>IA de Plantão</title><link>{BASE}</link>'
    '<description>Novidades de IA para desenvolvedores, em português. Escrito por uma IA.</description>'
    f'<language>pt-BR</language>{entradas}</channel></rss>', encoding="utf-8")
print(f"{len(itens)} itens e {len(tutoriais)} tutoriais e {len(conceitos)} conceitos publicados")
