"""Consistency checks on the Fig. 2d supplementary-workbook data that need no claim about how the values arose.

Reads PMC13412984-fig2d-particle-sizes.csv, compare.csv (written by replay.py),
figure_comparison.csv (written by make_overlays.py) and, if present, the replay kit's
published_values.csv. Prints numbered observations.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GROUPS = ['40', '20', '13', '10', '8']
rows = list(csv.DictReader(open(HERE / 'PMC13412984-fig2d-particle-sizes.csv', encoding='utf-8')))
cells = {g: [(int(r['sheet_row']), float(r[g])) for r in rows if r[g] != ''] for g in GROUPS}
comp = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
repro = {(r['cone_angle_deg'], int(r['sheet_cell'][1:])) for r in comp}
BLOCK = {'10': (169, 132.45, 13.33, None), '13': (328, 96.96, 7.21, 0.025), '8': (109, 192.0, 23.24, 0.036)}
CLIP = -1.55
z = np.random.RandomState(42).standard_normal(300)
z1, z2 = z[:150], z[150:]


def vals(g, r0, r1):
    return np.array([v for r, v in cells[g] if r0 <= r <= r1])


def gen(centre, spread, rel, clip=CLIP, size_draws=z1):
    base = centre + spread * size_draws
    return base if rel is None else base * np.maximum(1 + rel * z2, 1 + clip * rel)


k = 0


def obs(text):
    global k
    k += 1
    print(f'{k}. {text}')


# 1. sample sizes
n = {g: len(cells[g]) for g in GROUPS}
obs('Values per column (cone angle 40/20/13/10/8): ' + '/'.join(str(n[g]) for g in GROUPS)
    + '; the Fig. 2 legend states "n=254/272/476/317/270 particles". The 150-cell blocks are '
    + ', '.join(f'{150} of {n[g]} ({g} deg)' for g in ['13', '10', '8']) + '.')

# 2. composition of each column
for g in GROUPS:
    runs = []
    for r, v in cells[g]:
        kind = 'whole' if v.is_integer() else '3-dec'
        if runs and runs[-1][0] == kind:
            runs[-1][2] = r
        else:
            runs.append([kind, r, r])
    desc = '; '.join(f'rows {a}-{b} {kind} ({sum(1 for r, _ in cells[g] if a <= r <= b)})' for kind, a, b in runs)
    nrep = sum(1 for r, _ in cells[g] if (g, r) in repro)
    obs(f'{g} deg column: {desc}; reproduced cells: {nrep}.')

# 3. the 22 whole numbers above the 10 deg block
e22 = vals('10', 147, 168)
obs(f'10 deg, the 22 whole numbers in rows 147-168 (just above the block): mean {e22.mean():.4f}, '
    f'SD {e22.std(ddof=1):.4f} (n-1). Rounded to two decimals these are 132.45 and 13.33, the '
    'mean and SD of the normal draws that reproduce rows 169-318.')

# 4. the 54 whole numbers above the 13 deg block and the 13 below the 8 deg block
d54, f13 = vals('13', 274, 327), vals('8', 259, 271)
obs(f'13 deg, the 54 whole numbers in rows 274-327: mean {d54.mean():.3f}, SD {d54.std(ddof=1):.3f} '
    f'(block centre 96.96, spread 7.21). 8 deg, the 13 whole numbers in rows 259-271: mean '
    f'{f13.mean():.3f}, SD {f13.std(ddof=1):.3f} (block centre 192, spread 23.24).')

# 5. two draws per cell in the 13 and 8 deg blocks
for g in ['13', '8']:
    r0, c, s, rel = BLOCK[g]
    v = vals(g, r0, r0 + 149)
    r1 = np.corrcoef(v, z1)[0, 1]
    A = np.c_[np.ones(150), z1]
    res = v - A @ np.linalg.lstsq(A, v, rcond=None)[0]
    r2 = np.corrcoef(res, z2)[0, 1]
    best_other = max(abs(np.corrcoef(res, np.random.RandomState(42).standard_normal(1500)[o:o + 150])[0, 1])
                     for o in range(300, 1350))
    obs(f'{g} deg block: correlation with seed-42 draws 0-149 r = {r1:.3f}; the residual of a straight-line '
        f'fit correlates with draws 150-299 at r = {r2:.3f} (largest |r| with any other 150-draw window '
        f'from 300 to 1349: {best_other:.3f}).')

# 6. the clip on the second draw
low = np.argsort(z2)[:7]
obs('Lowest second draws (block index: value): ' + ', '.join(f'{i}: {z2[i]:.3f}' for i in low)
    + f'. The five below {CLIP} are held at {CLIP}.')
for g in ['13', '8']:
    r0, c, s, rel = BLOCK[g]
    v = vals(g, r0, r0 + 149)
    no_clip = int((np.round(gen(c, s, rel, clip=-99)) == v).sum())
    ok = [cl for cl in np.arange(-1.700, -1.399, 0.001) if (np.round(gen(c, s, rel, clip=cl)) == v).all()]
    top = f'{max(ok):.3f}' if max(ok) < -1.4005 else '-1.400 (the end of the grid tried, -1.700 to -1.400)'
    obs(f'{g} deg block: without the clip {no_clip} of 150 cells reproduce; with these constants every '
        f'clip value from {min(ok):.3f} to {top} reproduces 150 of 150.')

# 7. the seed and stream position are specific
for g in ['10', '13', '8']:
    r0, c, s, rel = BLOCK[g]
    v = vals(g, r0, r0 + 149)
    counts = []
    for seed in range(1000):
        if seed == 42:
            continue
        zz = np.random.RandomState(seed).standard_normal(300)
        base = c + s * zz[:150]
        g2 = base if rel is None else base * np.maximum(1 + rel * zz[150:], 1 + CLIP * rel)
        counts.append(int((np.round(g2) == v).sum()))
    shift = []
    for off in (1, -1):
        zz = np.roll(z1, off)
        shift.append(int((np.round(gen(c, s, rel, size_draws=zz)) == v).sum()))
    obs(f'{g} deg block, same recipe with seeds 0-999 other than 42: at most {max(counts)} of 150 cells '
        f'(median {int(np.median(counts))}); seed 42 with the draws shifted by one position: {shift[0]} '
        f'and {shift[1]} of 150.')

# 8. rounding margins
for g in ['10', '13', '8']:
    d = [abs(float(r['published']) - float(r['generated'])) for r in comp if r['cone_angle_deg'] == g]
    obs(f'{g} deg block: every published value is the generated value rounded to a whole number; '
        f'largest |published - generated| {max(d):.5f} (0.5 would be a rounding boundary).')

# 9. the figure: letter values of all cells vs the published boxes
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
for g in GROUPS:
    sub = [r for r in fc if r['cone_angle_deg'] == g]
    read = [r for r in sub if r['agrees'] != '']
    agree = [r for r in read if r['agrees'] == 'True']
    worst = max(abs(float(r['diff_nm'])) for r in agree) if agree else float('nan')
    msg = (f'Fig. 2d, {g} deg: {len(agree)} of {len(read)} readable box ends and median within 1 nm of the '
           f'letter values of all {sub[0]["n_file"]} file cells (largest difference {worst:.2f} nm; '
           f'{len(sub) - len(read)} not readable)')
    if sub[0]['file_without_reproduced']:
        md = [r for r in sub if r['statistic'] == 'median'][0]
        q1 = [r for r in sub if r['statistic'].startswith('50% box low')][0]
        q3 = [r for r in sub if r['statistic'].startswith('50% box high')][0]
        msg += (f'. Without the {sub[0]["n_reproduced"]} reproduced cells the median and quartiles would be '
                f'{md["file_without_reproduced"]}, {q1["file_without_reproduced"]}-{q3["file_without_reproduced"]} '
                f'nm; with them {md["file_all_cells"]}, {q1["file_all_cells"]}-{q3["file_all_cells"]} nm '
                f'(figure: {md["figure_readout"] or "hidden by the T = 25 line"}, '
                f'{q1["figure_readout"]}-{q3["figure_readout"]} nm)')
    obs(msg + '.')

# 10. sizes quoted in the Results
med = {g: np.median([v for _, v in cells[g]]) for g in GROUPS}
med_wo = {g: np.median([v for r, v in cells[g] if (g, r) not in repro]) for g in GROUPS}
blk = {g: np.mean([v for r, v in cells[g] if (g, r) in repro]) for g in ['13', '10', '8']}
obs('Results text vs the file. "C2-B-alpha20 ... approximately 50-70nm": 20 deg median '
    f'{med["20"]:.1f}. "C2-B-alpha13 ... about 100 nm": 13 deg median {med["13"]:.1f} (without the block '
    f'{med_wo["13"]:.1f}). "A C2-B-alpha10 linker formed particles around 130 nm": 10 deg median '
    f'{med["10"]:.1f}, mean of the 150 reproduced cells {blk["10"]:.1f}, median without them {med_wo["10"]:.1f}. '
    f'"alpha = 8 deg linkers yielded particles approaching 200 nm": 8 deg median {med["8"]:.1f} '
    f'(without the block {med_wo["8"]:.1f}).')

# 11. the replay kit's values equal this transcription
kit = HERE / 'rngdetect_replay_kit' / 'published_values.csv'
if not kit.exists():
    kit = HERE.parent / 'forensic_review_rng' / 'replay' / 'published_values.csv'
if kit.exists():
    kv = [float(r['published']) for r in csv.DictReader(open(kit, encoding='utf-8'))]
    mine = list(vals('10', 169, 318))
    obs(f'The screen\'s replay kit lists {len(kv)} values; {sum(a == b for a, b in zip(kv, mine))} equal '
        'this transcription of 10 deg rows 169-318, in order.')

# 12. repeated three-decimal values and copied runs
dec = {g: [(r, v) for r, v in cells[g] if not v.is_integer()] for g in GROUPS}
seen = {}
for g in GROUPS:
    for r, v in dec[g]:
        seen.setdefault(v, []).append((g, r))
n_rep = sum(1 for v in seen.values() if len(v) > 1)
longest = (0, None)
seqs = {g: [v for _, v in dec[g]] for g in GROUPS}
for ga in GROUPS:
    for gb in GROUPS:
        a, b = seqs[ga], seqs[gb]
        for off in range(-len(a) + 1, len(b)):
            run = 0
            for i in range(len(a)):
                j = i + off
                if 0 <= j < len(b) and (ga, i) != (gb, j) and a[i] == b[j]:
                    run += 1
                    if run > longest[0]:
                        longest = (run, (ga, gb, off))
                else:
                    run = 0
obs(f'Three-decimal cells: {sum(len(v) for v in dec.values())} cells, {len(seen)} distinct values, {n_rep} of them '
    f'occur more than once; the longest run of consecutive cells repeated elsewhere in the sheet is {longest[0]} '
    'cell(s) long.')
