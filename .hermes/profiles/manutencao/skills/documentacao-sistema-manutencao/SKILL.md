---
name: documentacao-sistema-manutencao
description: Use ao documentar. Gera docs/ e sincroniza c/ Obsidian.
---

# documentacao-sistema-manutencao

Gera documentação estruturada do sistema. Executa o script `generate-system-docs.py` que:

1. Escaneia o codebase (modelos SQLAlchemy, rotas FastAPI, componentes React)
2. Extrai bibliotecas (requirements.txt, package.json)
3. Identifica regras de negócio nos serviços
4. Gera `docs/estrutura_completa_sistema.md`
5. Salva `docs/metadata_sistema.json`
6. Sincroniza com OneDrive

## Workflow

**Passo 1 (direto):**
```
python3 /home/jm/.hermes/profiles/manutencao/scripts/generate-system-docs.py
```

**Passo 2 (com modelo nemotron gratuito):**
```
bash /home/jm/.hermes/profiles/manutencao/scripts/run-automation.sh generate-system-docs.py
```

## Disparo

- Após concluir módulo/feature do sistema
- Ao iniciar nova fase de desenvolvimento
- Cron job diário

## Módulo Backlog

O módulo Backlog (implantado) documenta-se com a skill `backlog-operacional-modulo`: estado, migrações 0021-0023, endpoints `/api/v1/backlog.*`, frontend `/backlog/*`, pendências e o procedimento para promover a planilha real (aguarda decisão humana; nunca automático).

## Convenções

- Documentar em português brasileiro
- Manter `docs/estrutura_completa_sistema.md` como fonte única da verdade estrutural
- Sincronizar com OneDrive após cada atualização
- Alternar para nemotron para economizar tokens de deepseek

## Outputs

| Arquivo | Conteúdo |
|---------|----------|
| `docs/estrutura_completa_sistema.md` | Documento completo da arquitetura |
| `docs/metadata_sistema.json` | Metadados para consumo programático |

## Lições Aprendidas

### Regex de modelos: suportar Column() e mapped_column()
O `generate-system-docs.py` usa um regex unificado que captura ambos os estilos:

```
r"^\s+(\w+)\s*(?::\s*Mapped\[.*?\])?\s*=\s*(?:mapped_)?column\s*\(\s*(.+?)\)\s*$"
```

- Suporta `col: Mapped[str] = mapped_column(...)` (SQLAlchemy 2.0)
- Suporta `col: Mapped[str | None] = mapped_column(...)`
- Suporta `col = Column(...)` (legado)

### Path parts são strings, não objetos
Ao iterar `relative_to(PROJECT_ROOT).parts`, cada parte é `str`, não `PosixPath`.
Não usar `.name` nos itens — comparar a string diretamente.

### Referências
Consulte `references/regex-patterns.md` para o histórico completo das expressões
regulares usadas no scanner do codebase.