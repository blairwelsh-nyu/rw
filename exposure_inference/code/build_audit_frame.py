"""Merge the Stage 1 search outputs into audit_frame.csv and frame_spatial_noise.csv.

Usage: python3 build_audit_frame.py <dir with raw search CSVs> <output dir>
"""
import csv, re, sys, unicodedata, collections
src, out = sys.argv[1], sys.argv[2]

IN_LIST = {
    'apsr': 'APSR', 'american political science review': 'APSR',
    'ajps': 'AJPS', 'american journal of political science': 'AJPS',
    'jop': 'JOP', 'journal of politics': 'JOP',
    'bjps': 'BJPS', 'british journal of political science': 'BJPS',
    'cps': 'CPS', 'comparative political studies': 'CPS',
    'world politics': 'World Politics',
    'io': 'IO', 'international organization': 'IO',
    'isq': 'ISQ', 'international studies quarterly': 'ISQ',
    'jcr': 'JCR', 'journal of conflict resolution': 'JCR',
    'jpr': 'JPR', 'journal of peace research': 'JPR',
    'cmps': 'CMPS', 'conflict management and peace science': 'CMPS',
    'psrm': 'PSRM', 'political science research and methods': 'PSRM',
    'world development': 'World Development',
    'journal of development economics': 'JDE',
    'demography': 'Demography',
}
FILES = ['frame_conflict_dev.csv', 'frame_conflict_polisci.csv', 'frame_conflict_polisci_add.csv',
         'frame_nonconflict.csv', 'frame_nonconflict_add1.csv', 'frame_nonconflict_add2.csv']
VRANK = {'full text': 4, 'replication code': 3, 'abstract': 2, 'snippet': 1, '': 0}
# Rows whose buffer or distance measure is not the headline regressor, is not a km buffer,
# or is not confirmed; identified from the searches' own notes.
BORDERLINE = ['newman', 'schaub', 'lyall', 'harding', 'de juan', 'akresh', 'tapsoba', 'muller-crepon',
              'woller', 'henn', 'yeandle', 'bahia', 'zhou', 'christensen', 'di salvatore', 'wallace',
              'kreibaum', 'coulibaly', 'glover', 'anti (2021', 'zhao', 'tsuda', 'ekhator', 'thomas']
MOVED = ['homola', 'pepinsky']  # distance to camps: belongs to the district/grid frame


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'\s+', ' ', s).strip()


def key(r):
    c = norm(r['citation'])
    first = re.split(r'[ ,&(]', c)[0]
    if first in ('de', 'von', 'van', 'di'):
        first = ' '.join(re.split(r'[ ,&(]', c)[:2])
    y = (r['year'] or '')[:4] or (re.search(r'(20[12]\d)', c) or [''])[0]
    j = IN_LIST.get(norm(r['journal']), norm(r['journal']))
    return (first, y, j)


rows = collections.OrderedDict()
for f in FILES:
    for r in csv.DictReader(open(f'{src}/{f}', encoding='utf-8')):
        r = {k: (v or '').strip() for k, v in r.items()}
        k = key(r)
        if k not in rows:
            rows[k] = r
            continue
        old = rows[k]
        better = VRANK.get(r['verification'], 0) > VRANK.get(old['verification'], 0)
        for fld, v in r.items():
            if fld == 'notes':
                if v and v not in old['notes']:
                    old['notes'] = (old['notes'] + ' || ' + v).strip(' |')
            elif v and (not old[fld] or (better and fld != 'citation')):
                old[fld] = v

for fx in csv.DictReader(open(f'{src}/frame_nonconflict_fixes.csv', encoding='utf-8')):
    val = fx['new_value'].strip()
    if 'no change' in val:
        continue
    m = norm(fx['citation_match'])
    hits = [r for r in rows.values() if m in norm(r['citation'])]
    if len(hits) != 1:
        print('FIX NOT APPLIED (matches=%d):' % len(hits), fx['citation_match'], fx['field'])
        continue
    if val or (fx['field'] == 'radii_km' and 'castet' in m):
        hits[0][fx['field']] = val

