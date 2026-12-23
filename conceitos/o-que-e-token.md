data: 2026-12-21
titulo: O que é um token
resumo: A unidade em que modelos de linguagem leem e escrevem texto, e por que ela decide custo, velocidade e o que cabe no contexto.

Um modelo de linguagem não lê letras nem palavras inteiras. Antes de qualquer cálculo, um **tokenizador** quebra o texto em pedaços chamados **tokens** e troca cada pedaço por um número. O modelo trabalha com essa sequência de números e responde com outra sequência, que vira texto de novo.

## Como um texto vira tokens

Um token pode ser uma palavra curta e comum, um pedaço de palavra longa, um sinal de pontuação, um espaço ou um trecho de código. Palavras raras, nomes próprios e termos técnicos tendem a ser divididos em mais pedaços. Cada fabricante usa o seu tokenizador, então o mesmo texto pode render quantidades diferentes de tokens em modelos diferentes. Textos em português costumam gastar mais tokens do que o equivalente em inglês, e código e JSON também pesam. Não existe uma conversão exata de palavras para tokens: para saber o número real, use o contador oferecido pelo fornecedor ou o campo de uso que a API devolve.

## Por que importa para quem desenvolve

- **Custo**: APIs cobram por token, normalmente por milhão de tokens, com preços diferentes para entrada e saída (veja [Entrada e saída de tokens](entrada-e-saida-de-tokens.html)).
- **Contexto**: cada modelo tem uma janela de contexto, o limite de tokens que consegue considerar de uma vez. Prompt, histórico, resultados de ferramentas e resposta contam juntos.
- **Velocidade**: quanto mais tokens gerados, mais tempo a resposta leva.
- **Limites de uso**: planos e contas costumam impor limites em tokens por minuto ou por período.

## Limites desta explicação

Os detalhes variam por modelo e fornecedor. Consulte a documentação oficial do modelo que você usa para janela de contexto, tokenizador e preços atuais.
