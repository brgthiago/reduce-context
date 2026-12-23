---
name: config-api-nemotron
description: Configura e valida a chave de API do NVIDIA Nemotron para o plugin reduce-context, selecionando automaticamente o modelo Nemotron 550B como padrão. Use quando o usuário quiser configurar, atualizar ou testar sua chave de API do Nemotron.
---

# Config API Nemotron

Sempre que o usuário quiser configurar ou atualizar a chave de API do Nemotron:

1. Solicite a chave de API caso o usuário ainda não tenha enviado.
2. Chame a ferramenta MCP `config_api_nemotron` do servidor `reduce-context-mcp` passando `api_key`.
   - Não é necessário informar `model` nem `base_url`, pois o padrão já é `nvidia/nemotron-3-ultra-550b-a55b` na API NVIDIA NIM (`https://integrate.api.nvidia.com/v1`), a menos que o usuário peça outro modelo ou endpoint.
3. Confirme ao usuário que a chave foi salva com segurança (usando apenas a versão mascarada retornada pela ferramenta — **nunca** repita a chave completa na resposta) e informe o status da validação.
