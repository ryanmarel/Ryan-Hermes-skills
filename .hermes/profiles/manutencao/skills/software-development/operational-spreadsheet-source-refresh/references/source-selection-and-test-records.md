# Source selection and test-record validation

Use when a user says a known code from a workbook did not import.

## Fast diagnosis

1. Read the exact configured workbook path inside the running application/container and calculate its SHA256.
2. Search the configured workbook for the expected code before changing import logic.
3. Locate other likely workbook copies (Downloads, shared folders, operational source) and compare hashes. Do not assume the edited file is the configured source.
4. Run a preview against the exact user-selected upload file and inspect the record classification.
5. Search the database by all identifiers in the row: primary code, client/DB code, plate, and serial.

## Interpretation

- Code absent from configured source: the configured refresh cannot import it; correct the source selection or use manual upload of the intended file.
- Existing client/DB code: preview may update an existing master record instead of inserting a new one.
- Reused plate/serial/fleet: safe matching should classify as possible duplicate or conflict, never silently create/merge.

## Safe test-record preparation

When the user explicitly authorizes editing a test row, back up the workbook first. Give the test row unique values for every identifier used by matching (primary code, client/DB code, plate, serial, and fleet where present). Then validate the parser preview shows `NOVO` before confirmation.

After confirmation, verify the created record by primary code and report inserted/updated/conflict counts. Preserve the pre-import database backup for rollback.
