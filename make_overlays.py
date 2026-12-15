"""Draw the supplementary-workbook values of Fig. 2d on the published panel and compare its boxes.

Fig. 2d is a raster image (a letter-value box plot) inside the author manuscript PDF
(sources/10.1038--s41586-026-10464-0.pdf, page 25). This script

  1. takes the figure image out of the PDF and crops panel d;
  2. calibrates the y axis from two labelled ticks of the panel (constants below);
  3. recomputes from PMC13412984-fig2d-particle-sizes.csv the median and the box ends the
     legend names (middle 50%, 75%, 87.5% and 93.75% of the data) for each cone angle;
  4. reads the published box ends off the image (dark horizontal edges on the group's centre
     line) and writes figure_comparison.csv;
  5. writes overlays/figure_2d_overlay.png: the panel as published, and the same panel with
     the file's values and the recomputed box ends drawn on it.

Cells that replay.py reproduces (compare.csv) are red; the file's other cells are blue.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pymupdf                    # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '10.1038--s41586-026-10464-0.pdf'
PAGE = 24                         # 0-based: "Page 25" of the author manuscript
CROP = (1180, 0, 1800, 680)       # x0, y0, x1, y1 in pixels of the embedded 1800 x 1794 image

# Calibration, measured on the embedded image: centre rows of the tick marks left of the y axis
# (x = 1237-1240) labelled 250 and 50 (the ticks 200, 150, 100 sit at rows 154, 275, 396).
Y_TICK_HI, ROW_HI = 250.0, 33.0
Y_TICK_LO, ROW_LO = 50.0, 517.0
OTHER_TICKS = {200.0: 154.0, 150.0: 275.0, 100.0: 396.0}
# Centres of the x tick marks below the axis (rows 612-616), in the order of the panel.
GROUP_X = {'40': 1291.0, '20': 1387.0, '13': 1483.0, '10': 1579.0, '8': 1675.0}
TOL_NM = 1.0                      # agreement tolerance in nm (2.4 px); read-out accuracy about +-0.5 nm
LEVELS = [(25.0, '50%'), (12.5, '75%'), (6.25, '87.5%'), (3.125, '93.75%')]

PX_PER_NM = (ROW_LO - ROW_HI) / (Y_TICK_HI - Y_TICK_LO)


def row_of(v):
    return ROW_LO - (v - Y_TICK_LO) * PX_PER_NM


def nm_of(row):
    return Y_TICK_LO + (ROW_LO - row) / PX_PER_NM


def load_image():
    doc = pymupdf.open(PDF)
    xref = doc[PAGE].get_images()[0][0]
    pix = pymupdf.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    assert (pix.width, pix.height) == (1800, 1794), (pix.width, pix.height)
    return img.astype(int)


def letter_values(v):
    out = [('median', float(np.percentile(v, 50)))]
    for lo, name in LEVELS:
        out.append((f'{name} box low ({lo:g}th pct)', float(np.percentile(v, lo))))
        out.append((f'{name} box high ({100 - lo:g}th pct)', float(np.percentile(v, 100 - lo))))
    return out


def edge_rows(img, xc):
    """Rows where a near-black horizontal edge crosses the group's centre line."""
    x0 = int(round(xc)) - 3
    strip = img[:, x0:x0 + 7, :]
    dark = (strip.max(axis=2) < 75) & ((strip[:, :, 2] - strip[:, :, 0]) < 25)
    rows = np.where(dark.sum(axis=1) >= 6)[0]
    runs = []
    for r in rows:
        if runs and r - runs[-1][-1] <= 1:
            runs[-1].append(r)
        else:
            runs.append([r])
    return [float(np.mean(r)) for r in runs if len(r) <= 6]   # longer runs are vertical sides


