# Recuperação de autenticação local

Use este roteiro para falhas 401, cookies de sessão, primeiro acesso, token temporário e bloqueio de login no sistema Manutenção Oficina.

## Diagnóstico por camadas

1. Confirme containers e saúde antes de tratar como falha de autenticação.
2. Leia logs recentes do backend e identifique os endpoints:
   - `/health` 200 + rotas protegidas 401: aplicação está online; falta sessão válida.
   - `/api/v1/auth/status` 200 + `/api/v1/auth/me` 401: visitante não autenticado ou cookie ausente.
   - `/first-password-change` 401 com “Token temporário obrigatório”: a tela abriu sem o token retornado pelo login.
3. Inspecione configuração efetiva do container sem imprimir segredos.
4. Reproduza em Playwright e conte chamadas protegidas; visitante sem sessão não deve montar conteúdo que dispara APIs do dashboard.

## Cookies em HTTP local

Cookies de sessão devem variar por ambiente:

- `APP_ENV=development`: `Secure=False`, porque o acesso local usa HTTP.
- staging/produção: `Secure=True`.
- Preserve `HttpOnly` para sessão e `SameSite=Strict`.

Modele isso em uma propriedade testável de configuração (`cookie_secure`) e use a mesma decisão nos cookies de sessão e CSRF. Nunca desative `Secure` globalmente para corrigir o ambiente local.

## Guard de autenticação no frontend

O `AppShell` deve:

1. Declarar todos os hooks antes de qualquer retorno antecipado.
2. Não renderizar `children` protegidos enquanto `loading` for verdadeiro.
3. Quando `loading=false` e `user=null`, redirecionar para `/login` e continuar sem montar a página protegida.
4. Liberar `/login` e `/primeiro-acesso` como páginas de autenticação.

Teste E2E: abrir `/` sem sessão deve terminar em `/login` e não disparar chamadas como `/api/v1/dashboard/resumo`.

## Fluxo correto de primeiro acesso

1. `/login` deve permanecer na tela mesmo quando `/auth/status` indicar `requires_bootstrap=true`.
2. O usuário envia credenciais no login.
3. O backend retorna `requires_password_change=true` e `temp_token`.
4. O frontend salva `temp_token` em `sessionStorage` e só então navega para `/primeiro-acesso`.
5. A troca envia `Authorization: Bearer <temp_token>`.
6. `/primeiro-acesso` sem token deve redirecionar para `/login`, não permitir envio vazio.
7. Após sucesso, remova `temp_token` do `sessionStorage`.

Pitfall: um `useEffect` em `/login` que redireciona automaticamente com base apenas em `requires_bootstrap` abre a troca antes da autenticação e produz “Token temporário obrigatório”.

## Testes E2E sem condição de corrida

Ao validar redirecionamentos disparados por `/auth/status`, aguarde explicitamente a resposta antes de afirmar a URL:

```ts
const statusResponse = page.waitForResponse((response) =>
  response.url().includes('/api/v1/auth/status') && response.status() === 200
);
await page.goto('/login');
await statusResponse;
await page.waitForTimeout(300);
await expect(page).toHaveURL(/\/login$/);
```

Uma asserção imediata após `page.goto()` pode passar antes do `useEffect` executar e esconder o bug.

## Bloqueio por tentativas

O rate limiter atual é em memória. Para limpar um bloqueio operacional sem alterar dados:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml stop backend
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d backend
```

Depois aguarde `healthy` e valide um único login correto. Não repita tentativas erradas durante a verificação.

## Redefinição segura de senha local

1. Liste apenas usuário, papel e flags; nunca consulte o hash.
2. Faça `pg_dump --data-only --table='auth_*'` e valide o arquivo antes da alteração.
3. Gere o hash usando `app.auth.hash_password`, não SQL ou texto puro.
4. Para reiniciar primeiro acesso, marque `requires_password_change=True`, mantenha a conta ativa e limpe `password_changed_at` conforme o modelo atual.
5. Use uma senha temporária aprovada pelo usuário e force troca imediata.
6. Valide HTTP 200 e `requires_password_change=true`, mas não imprima `temp_token` nem cookies.

## Gates mínimos

- Teste unitário da decisão `cookie_secure` para development e produção.
- Playwright: guard sem sessão, login com bootstrap pendente e primeiro acesso sem token.
- `tsc --noEmit`.
- ESLint dos arquivos alterados.
- Build Next.js.
- Saúde do backend e rotas públicas HTTP 200.

Se a suíte global falhar por problemas preexistentes não relacionados, reporte o bloqueio separadamente e não o confunda com a validação direcionada da correção.
