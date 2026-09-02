---
name: maintenance-equipment-master-data
description: Use for PCM equipment master data and spreadsheet imports.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, pcm, equipment, master-data, spreadsheet-import, postgres]
    created_by: agent
---

# Maintenance Equipment Master Data

Use when designing, reviewing, or implementing the equipment domain in a maintenance/PCM system that is transitioning from spreadsheets to an operational database.

## Core model

Keep a single master equipment record. Do **not** create independent copies for source groups such as company-owned equipment, rented equipment, or an equipment relation for one worksite.

Preferred concept:

```text
equipment (master)
  ├── identifiers
  ├── ownership/modality
  ├── normalized catalogs
  └── equipment_worksite (history)
        └── worksite
```

A worksite relation must join to the master equipment so edits to brand, model, plate, serial number, type, or company appear immediately in every related view.

## Spreadsheet import rules

Before implementation, inspect real source sheets, headers, row layout, current configured source path, and file hash. Never infer spreadsheet column names from file names or prior assumptions.

Imports must be:

- incremental: insert new records and controlled-update existing records;
- idempotent: repeat import does not duplicate data;
- non-destructive: absence in a file never implies deletion;
- preview-first for manual uploads: validate → normalize → match → preview → explicit confirm;
- auditable: file/hash/source/sheet/row/counts/field changes/conflicts recorded;
- conflict-safe: never auto-merge conflicting identifiers.

Treat `""`, `-`, `0`, `N/A`, `NA`, `NULL`, and `None` as missing values. Never overwrite a good existing field with a missing incoming value.

**PLACA/SERIE = '0' pitfall**: Spreadsheet XML exports frequently output `0` for empty cells on numeric-format columns (placa, serie, CBM/GRM). The `_clean()`, `_field_value()`, and `_normalized_identifier()` functions must all treat `'0'` as blank. Without this, `0` as a literal comparison value causes false-positive conflict detections during import preview. Do NOT rely solely on `BLANK_VALUES` — `_clean()` itself must also return `None` for `'0'` because `_clean()` is used by readers that never call `_is_blank_import_value()`.

**Conflict-resolution gate before mass import**: Before running a full import across all three sheets (EQUIPTOS CBM, RELAÇÃO EMS, BASE ALUGADOS), first PREVIEW each sheet and resolve every POSSIVEL_DUPLICADO and CONFLITO. Common resolutions:
- Delete phantom equipment records (same code, no real data, from earlier bad imports).
- Delete duplicate "DESxxx" / "TI-xxx" records that represent the same physical vehicle as CBM-xxx, keeping the CBM record.
- Set `placa='0'` and `serie='0'` to NULL in the database.
- After each deletion, re-preview before importing.

## Matching classification

Every candidate row should result in one explicit decision:

```text
NOVO
POSSIVEL_DUPLICADO
CONFLITO
DUPLICADO_CONFIRMADO
```

Use available identifiers together: primary code, client/DB code, plate, serial number, asset ID, fleet, equipment code, and external codes. A single weak identifier should not silently merge records. Conflicting identifiers must enter a review queue.

## Worksite history

Use a worksite-link entity when a relation represents mobilization history. A demobilized equipment record stays in the worksite history; only the link status changes.

Minimum conceptual fields:

```text
equipment_id
worksite_id
mobilization_date
demobilization_date
mobilization_status
source
import_reference
created_at
updated_at
```

## Catalogs

Prefer existing normalized entities for companies, equipment types, manufacturers, and models. Normalize comparison keys (case, whitespace, accents and safe punctuation) while preserving the official display value.

A model must be unique within its manufacturer. Existing equipment text fields can be retained during a compatibility migration; add nullable foreign keys/backfill before removing or changing legacy fields.

## Manual registration and identifier integrity

For a manual equipment form, load Tipo, Marca, Modelo and Empresa from the normalized catalog endpoints/database and submit their official display values; do not let free-text variants create parallel catalog values. Filter Modelos by the selected Marca and keep the selected catalog value synchronized with the payload.

Normalize every textual create-field at the API boundary with trim + uppercase, not only the required fields. Keep the UI uppercase as feedback, but treat backend normalization as the source of truth. If pre-existing records are corrected to uppercase, take a scoped database backup first and verify the exact affected rows afterward.

Reject a create when any nonblank operational identifier already belongs to another equipment: codigo_principal/chave_ativo, codigo_protheus, codigo_cliente, placa or serie. Treat `0`, `-`, `N/A`, `NA` and `NULL` as blank for plate/serial-style identifiers. Do not make shared catalog attributes (tipo, marca, modelo, empresa) globally unique. Return a conflict response naming the duplicated identifier and cover each identifier with an API test.

Keep `codigo_principal` (the equipment's CÓDIGO) semantically separate from `codigo_protheus`. Add a nullable persisted `codigo_protheus` field through an additive migration; never derive or copy Protheus from the equipment code. Expose both fields in create/read/update contracts and show them as separate fields in the equipment detail. When a manually created equipment stores canonical values in columns but has empty JSON `cadastro_dados`, the detail read model must compose the Dados Equipamento view from canonical columns plus JSON extensions, with explicit precedence and tests.

## Analysis-only gate

When the user explicitly requests a first execution that is **analysis only**:

1. inspect code, models, migrations, database counts, endpoints, screens, tests, and actual spreadsheet sheets;
2. write the diagnosis, mapping, proposed model, impact, risks, migrations, affected files, tests, and implementation order;
3. do **not** alter code, database, migrations, routes, or test fixtures;
4. stop after presenting the diagnosis for validation.

A diagnosis must flag source-version divergence when configured file path, mounted file hash, and prior import hash differ.

## Verification before implementation

Before executing an approved design:

- isolate unrelated working-tree changes in a branch/worktree;
- create targeted failing tests for matching, blank-value preservation, preview, idempotency, worksite visibility/history, and catalog uniqueness;
- use additive migrations first; do not drop current tables during a restructure;
- preserve unrelated modules and routes until dependencies are explicitly reviewed.

## Reference

See `references/equipment-master-data-analysis-2026-08.md` for a compact worked analysis of EMS/CBM/rented equipment, source-sheet mapping, and high-risk conditions.

See `references/conflict-resolution-2026-08.md` for a real session resolving conflicts across all three sheets (EQUIPTOS CBM, RELAÇÃO EMS, BASE ALUGADOS), including the `placa='0'` pitfall and duplicate-vehicle consolidation steps.