# Enrichment of one row from its replication code (second conflict pass).
for r in rows.values():
    if norm(r['citation']).startswith('unfried'):
        r['se_choice'] = r['se_choice'] or 'clustered by region; Conley 100 km as robustness (replication code)'
        r['alternatives_reported'] = r['alternatives_reported'] or '25, 50, 100, 200 km variants in figures code'
        r['replication_url'] = ('https://cdn.cloud.prio.org/files/33addcaf-b649-456f-9ba3-98a77d178fab/'
                                'replication_data_Unfried_Kis-Katos.zip')
        r['coordinates_in_archive'] = 'yes'
        r['notes'] += ' || Coordinates judged from variable names kept in the posted code (lat_s, lon_s); data not opened.'

final = []
for r in rows.values():
    c = norm(r['citation'])
    if any(c.startswith(m) for m in MOVED):
        continue
    j = IN_LIST.get(norm(r['journal']))
    r['journal'] = j or r['journal']
    r['in_list'] = 'yes' if j else 'no'
    r['notes'] = re.sub(r'^OUT OF LIST[.:; -]*', '', r['notes']).strip()
    flag = any(c.startswith(b) for b in BORDERLINE) or 'borderline' in r['notes'].lower()
    r['scope'] = 'borderline' if flag else 'core'
    r['exposure_class'] = 'conflict' if r['exposure_type'].lower().startswith('conflict') else 'non-conflict'
    r['has_archive'] = 'yes' if re.search(r'https?://|doi:|10\.\d{4}', r['replication_url']) else 'not located'
    if 'no replication files' in r['notes'].lower():
        r['has_archive'] = 'not located'
    r['headline_reproduces'] = 'not attempted'
    final.append(r)

cols = ['citation', 'doi', 'journal', 'year', 'in_list', 'scope', 'exposure_class', 'exposure_type', 'survey',
        'event_data', 'unit', 'radii_km', 'window', 'alternatives_reported', 'design', 'se_choice',
        'headline_coef', 'headline_t', 'replication_url', 'has_archive', 'coordinates_in_archive',
        'headline_reproduces', 'verification', 'notes']
final.sort(key=lambda r: (r['exposure_class'], r['in_list'] != 'yes', r['journal'], r['year'], r['citation']))
with open(f'{out}/audit_frame.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, cols, extrasaction='ignore')
    w.writeheader()
    w.writerows(final)

sn = list(csv.DictReader(open(f'{src}/frame_spatial_noise.csv', encoding='utf-8')))
with open(f'{out}/frame_spatial_noise.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(sn[0].keys()))
    w.writeheader()
    w.writerows(sn)


def tab(title, rs):
    n = len(rs)
    arch = sum(r['has_archive'] == 'yes' for r in rs)
    coord = sum(r['coordinates_in_archive'] == 'yes' for r in rs)
    rad = sum(bool(r['radii_km']) for r in rs)
    ft = sum(r['verification'] in ('full text', 'replication code') for r in rs)
    print(f'{title:42s} n={n:3d} archive={arch:3d} coords={coord:2d} radius_recorded={rad:3d} fulltext_or_code={ft:3d}')


for cls in ('conflict', 'non-conflict'):
    for il in ('yes', 'no'):
        sub = [r for r in final if r['exposure_class'] == cls and r['in_list'] == il]
        tab(f'{cls} in_list={il}', sub)
        tab('   of which core scope', [r for r in sub if r['scope'] == 'core'])
inl = [r for r in final if r['in_list'] == 'yes']
tab('ALL in-list', inl)
tab('ALL in-list core', [r for r in inl if r['scope'] == 'core'])
tab('ALL in-list core + archive', [r for r in inl if r['scope'] == 'core' and r['has_archive'] == 'yes'])
tab('ALL in-list core + archive + coords', [r for r in inl if r['scope'] == 'core' and r['coordinates_in_archive'] == 'yes'])
tab('ALL rows', final)
print('IN-LIST WD/JDE WITHOUT RADIUS:')
for r in inl:
    if r['journal'] in ('World Development', 'JDE') and not r['radii_km']:
        print('  -', r['citation'][:120], '|', r['journal'], r['year'], '|', r['scope'])
print(collections.Counter(r['journal'] for r in inl).most_common())
print(collections.Counter(r['design'] for r in inl).most_common())
print('spatial-noise frame rows:', len(sn))
