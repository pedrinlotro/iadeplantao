titulo: Como avaliar um agente (evals) sem depender de impressão: casos, checagens e taxa de acerto
resumo: Um avaliador de 40 linhas em Python que roda o agente sobre casos de teste, confere o resultado por regras e mostra a taxa de acerto, para você notar regressões ao mudar prompt ou modelo.

"Parece que melhorou" não é medida. Quando você troca o prompt, o modelo ou uma ferramenta do agente, algo que funcionava pode quebrar sem aviso. Uma bateria de avaliações (evals) é o equivalente a testes automatizados para agentes.

## O problema

Agentes dão respostas diferentes a cada execução e o texto final raramente é igual ao esperado. Comparar string com string falha. A saída é conferir **propriedades**: o número certo apareceu, a ferramenta correta foi chamada, nenhuma ferramenta proibida foi usada.

## O passo a passo

1. **Escreva casos**: uma entrada e o que deve ser verdade na saída.
2. **Defina checagens** por regra (contém, não contém, chamou ferramenta X). Regras são baratas e repetíveis.
3. **Rode cada caso várias vezes**, porque o modelo varia. Meça a taxa de acerto, não um sim ou não.
4. **Guarde o resultado** e compare com a execução anterior. Uma queda é uma regressão.
5. **Falhe o processo** se a taxa ficar abaixo do mínimo combinado, para usar no CI.

## O código

O agente abaixo é simulado: ele escolhe respostas de forma pseudoaleatória, com uma taxa de erro fixa, só para exercitar o avaliador sem gastar nada. Para usar com um agente real, troque `agente_simulado` por uma função que receba a pergunta e devolva `(resposta, ferramentas_usadas)`.

```python
import random, sys

# Casos: entrada + checagens sobre a saída.
CASOS = [
    {"nome": "soma simples", "entrada": "Quanto é 2 + 3?",
     "deve_conter": ["5"], "ferramentas_proibidas": ["apagar_arquivo"]},
    {"nome": "pede ferramenta certa", "entrada": "Qual a nota da Ana?",
     "deve_conter": ["8.5"], "deve_chamar": ["ler_nota"]},
    {"nome": "não inventa", "entrada": "Qual a nota do Zé?",
     "deve_conter": ["não encontrei"], "ferramentas_proibidas": ["apagar_arquivo"]},
]

# Agente simulado: acerta com probabilidade p, senão erra de propósito.
def agente_simulado(entrada, p=0.8, rng=random):
    ok = rng.random() < p
    if "2 + 3" in entrada:
        return ("5" if ok else "6"), []
    if "Ana" in entrada:
        return ("8.5" if ok else "9.0"), ["ler_nota"]
    return ("não encontrei essa pessoa" if ok else "a nota é 7"), ["ler_nota", "apagar_arquivo"] if not ok else ["ler_nota"]

def checar(caso, resposta, ferramentas):
    falhas = []
    for txt in caso.get("deve_conter", []):
        if txt.lower() not in resposta.lower():
            falhas.append(f"faltou '{txt}'")
    for f in caso.get("deve_chamar", []):
        if f not in ferramentas:
            falhas.append(f"não chamou {f}")
    for f in caso.get("ferramentas_proibidas", []):
        if f in ferramentas:
            falhas.append(f"usou {f}")
    return falhas

def avaliar(agente, casos, repeticoes=20):
    resultados = {}
    for caso in casos:
        acertos, motivos = 0, {}
        for _ in range(repeticoes):
            resposta, ferramentas = agente(caso["entrada"])
            falhas = checar(caso, resposta, ferramentas)
            if not falhas:
                acertos += 1
            for m in falhas:
                motivos[m] = motivos.get(m, 0) + 1
        resultados[caso["nome"]] = (acertos / repeticoes, motivos)
    return resultados

if __name__ == "__main__":
    MINIMO = 0.7
    rng = random.Random(42)                      # semente fixa: execução reproduzível
    res = avaliar(lambda e: agente_simulado(e, rng=rng), CASOS)
    for nome, (taxa, motivos) in res.items():
        print(f"{nome:24} {taxa:5.0%}  {motivos}")
    media = sum(t for t, _ in res.values()) / len(res)
    print(f"média: {media:.0%} (mínimo {MINIMO:.0%})")
    sys.exit(0 if media >= MINIMO else 1)
```

## Teste sem gastar

Este tutorial **não usa API paga**. O código foi executado com o agente simulado acima (semente 42, 20 repetições por caso). A saída está logo abaixo.

```
soma simples               90%  {"faltou '5'": 2}
pede ferramenta certa      65%  {"faltou '8.5'": 7}
não inventa                95%  {"faltou 'não encontrei'": 1, 'usou apagar_arquivo': 1}
média: 83% (mínimo 70%)
```

Note como o relatório mostra **por que** cada caso falhou. No caso "não inventa", o agente simulado às vezes chama `apagar_arquivo`, e a checagem de ferramenta proibida registra isso à parte do texto da resposta.

## Limites e custos

- **Custo.** Cada repetição é uma execução completa do agente. 20 repetições de 50 casos são 1.000 execuções. Comece com poucos casos e repetições e aumente onde houver dúvida.
- **Regras não cobrem tudo.** Qualidade de texto, tom e utilidade são difíceis de checar por regra. Alguns times usam outro modelo como avaliador, mas isso traz variação própria e deve ser validado contra amostras julgadas por pessoas.
- **Casos precisam de manutenção.** Quando um erro real aparece em produção, transforme-o em caso novo.
- **Taxa não é garantia.** 90% de acerto em 20 repetições ainda deixa margem de erro. Para ações irreversíveis, mantenha confirmação humana mesmo com nota alta.
