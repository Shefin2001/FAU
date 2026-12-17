"""[OPUS] x spacing along the track (z = 0) inside the Sim2 gap box: Sim2 vs v7 vs v8."""
import os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
AG = r"D:/FAU/Schaeffler/diffusion comaprison/analysis/mesh_design/agentB_ohne"
G = np.load(r"C:/Users/Shefin/AppData/Local/Temp/claude/s/675239865896/scratchpad/gapgrid.npy")
def track_x(X):
    P = X[(np.abs(X[:, 2]) < 1e-6) & (X[:, 0] > 1.6135 - 1e-6) & (X[:, 0] < 3.54 + 1e-6)]
    T = P[P[:, 1] < P[:, 1].min() + 1e-4]; return np.unique(np.round(T[:, 0], 7))
S = {'Sim2': G[:, 0, 0, 0][G[:, 0, 0, 0] <= 3.54 + 1e-6]}
for lab, f in [('v7', '_v9_X.npy'), ('v8', '_v10_X.npy')]:
    if os.path.exists(os.path.join(AG, f)): S[lab] = track_x(np.load(os.path.join(AG, f)))
COL = {'Sim2': '#257de0', 'v7': '#f47230', 'v8': '#00b894'}
fig, ax = plt.subplots(2, 1, figsize=(10, 6.6), sharex=True, gridspec_kw=dict(height_ratios=[2, 1.2]))
for lab, xs in S.items():
    dx = np.diff(xs)*1e3; xm = 0.5*(xs[1:]+xs[:-1]); r = dx[:-1]/dx[1:]           # ratio toward the contact
    r = np.maximum(r, 1/r)
    same = lab == 'v7' and 'v8' in S and len(S['v8']) == len(xs) and np.abs(S['v8']-xs).max() < 1e-4
    ls, lw, z = ('--', 1.4, 5) if lab == 'v7' else ('-', 2.2, 3)
    ax[0].step(xs[:-1], dx, where='post', color=COL[lab], lw=lw, ls=ls, zorder=z, label=f"{lab}: {len(dx)} cells, {dx.min():.2f}–{dx.max():.2f} µm" + ("  (same as v8, dashed)" if same else ""))
    ax[0].plot(xs[:-1], dx, '|', color=COL[lab], ms=6, alpha=.6)
    ax[1].plot(xs[1:-1], r, 'o' if lab != 'v7' else 'x', color=COL[lab], ms=3.5 if lab != 'v7' else 3, label=lab, zorder=5 if lab == 'v7' else 3)
    print(lab, len(dx), 'cells, max neighbour ratio %.3f at x %.4f' % (r.max(), xs[1:-1][r.argmax()]))
ax[0].axvline(3.1539, color='#999', ls='--', lw=1); ax[0].text(3.16, 26.3, 'Sim2 step\nx = 3.1539', fontsize=8, color='#555', va='top')
ax[0].axvspan(2.0, 2.9, color='#999', alpha=.12); ax[0].text(2.45, 11.2, 'meniscus region x ≈ 2.0–2.9', ha='center', fontsize=8, color='#555')
ax[0].set_ylabel('cell length in x, Lx (µm)'); ax[0].set_ylim(10, 27); ax[0].legend(frameon=False, loc='lower left'); ax[0].grid(alpha=.25)
ax[0].set_title('x spacing along the track (z = 0), gap box from its front edge to the contact', loc='left', fontsize=11)
ax[1].axhline(1, color='#999', lw=.8); ax[1].set_ylabel('size ratio of\nneighbouring cells'); ax[1].set_ylim(0.95, 1.9); ax[1].set_yticks([1, 1.2, 1.4, 1.6, 1.8]); ax[1].annotate('Sim2: 24.85 → 13.79 µm\nin one step (×1.80)', (3.1539, 1.80), (2.6, 1.6), fontsize=8, color='#555', arrowprops=dict(arrowstyle='->', color='#999')); ax[1].text(3.0, 1.12, 'v7/v8: at most ×1.04', fontsize=8, color='#555'); ax[1].grid(alpha=.25)
ax[1].set_xlabel('x (mm)   (contact at x = 3.54)'); ax[1].set_xlim(1.6135, 3.54); ax[1].legend(frameon=False, loc='upper left', ncol=3)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'x_grading.png'), dpi=150); print('saved')
