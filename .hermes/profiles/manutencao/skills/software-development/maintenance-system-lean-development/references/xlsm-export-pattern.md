# XLSM Export with openpyxl (FastAPI StreamingResponse)

Pattern for generating `.xlsm` files from database data using openpyxl in the manutencao FastAPI backend.

## Essential imports

```python
import io
from datetime import datetime, timezone
from fastapi.responses import StreamingResponse
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

THIN_BORDER = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin'),
)
HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
HEADER_FONT = Font(bold=True, color='FFFFFF', size=10)
DATA_FONT = Font(size=10)
```

## Workbook creation

```python
def _create_workbook():
    wb = openpyxl.Workbook()
    return wb  # Keep the default sheet (wb.active exists)
```

**Pitfall**: `wb.remove(wb.active)` at creation makes `ws = wb.active` return `None`. The fresh workbook has exactly one sheet — keep it.

## Writing data

```python
def _write_header(ws, headers: list[str]):
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER

def _write_row(ws, row_idx: int, values: list[str]):
    for col_idx, value in enumerate(values, 1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value or '')
        cell.font = DATA_FONT
        cell.border = THIN_BORDER

def _auto_width(ws, max_col: int):
    for col_idx in range(1, max_col + 1):
        max_len = 0
        for row in ws.iter_rows(min_col=col_idx, max_col=col_idx, values_only=True):
            val = str(row[0] or '')
            max_len = max(max_len, len(val))
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = min(max_len + 3, 50)
```

## Streaming response

```python
@router.get('/export/example')
def export_example(db: Session = Depends(get_db)):
    items = fetch_data(db)  # no pagination limit (e.g. limit=10000)
    wb = _create_workbook()
    ws = wb.active
    ws.title = 'ABA_NAME'
    _write_header(ws, HEADERS_LIST)
    for row_idx, item in enumerate(items, 2):
        _write_row(ws, row_idx, extract_cols(item))
    _auto_width(ws, len(HEADERS_LIST))

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename="export-{datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")}.xlsx"',
        },
    )
```

## Router method

Use `@router.get` for download endpoints — `@router.post` returns **405 Method Not Allowed** when the browser's `<a download>` or `window.location` tries a GET.

```python
# CORRECT — download via link/button click
@router.get('/ems')
def export_ems(...):

# WRONG — browser can't POST from a simple download link
@router.post('/ems')  # → 405
```

## Multiple abas from one .xlsm reference

When matching the exported columns to an existing .xlsm template's abas, inspect the file with openpyxl first:

```python
wb = openpyxl.load_workbook('/path/to/template.xlsm', data_only=True, keep_vba=False)
for name in wb.sheetnames:
    print(name)

ws = wb['ABA_NAME']
print(f"Columns: {ws.max_column}, Rows: {ws.max_row}")
for col in range(1, ws.max_column + 1):
    print(f"  Col {col}: {ws.cell(1, col).value}")
# Data may start at row 3+ (header + subheader rows)
for row in range(3, min(8, ws.max_row + 1)):
    vals = [ws.cell(row, c).value for c in range(1, ws.max_column + 1)]
    print(f"  Row {row}: {vals}")
```

When data rows have a header row at a non-row-1 offset (e.g. row 3), the system export creates a fresh clean sheet starting from row 1 with only one header row — the user will paste into the existing template.

## Dependencies

Add to `requirements.txt`:
```
openpyxl==3.1.5
```

The Docker image needs a rebuild (`docker compose build backend`) for the pip install — `docker compose up -d` alone won't pick up new pip packages (it uses a cached layer from `COPY requirements.txt && RUN pip install`).