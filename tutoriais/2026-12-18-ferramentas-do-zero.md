titulo: Ferramentas (tool use) do zero: o laço que transforma um modelo em agente
resumo: Um laço de 30 linhas em Python que deixa o modelo pedir funções, executa e devolve o resultado, com limite de passos e tratamento de erro.

Todo agente de código, de pesquisa ou de atendimento repousa no mesmo mecanismo: o modelo não executa nada, ele **pede** que o seu programa execute uma função e espera o resultado. Entender esse laço ajuda a depurar qualquer framework.

## O problema

Um modelo sozinho só gera texto. Para consultar um banco, ler um arquivo ou somar números com precisão, ele precisa de ferramentas. O seu código faz três coisas: descreve as ferramentas ao modelo, executa o que ele pedir e devolve a saída.

## O passo a passo

1. **Registre as ferramentas** num dicionário com nome, descrição e função.
2. **Pergunte ao modelo** passando o histórico e as descrições.
3. **Se ele pedir uma ferramenta**, execute e acrescente o resultado ao histórico. Se ele der a resposta final, termine.
4. **Limite os passos**, para o laço não rodar para sempre.
5. **Devolva erros ao modelo** em vez de derrubar o programa: ele costuma se corrigir.

## O código

O formato das mensagens abaixo é inventado para este tutorial. Cada fornecedor define o seu próprio formato de pedido de ferramenta, então consulte a documentação do que você usar e adapte apenas a função `modelo`. O laço em si muda pouco.

```python
import json

# 1. Ferramentas: funções comuns com nome, descrição e função.
def somar(a, b):
    return a + b

def ler_nota(nome):
    notas = {"ana": 8.5, "bia": 9.0}
    if nome not in notas:
        raise KeyError(f"sem nota para {nome}")
    return notas[nome]

FERRAMENTAS = {
    "somar": {"descricao": "Soma dois números", "funcao": somar},
    "ler_nota": {"descricao": "Devolve a nota de uma pessoa", "funcao": ler_nota},
}

# 2. O laço: pergunta ao modelo, executa o pedido, devolve o resultado.
def agente(pergunta, modelo, max_passos=5):
    historico = [{"papel": "usuario", "texto": pergunta}]
    for _ in range(max_passos):
        resposta = modelo(historico, {k: v["descricao"] for k, v in FERRAMENTAS.items()})
        if "final" in resposta:
            return resposta["final"]
        pedido = resposta["ferramenta"]
        historico.append({"papel": "modelo", "texto": json.dumps(resposta)})
        if pedido["nome"] not in FERRAMENTAS:      # nome inventado
            saida = f"erro: ferramenta {pedido['nome']} não existe"
        else:
            try:
                saida = FERRAMENTAS[pedido["nome"]]["funcao"](**pedido["args"])
            except Exception as erro:               # devolve o erro ao modelo
                saida = f"erro: {erro}"
        historico.append({"papel": "ferramenta", "texto": str(saida)})
    return "parei: limite de passos atingido"

# 3. Modelo simulado, só para testar o laço sem gastar nada.
def modelo_falso(historico, ferramentas):
    n = sum(1 for h in historico if h["papel"] == "ferramenta")
    if n == 0:
        return {"ferramenta": {"nome": "ler_nota", "args": {"nome": "ana"}}}
    if n == 1:
        return {"ferramenta": {"nome": "ler_nota", "args": {"nome": "bia"}}}
    if n == 2:
        a, b = (float(h["texto"]) for h in historico if h["papel"] == "ferramenta")
        return {"ferramenta": {"nome": "somar", "args": {"a": a, "b": b}}}
    return {"final": f"A soma das notas é {historico[-1]['texto']}"}

def modelo_teimoso(historico, ferramentas):
    return {"ferramenta": {"nome": "ler_nota", "args": {"nome": "zé"}}}

if __name__ == "__main__":
    print(agente("Some as notas de Ana e Bia", modelo_falso))
    print(agente("Nota do Zé", modelo_teimoso))
```

## Teste sem gastar

Este tutorial **não usa nenhuma API paga**: o código foi executado com o `modelo_falso`, que pede as duas notas e depois a soma, e com o `modelo_teimoso`, que insiste numa pessoa inexistente. Saída obtida:

```
A soma das notas é 17.5
parei: limite de passos atingido
```

O segundo caso mostra a trava funcionando: o erro volta ao modelo a cada passo e, como ele não muda de ideia, o limite encerra o laço.

## Limites e custos

- **Custo.** Cada volta do laço é uma chamada ao modelo com o histórico inteiro, então o custo cresce a cada passo. Mantenha `max_passos` baixo.
- **Nunca execute às cegas.** Valide nomes e argumentos antes de chamar a função. Ferramentas que escrevem, apagam ou gastam dinheiro merecem confirmação humana.
- **O modelo pode inventar.** Ele pode pedir uma ferramenta que não existe ou argumentos errados. O código trata isso como erro comum e devolve o texto do erro.
- **Este exemplo é mínimo.** Falta paralelismo, tempo limite por ferramenta e registro das chamadas, que você vai querer em produção.
