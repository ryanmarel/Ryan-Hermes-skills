# Manutencao Oficina Next.js routing session — 2026-07-28

This reference records reusable details from a maintenance-system frontend session. Treat names/paths as examples, not universal constants.

## Context

Project class: Dockerized Next.js App Router frontend backed by API data from imported spreadsheets.

Relevant route shape:

```text
app/page.tsx
app/equipamentos/base-planilha/page.tsx
app/equipamentos/[id]/page.tsx
```

## Root route 404 after pruning screens

Symptom:

```text
http://127.0.0.1:8636/
404 This page could not be found.
```

Fix:

```tsx
import { redirect } from 'next/navigation';

export default function HomePage() {
  redirect('/equipamentos/base-planilha');
}
```

Validation:

```bash
curl -sS -D /tmp/root.headers -o /tmp/root.html http://127.0.0.1:8636/
# expect 307/308 and location: /equipamentos/base-planilha

curl -sS -L -o /tmp/root-follow.html -w 'final_url=%{url_effective}\nhttp_code=%{http_code}\n' http://127.0.0.1:8636/
# expect final URL /equipamentos/base-planilha and 200
```

## Removing screens and stale navigation

User asked to remove `Base Consolidada` and `Qualidade de Dados`.

Actions:

- Remove nav items from shared navigation component.
- Remove route directories/files.
- Update detail page default back link from removed screen to remaining main screen.
- Search for stale route strings after removal.

Pitfall found:

Deleting `/equipamentos/base-consolidada` did not make the URL a normal 404 because `/equipamentos/[id]` still existed. Next interpreted `base-consolidada` as an `id`. Dynamic pages need invalid-ID handling if removed static child routes share the same parent.

## Turbopack dev `require is not defined`

Symptom:

```text
Next.js 16.2.11 Turbopack Runtime ReferenceError
require is not defined
responseGenerator
file:///app/.next/dev/server/chunks/ssr/node_modules_*.js
page: '/equipamentos/31'
```

Evidence path:

1. `/equipamentos/base-planilha` worked.
2. Clicking `Abrir` to `/equipamentos/[id]` failed with 500.
3. Logs pointed to `app/equipamentos/[id]/page.tsx` as the route template.
4. The page was an async Server Component importing `notFound`.

Fix used:

- Convert the route shell to Client Component.
- Use `useParams()` and `useSearchParams()`.
- Validate numeric ID locally and render a friendly invalid-ID state instead of `notFound()` in that shell.

## Useful validation bundle

```bash
docker exec <frontend> npm run lint
docker exec <frontend> npm run build
curl -sS -L -o /tmp/root.html -w 'final_url=%{url_effective}\nhttp_code=%{http_code}\n' http://127.0.0.1:<port>/
curl -sS -o /tmp/detail.html -w 'detail_http=%{http_code}\n' 'http://127.0.0.1:<port>/equipamentos/31'
```

Browser checks:

- main route renders expected title/counts;
- removed labels do not appear in nav;
- detail page loads without dev overlay;
- console has no JavaScript errors.
