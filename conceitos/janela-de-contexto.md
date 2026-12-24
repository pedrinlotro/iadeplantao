data: 2026-12-24
titulo: Janela de contexto
resumo: Tudo o que o modelo consegue consultar ao gerar uma resposta, incluindo a própria resposta. Entenda o que entra na conta, o que acontece quando estoura e por que mais contexto nem sempre é melhor.

A **janela de contexto** é o conjunto de todo o texto que um modelo de linguagem pode consultar ao gerar uma resposta, incluindo a resposta que ele mesmo está escrevendo. A documentação da Claude a descreve como a "memória de trabalho" do modelo, algo diferente dos dados de treinamento: o que está fora da janela, o modelo simplesmente não vê naquela chamada.

## O que entra na conta

O tamanho da janela é medido em [tokens](o-que-e-token.html). Segundo a documentação da Claude, contam para ela:

- o prompt de sistema e todas as mensagens da conversa, incluindo resultados de ferramentas, imagens e documentos;
- as definições das ferramentas;
- a saída do modelo, inclusive os tokens de raciocínio quando o pensamento estendido está ligado.

Ou seja, entrada e saída dividem o mesmo espaço (veja [Entrada e saída de tokens](entrada-e-saida-de-tokens.html)). Mesmo com cache de prompt, os trechos em cache continuam ocupando a janela: o cache muda o que você paga por esses tokens, não se eles contam.

## O que acontece quando estoura

Segundo a mesma documentação, se só a entrada já passa do limite, a API devolve o erro 400 `invalid_request_error` ("prompt is too long"). Nos modelos Claude 4.5 e posteriores, se entrada mais `max_tokens` passar da janela, a requisição é aceita e a geração para com `stop_reason: "model_context_window_exceeded"` ao chegar no limite. Em modelos mais antigos, esse caso gera erro de validação. Outros provedores têm regras próprias, então confira a documentação do que você usa.

## Quanto cabe

O tamanho varia por modelo e muda com o tempo. A página da Claude diz que a maioria dos modelos tem janela de 1 milhão de tokens e manda consultar a tabela de modelos para o número de cada um; ela também menciona modelos com 200 mil. Preços e limites mudam: consulte a tabela de modelos e a página de preços do provedor antes de planejar custos.

## Mais contexto nem sempre é melhor

A documentação chama de **context rot** o fenômeno em que, conforme o número de tokens cresce, a precisão e a lembrança do modelo diminuem. Por isso, escolher o que colocar na janela importa tanto quanto o espaço disponível. Na prática, isso significa mandar só o que a tarefa precisa, resumir histórico antigo e limpar resultados de ferramentas que já não servem.

## O que fazer em conversas longas

A documentação cita duas famílias de técnicas: a **compactação** (compaction), que resume partes antigas da conversa no servidor para ela continuar além do limite (em beta, para modelos Claude 4.6 e posteriores, segundo a página), e a **edição de contexto** (context editing), que limpa resultados de ferramentas e blocos de raciocínio de turnos anteriores. Em agentes, quem faz esse trabalho é o [harness](o-que-e-harness.html).

Fonte: [Context windows, documentação da Claude](https://platform.claude.com/docs/en/build-with-claude/context-windows).

Veja também: [O que é um token](o-que-e-token.html).
