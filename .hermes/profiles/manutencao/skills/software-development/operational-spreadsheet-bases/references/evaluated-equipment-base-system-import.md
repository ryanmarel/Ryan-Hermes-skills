# Importing an evaluated equipment workbook as the system base

Use this reference when Ryan says to "levar esses dados para o sistema" after he has manually evaluated equipment sheets such as `Base CB`, `Base CA`, `Base EH`, `Base TE`, and `Base Veiculos`.

## Pattern

1. Treat the workbook as a new source of truth for the equipment base, not just an audit export.
2. Preserve safety before replacing live data:
   - create a database backup under `/home/ryan/backups/manutencao-oficina/`;
   - record backup path, size and SHA-256;
   - copy the previous seed CSV with a timestamped `.bak` suffix.
3. Transform the evaluated workbook/CSV into the system's existing seed contract, typically `database/initial_data/ativos_candidatos_mvp.csv`:
   - keep `chave_ativo` unique;
   - map the evaluated operational identifier to `tag` and searchable identifiers;
   - preserve Protheus/código only as an identifier, not as an ERP integration;
   - set `origem_arquivos`/`origem_abas` with workbook/sheet/line lineage;
   - mark imported rows as requiring validation unless Ryan explicitly says they are final.
4. Replace the live equipment table only after backup:
   - clear self-references such as `ativo_duplicado_de_id` first;
   - delete/reimport `equipamentos` from the updated seed;
   - do not assume old test counts remain valid after Ryan provides a smaller evaluated base.
5. Update regression tests to the new source-of-truth counts and examples:
   - raw equipment total;
   - Base Consolidada total;
   - known search example from the new base;
   - known intentional pendencies such as duplicated customer code or ambiguous TAG.
6. Verification gates:
   - backend tests inside the running backend container, e.g. `docker exec manutencao-oficina-backend pytest -q`;
   - frontend build inside the frontend container if local `node_modules` is absent, e.g. `docker exec manutencao-oficina-frontend npm run build`;
   - API probes for total counts and representative items;
   - browser load of `/equipamentos/base-consolidada` and console check;
   - focused ad-hoc verification script in `/tmp` when the normal tests do not fully prove the data contract.
7. Ad-hoc verification scripts should be disposable:
   - create them under `/tmp/hermes-verify-...`;
   - remove them before finalizing;
   - assert the script path no longer exists;
   - avoid leaving one-off scripts in the repository unless they are intentionally reusable.
8. Document the import in Obsidian under the maintenance project, including source workbook, source sheets, backup paths, counts, representative probes and command outputs.

## Pitfalls

- If the running backend listens only inside its container, host `localhost:8000` may fail. Run API probes inside the backend container or use the exposed/frontend route.
- Do not call the old large Base Consolidada total a failure after replacing the seed with Ryan's evaluated smaller base; update tests to the new official scope.
- If a representative test example disappeared from the new evaluated base, choose a stable example from the new base rather than preserving stale assumptions.
- Treat duplicate identifiers found in the evaluated base as pending saneamento unless Ryan explicitly confirms physical deletion or merge.
