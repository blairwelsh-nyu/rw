"""Builds paper/manuscript.md and its figures from the output files and paper/manuscript_template.md.

Run from exposure_inference/:  python3 code/make_paper.py
Tables 3, 5, 6 and 7 are copied from audit_writeup.md and remaining_checks.md, which are themselves
written from the output files; Tables 2 and 4, the figures and all in-text counts are computed here.
"""
import json, re, statistics as st, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, 'code')
import make_writeup as mw          # rebuilds audit_writeup.md and exposes the placebo rows

BLUE, ORANGE, INK, MUTED, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e3e3e3'
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.linewidth': 0.6, 'savefig.dpi': 300, 'savefig.bbox': 'tight'})
L = lambda f: json.load(open(f))
pct = lambda v, d=1: f'{100 * v:.{d}f}%'
rows = mw.rows
short = lambda r: r['study'].split(' (')[0]


def table_after(path, heading):
    s = open(path).read(); s = s[s.index(heading):]
    lines = s.splitlines(); i = next(k for k, l in enumerate(lines) if l.startswith('|'))
    j = i
    while j < len(lines) and lines[j].startswith('|'):
        j += 1
    return '\n'.join(lines[i:j])


# Figure 1: placebo rejection rates
o = sorted(rows, key=lambda r: r['rej'])
fig, ax = plt.subplots(figsize=(6.3, 5.2))
yy = np.arange(len(o))
ax.hlines(yy, 0, [100 * r['rej'] for r in o], color=GRID, lw=1, zorder=1)
for fr, fc, lab in (('survey', BLUE, 'Survey exposure'), ('district', 'white', 'District or grid')):
    k = [i for i, r in enumerate(o) if (r['frame'] == 'survey') == (fr == 'survey')]
    ax.scatter([100 * o[i]['rej'] for i in k], k, s=38, facecolor=fc, edgecolor=BLUE, lw=1.4, zorder=3, label=lab)
ax.axvline(5, color=INK, lw=0.8, ls=(0, (4, 3)), zorder=2)
ax.text(5.6, len(o) - 0.35, 'nominal 5%', color=MUTED, fontsize=8, va='center')
ax.set_yticks(yy); ax.set_yticklabels([short(r) for r in o]); ax.set_ylim(-0.7, len(o) - 0.1)
ax.set_xlim(0, 60); ax.set_xlabel('Placebo exposures significant at the 5% level (% of draws)')
ax.tick_params(axis='y', length=0); ax.legend(frameon=False, loc='lower right', handletextpad=0.2)
fig.savefig('paper/figures/fig1_placebo_rejection.png'); fig.savefig('paper/figures/fig1_placebo_rejection.pdf'); plt.close(fig)

# Figure 2: exposure curves with pointwise and uniform intervals
bz = pd.read_csv('pilot_output/brazys_A_grid.csv'); hc = pd.read_csv('audit_output/hc_authors_sweep_20_50.csv')
hcc = L('audit_output/hc_summary.json')['authors_sweep_20_50']['supt_crit']
fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9))
panels = ((axs[0], bz.radius, bz['diff'], bz.lo_point, bz.hi_point, bz.lo_unif, bz.hi_unif, 50, 'Brazys and Kotsadam (2020)'),
          (axs[1], hc.radius, hc.est, hc.est - 1.96 * hc.se, hc.est + 1.96 * hc.se, hc.est - hcc * hc.se, hc.est + hcc * hc.se, 20, 'Huang and Cao (2023)'))
for ax, r, e, lp, hp, lu, hu, pub, title in panels:
    ax.fill_between(r, lu, hu, color=BLUE, alpha=0.16, lw=0, label='Uniform 95% band')
    ax.fill_between(r, lp, hp, color=BLUE, alpha=0.34, lw=0, label='Pointwise 95% interval')
    ax.plot(r, e, color=BLUE, lw=2, label='Estimate')
    ax.axhline(0, color=INK, lw=0.7)
    ax.scatter([pub], [float(e[r == pub].iloc[0])], s=42, facecolor='white', edgecolor=INK, lw=1.3, zorder=5, label='Published radius')
    ax.set_title(title, fontsize=9, loc='left', color=INK); ax.set_xlabel('Radius (km)')
