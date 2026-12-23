data: 2026-12-23
titulo: O que é um harness
resumo: O código em volta do modelo que o transforma em agente: laço, ferramentas, contexto, permissões e checagens. E por que ele pesa tanto quanto o modelo.

Um modelo sozinho só recebe texto e devolve texto. O **harness** (em português, algo como "arnês" ou estrutura de controle) é todo o software em volta dele que o faz trabalhar como agente. É o que decide o que o modelo vê, o que ele pode fazer e quando parar.

## O que um harness normalmente faz

- **Laço do agente**: chama o modelo, executa as ferramentas que ele pediu, devolve os resultados e repete até a tarefa acabar ou um limite ser atingido.
- **Ferramentas**: define e executa leitura de arquivos, shell, busca, navegador e integrações como servidores MCP.
- **Contexto**: monta o prompt, carrega instruções do projeto, resume ou descarta histórico antigo para caber na janela.
- **Permissões e segurança**: pede confirmação antes de ações arriscadas, restringe diretórios e rede.
- **Verificação**: roda testes, linters ou checagens e reenvia o erro ao modelo.
- **Registro**: guarda logs, contagem de tokens e custo.

## Exemplos

Ferramentas de programação com agentes, como o Claude Code, o Codex CLI e assistentes embutidos em editores, são cada uma um harness em volta de um ou mais modelos. Os tutoriais deste site sobre [multiagentes](../tutoriais/multiagentes-em-python.html) e [ferramentas do zero](../tutoriais/ferramentas-do-zero.html) constroem harnesses mínimos.

## Por que importa

Dois produtos com o mesmo modelo podem se comportar de forma muito diferente porque o harness muda as ferramentas, o contexto e as regras de parada. Por isso, ao avaliar um agente, avalie o conjunto: modelo mais harness. Isso é o que as [evals](../tutoriais/avaliar-agente-com-evals.html) medem.

## Limite da definição

O termo ainda não tem definição única. Algumas pessoas o usam para o laço e as ferramentas, outras para todo o software em volta do modelo, como fizemos aqui.

Veja também: [O que é um token](o-que-e-token.html) e [Entrada e saída de tokens](entrada-e-saida-de-tokens.html).
