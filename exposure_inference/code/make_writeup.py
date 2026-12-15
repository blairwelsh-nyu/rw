"""Builds audit_writeup.md: the placebo table and its summary counts are read from the output files."""
import json, statistics as st
o = 'audit_output/'; p = 'pilot_output/'; L = lambda f: json.load(open(f))
rows = []
def add(study, frame, label, t, share, rej, mor, alt, verif):
    rows.append(dict(study=study, frame=frame, label=label, t=t, share=share, rej=rej, mor=mor, alt=alt, verif=verif))
def addb(study, frame, label, r, verif):
    add(study, frame, label, r['t'], r['share_abs_t_ge_published'], r['reject_rate_5pct'], r['moran_resid_I'], min(abs(v) for v in r['alt_t'].values()), verif)
# pilot
b = L(p + 'brazys_B_summary.json'); rr = L(p + 'brazys_rerand_summary.json')['placebo']
add('Brazys and Kotsadam (ISQ 2020)', 'survey', 'active minus inactive, 25 km (sites re-randomised: relocate)', b['t_published'], rr['relocate']['share_abs_t_ge_published'], rr['relocate']['reject_rate_5pct'], b['moran_resid_I'], min(abs(v) for v in b['alt_t'].values()), 'exact')
u = L(p + 'unfried_summary.json'); uc = L(p + 'unfried_rerand_common.json')
add('Unfried and Kis-Katos (JPR 2023)', 'survey', 'conflict exposure (events shifted)', u['A']['t'], uc['share_abs_t_ge_published'], uc['reject_rate_5pct'], u['B']['moran_resid_I'], min(abs(v) for v in u['B']['alt_t'].values()), 'matches working paper')
a = L(p + 'abs_summary.json')['dem']
add('Acharya, Blackwell and Sen (JOP 2016)', 'district', 'Democratic identification on 1860 slave share', a['t'], a['placebo_raw']['share_abs_t_ge_published'], a['placebo_raw']['reject_rate_5pct'], a['moran_resid_I'], min(abs(v) for v in a['alt_t'].values()), 'unverified')
pd_ = L(p + 'pdm_summary.json')['battle_index']
add('Pierskalla, De Juan and Montgomery (BJPS 2019)', 'grid', 'battle index', pd_['t'], pd_['share_abs_t_ge_published'], pd_['reject_rate_5pct'], pd_['moran_resid_I'], min(abs(v) for v in pd_['alt_t'].values()), 'exact')
# audit
j = L(o + 'pengl_summary.json'); B = j['B']; add('Pengl, Roessler and Rueda (APSR 2022)', 'survey', 'cash-crop area, first column', j['t'], B['share_abs_t_ge_published'], B['reject_rate_5pct'], B['moran_resid_I'], min(abs(v) for v in B['alt_t'].values()), 'close')
k = L(o + 'kaila_summary.json')['whz']['B']; addb('Kaila, Nawo and Son (EDCC, forthcoming)', 'survey', 'weight-for-height, 20 km and 3 months', k, 'unverified')
bl = L(o + 'blair_summary.json'); kk = [x for x in bl if x.startswith('r2_c_state_top|acled_any_wartime') and not x.endswith('i10')][0]; r = bl[kk]
add('Blair (BJPS 2022)', 'survey', 'prefers state security, any wartime event nearby', r['t'], r['share_abs_t_ge_published'], r['reject_rate_5pct'], r['moran_resid_I'], min(abs(v) for v in r['alt_t'].values()), 'unverified')
for f, study, key, label, verif in (
    ('dfgn', 'Dower et al. (APSR 2018)', 'reduced_form', 'representation on serf share (reduced form)', 'unverified'),
    ('haff', 'Haffert (APSR 2022)', 'col2', 'Catholic share x Prussia', 'unverified'),
    ('zhb', 'Ziblatt, Hilbig and Bischof (APSR 2024)', 'hannover_dist|controls and state effects', 'dialect distance, controls and state effects', 'unverified'),
    ('maz', 'Mazumder (AJPS 2018)', 'resent', 'racial resentment on protest', 'unverified'),
    ('char', 'Charnysh (World Politics 2022)', 'PC1', 'relief index on Muslim share', 'unverified'),
    ('baut', 'Bautista et al. (AJPS 2023)', 'VoteShareNo|DMilitaryPresence', 'No share on military presence (reduced form)', 'exact'),
    ('ll', 'Lankina and Libman (APSR 2021)', 'democ_vanhanen_96|region dummies', 'Vanhanen index on meshchane share', 'unverified'),
    ('wang', 'Wang (BJPS 2021)', 'trustcentralhead|full controls', 'trust in central leaders, full controls', 'exact'),
    ('pk', 'Pardelli and Kustov (World Politics 2022)', 'afrodes.prop.2000|ln.pc.receita1920.sd', 'Afro-descendant share on 1920 state capacity', 'unverified'),
    ('hh', 'Hager and Hilbig (AJPS 2019)', 'women in council, controls', 'women in council, controls', 'unverified'),
    ('dj', 'De Juan et al. (APSR 2024)', 'nsdap_share', 'NSDAP share on fatality rate, pooled', 'exact'),
    ('har', 'Harada, Ito and Smith (JOP 2024)', 'lnr_proexe|2015', 'managers and professionals 2015 (polynomial version)', 'not the published model')):
    addb(study, 'district', label, L(o + f + '_summary.json')[key], verif)
