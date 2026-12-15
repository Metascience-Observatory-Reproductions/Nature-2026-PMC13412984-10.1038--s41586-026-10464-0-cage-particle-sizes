"""Regenerate the Fig. 2d particle sizes that equal NumPy output, and compare every cell.

Three columns of the supplementary-workbook sheet `Fig2d_cone-angle_size` each hold a block of 150 whole
numbers that a fresh `np.random.seed(42)` reproduces:

  10 deg, sheet rows 169-318:  round(np.random.normal(132.45, 13.33, 150))
  13 deg, sheet rows 328-477:  round(size * factor), size = np.random.normal(96.96, 7.21, 150),
                               factor = np.random.normal(1, 0.025, 150) held at >= 1 - 1.55*0.025
   8 deg, sheet rows 109-258:  the same with 192, 23.24 and 0.036

Reads PMC13412984-fig2d-particle-sizes.csv (the transcribed sheet), writes compare.csv
(published, generated = the unrounded generator output, diff = published - generated) and exits
non-zero unless every one of the 450 cells equals the rounded generated value.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 150
CLIP = -1.55   # lowest value of the second normal draw that is used as drawn (see README)

# column, first sheet row, centre, spread, relative noise (None: no second draw)
BLOCKS = [
    ('10', 169, 132.45, 13.33, None),
    ('13', 328, 96.96, 7.21, 0.025),
    ('8', 109, 192.0, 23.24, 0.036),
]


def generate(centre, spread, rel):
    """One fresh seed-42 run: N normal draws, then (if rel) N more for a relative factor."""
    np.random.seed(42)
    size = np.random.normal(centre, spread, N)            # draws 0-149
    if rel is None:
        return size, None
    factor = np.random.normal(1.0, rel, N)                # draws 150-299
    factor = np.maximum(factor, 1.0 + CLIP * rel)
    return size * factor, factor


sheet = {}
with open(HERE / 'PMC13412984-fig2d-particle-sizes.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        sheet[int(r['sheet_row'])] = r

out, ok_total, n_total = [], 0, 0
for col, row0, centre, spread, rel in BLOCKS:
    gen, factor = generate(centre, spread, rel)
    ok = 0
    for i in range(N):
        row = row0 + i
        pub = float(sheet[row][col])
        g = float(gen[i])
        good = pub == float(np.round(g))
        ok += good
        d = pub - g
        out.append({
            'cone_angle_deg': col,
            'sheet_cell': f"{'BCDEF'[['40', '20', '13', '10', '8'].index(col)]}{row}",
            'draw_size': i,
            'draw_factor': '' if rel is None else N + i,
            'published': sheet[row][col],
            'generated': repr(g),
            'diff': '0' if d == 0 else f'{d:.2e}',
        })
    recipe = (f'round(normal({centre}, {spread}))' if rel is None else
              f'round(normal({centre}, {spread}) x max(normal(1, {rel}), {1 + CLIP * rel:.5g}))')
    print(f'{col:>2} deg, sheet rows {row0}-{row0 + N - 1}: {ok} of {N} cells reproduced by '
          f'np.random.seed(42); {recipe}')
    ok_total += ok
    n_total += N

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f'\n{ok_total} of {n_total} cells reproduced (NumPy {np.__version__}, legacy RandomState, seed 42).')
sys.exit(0 if ok_total == n_total else 1)
