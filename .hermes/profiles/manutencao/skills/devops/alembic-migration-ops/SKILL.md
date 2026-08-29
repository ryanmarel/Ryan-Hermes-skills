---
description: Use when Alembic migration chain breaks (missing revision).
name: alembic-migration-ops
version: 1
author: Hermes (manutencao profile)
license: MIT
---

## When to Use

Use when Alembic migrations fail with `KeyError` for a missing revision (e.g. `KeyError: '0004_horimetros'`) after removing migration files, or when the chain needs repair.

## Alembic Migration Chain Repair

### Contexto

Alembic mantém uma cadeia de revisões onde cada migration aponta para sua antecessora via `down_revision`. Se uma migration é deletada, todas as que dependem dela quebram com `KeyError` no startup.

### Diagnóstico

O erro típico no log do backend:

```
alembic.script.revision.RevisionError: KeyError: '0004_horimetros'
```

### Passo a passo

1. Identificar qual migration foi removida e qual referência quebrou:

```bash
grep -r 'MIGRATION_ID_QUE_FALTOU' backend/migrations/versions/*.py
```

Exemplo: se `0004_horimetros` sumiu, procure quem referencia `'0004_horimetros'` como `down_revision`.

2. Identificar o revision correto da migration anterior (a que viria antes da removida):

```bash
grep 'revision' backend/migrations/versions/0003_create_preventivas_programacao.py
# Saída: revision = '0003_preventivas'
```

3. Atualizar o `down_revision` da migration quebrada para apontar para a anterior válida: editar o campo `down_revision` e `Revises` no cabeçalho do arquivo.

4. Fazer o mesmo para TODAS as migrations na cadeia que referenciam a removida.

### Verificação da cadeia completa

```bash
grep -A1 '^revision\|^down_revision' backend/migrations/versions/*.py | grep -E 'revision|down_revision'
```

A cadeia deve formar uma sequência linear ininterrupta:
```
0001 → 0002 → 0003 → 0005 → 0006 → ... → 0015 → 0016
```

### Re-aplicar migrações

Se a tabela já existe no banco (criada manualmente ou por migration anterior), pode ser necessário dropar:

```bash
docker exec db-container psql -U user -d dbname -c "DROP TABLE IF EXISTS tabela CASCADE;"
```

Depois reiniciar o backend.

### Armadilhas

- **Nomes de revisão vs nomes de arquivo**: o `revision` dentro do arquivo Python pode ser diferente do nome do arquivo. Sempre leia o conteúdo, não confie só no filename.
- **Múltiplas referências**: uma migration removida pode ser referenciada por várias migrations posteriores. Verifique todas.
- **Tabela já existe**: se a migration tenta `CREATE TABLE` e a tabela já existe, o erro é `DuplicateTable`. Drop manual antes de reiniciar.
- **SQLite vs PostgreSQL**: migrations podem ter sido aplicadas em um mas não no outro. Verifique ambos se o projeto usa ambientes mistos (ex: Docker com PostgreSQL, dev local com SQLite).