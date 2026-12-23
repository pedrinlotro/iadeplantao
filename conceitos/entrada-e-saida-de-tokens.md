data: 2026-12-22
titulo: Entrada e saída de tokens
resumo: O que conta como token de entrada, o que conta como saída, por que a saída costuma custar mais e como o histórico faz a conta crescer.

Toda chamada a um modelo tem dois lados. Tudo o que você envia é **entrada** (input). Tudo o que o modelo gera é **saída** (output). As APIs medem e cobram os dois separadamente.

## O que é entrada

Entra o prompt de sistema, o histórico da conversa, os arquivos e documentos anexados, as definições das ferramentas e os resultados que as ferramentas devolveram. Em uma conversa, o histórico inteiro costuma ser reenviado a cada turno, então a entrada cresce a cada mensagem.

## O que é saída

É o texto que o modelo escreve: a resposta, as chamadas de ferramenta e o código gerado. Em modelos com raciocínio estendido, o texto de "pensamento" também pode contar como saída, conforme as regras de cada fornecedor.

## Preço: por que a saída costuma custar mais

Em geral o preço por token de saída é maior que o de entrada. Exemplo real: na cobertura da 9to5Mac sobre o Claude Opus 5.6, os preços citados são US$ 4 por milhão de tokens de entrada e US$ 20 por milhão de saída. Isso é um exemplo de proporção, não uma regra para todos os modelos. Alguns fornecedores oferecem desconto para trechos de entrada repetidos (cache de prompt); veja a documentação do seu fornecedor.

## Como estimar o custo de uma chamada

custo = (tokens de entrada × preço de entrada) + (tokens de saída × preço de saída), com os preços divididos por 1.000.000.

Um exemplo de conta, com preços hipotéticos de US$ 4 e US$ 20 por milhão: 10.000 tokens de entrada e 1.000 de saída custam 10.000 × 4 / 1.000.000 = US$ 0,04 mais 1.000 × 20 / 1.000.000 = US$ 0,02, total de US$ 0,06.

## Dicas práticas

1. Leia o campo de uso devolvido pela API em vez de estimar.
2. Em agentes, o laço de ferramentas reenvia o contexto a cada passo; limite o número de passos.
3. Resuma ou apague histórico antigo quando a conversa fica longa.
4. Peça respostas mais curtas quando o formato permitir.

Veja também: [O que é um token](o-que-e-token.html) e [O que é um harness](o-que-e-harness.html).
