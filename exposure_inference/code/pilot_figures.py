"""Greyscale exposure-curve figures for the pilot studies. Usage: python3 pilot_figures.py <pilot_output dir>"""
import sys, json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker

d = sys.argv[1]
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})


def curve(ax, x, est, lo_p, hi_p, lo_u, hi_u, pub):
    ax.fill_between(x, lo_u, hi_u, color='0.85', lw=0, label='Uniform 95% band')
    ax.fill_between(x, lo_p, hi_p, color='0.65', lw=0, label='Pointwise 95% interval')
    ax.plot(x, est, color='black', lw=1.2, marker='o', ms=3, label='Estimate')
    ax.axhline(0, color='black', lw=0.6, ls=':')
    ax.axvline(pub, color='0.3', lw=0.6, ls='--')


g = pd.read_csv(f'{d}/brazys_A_grid.csv')
fig, ax = plt.subplots(figsize=(5.2, 3.4))
curve(ax, g.radius, g['diff'], g.lo_point, g.hi_point, g.lo_unif, g.hi_unif, 50)
ax.set_xlabel('Radius (km)'); ax.set_ylabel('Active minus inactive (bribe paid)')
ax.set_title('Brazys and Kotsadam (2020): effect by radius', loc='left', fontsize=9)
fig.legend(frameon=False, fontsize=8, loc='lower center', ncol=3)
ax.annotate('published\nradius', (50, ax.get_ylim()[1]), xytext=(53, ax.get_ylim()[1]), va='top', fontsize=7, color='0.3')
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(f'{d}/fig_brazys.png', dpi=200); plt.close(fig)

u = pd.read_csv(f'{d}/unfried_A_grid.csv')
r = u[u.threshold == 1000]
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), sharey=True)
curve(axs[0], r.radius, r.coef, r.lo_point, r.hi_point, r.lo_unif_radius, r.hi_unif_radius, 50)
axs[0].set_xscale('log'); axs[0].set_xticks([25, 50, 100, 200]); axs[0].set_xticklabels(['25', '50', '100', '200']); axs[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
axs[0].set_xlabel('Radius (km), threshold 1,000 deaths'); axs[0].set_ylabel('Years of education per high-intensity year')
axs[0].set_title('Unfried and Kis-Katos (2023): by radius', loc='left', fontsize=9)
handles, labels = axs[0].get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, fontsize=8, loc='lower center', ncol=3)
t = u[u.radius == 50]
curve(axs[1], t.threshold, t.coef, t.lo_point, t.hi_point, t.lo_unif_all, t.hi_unif_all, 1000)
axs[1].set_xscale('log'); axs[1].set_xlabel('Deaths threshold, radius 50 km (band over all 32 cells)')
axs[1].set_title('by intensity threshold', loc='left', fontsize=9)
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(f'{d}/fig_unfried.png', dpi=200); plt.close(fig)
