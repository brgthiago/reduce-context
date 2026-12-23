---
name: reduce-context
description: Comprime mensagens e prompts do usuário usando o modelo NVIDIA Nemotron 550B para reduzir o contexto e economizar tokens mantendo o valor semântico. Use quando o usuário pedir para reduzir contexto, comprimir um prompt ou otimizar uma mensagem antes de enviar para uma IA.
---

# Reduce Context

Sempre que o usuário quiser reduzir o tamanho ou o contexto de uma mensagem mantendo o mesmo valor semântico:

1. Chame a ferramenta MCP `reduce_context` do servidor `reduce-context-mcp` passando:
   - `message`: o texto original enviado pelo usuário.
   - `aggressiveness`: `"low"`, `"medium"` (padrão) ou `"high"`, conforme pedido.
   - `preserve_code`: `true` (padrão) para manter blocos de código, caminhos e identificadores intactos.
2. Se a ferramenta retornar erro indicando que a chave de API não está configurada, oriente o usuário a informar a chave de API do Nemotron para configurá-la via `config_api_nemotron`.
3. Apresente a mensagem comprimida pronta para uso junto com o percentual de redução obtido.
