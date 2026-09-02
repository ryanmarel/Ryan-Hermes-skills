---
name: antigravity
description: "Delegar tarefas de codificação, refatoração, análise e automação ao Google Antigravity CLI (agy) e Python SDK."
version: 1.0.0
author: Google Deepmind / Antigravity + CBM TECH
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, Antigravity, Gemini, Google, Code-Review, Refactoring, Automation]
    related_skills: [claude-code, codex, hermes-agent, opencode]
---

# Google Antigravity — Hermes Orchestration Guide

Delegue tarefas complexas de desenvolvimento, navegação e modificação de código ao **Google Antigravity CLI (`agy`)** ou ao **SDK Python (`google-antigravity`)** diretamente a partir do Hermes.

## 1. Modos de Execução no Hermes

### Modo 1: Execução Não-Interativa (Print / One-Shot Mode)
Executa a instrução, processa o workspace e retorna a conclusão para o Hermes:

```sh
# Via agy CLI (One-shot)
agy -p "Analise o repositório e aplique a correção solicitada" --workspace "."
```

### Modo 2: Python SDK Integrado (`google-antigravity`)
Para automações estruturadas e pipelines dentro do Hermes:

```python
import asyncio
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig

async def run_task(prompt: str):
    config = LocalAgentConfig(
        system_instructions="Assistente técnico avançado Antigravity.",
        capabilities=CapabilitiesConfig()
    )
    async with Agent(config) as agent:
        response = await agent.chat(prompt)
        async for token in response:
            print(token, end="", flush=True)

if __name__ == "__main__":
    asyncio.run(run_task("Descreva o status do sistema"))
```

### Modo 3: Subagente / MCP Tooling
O Antigravity expõe ferramentas de leitura, edição, execução de comandos e MCP servers que podem ser consumidos pelo Hermes.

## 2. Configuração de Modelos Gemini / Antigravity no Hermes

Para utilizar os modelos de inteligência do Antigravity (Gemini 2.5 Pro / Flash) nativamente como backend do Hermes:

No arquivo `config.yaml` do Hermes:

```yaml
model:
  default: "gemini-2.5-pro"
  provider: "gemini"

# Ou via endpoint compatível OpenAI / Google AI Studio:
providers:
  gemini:
    base_url: "https://generativelanguage.googleapis.com/v1beta/openai/"
    key_env: "GEMINI_API_KEY"
```
