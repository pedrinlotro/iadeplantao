data: 2026-12-26
titulo: Alucinação
resumo: Quando o modelo escreve algo incorreto ou incoerente com o contexto, com ar de certeza. Veja o que a documentação da Claude recomenda para reduzir o problema e por que nenhuma técnica o elimina.

**Alucinação** é o nome dado ao fenômeno em que um modelo de linguagem gera texto factualmente incorreto ou inconsistente com o contexto que recebeu. A documentação da Claude, na página sobre como reduzir alucinações, diz que isso pode acontecer até com os modelos mais avançados e que prejudica a confiabilidade de soluções baseadas em IA.

## Por que importa para quem desenvolve

O texto errado costuma sair com o mesmo tom do texto certo. Por isso, em qualquer sistema que dependa da resposta (resumo de contrato, atendimento, análise de documentos), é preciso tratar a verificação como parte do projeto, não como detalhe.

## O que a documentação recomenda

A página lista sete técnicas. Três são chamadas de básicas:

- **Permitir que o modelo diga "não sei"**: autorizar de forma explícita a admitir incerteza. A documentação afirma que isso pode reduzir bastante a informação falsa.
- **Usar citações literais como base**: em tarefas com documentos longos (a página cita mais de 20 mil tokens), pedir primeiro os trechos exatos e só depois a tarefa, para que a resposta se apoie no texto real.
- **Verificar com citações**: pedir que cada afirmação venha com citação e fonte. O modelo também pode procurar um trecho de apoio para cada afirmação e, se não achar, retirá-la.

As outras quatro são chamadas de avançadas:

- **Verificação da cadeia de raciocínio**: com o thinking resumido ativado, ler os blocos de raciocínio quando a resposta parecer errada, para achar premissas ou lógica falhas.
- **Verificação best-of-N**: rodar o mesmo prompt várias vezes e comparar. Diferenças entre as saídas podem indicar alucinação.
- **Refinamento iterativo**: usar a saída como entrada de perguntas de acompanhamento para checar ou expandir afirmações anteriores.
- **Restrição de conhecimento externo**: instruir o modelo a usar só os documentos fornecidos, e não conhecimento geral.

## Um exemplo de prompt

Para um relatório de análise, algo como: "Use apenas os trechos citados do documento. Se não houver trecho que sustente uma afirmação, escreva que não há informação suficiente em vez de supor."

## Limite

A própria documentação avisa que essas técnicas reduzem bastante as alucinações, mas não as eliminam, e que informação crítica deve sempre ser validada, principalmente em decisões de alto risco. Em produção, combine as técnicas com testes: veja as [evals](../tutoriais/avaliar-agente-com-evals.html).

Fonte: [Reduce hallucinations, documentação da Claude](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations).

Veja também: [Janela de contexto](janela-de-contexto.html) e [Cache de prompt](cache-de-prompt.html).
