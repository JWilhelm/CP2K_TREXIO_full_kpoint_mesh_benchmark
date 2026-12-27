"""k-points of a MoS2 monolayer and occupation numbers of iron in the TREXIO file; run times (ten runs each)"""
import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 9, 'mathtext.fontset': 'custom', 'mathtext.it': 'Liberation Sans:italic', 'mathtext.rm': 'Liberation Sans'})
D = json.load(open('figure_data.json'))
A = np.array([[3.16, 0, 0], [-1.58, 2.7366402759588263, 0], [0, 0, 20]]); B = 2*np.pi*np.linalg.inv(A).T*10   # 1/nm
box = dict(frameon=True, fancybox=False, edgecolor='black', facecolor='white', framealpha=1)
fig, ax = plt.subplots(1, 4, figsize=(9.6, 2.9), gridspec_kw=dict(width_ratios=[1, 1, 1.25, .6]))
r = np.linalg.norm(B[0])/np.sqrt(3); a0 = np.arctan2(B[0][1], B[0][0]) + np.pi/6
hexagon = np.array([[r*np.cos(a0 + i*np.pi/3), r*np.sin(a0 + i*np.pi/3)] for i in range(7)])
def first_zone(k): return min((B.T @ (np.array(k) + [i, j, 0]) for i in (-1, 0, 1) for j in (-1, 0, 1)), key=lambda g: round(np.linalg.norm(g), 6))
for x, n, t in zip(ax, ('before', 'after'), ('current CP2K master', 'this pull request')):
    p = np.array([first_zone(k) for k in D[n]['k']]); q = np.array([first_zone(k) for k in D['reference']['k']])
    x.plot(*hexagon.T, color='black', lw=.8, zorder=2)
    x.scatter(q[:, 0], q[:, 1], s=34, facecolor='white', edgecolor='black', lw=.7, zorder=3, label='full mesh')
    x.scatter(p[:, 0], p[:, 1], s=12, color='#2a78d6', zorder=4, label='in the file')
    x.set(aspect='equal', xlim=(-18, 18), ylim=(-18, 24), xlabel='$k_x$ (nm$^{-1}$)'); x.set_title(f'MoS$_2$, {t}:\n{len(p)} of {len(q)} k-points', fontsize=9)
    for a in (x.xaxis, x.yaxis): a.set_major_locator(MultipleLocator(10)); a.set_minor_locator(MultipleLocator(5))
    x.legend(loc='upper right', fontsize=7, handletextpad=.1, borderpad=.3, ncol=1, **box)
ax[0].set_ylabel('$k_y$ (nm$^{-1}$)')
x = ax[2]
for n, m, c, z, l in (('Fe_reference', 'o', 'white', 3, 'all k-points in the SCF'), ('Fe_after', '.', '#2a78d6', 4, 'this pull request'), ('Fe_before', 'x', '#d03b3b', 5, 'current CP2K master')):
    e, o = np.array(D[n]['e']), np.array(D[n]['o']); s = abs(e) < 1.05
    if m == 'o': x.plot(e[s], o[s], m, ms=5.5, mfc=c, mec='black', mew=.7, zorder=z, label=l)
    else: x.plot(e[s], o[s], m, ms=4.5, color=c, mew=.9, zorder=z, label=l)
x.set(xlim=(-1, 1), ylim=(-.12, 1.85), xlabel='energy $E$ − $E$$_{Fermi}$ (eV)', ylabel='occupation number'); x.set_title('iron, 3×3×3 k-points,\nSYMMETRY T', fontsize=9)
x.xaxis.set_major_locator(MultipleLocator(1)); x.xaxis.set_minor_locator(MultipleLocator(.2)); x.yaxis.set_major_locator(MultipleLocator(1)); x.yaxis.set_minor_locator(MultipleLocator(.2))
x.legend(loc='upper right', fontsize=7, handletextpad=.2, borderpad=.3, **box)
x = ax[3]; m = [max(D['time_master']), max(D['time_fix'])]
x.bar([0, 1], m, width=.6, color=['0.6', '#2a78d6'], edgecolor='black', lw=.5, zorder=2)
x.set_xticks([0, 1], ['current\nmaster', 'this pull\nrequest'], fontsize=7.5); x.set_ylabel('run time (s)'); x.set_title('MoS$_2$, slowest\nof ten runs', fontsize=9)
x.yaxis.set_major_locator(MultipleLocator(10)); x.yaxis.set_minor_locator(MultipleLocator(5)); x.set_xlim(-.6, 1.6); x.set_ylim(0, max(m)*1.25)
for x, l in zip(ax, 'abcd'):
    x.grid(True, color='0.85', lw=.5); x.grid(True, which='minor', color='0.93', lw=.4); x.set_axisbelow(True)
    x.text(.03, .97, f'({l})', transform=x.transAxes, va='top', bbox=dict(fc='white', ec='none', pad=1), zorder=6)
fig.tight_layout(w_pad=.7); fig.savefig('trexio_full_kpoint_grid.png', dpi=220)