def main():
    with open(HERE / 'PMC13412984-fig2d-particle-sizes.csv', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    reproduced = set()
    with open(HERE / 'compare.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            reproduced.add((r['cone_angle_deg'], int(r['sheet_cell'][1:])))
    values, flags = {}, {}
    for g in GROUP_X:
        cells = [(int(r['sheet_row']), float(r[g])) for r in rows if r[g] != '']
        values[g] = np.array([v for _, v in cells])
        flags[g] = np.array([(g, row) in reproduced for row, _ in cells])

    img = load_image()
    # calibration check: every labelled tick must sit where the two-tick calibration puts it
    for v, r in OTHER_TICKS.items():
        assert abs(row_of(v) - r) <= 1.0, (v, row_of(v), r)

    comp = []
    for g, xc in GROUP_X.items():
        edges = edge_rows(img, xc)
        lv_all = letter_values(values[g])
        lv_other = dict(letter_values(values[g][~flags[g]])) if flags[g].any() else {}
        for stat, v in lv_all:
            near = [e for e in edges if abs(nm_of(e) - v) <= 2 * TOL_NM]
            read = nm_of(min(near, key=lambda e: abs(nm_of(e) - v))) if near else None
            comp.append({
                'cone_angle_deg': g, 'n_file': len(values[g]), 'n_reproduced': int(flags[g].sum()),
                'statistic': stat, 'file_all_cells': f'{v:.2f}',
                'file_without_reproduced': f'{lv_other[stat]:.2f}' if lv_other else '',
                'figure_readout': '' if read is None else f'{read:.2f}',
                'diff_nm': '' if read is None else f'{read - v:+.2f}',
                'agrees': '' if read is None else str(abs(read - v) <= TOL_NM),
            })
    with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(comp[0]))
        w.writeheader()
        w.writerows(comp)
    n_stat = len(comp)
    n_agree = sum(c['agrees'] == 'True' for c in comp)
    n_unread = sum(c['agrees'] == '' for c in comp)

    # ---- drawing -------------------------------------------------------------------------------
    x0, y0, x1, y1 = CROP
    crop = img[y0:y1, x0:x1].astype(np.uint8)
    h, w = crop.shape[:2]
    scale = 1.5
    fig, axes = plt.subplots(1, 2, figsize=(2 * w * scale / 100, h * scale / 100 + 1.1), dpi=100)
    for ax in axes:
        ax.imshow(crop, extent=(x0, x1, y1, y0), interpolation='lanczos')
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis('off')
    axes[0].set_title('Fig. 2d as published', fontsize=11)
    ax = axes[1]
    for g, xc in GROUP_X.items():
        v, fl = values[g], flags[g]
        # file values as a rug: other cells blue (left of the box), reproduced cells red (right)
        for val in v[~fl]:
            ax.plot([xc - 46, xc - 40], [row_of(val)] * 2, color='#1f4fff', lw=0.6, alpha=0.8)
        for val in v[fl]:
            ax.plot([xc + 40, xc + 46], [row_of(val)] * 2, color='#e00000', lw=0.6, alpha=0.8)
        # recomputed median and box ends, all cells: green dashes across the box
        for k, (stat, val) in enumerate(letter_values(v)):
            half = 34 if k == 0 else 34 - 6 * ((k + 1) // 2)
            ax.plot([xc - half, xc + half], [row_of(val)] * 2, color='#00d000', lw=1.0)
        # median and quartiles without the reproduced cells: orange ticks
        if fl.any():
            for stat, val in letter_values(v[~fl])[:3]:
                ax.plot([xc + 30, xc + 46], [row_of(val)] * 2, color='#ff9900', lw=1.6)
    handles = [
        plt.Line2D([], [], color='#e00000', lw=1.5, label='file cells reproduced by replay.py'),
        plt.Line2D([], [], color='#1f4fff', lw=1.5, label='other file cells'),
        plt.Line2D([], [], color='#00d000', lw=1.5, label='median and box ends recomputed from all file cells'),
        plt.Line2D([], [], color='#ff9900', lw=2, label='median and quartiles without the reproduced cells'),
    ]
    ax.legend(handles=handles, loc='upper left', bbox_to_anchor=(0.11, 0.985), fontsize=8, framealpha=0.95)
    ax.set_title(f'with the workbook values drawn on top: {n_agree} of {n_stat} medians and box ends '
                 f'within ±{TOL_NM:g} nm', fontsize=10)
    fig.suptitle('Fig. 2d: 450 of 1,589 workbook cells reproduced by np.random.seed(42); '
                 'the plotted boxes are those of all 1,589 cells', fontsize=11)
    fig.tight_layout()
    (HERE / 'overlays').mkdir(exist_ok=True)
    fig.savefig(HERE / 'overlays' / 'figure_2d_overlay.png', dpi=100)
    print(f'figure_comparison.csv: {n_agree} of {n_stat} recomputed medians and box ends within '
          f'±{TOL_NM:g} nm of the published edge; {n_unread} not readable')
    print('wrote overlays/figure_2d_overlay.png')


if __name__ == '__main__':
    main()