axs[0].set_ylabel('Active minus inactive')
h, l = axs[0].get_legend_handles_labels()
fig.tight_layout(rect=(0, 0.09, 1, 1)); fig.legend(h, l, frameon=False, fontsize=8, ncol=4, loc='lower center'); fig.savefig('paper/figures/fig2_exposure_curves.png'); fig.savefig('paper/figures/fig2_exposure_curves.pdf'); plt.close(fig)

# Figure 3: published t against the smallest t under alternative standard errors
o = sorted(rows, key=lambda r: abs(r['t']))
fig, ax = plt.subplots(figsize=(6.3, 5.2)); yy = np.arange(len(o))
ax.hlines(yy, [min(abs(r['t']), r['alt']) for r in o], [max(abs(r['t']), r['alt']) for r in o], color=GRID, lw=2, zorder=1)
ax.scatter([abs(r['t']) for r in o], yy, s=38, color=BLUE, zorder=3, label='Published standard error')
ax.scatter([r['alt'] for r in o], yy, s=38, marker='D', color=ORANGE, zorder=3, label='Smallest among the alternatives')
ax.axvline(1.96, color=INK, lw=0.8, ls=(0, (4, 3))); ax.text(2.02, -0.55, '1.96', color=MUTED, fontsize=8, va='center')
ax.set_yticks(yy); ax.set_yticklabels([short(r) for r in o]); ax.tick_params(axis='y', length=0); ax.set_ylim(-0.9, len(o) - 0.3)
ax.set_xlim(0, 7.5); ax.set_xlabel('Absolute t statistic'); ax.legend(frameon=False, loc='lower right', handletextpad=0.2)
fig.savefig('paper/figures/fig3_alternative_se.png'); fig.savefig('paper/figures/fig3_alternative_se.pdf'); plt.close(fig)

# Table 2: simulation
s1, s2 = L('pilot_output/sim_check.json'), L('pilot_output/sim_blocks.json')
sc = list(s1)
simrows = [('Published radius, cluster-robust t against 1.96', [s1[k]['point_fixed'] for k in sc]),
           ('Best of ten radii against 1.96', [s1[k]['point_search'] for k in sc]),
           ('Uniform band, scores by survey cluster', [s1[k]['uniform'] for k in sc]),
           ('Uniform band, scores by 100 km block (49 blocks)', [s2[k]['block_100km']['any_radius_band'] for k in sc]),
           ('Uniform band, scores by 175 km block (16 blocks)', [s2[k]['block_175km']['any_radius_band'] for k in sc]),
           ('Spatial-noise placebo test at the published radius', [s1[k]['placebo'] for k in sc])]
T2 = '| Procedure | Independent outcome | Spatial outcome, range 50 km | Spatial outcome, range 150 km |\n|---|---|---|---|\n' + \
     '\n'.join(f'| {a} | ' + ' | '.join(pct(v) for v in b) + ' |' for a, b in simrows)

# Table 4: placebo
T4 = ('| Study | Regression | Published t | Moran\'s I of residuals | Smallest \\|t\\| among alternatives | Placebo share | Placebo rejection at 5% | Reproduction |\n|---|---|---|---|---|---|---|---|\n'
      + '\n'.join(f"| {r['study']} | {r['label']} | {r['t']:.2f} | {r['mor']:.2f} | {r['alt']:.2f} | {pct(r['share'])} | {pct(r['rej'])} | {r['verif']} |" for r in rows))

