titulo: Seu primeiro sistema multiagente em Python, sem framework
resumo: Um orquestrador divide a tarefa, agentes trabalham em paralelo e um revisor junta tudo, em menos de 40 linhas.

Antes de adotar um framework, vale montar o padrão na mão. O mais útil para começar é o **orquestrador e trabalhadores**:

1. O **orquestrador** quebra o objetivo em subtarefas independentes.
2. Os **trabalhadores** resolvem cada uma em paralelo, com contexto próprio.
3. O **revisor** junta as respostas e aponta contradições.

## Quando vale a pena

Use quando as partes não dependem umas das outras: analisar vários arquivos, comparar opções, pesquisar temas distintos. Se cada passo depende do anterior, um único agente costuma ser mais simples e barato.

## O código

Instale com `pip install anthropic` e defina a variável `ANTHROPIC_API_KEY`. A API é paga à parte.

```python
import json
from concurrent.futures import ThreadPoolExecutor


def claude(sistema, texto):
    import anthropic
    r = anthropic.Anthropic().messages.create(
        model="claude-haiku-5-5", max_tokens=2000,
        system=sistema, messages=[{"role": "user", "content": texto}])
    return "".join(b.text for b in r.content if b.type == "text")


def orquestrar(objetivo, llm=claude, max_agentes=4):
    plano = llm("Divida o objetivo em subtarefas independentes. "
                "Responda só com um array JSON de strings.", objetivo)
    tarefas = json.loads(plano[plano.index("["):plano.rindex("]") + 1])[:max_agentes]

    with ThreadPoolExecutor(max_workers=max_agentes) as pool:
        respostas = list(pool.map(
            lambda t: llm("Resolva apenas a sua subtarefa, de forma objetiva.",
                          f"Objetivo geral: {objetivo}\nSua subtarefa: {t}"), tarefas))

    material = "\n\n".join(f"## {t}\n{r}" for t, r in zip(tarefas, respostas))
    return llm("Você é o revisor. Una o material numa resposta só e aponte contradições.",
               f"Objetivo: {objetivo}\n\n{material}")


if __name__ == "__main__":
    print(orquestrar("Compare REST, GraphQL e gRPC para um ERP"))
```

## Teste sem gastar

O fluxo deste tutorial foi executado com o modelo falso abaixo, não com a API real.

Como o modelo entra por parâmetro, dá para testar o fluxo com um modelo falso:

```python
def falso(sistema, texto):
    if sistema.startswith("Divida"):
        return '["REST", "GraphQL", "gRPC"]'
    return texto

print(orquestrar("teste", llm=falso))
```

## Cuidados antes de produção

- **Limite os agentes.** Cada um é uma chamada paga a mais.
- **Valide o plano.** Se o JSON vier quebrado, o código acima falha; trate o erro e tente de novo.
- **Não confie na junção.** O revisor também erra. Para fatos e números, confira na fonte.
- **Dê ferramentas com parcimônia.** Um agente que só lê é bem menos arriscado que um que escreve ou apaga.
