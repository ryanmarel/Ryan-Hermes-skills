# Preview and confirmation UX

Use for spreadsheet imports shown in client-side tables.

- Preview must be labeled as non-writing and require explicit confirmation.
- After confirmation, display `inseridos`, `atualizados`, `sem_alteracao` and `conflitos`.
- Trigger the client data loader after confirmation. `router.refresh()` does not update data held in a client `useEffect`; use a reload token or call the loader directly.
- Keep actionable review items for `POSSIVEL_DUPLICADO` and `CONFLITO`: key, reason and source line. Return them to the UI and persist them in import history.
- When an import appears to do nothing, compare configured-source preview and upload preview. A result with zero new items and many unchanged items is correct idempotence, not a failed import. Confirm one controlled preview only after a backup.