w = L(o + 'wilf_summary.json')['schools 2009-12 (model 5)']['B']; addb('Wilfahrt (World Politics 2018)', 'district', 'schools 2009-12 (linear model)', w, 'not the published model')
g = L(o + 'gv_summary.json'); addb('Gingerich and Vogler (World Politics 2021)', 'district', 'land inequality on Black Death score', g['landgini']['B'], 'unverified')
n = len(rows); rej = [r['rej'] for r in rows]; over = [r for r in rows if r['share'] > 0.05]
fall = [r for r in rows if abs(r['t']) > 1.96 and r['alt'] < 1.96]
tab = "\n".join(f"| {r['study']} | {r['label']} | {r['t']:.2f} | {r['mor']:.2f} | {r['alt']:.2f} | {100*r['share']:.1f}% | {100*r['rej']:.1f}% | {r['verif']} |" for r in rows)
sim = L(p + 'sim_check.json')
txt = open('code/writeup_template.md').read()
txt = (txt.replace('{{TABLE_B}}', tab).replace('{{N_B}}', str(n)).replace('{{MED_REJ}}', f"{100*st.median(rej):.1f}%")
       .replace('{{MIN_REJ}}', f"{100*min(rej):.1f}%").replace('{{MAX_REJ}}', f"{100*max(rej):.1f}%")
       .replace('{{N_REJ_GT10}}', str(sum(x > 0.10 for x in rej))).replace('{{N_SHARE_GT5}}', str(len(over)))
       .replace('{{LIST_SHARE_GT5}}', "; ".join(f"{r['study'].split(' (')[0]} ({100*r['share']:.1f}%)" for r in over))
       .replace('{{N_ALT_FALL}}', str(len(fall))).replace('{{LIST_ALT_FALL}}', "; ".join(r['study'].split(' (')[0] for r in fall))
       .replace('{{SIM_IND_SEARCH}}', f"{100*sim['independent outcome']['point_search']:.1f}%").replace('{{SIM_IND_UNI}}', f"{100*sim['independent outcome']['uniform']:.1f}%")
       .replace('{{SIM_SP_UNI}}', f"{100*sim['spatial outcome, range 50 km']['uniform']:.0f}% to {100*sim['spatial outcome, range 150 km']['uniform']:.0f}%")
       .replace('{{SIM_PLA}}', f"{100*sim['spatial outcome, range 150 km']['placebo']:.1f}% to {100*sim['independent outcome']['placebo']:.1f}%"))
assert '{{' not in txt, txt[txt.index('{{'):][:40]
open('audit_writeup.md', 'w').write(txt); print(n, 'rows;', 'median rejection', st.median(rej), '; share>5%:', len(over), '; alt falls:', len(fall))