rej = [r['rej'] for r in rows]; over = [r for r in rows if r['share'] > 0.05]
fall = [r for r in rows if abs(r['t']) > 1.96 and r['alt'] < 1.96]
both = [r for r in over if r in fall]
u = L('audit_output/unfried_checks.json'); t24 = L('audit_output/tuki24_summary.json')['radii']['30']
V = dict(
    N_B=len(rows), N_SURVEY_B=sum(r['frame'] == 'survey' for r in rows), N_DIST_B=sum(r['frame'] != 'survey' for r in rows),
    MED_REJ=pct(st.median(rej)), MIN_REJ=pct(min(rej)), MAX_REJ=pct(max(rej)), N_REJ_GT10=sum(x > 0.10 for x in rej),
    N_REJ_LE22=sum(x <= 0.22 for x in rej), N_REJ_GT22=sum(x > 0.22 for x in rej),
    N_SHARE_GT5=len(over), LIST_SHARE_GT5=', '.join(f'{short(r)} ({pct(r["share"])})' for r in over),
    N_ALT_FALL=len(fall), LIST_ALT_FALL=', '.join(short(r) for r in fall), N_BOTH=len(both), LIST_BOTH=', '.join(short(r) for r in both),
    N_EXACT=sum(r['verif'] in ('exact', 'close', 'matches working paper') for r in rows),
    SIM_FIX_IND=pct(s1[sc[0]]['point_fixed']), SIM_SEARCH_IND=pct(s1[sc[0]]['point_search']), SIM_UNI_IND=pct(s1[sc[0]]['uniform']),
    SIM_UNI_SP50=pct(s1[sc[1]]['uniform']), SIM_UNI_SP150=pct(s1[sc[2]]['uniform']), SIM_FIX_SP50=pct(s1[sc[1]]['point_fixed'], 0),
    SIM_FIX_SP150=pct(s1[sc[2]]['point_fixed'], 0), SIM_PLA_LO=pct(min(s1[k]['placebo'] for k in sc)), SIM_PLA_HI=pct(max(s1[k]['placebo'] for k in sc)),
    SIM_CRIT=f"{s1[sc[0]]['crit']:.2f}", SIM_B100_IND=pct(s2[sc[0]]['block_100km']['any_radius_band']), SIM_B175_IND=pct(s2[sc[0]]['block_175km']['any_radius_band']),
    SIM_B_SP_LO=pct(min(s2[k][b]['any_radius_band'] for k in sc[1:] for b in ('block_100km', 'block_175km')), 0),
    SIM_B_SP_HI=pct(max(s2[k][b]['any_radius_band'] for k in sc[1:] for b in ('block_100km', 'block_175km')), 0),
    U_CRIT24=f"{u['grid']['region']['all_24']['crit']:.2f}", U_CRIT_R=f"{u['grid']['region']['radii_only']['crit']:.2f}",
    U_CRIT_W=f"{u['grid']['region']['windows_only']['crit']:.2f}", U_T=f"{u['grid']['region']['t_published_cell']:.2f}",
    U_BEYOND24=u['grid']['region']['all_24']['beyond_band'], U_POINT24=u['grid']['region']['pointwise'],
    U_CAL_T50=f"{u['displacement']['50']['t_calibrated']:.2f}", U_CAL_B50=f"{u['displacement']['50']['coef_calibrated']:.3f}",
    U_NAIVE_B50=f"{u['displacement']['50']['coef_naive']:.3f}", U_CORR50=f"{u['displacement']['50']['corr_naive_calibrated']:.3f}",
    T24_T=f"{t24['t']['default']:.2f}", T24_TD=f"{t24['t']['district']:.2f}", T24_F=f"{t24['first_stage_F']['default']:.1f}", T24_FD=f"{t24['first_stage_F']['district']:.1f}",
    TABLE2=T2, TABLE4=T4,
    TABLE3=table_after('audit_writeup.md', '## Diagnostic A'), TABLE5=table_after('audit_writeup.md', '## Clustering below'),
    TABLE6=table_after('remaining_checks.md', '## 2. Uniform band with spatial blocks'),
    TABLE7=table_after('remaining_checks.md', '## 5. Uniform band with coarse clusters'),
)
txt = open('paper/manuscript_template.md').read()
for k, v in V.items():
    txt = txt.replace('{{' + k + '}}', str(v))
left = re.findall(r'\{\{[A-Z0-9_]+\}\}', txt)
assert not left, left
open('paper/manuscript.md', 'w').write(txt)
body = txt.split('## References')[0]
print('words in main text:', len(re.findall(r"[A-Za-z][A-Za-z'-]+", re.sub(r'^\|.*$', '', body, flags=re.M))))
print({k: v for k, v in V.items() if not k.startswith('TABLE')})
