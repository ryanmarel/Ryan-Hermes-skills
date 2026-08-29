---
name: saas-secure-coding
description: Diretrizes obrigatórias de segurança defensiva para desenvolvimento SaaS, APIs Web, No-Code e mitigação de vulnerabilidades geradas por IA.
---

# SaaS & Web Secure Coding Standard (Zero-Trust)

Esta skill define as diretrizes estritas e inegociáveis de segurança que o agente deve aplicar em qualquer geração, modificação ou revisão de código no backend (FastAPI/Python), frontend (Next.js/React) e banco de dados (PostgreSQL/SQLite).

---

## 🔒 1. Regras Mandatórias de Autorização e Isolamento (Anti-IDOR)

1. **Nunca busque recursos apenas pelo ID da URL:**
   - Em toda rota como `/equipamentos/{id}`, `/ordens-servico/{id}`, `/relatorios/{id}`, você **DEVE** incluir a verificação de tenant/organização/propriedade (`tenant_id == current_user.tenant_id` ou verificação de permissão no service).
2. **Proibido confiar no cliente:**
   - O payload do cliente **NUNCA** pode definir `user_id`, `role`, `is_admin` ou `tenant_id`. Esses valores devem ser extraídos exclusivamente do token validado na dependência de autenticação do backend.
3. **Rotas Administrativas:**
   - Toda rota que realize ações privilegiadas (cadastro de usuários, alteração de permissões, deleções em massa, exportações globais) deve ter a dependência explícita `Depends(require_role("ADMIN"))`.

---

## 🛡️ 2. Sanitização de Entrada & Prevenção de Injeções

1. **Anti-SQL Injection:**
   - Nunca use `f-strings` ou concatenação de strings para montar queries SQL.
   - Parâmetros de ordenação (`sort_by`) e paginação devem ser validados contra uma `set` de campos permitidos (*whitelist*).
2. **Anti-Formula Injection (CSV/Excel):**
   - Ao exportar dados para planilhas (`.csv`, `.xlsx`), qualquer célula de texto que inicie com `=`, `+`, `-`, `@`, `\t` ou `\r` deve ser prefixada com `'` (aspas simples).
3. **Validação de Uploads:**
   - Validar *magic bytes* e limitar o tamanho do payload. Nunca salvar arquivos com nomes fornecidos diretamente pelo usuário sem sanitização de caminho (*Anti-Path Traversal*).

---

## 🔑 3. Gestão de Segredos & Variáveis de Ambiente

1. **Proibido Segredos Hardcoded:**
   - Nunca adicione chaves secretas, senhas de banco ou tokens literais no código.
   - Use Pydantic `BaseSettings` para ler variáveis de ambiente.
2. **Configurações em Produção:**
   - O sistema deve interromper a inicialização com erro caso variáveis críticas (`JWT_SECRET`, `DATABASE_URL`) estejam ausentes ou com valores padrão inseguros.

---

## 🌐 4. Segurança de Sessão & Headers HTTP

1. **Cookies:**
   - Sempre definir `HttpOnly=True`, `Secure=True`, `SameSite="Lax"` ou `"Strict"`.
2. **JWT:**
   - Fixar algoritmo `HS256` ou `RS256` na decodificação (`algorithms=["HS256"]`).
   - Validar expiração (`exp`) e unicidade (`jti`).
3. **CORS:**
   - Configurar `allow_origins` com lista explícita vinda das variáveis de ambiente. Nunca usar `*` com `allow_credentials=True`.

---

## ⚠️ 5. Tratamento de Erros Seguro (Exception Hardening)

1. **Nunca vazar tracebacks para o cliente:**
   - Em blocos `except`, use `logger.exception()` para registro interno.
   - Retorne respostas HTTP com mensagens genéricas e um identificador de rastreamento (`correlation_id`).
