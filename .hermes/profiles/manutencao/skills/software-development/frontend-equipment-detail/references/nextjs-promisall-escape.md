# Next.js/Promise.all Escaped Newline Issue

## Problem
In Next.js applications with TypeScript/JSX, when using Promise.all with array mapping, an escaped newline sequence (`\\\\n`) can inadvertently be introduced into template literals, causing JSX parsing errors.

## Example of Problematic Code
```tsx
const catalogResponses = await Promise.all(['empresas', 'tipos', 'marcas', 'modelos']\\n.map((catalog) => fetch(`/api/v1/cadastros/${catalog}`)));
```

Note the `\\n` between the closing bracket and `.map`. This causes:
- Parsing error: "Invalid character" 
- Or: "Unexpected token. Did you mean '{'>'}' or '>'?"

## Root Cause
When strings are processed, `\\n` becomes a literal backslash followed by 'n' in the resulting string, which breaks the JSX syntax expectation of having `.map` directly follow the array literal.

## Solution
Ensure array literals are directly followed by `.map` without any intervening characters:
```tsx
// Correct
const catalogResponses = await Promise.all(['empresas', 'tipos', 'marcas', 'modelos'].map((catalog) => fetch(`/api/v1/cadastros/${catalog}`)));

// Or if you need to build the array dynamically
const catalogs = ['empresas', 'tipos', 'marcas', 'modelos'];
const catalogResponses = await Promise.all(catalogs.map((catalog) => fetch(`/api/v1/cadastros/${catalog}`)));
```

## Prevention
1. Use editor tools to highlight unusual escape sequences (in VS Code, enable "Render Whitespace")
2. When copying code from external sources, verify no extra escape sequences were added
3. Consider using a pre-commit hook to check for `\\n` patterns in TSX files
4. Run `npm run lint` and `npm run build` frequently during development to catch these issues early

## Verification
After fixing, these commands should pass without errors:
```bash
npm run lint
npm run build
# or for Next.js
next build
```