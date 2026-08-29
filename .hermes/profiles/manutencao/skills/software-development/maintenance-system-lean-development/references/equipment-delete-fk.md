# Equipment deletion blocked by foreign keys

Use when the detail screen reports `API retornou 500` during equipment deletion.

## Inspect the exact cause

```bash
docker compose logs --tail=200 backend | grep -E 'DELETE /api/v1/equipamentos|IntegrityError|ForeignKeyViolation|DETAIL'
```

List every FK that references the equipment ID:

```bash
docker compose exec -T db psql -U manutencao -d manutencao_oficina -Atc "SELECT tc.table_name, kcu.column_name, rc.delete_rule FROM information_schema.table_constraints tc JOIN information_schema.key_column_usage kcu ON tc.constraint_name=kcu.constraint_name AND tc.table_schema=kcu.table_schema JOIN information_schema.referential_constraints rc ON tc.constraint_name=rc.constraint_name AND tc.constraint_schema=rc.constraint_schema WHERE tc.constraint_type='FOREIGN KEY' AND kcu.column_name='equipamento_id' ORDER BY tc.table_name;"
```

Count dependencies for the target ID before changing anything:

```bash
docker compose exec -T db psql -U manutencao -d manutencao_oficina -Atc "SELECT 'equipamento_obra', count(*) FROM equipamento_obra WHERE equipamento_id=<ID> UNION ALL SELECT 'ordem_servico_interna', count(*) FROM ordem_servico_interna WHERE equipamento_id=<ID>;"
```

## Safe endpoint pattern

- `equipamento_obra` is a membership/link relation. Delete its rows first, `flush()`, then delete the equipment.
- `ordem_servico_interna` is an operational record. Do not delete it implicitly; return HTTP 409 with a clear `detail` message.
- Other `SET NULL` relations can remain and preserve their historical rows.

```python
internal_orders = db.query(InternalWorkOrder).filter(
    InternalWorkOrder.equipamento_id == equipment_id
).count()
if internal_orders:
    raise HTTPException(status_code=409, detail='...')

for link in db.query(EquipmentWorksite).filter(
    EquipmentWorksite.equipamento_id == equipment_id
).all():
    db.delete(link)
db.flush()
db.delete(equipment)
db.commit()
```

## Safe verification

Do not delete the real target while diagnosing. Validate the SQL ordering in a transaction and roll it back:

```sql
BEGIN;
DELETE FROM equipamento_obra WHERE equipamento_id=<ID>;
DELETE FROM equipamentos WHERE id=<ID>;
ROLLBACK;
```

Confirm the target and its dependent rows still exist after rollback. Then restart the bind-mounted backend and run Python compilation plus the affected API/UI checks.
