"""Quick script to read and analyze the motor list Excel file."""
import openpyxl

wb = openpyxl.load_workbook('data/2023-108-MOTOR-LIST-2024-12-19.xlsx', data_only=True)
print('Sheets:', wb.sheetnames)

for sname in wb.sheetnames:
    ws = wb[sname]
    print(f'\n=== Sheet: {sname} ===')
    print(f'Rows: {ws.max_row}, Cols: {ws.max_column}')
    
    # Print first 8 rows
    for row_idx in range(1, min(9, ws.max_row + 1)):
        vals = []
        for col_idx in range(1, min(ws.max_column + 1, 35)):
            cell = ws.cell(row=row_idx, column=col_idx)
            v = cell.value
            if v is not None:
                vals.append(f'C{col_idx}={str(v)[:80]}')
        if vals:
            sep = ' | '
            print(f'  R{row_idx}: {sep.join(vals)}')
    
    # Print a sample of data rows (rows 9-15)
    print('  --- Sample data rows ---')
    for row_idx in range(9, min(20, ws.max_row + 1)):
        vals = []
        for col_idx in range(1, min(ws.max_column + 1, 35)):
            cell = ws.cell(row=row_idx, column=col_idx)
            v = cell.value
            if v is not None:
                vals.append(f'C{col_idx}={str(v)[:80]}')
        if vals:
            sep = ' | '
            print(f'  R{row_idx}: {sep.join(vals)}')
