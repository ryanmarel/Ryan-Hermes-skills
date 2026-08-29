---
name: maintenance-auth-local-recovery
description: "Use para corrigir login local 401, 429 e token temporário."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [manutencao, auth, jwt, cookies, playwright, docker]
---

# Recuperação de autenticação local — Manutenção Oficina

## Quando usar

Use quando o sistema local em `http://localhost:8636` apresentar:

- `API retornou 401`;
- `Muitas tentativas. Tente novamente em 30 minutos`;
- `Token temporário obrigatório`;
- loop entre `/login` e `/primeiro-acesso`.

## Princípios

- Diagnosticar pelos logs antes de alterar senha ou código.
- Nunca consultar, imprimir ou armazenar hashes de senha.
- Fazer backup das tabelas `auth_*` antes de reset de conta.
- Não testar contra o banco operacional quando a suíte puder escrever dados.
- Não expor JWT ou `temp_token` em saída de ferramenta.
- Preservar `Secure=true` fora de desenvolvimento.

## Diagnóstico

```bash
docker logs --since 10m manutencao-oficina-backend
docker compose -f docker-compose.yml -f docker-compose.dev.yml ps
```

Interpretação:

- `/auth/status` 200 + rotas protegidas 401: sessão ausente/inválida.
- Login 429: rate limiter em memória bloqueou usuário+IP.
- `/first-password-change` 401: cabeçalho `Authorization: Bearer <temp_token>` ausente.
- Frontend abre páginas protegidas antes da sessão: falta guard no `AppShell`.

## Cookie local e produção

`Settings` deve declarar `app_env` e derivar:

```python
@property
def cookie_secure(self) -> bool:
    return self.app_env.strip().lower() != "development"
```

As rotas de login usam `secure=get_settings().cookie_secure` nos cookies de sessão e CSRF.

- `development` em HTTP local: `Secure=false`.
- staging/produção: `Secure=true`.

Nunca desabilitar `Secure` globalmente.

## Guard de autenticação no frontend

Para páginas protegidas:

1. Aguarde `checkSession()`.
2. Enquanto `loading` ou sem usuário, não monte `children` protegidos.
3. Quando não autenticado, use `router.replace('/login')`.
4. Teste que nenhuma chamada de dashboard ocorre antes da autenticação.

## Fluxo de primeiro acesso

1. `/login` deve permanecer visível mesmo com `requires_bootstrap=true`.
2. O usuário envia credenciais.
3. Login 200 retorna `requires_password_change=true` e `temp_token`.
4. Frontend grava `sessionStorage.setItem('temp_token', token)`.
5. Só então navega para `/primeiro-acesso`.
6. A tela de primeiro acesso lê o token e envia `Authorization: Bearer <temp_token>`.
7. Acesso direto a `/primeiro-acesso` sem token deve voltar a `/login`.
8. Após troca bem-sucedida, remover o token do `sessionStorage`.

## Reset seguro da conta ROOT

1. Confirmar usuários sem consultar hashes:

```bash
docker exec manutencao-oficina-db psql -U manutencao -d manutencao_oficina -P pager=off -c "SELECT id, username, role, is_active, is_root, requires_password_change FROM auth_usuario ORDER BY id;"
```

2. Criar backup local das tabelas de autenticação:

```bash
STAMP=$(date +%Y%m%d-%H%M%S)
docker exec manutencao-oficina-db pg_dump -U manutencao -d manutencao_oficina --data-only --table='auth_*' > "/home/jm/backups/manutencao-oficina/auth-reset-$STAMP.sql"
```

3. Redefinir pelo código de hashing da aplicação, nunca por hash manual. Marcar:

- `requires_password_change=True`;
- `is_active=True`;
- `is_root=True`;
- `password_changed_at=None`.

Use a senha temporária aprovada pelo usuário ou a senha bootstrap já definida pelo projeto. Não inventar nem publicar senha nova sem necessidade.

4. Validar somente HTTP/status/flags; não imprimir o token temporário.

## Desbloqueio do rate limiter

O rate limiter atual é em memória. Para limpar bloqueio, reinicie apenas o backend:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml stop backend
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d backend
```

Aguarde `healthy`. Não reinicie banco ou frontend sem necessidade.

## TDD e verificação

Criar testes antes da correção e observar RED. Cobrir:

- visitante sem sessão vai a `/login` sem chamar API protegida;
- `requires_bootstrap=true` não tira usuário da tela de login;
- `/primeiro-acesso` sem token volta ao login;
- `cookie_secure` é falso somente em desenvolvimento.

Gates mínimos:

```bash
docker exec manutencao-oficina-backend pytest tests/test_auth_cookie_security.py -q
npx playwright test tests/auth-guard.spec.ts --project=chrome-desktop
npx tsc --noEmit
npx eslint app/login/page.tsx app/primeiro-acesso/page.tsx app/components/app-shell.tsx tests/auth-guard.spec.ts
npm run build
```

Depois confirme:

- backend e banco saudáveis;
- `/login` e `/api/v1/auth/status` retornam HTTP 200;
- login gera token temporário sem expô-lo;
- troca de senha não retorna 401.

## Problemas conhecidos separados

- A suíte backend completa pode falhar antes dos testes por migração antiga que tenta remover tabela inexistente.
- O `qa-runner.sh` pode encerrar após o primeiro PASS; nesse caso execute os gates diretamente.
- O ESLint global pode apontar erros preexistentes em telas de horímetros; diferencie-os dos arquivos alterados.
