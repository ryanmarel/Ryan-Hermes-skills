# Pruning spreadsheet-base UI routes in Next.js App Router

## Trigger

Use when Ryan asks to remove/hide spreadsheet-backed screens or modules from the maintenance frontend, especially App Router routes such as:

- `/equipamentos/base-consolidada`
- `/qualidade-dados`
- other analysis/quality dashboards that are no longer wanted in the MVP menu

## Workflow

1. Search for every route/menu reference before deleting:
   - labels shown to the user;
   - `href` paths;
   - fallback/return links from detail pages;
   - app route folders.
2. Remove the route folders/components only for the scope Ryan requested.
   - If he says remove the screen/menu, do not automatically drop backend tables/API unless he explicitly asks to remove the data contract too.
   - If he asks to remove the module entirely, follow the full module-removal checklist in the main skill.
3. Update `Navigation` or equivalent to keep only active screens.
4. Update any default `returnTo`/back-link behavior so detail pages return to the remaining canonical screen.
5. Search again for removed labels and links in the frontend source.

## Dynamic route pitfall

In Next App Router, a deleted static nested route can fall through to a remaining dynamic route.

Example:

```text
Removed: /equipamentos/base-consolidada
Remaining: /equipamentos/[id]
```

A request for `/equipamentos/base-consolidada` may be handled as:

```text
id = "base-consolidada"
```

So HTTP status alone can be misleading. If the dynamic route intentionally renders an invalid-ID screen with status 200, the old screen is still removed as long as:

- source folder/file for the old route is absent;
- build route list no longer contains the old route;
- menu and HTML no longer contain the old label/link;
- the body shows invalid-item behavior, not the removed page.

If a true 404 is required for nonnumeric IDs under a dynamic route, implement the dynamic page as a Server Component that calls `notFound()` or add another server-side guard compatible with the project. In Next.js 16/Turbopack dev, test this carefully because `notFound()` in an async Server Component previously triggered a `require is not defined` runtime error in this project.

## Turbopack/dev cache pitfall after route deletion

After deleting App Router route folders while `next dev` runs in Docker with a mounted `.next` volume, Turbopack may keep stale route artifacts or briefly report endpoint/panic errors for the removed page.

Use this cleanup sequence when the source/build is correct but dev server behavior is stale:

```bash
docker stop <frontend-container>
docker rm <frontend-container>
docker volume rm <project>_frontend_next
docker compose up -d frontend
```

Then recheck the active route and the removed routes.

Do not encode this as “Turbopack is broken”; it is a cache cleanup procedure for structural route deletion.

## Verification pattern

Minimum gates:

```bash
npm run lint
npm run build
```

Then verify:

- build route list contains only expected pages;
- active canonical page returns 200;
- deleted standalone pages return 404 when no dynamic fallback exists;
- dynamic fallback paths do not show removed page markers;
- rendered navigation shows only active menu entries;
- detail/back links point to the remaining canonical screen;
- browser console has no JS errors.

Use a disposable `/tmp/hermes-verify-...` script for focused checks when normal tests do not prove menu/route absence. Remove the script before finalizing.
