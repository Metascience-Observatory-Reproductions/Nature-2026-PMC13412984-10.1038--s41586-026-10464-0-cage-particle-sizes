"""Transcribe sheet `Fig4g_GFP-intensity` of the Source Data workbook into a CSV.

Reads sources/41586_2026_10464_MOESM6_ESM.xlsx (not redistributed here) and writes
PMC13412984-fig4g-gfp-intensity.csv: one row per sheet row, the sheet row number, then the
nine per-particle columns (three experiments x 40nmGEMs, C3-B-a13, C3-B-a10; sheet columns
A-C, E-G, I-K). Values are the numbers stored in the cells, unchanged (the workbook holds
numbers there, not formulas); empty cells stay empty. Needs openpyxl.
"""

import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / 'sources' / '41586_2026_10464_MOESM6_ESM.xlsx'
OUT = HERE / 'PMC13412984-fig4g-gfp-intensity.csv'
COLS = [('A', 'exp1_gem40'), ('B', 'exp1_a13'), ('C', 'exp1_a10'),
        ('E', 'exp2_gem40'), ('F', 'exp2_a13'), ('G', 'exp2_a10'),
        ('I', 'exp3_gem40'), ('J', 'exp3_a13'), ('K', 'exp3_a10')]

ws = openpyxl.load_workbook(XLSX)['Fig4g_GFP-intensity']          # formulas kept, to show there are none
assert [ws[f'{c}2'].value for c in 'ABC'] == ['40nmGEMs', 'C3-B-α13', 'C3-B-α10']
n = 0
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet_row'] + [f'{name}_col{c}' for c, name in COLS])
    for r in range(3, 400):
        cells = [ws[f'{c}{r}'].value for c, _ in COLS]
        if all(v is None for v in cells):
            continue
        assert all(v is None or isinstance(v, (int, float)) for v in cells), (r, cells)
        w.writerow([r] + ['' if v is None else repr(v) if isinstance(v, float) else str(v) for v in cells])
        n += 1
print(f'wrote {OUT.name}: {n} sheet rows, all cells numbers (no formulas)')
