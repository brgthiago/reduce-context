# Reduce Context

Plugin para Antigravity que comprime mensagens e prompts usando o modelo **NVIDIA Nemotron 550B** (`nvidia/nemotron-3-ultra-550b-a55b`), mantendo o valor semântico para reduzir o contexto e economizar tokens.

## Métodos disponíveis

1. **`config_api_nemotron`**: Configura e valida a chave de API do Nemotron (NVIDIA NIM). O modelo padrão `nvidia/nemotron-3-ultra-550b-a55b` é selecionado automaticamente.
2. **`reduce_context`**: Recebe uma mensagem e a comprime mantendo a intenção semântica, requisitos técnicos e blocos de código.

## Armazenamento seguro

A chave de API é salva localmente em `~/.config/reduce-context/config.json` com permissão `0600` (acesso exclusivo do usuário). Também é possível usar a variável de ambiente `NEMOTRON_API_KEY`.
