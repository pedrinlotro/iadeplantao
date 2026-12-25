data: 2026-12-25
titulo: Cache de prompt
resumo: Guardar o início repetido de um prompt para que a API não o processe de novo a cada chamada. Veja o que entra no cache, quanto tempo ele dura, o que o invalida e como o custo muda.

O **cache de prompt** (prompt caching) permite que a API retome o processamento a partir de um prefixo que já viu antes. A documentação da Claude diz que isso reduz o tempo de processamento e o custo em tarefas repetitivas ou com partes constantes, como um prompt de sistema longo, documentos de referência ou o histórico de uma conversa.

## Como funciona

O cache cobre o prefixo do prompt, na ordem **ferramentas, sistema e mensagens**, até o bloco marcado com `cache_control`. Há dois jeitos de marcar, segundo a documentação:

- **Automático**: um único campo `cache_control` no nível superior da requisição. O ponto de corte vai para o último bloco que pode ser guardado e avança conforme a conversa cresce.
- **Explícito**: `cache_control` colocado direto em blocos individuais, para controle fino.

Podem entrar no cache definições de ferramentas, blocos de sistema, texto de usuário e de assistente, imagens e documentos em turnos do usuário, e blocos `tool_use` e `tool_result`. Blocos de raciocínio (thinking) não aceitam `cache_control` diretamente.

## Quanto tempo dura

Por padrão, o cache dura 5 minutos, e cada uso do conteúdo guardado renova esse prazo sem custo extra. Existe também a opção de 1 hora (`"ttl": "1h"`), com custo adicional na escrita.

## Quanto custa

Segundo a documentação, em relação ao preço base dos tokens de entrada:

- escrever no cache com TTL de 5 minutos custa 1,25 vez;
- escrever com TTL de 1 hora custa 2 vezes;
- ler do cache custa 0,1 vez, com exceções por modelo indicadas em nota da tabela (por exemplo, 0,05 vez em modelos como o Opus 5.6 e o Sonnet 5.6).

Preços mudam: confira a tabela atual na [página oficial de prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) antes de fazer contas.

## Limites e pegadinhas

- **Tamanho mínimo**: existe um mínimo de tokens para um prefixo ser guardado, e ele varia por modelo (a tabela da documentação vai de 512 a 4.096 tokens). Abaixo do mínimo, a API processa o prompt sem cache e não devolve erro.
- **Invalidação**: mudar as definições de ferramentas invalida o cache de ferramentas, de sistema e de mensagens. Ligar ou desligar busca na web, citações ou a configuração de velocidade invalida sistema e mensagens. Mudar `tool_choice` ou incluir imagens invalida as mensagens. Uma mudança em um nível invalida esse nível e todos os seguintes.
- **Como saber se funcionou**: se `cache_creation_input_tokens` e `cache_read_input_tokens`, na resposta, forem os dois zero, o prompt não foi guardado.
- **Pontos de corte**: automático e explícito disputam o mesmo limite de pontos; a documentação descreve os casos que retornam erro 400, como combinar TTLs diferentes.

## Na prática

Coloque o que não muda (ferramentas, instruções, documentos de referência) no começo e o que muda (a pergunta do momento) no fim. Qualquer alteração no começo derruba o cache do que vem depois.

Veja também: [Janela de contexto](janela-de-contexto.html), [Entrada e saída de tokens](entrada-e-saida-de-tokens.html) e [O que é um harness](o-que-e-harness.html), que costuma ser quem decide o que fica no prefixo.
