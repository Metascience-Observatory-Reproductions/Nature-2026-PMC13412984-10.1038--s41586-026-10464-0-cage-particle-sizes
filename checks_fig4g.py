"""Fig. 4g source data: the cage intensities compared with the 40nm-GEM intensities, row by row.

Reads PMC13412984-fig4g-gfp-intensity.csv (written by transcribe_fig4g.py). For each of the three
experiments and each cage column it divides every cage cell by the 40nm-GEM cell of the same sheet
row and prints the range of the ratio. No random number generator is involved in this check.
"""

import csv
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'PMC13412984-fig4g-gfp-intensity.csv', encoding='utf-8')))
names = list(rows[0])[1:]
col = {n: [(int(r['sheet_row']), float(r[n])) for r in rows if r[n] != ''] for n in names}
ok = True
for e in (1, 2, 3):
    gname = next(n for n in names if n.startswith(f'exp{e}_gem40'))
    gem = dict(col[gname])
    print(f'Exp{e}: 40nmGEMs {len(gem)} cells (sheet rows {min(gem)}-{max(gem)}), median {statistics.median(gem.values()):.6f}')
    for cage in ('a13', 'a10'):
        cname = next(n for n in names if n.startswith(f'exp{e}_{cage}'))
        c = col[cname]
        ratios = [v / gem[r] for r, v in c if r in gem]
        k = round(statistics.median(ratios), 4)
        exact = sum(abs(v - k * gem[r]) <= 1e-9 * abs(v) for r, v in c if r in gem)
        ok &= exact == len(c)
        print(f'  C3-B-{cage}: {len(c)} cells (sheet rows {c[0][0]}-{c[-1][0]}); cage / GEM of the same row: '
              f'min {min(ratios):.9f}, max {max(ratios):.9f}; {exact} of {len(c)} cells equal {k} x the GEM cell; '
              f'median {statistics.median(v for _, v in c):.6f}, / GEM median {statistics.median(v for _, v in c) / statistics.median(gem.values()):.6f}')
sys.exit(0 if ok else 1)
