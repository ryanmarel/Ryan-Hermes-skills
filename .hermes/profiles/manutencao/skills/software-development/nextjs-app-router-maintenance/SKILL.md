---
name: nextjs-app-router-maintenance
description: "Use when maintaining Next.js App Router routes."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [nextjs, app-router, turbopack, frontend, debugging, routing]
    related_skills: [frontend-react-nextjs, testing-quality-gates, nextjs-turbopack]
---

# Next.js App Router Maintenance

Use this when changing Next.js App Router pages, removing screens, adding a default landing route, debugging dynamic routes, or investigating Turbopack dev runtime errors.

## Core workflow

1. Identify the exact route being changed or failing.
2. Build a tight HTTP feedback loop before editing:

```bash
curl -sS -D /tmp/headers.txt -o /tmp/body.html 'http://127.0.0.1:<port>/<route>'
sed -n '1,20p' /tmp/headers.txt
```

3. Inspect source under `app/` and distinguish:
   - static routes, e.g. `app/equipamentos/base-planilha/page.tsx`
   - dynamic routes, e.g. `app/equipamentos/[id]/page.tsx`
   - root route, e.g. `app/page.tsx`
4. Apply the smallest route-level change.
5. Validate with lint/build and browser/HTTP checks.

## Root `/` should point to the active screen

If the app has a single main operational screen, do not leave `/` as a 404. Add `app/page.tsx`:

```tsx
import { redirect } from 'next/navigation';

export default function HomePage() {
  redirect('/equipamentos/base-planilha');
}
```

Validate both modes:

```bash
curl -sS -D /tmp/root.headers -o /tmp/root.html http://127.0.0.1:<port>/
curl -sS -L -o /tmp/root-follow.html -w 'final_url=%{url_effective}\nhttp_code=%{http_code}\n' http://127.0.0.1:<port>/
```

## Removing screens/routes safely

When the user asks to remove screens:

1. Remove navigation links first.
2. Remove the route directory/files under `app/`.
3. Search for stale links to removed routes.
4. Update detail pages' default `returnTo`/back links to the remaining main screen.
5. Restart the dev server or clear `.next` cache if Turbopack serves stale pages after deletion.

Important dynamic-route pitfall:

- If a removed route shares a parent with a dynamic route, e.g. deleting `/equipamentos/base-consolidada` while `/equipamentos/[id]` exists, Next can interpret `base-consolidada` as an `id` parameter.
- Either add invalid-ID handling in `[id]/page.tsx`, or add an explicit redirect/not-found route depending on desired UX.

## Debugging Turbopack `require is not defined`

Symptom often appears as:

```text
Next.js 16.x Turbopack Runtime ReferenceError
require is not defined
responseGenerator
file:///app/.next/dev/server/chunks/ssr/node_modules_*.js
```

Do not edit generated `.next` files. Use the stack to find the App Router page named in the generated chunk or log, such as `/equipamentos/[id]/page.tsx`.

Investigation steps:

1. Reproduce the exact URL with `curl` and browser console.
2. Check container/dev-server logs for `page: '/route'`.
3. Inspect the page component and imports.
4. Pay special attention to async Server Component route shells importing `notFound`/navigation helpers.

A pragmatic fix when the page only wraps a client detail component:

- Convert the route shell to a Client Component.
- Read route values with `useParams()` and `useSearchParams()`.
- Handle invalid IDs in UI or a dedicated boundary instead of calling `notFound()` in the problematic shell.

## Validation gates

Run what exists in the project:

```bash
npm run lint
npm run build
```

For Dockerized projects, run inside the frontend container if dependencies live there:

```bash
docker exec <frontend-container> npm run lint
docker exec <frontend-container> npm run build
```

HTTP/browser checks:

- `/` redirects to the active screen.
- active screen returns 200 and shows expected markers/counts.
- removed routes no longer appear in navigation.
- dynamic detail routes still open and back-link to the active screen.
- browser console has no JavaScript errors.

## References

- `references/manutencao-oficina-nextjs-routing-2026-07-28.md` — concrete session notes for route removal, root redirect, and Turbopack `require is not defined` on a dynamic detail route.
