"""Transcribe sheet `Fig2d_cone-angle_size` of the Source Data workbook into a CSV.

Reads sources/41586_2026_10464_MOESM6_ESM.xlsx (Source Data for Fig. 2d and Fig. 4 of the
paper; not redistributed here) and writes PMC13412984-fig2d-particle-sizes.csv: one row per
sheet row, the sheet row number, then the five columns under their header (target cone angle
in degrees: 40, 20, 13, 10, 8). Values are the numbers stored in the cells, unchanged; empty
cells stay empty. Every cell of the sheet carries the number format "0", so Excel displays
all of them as whole numbers; the stored values are what is transcribed.

Needs openpyxl (not in requirements.txt: the CSV is committed, so replay.py does not need it).
"""

import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / 'sources' / '41586_2026_10464_MOESM6_ESM.xlsx'
OUT = HERE / 'PMC13412984-fig2d-particle-sizes.csv'

ws = openpyxl.load_workbook(XLSX, data_only=True)['Fig2d_cone-angle_size']
assert ws['A1'].value == 'cone angle (degree)' and ws['A2'].value == 'size (nm)'
cols = 'BCDEF'
header = ['sheet_row'] + [str(ws[f'{c}1'].value) for c in cols]
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(header)
    for r in range(2, ws.max_row + 1):
        cells = [ws[f'{c}{r}'].value for c in cols]
        if all(v is None for v in cells):
            continue
        w.writerow([r] + ['' if v is None else repr(v) if isinstance(v, float) else str(v) for v in cells])
print(f'wrote {OUT.name}: header {header}, sheet rows 2-{ws.max_row}')
