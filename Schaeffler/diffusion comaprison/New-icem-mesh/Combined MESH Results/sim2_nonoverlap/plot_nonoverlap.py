"""[OPUS] Picture of where Sim2's non-overlapping interface faces sit (reads nonoverlap_faces.csv)."""
import csv, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = list(csv.DictReader(open('nonoverlap_faces.csv')))
X0, X1, Z1 = 1.6135, 5.4665, 1.9265
def unfold(r):           # front z 0->Z1, then side x X0->X1, then rear z Z1->0  (mm along the interface rim)
    x, z = float(r['x_mm']), float(r['z_mm'])
    if r['patch'] == 'front': return z
    if r['patch'] == 'side':  return Z1 + (x - X0)
    return Z1 + (X1 - X0) + (Z1 - z)
HEX, POLY = '#257de0', '#f47230'
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw=dict(width_ratios=[2.3, 1]))
for zone_is_poly, col, lab in [(False, HEX, 'gap (hexa) side: 301 faces, 3,610 µm²'), (True, POLY, 'poly side: 261 faces, 2,245 µm²')]:
    Q = [r for r in R if r['zone'].startswith('polyhedral') == zone_is_poly]
    u = np.array([unfold(r) for r in Q]); s = np.array([float(r['s_across_gap']) for r in Q]); a = np.array([float(r['area_mm2'])*1e6 for r in Q])
    ax[0].scatter(u, s, s=8 + a/2, c=col, alpha=.75, edgecolors='white', linewidths=.5, label=lab)
for b in [Z1, Z1 + X1 - X0]: ax[0].axvline(b, color='#999', lw=1, ls='--')
L = 2*Z1 + X1 - X0
ax[0].text(Z1/2, 1.09, 'FRONT face  x = 1.6135', ha='center'); ax[0].text(Z1 + (X1-X0)/2, 1.09, 'SIDE face  z = 1.9265', ha='center'); ax[0].text(L - Z1/2, 1.09, 'REAR face  x = 5.4665', ha='center')
ax[0].set_xlim(0, L); ax[0].set_ylim(-0.08, 1.15); ax[0].set_yticks([0, .25, .5, .75, 1]); ax[0].set_yticklabels(['0  track', '.25', '.5', '.75', '1  ball'])
ax[0].set_xlabel('position along the interface, unfolded front → side → rear (mm)'); ax[0].set_ylabel('height across the gap (fraction)')
ax[0].set_title('Sim2: where the 562 non-overlapping faces are (dot size ∝ face area)', loc='left', fontsize=11)
ax[0].legend(loc='center', frameon=False, fontsize=9); ax[0].grid(alpha=.25)
# right: top view of the front/side corner (x vs z), only the mid-gap corner faces
for zone_is_poly, col in [(False, HEX), (True, POLY)]:
    Q = [r for r in R if r['zone'].startswith('polyhedral') == zone_is_poly and float(r['x_mm']) < 1.63 and float(r['z_mm']) > 1.90 and .05 < float(r['s_across_gap']) < .95]
    ax[1].scatter([(float(r['x_mm'])-X0)*1e3 for r in Q], [(float(r['z_mm'])-Z1)*1e3 for r in Q], s=[8 + float(r['area_mm2'])*1e6/2 for r in Q], c=col, alpha=.8, edgecolors='white', linewidths=.5)
ax[1].plot([0, 0, 8], [-8, 0, 0], color='#444', lw=1.5); ax[1].text(0.3, -7.6, 'hexa front face', fontsize=8, color='#444'); ax[1].text(4, 0.4, 'hexa side face', fontsize=8, color='#444')
ax[1].set_xlim(-1, 10); ax[1].set_ylim(-8, 2); ax[1].set_aspect('equal')
ax[1].set_xlabel('x − 1.6135 (µm)'); ax[1].set_ylabel('z − 1.9265 (µm)')
ax[1].set_title('Top view of the front/side corner\n(mid-gap faces only)', loc='left', fontsize=11); ax[1].grid(alpha=.25)
fig.tight_layout(); fig.savefig('sim2_nonoverlap_map.png', dpi=150); print('saved')
