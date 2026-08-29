---
description: Use when debugging JSX build errors in Next.js (Turbopack).
name: jsx-build-error-debugging
version: 1
author: Hermes (manutencao profile)
license: MIT
---

## When to Use

Use when debugging JSX/TSX build errors in Next.js (Turbopack): parsing errors, cascading failures, nested expression issues, or when a `replace_all` accident destroys a file.

## Contexto

Erros de build em JSX/TSX com Turbopack frequentemente têm causas encadeadas: um erro de sintaxe inicial gera cascata de erros falsos em outras linhas. Este skill documenta a abordagem para depuração segura.

## Passo a passo

### 1. Ler o erro raiz

Turbopack geralmente mostra o primeiro erro real no topo. Ignore erros em cascata (linhas posteriores) — foque na **primeira ocorrência**.

Examine o erro real (e.g. `Expected a semicolon`, `Unterminated regexp literal`, `Unexpected token`):

- `grep -n 'pattern' arquivo.tsx` para localizar a linha exata
- Confira se é erro de parsing ou de tipo TypeScript

### 2. Identificar padrões suspeitos em JSX aninhado

Erros mais comuns em JSX expression blocks aninhados:

| Padrão errado | Correto | Problema |
|---|---|---|
| `className={{cond ? 'a' : 'b'}` | `className={cond ? 'a' : 'b'}` | Dupla chave `{{` cria objeto |
| `{([...])}.map(...)` | `{([...]).map(...)}` | `}` fecha expression antes do map |
| `{...\n.map(...)}` | `{....map(...)}` | `\n` literal quebra o parser |
| `{...  ))}` | `{...  ))}` | Falta `}` final do expression |

### 3. Antes de alterar: BACKUP

```bash
cp arquivo.tsx arquivo.tsx.backup-$(date +%Y%m%d_%H%M%S)
```

Verifique backups existentes: `ls *.backup* *.bak 2>/dev/null`

### 4. Corrigir com precisão cirúrgica

Use `sed` com linha específica:

```bash
sed -i '42s/errado/correto/' arquivo.tsx
```

Ou `patch` do Hermes com contexto único.

**NUNCA use `replace_all=true`** em strings curtas como `))`, `}}` — match genérico quebra dezenas de lugares não relacionados.

### 5. Verificar passo a passo

```bash
npm run build 2>&1 | tail -30
```

Se passar parsing mas falhar TypeScript, são só erros de tipo — resolva com casts.

### 6. Recuperação de desastre

Se `git checkout` restaurou HEAD e perdeu alterações não commitadas:
1. Verifique backups locais: `ls *.backup*`
2. Se houver backup, copie por cima
3. Se não, reconstrua de leituras anteriores no chat

Alternativa mais segura: `git stash push -m "antes-do-desastre"` preserva as alterações.

### 7. Depois do build OK

```bash
cp arquivo.tsx arquivo.tsx.corrigido
```

## Armadilhas conhecidas

- `replace_all=true`: match em qualquer substring, perigoso com padrões de 2-3 chars
- `git checkout` em arquivo modificado: restaura HEAD e perde alterações. Sempre `git diff` primeiro
- "Unterminated regexp literal": JSX expression mal fechada — `</tag>` vira regex
- `\\n` literal vs `\n` real: no fonte são 2 chars (backslash + n); no sed é newline real