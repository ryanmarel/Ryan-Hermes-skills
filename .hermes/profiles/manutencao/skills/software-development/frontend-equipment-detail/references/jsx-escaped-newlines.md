# Escaped Newlines in Template Literals (JSX)

## Problem
When using template literals inside JavaScript expressions in JSX, an escaped newline sequence (two backslashes followed by 'n': `\\\\n`) can be introduced inadvertently. This breaks JSX parsing because the backslashes are literal characters in the string, and when the string is processed, the `\\\\n` becomes `\\n` in the resulting string, which is not valid JSX.

Example problematic code:
```tsx
const catalogResponses = await Promise.all(['empresas', 'tipos', 'marcas', 'modelos']\\\\n.map((catalog) => fetch(...)));
```
Note the `\\\\n` before `.map`. This causes a parsing error: "Unexpected token. Did you mean '{'>'}' or '>'?".

## Solution
- Ensure that array literals are directly followed by `.map` without any intervening characters.
- Remove any stray escaped newline sequences: replace `\\\\n.map` with `.map`.
- When building strings dynamically, avoid inserting newline escape sequences that could be interpreted as part of JSX.
- After fixing, run `npm run lint` and `npm run build` to confirm no parsing errors.

## Prevention
- Use editor tools to highlight trailing whitespace or unusual sequences.
- When copying code from external sources, verify that no extra escape sequences were added.
- Consider using a pre-commit hook to check for `\\\\n` in TSX files.