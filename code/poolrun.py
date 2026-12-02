import pandas as pd, numpy as np, re, json, sys
from datetime import date, timedelta

H = '/home/hatch/workspace/goals/shiga-pollen-timing-probability-model/hidden_files'
CLEAN = f'{H}/hanako-clean-2026-11-11'
rng = np.random.default_rng(20261111)

# ---------- prefecture normalization ----------
def canon_pref(p):
    p = str(p).strip()
    if p in ('東京都', '京都府', '大阪府', '北海道'): return p
    base = re.sub(r'[県府]$', '', p)
    if base == '東京': return '東京都'
    if base == '京都': return '京都府'
    if base == '大阪': return '大阪府'
    if base == '北海': return '北海道'
    return base + '県'

# ---------- weather ----------
w = pd.read_csv(f'{H}/weather-2026-11-11/jma_daily_with_cumtemp.csv')
w['都道府県'] = w['都道府県'].map(canon_pref)
CUM = {}   # (pref, date_str) -> cumtemp
for (p, d), v in zip(zip(w['都道府県'], w['日付']), w['積算気温']):
    CUM[(p, d)] = v
def cumtemp(pref, dstr):
    return CUM.get((pref, dstr))

# ---------- canonical Hanako site key ----------
PREFIXES = ['独立行政法人', '国立研究開発法人', '一般社団法人', '公益社団法人', '社団法人',
            '公益財団法人', '財団法人', '一般財団法人', '国立大学法人', '公立大学法人', '学校法人']
def canon_name(name, facility):
    base = facility if isinstance(facility, str) and facility.strip() else name
    s = re.sub(r'\s+', '', str(base))
    for px in PREFIXES:
        s = s.replace(px, '')
    return s

labels = pd.read_pickle(f'{CLEAN}/sites_labeled.pkl')
labels['都道府県'] = labels['都道府県'].map(canon_pref)
labels['key'] = labels.apply(lambda r: f"{r['ブロック']}|{r['都道府県']}|{canon_name(r['地点'], r['施設名'])}", axis=1)
NAME2KEY = {(r['ブロック'], r['地点']): r['key'] for _, r in labels.iterrows()}
KEYINFO = {}
for _, r in labels.iterrows():
    KEYINFO.setdefault(r['key'], {'ブロック': r['ブロック'], '都道府県': r['都道府県'],
                                   '気候区分': r['気候区分'], '太平洋': r['太平洋プール'] == '対象'})

# ---------- training data 2007-2021 ----------
on = pd.read_pickle(f'{CLEAN}/hanako_onset.pkl')
on = on[on['年'] >= 2007].copy()
cov = pd.read_pickle(f'{CLEAN}/coverage.pkl')
covmap = {(r['年'], r['ブロック'], r['地点']): r['カバー率_2-4月'] for _, r in cov.iterrows()}
rows = []
for _, r in on.iterrows():
    key = NAME2KEY.get((r['ブロック'], r['地点']))
    if key is None: continue
    info = KEYINFO[key]
    o_str, f_str = r['開始日_参考5月含む'], r['本格開始日_参考5月含む']
    if not isinstance(o_str, str) or not isinstance(f_str, str): continue
    th_o = cumtemp(info['都道府県'], o_str)
    th_f = cumtemp(info['都道府県'], f_str)
    if th_o is None or th_f is None: continue
    rows.append({'key': key, '年': r['年'], 'ブロック': info['ブロック'], '都道府県': info['都道府県'],
                 '太平洋': info['太平洋'], 'onset': o_str, 'full': f_str,
                 'doy_o': date.fromisoformat(o_str).timetuple().tm_yday,
                 'doy_f': date.fromisoformat(f_str).timetuple().tm_yday,
                 'th_o': th_o, 'th_f': th_f,
                 'coverage': covmap.get((r['年'], r['ブロック'], r['地点']), np.nan)})
train = pd.DataFrame(rows)
print(f'training site-years: {len(train)} | canonical sites: {train["key"].nunique()}')

# ---------- test labels (MOE 2024-2026) ----------
moe = pd.read_pickle(f'{CLEAN}/moe_onset.pkl')
moel = pd.read_pickle(f'{CLEAN}/moe_labeled.pkl')
moel['都道府県'] = moel['都道府県'].map(canon_pref)
MOEINFO = {(r['都道府県'], r['地点']): {'気候区分': r['気候区分'], '太平洋': r['太平洋プール'] == '対象'} for _, r in moel.iterrows()}
PREF2BLOCK = {}
for _, r in labels.iterrows(): PREF2BLOCK[r['都道府県']] = r['ブロック']
EXCLUDE_PREFS = {'北海道', '青森県', '岩手県', '宮城県', '秋田県', '山形県', '福島県'}
PAIR = {('栃木県', '壬生町'): '宇都宮市中央生涯学習センター', ('東京都', '千代田区'): '新宿区役所第二分庁舎',
        ('神奈川県', '横浜市'): '第二分庁舎', ('石川県', '小松市'): '金沢大学医学部',
        ('山梨県', '甲府市'): '衛生環境研究所', ('岐阜県', '大垣市'): '大垣市民病院',
        ('静岡県', '静岡市'): '静岡県庁', ('三重県', '津市'): '県庁', ('滋賀県', '大津市'): '琵琶湖',
        ('京都府', '京都市'): '府立医科大学', ('大阪府', '泉佐野市'): '泉大津市役所',
        ('兵庫県', '西宮市'): '北山緑化植物園', ('鳥取県', '米子市'): '中部総合事務所',
        ('広島県', '尾道市'): '三原', ('香川県', '三木町'): '県庁', ('福岡県', '福岡市'): '久留米',
        ('熊本県', '八代市'): '医師会', ('宮崎県', '宮崎市'): '県庁', ('埼玉県', 'さいたま市'): 'さいたま市役所',
        ('奈良県', '奈良市'): '産業振興', ('愛媛県', '松山市'): '愛媛大学農学部'}
tests = []
for _, r in moe.iterrows():
    pref = canon_pref(r['都道府県'])
    if pref in EXCLUDE_PREFS: continue
    info = MOEINFO.get((pref, r['地点']))
    if info is None: print('no moe label:', pref, r['地点']); continue
    o_str, f_str = r['開始日_参考5月含む'], r['本格開始日_参考5月含む']
    if not isinstance(o_str, str): continue
    tests.append({'年': r['年'], '都道府県': pref, '地点': r['地点'], 'ブロック': PREF2BLOCK.get(pref),
                  '太平洋': info['太平洋'], 'onset_raw': o_str, 'full_raw': f_str})
test = pd.DataFrame(tests)
print(f'test site-years in scope: {len(test)}')

def find_pair(pref, site):
    frag = PAIR.get((pref, site))
    if frag is None: return None
    hits = [k for k in KEYINFO if KEYINFO[k]['都道府県'] == pref and frag in k]
    return hits[0] if len(hits) == 1 else (hits[0] if hits else None)

# ---------- fitting ----------
def fit(train_df):
    """returns centers + deviation pools per structure"""
    g = train_df.groupby('key')
    centers = {}
    for key, sub in g:
        if len(sub) >= 3:
            centers[key] = {'doy_o': sub['doy_o'].mean(), 'doy_f': sub['doy_f'].mean(),
                            'th_o': sub['th_o'].mean(), 'th_f': sub['th_f'].mean(), 'n': len(sub)}
    t = train_df[train_df['key'].isin(centers)].copy()
    for c in ['doy_o', 'doy_f', 'th_o', 'th_f']:
        t['dev_' + c] = t[c] - t['key'].map(lambda k: centers[k][c])
    pools = {}
    def devs(sub):
        return {c: np.sort(sub['dev_' + c].values) for c in ['doy_o', 'doy_f', 'th_o', 'th_f']}
    for b in ['関東', '中部', '関西', '中四国', '九州']:
        pools[('block', b)] = devs(t[t['ブロック'] == b])
    pools[('pacific', 'all')] = devs(t[t['太平洋']])
    for p in t['都道府県'].unique():
        sub = t[t['都道府県'] == p]
        if len(sub) >= 10: pools[('pref', p)] = devs(sub)
    site_devs = {}
    for key, sub in t.groupby('key'):
        site_devs[key] = {c: np.sort(sub[c].values) for c in ['doy_o', 'doy_f', 'th_o', 'th_f']}  # raw values for site design
    pref_centers, block_centers = {}, {}
    cdf = pd.DataFrame(centers).T
    for p, sub in cdf.groupby(train_df.drop_duplicates('key').set_index('key').loc[cdf.index, '都道府県']):
        pref_centers[p] = {c: sub[c].mean() for c in ['doy_o', 'doy_f', 'th_o', 'th_f']}
    for b, sub in cdf.groupby(train_df.drop_duplicates('key').set_index('key').loc[cdf.index, 'ブロック']):
        block_centers[b] = {c: sub[c].mean() for c in ['doy_o', 'doy_f', 'th_o', 'th_f']}
    return centers, pools, site_devs, pref_centers, block_centers

def F(arr, x):
    return np.searchsorted(arr, x, side='right') / len(arr)

def predict(fitobj, trow, pair_key, corrected=True):
    centers, pools, site_devs, pref_centers, block_centers = fitobj
    pref, block = trow['都道府県'], trow['ブロック']
    if pair_key and pair_key in centers: ctr, own = centers[pair_key], site_devs.get(pair_key)
    elif pref in pref_centers: ctr, own = pref_centers[pref], None
    else: ctr, own = block_centers[block], None
    o = date.fromisoformat(trow['onset_raw']) + timedelta(days=-9 if corrected else 0)
    f = date.fromisoformat(trow['full_raw']) + timedelta(days=-1 if corrected else 0)
    events = {'onset': o, 'full': f}
    out_rows = []
    d = date(trow['年'], 2, 1)
    last = date(trow['年'], 4, 30)
    cum_series = {}
    dd = date(trow['年'], 1, 1)
    while dd <= date(trow['年'], 5, 31):
        cum_series[dd] = cumtemp(pref, dd.isoformat())
        dd += timedelta(days=1)
    designs = {'A_block': ('block', block),
               'B_pacific': ('pacific', 'all') if trow['太平洋'] else ('block', block),
               'D_pref': ('pref', pref) if ('pref', pref) in pools else ('block', block)}
    while d <= last:
        for ev, edate in events.items():
            if d >= edate: continue
            doy_d = d.timetuple().tm_yday
            for k in (7, 3):
                dk = d + timedelta(days=k)
                doy_k = dk.timetuple().tm_yday + (366 if dk.year != d.year else 0)
                y = 1.0 if edate <= dk else 0.0
                rec = {'sy': f"{trow['年']}|{pref}|{trow['地点']}", '年': trow['年'], 'target': f'{ev}{k}d',
                       '太平洋地点': bool(trow['太平洋']), 'y': y}
                for dn, pk in designs.items():
                    arr_d = pools[pk]['doy_o' if ev == 'onset' else 'doy_f']
                    arr_t = pools[pk]['th_o' if ev == 'onset' else 'th_f']
                    c_d = ctr['doy_o' if ev == 'onset' else 'doy_f']
                    c_t = ctr['th_o' if ev == 'onset' else 'th_f']
                    rec[dn + '_clim'] = F(arr_d, doy_k - c_d) - F(arr_d, doy_d - c_d)
                    rec[dn + '_rule'] = F(arr_t, cum_series[dk] - c_t) - F(arr_t, cum_series[d] - c_t)
                if own is not None:
                    arr_d = own['doy_o' if ev == 'onset' else 'doy_f']
                    arr_t = own['th_o' if ev == 'onset' else 'th_f']
                    rec['C_site_clim'] = F(arr_d, doy_k) - F(arr_d, doy_d)
                    rec['C_site_rule'] = F(arr_t, cum_series[dk]) - F(arr_t, cum_series[d])
                else:
                    rec['C_site_clim'] = rec['A_block_clim']; rec['C_site_rule'] = rec['A_block_rule']
                out_rows.append(rec)
        d += timedelta(days=1)
    return out_rows

def run(train_df, corrected=True):
    fitobj = fit(train_df)
    all_rows = []
    pair_report = []
    for _, trow in test.iterrows():
        pk = find_pair(trow['都道府県'], trow['地点'])
        pair_report.append((trow['都道府県'], trow['地点'], pk is not None))
        all_rows.extend(predict(fitobj, trow, pk, corrected))
    return pd.DataFrame(all_rows), pair_report

def brier_table(df):
    cols = [c for c in df.columns if c.endswith(('_clim', '_rule'))]
    tab = {}
    for c in cols:
        tab[c] = (df[c] - df['y']).pow(2).mean()
    per_target = {}
    for t in ['onset7d', 'onset3d', 'full7d', 'full3d']:
        sub = df[df['target'] == t]
        per_target[t] = {c: round((sub[c] - sub['y']).pow(2).mean(), 4) for c in cols}
    return tab, per_target

print('=== FULL FIT, corrected labels ===')
pred_full, pr = run(train)
print('pairing success:', sum(1 for *_, ok in pr if ok), '/', len(pr), '| unpaired:', [(p, s) for p, s, ok in pr if not ok][:12])
tab, pt = brier_table(pred_full)
print('overall Brier:', {k: round(v, 4) for k, v in tab.items()})
for t, v in pt.items(): print(t, v)
pred_full.to_pickle('pred_full.pkl')

print('=== EXCLUSION FIT (coverage>=0.80), corrected labels ===')
train_ex = train[(train['coverage'] >= 0.80) | (train['coverage'].isna())].copy()
print('training rows after exclusion:', len(train_ex), 'of', len(train))
pred_ex, _ = run(train_ex)
tabx, ptx = brier_table(pred_ex)
print('overall Brier:', {k: round(v, 4) for k, v in tabx.items()})
for t, v in ptx.items(): print(t, v)
pred_ex.to_pickle('pred_excl.pkl')

print('=== SENSITIVITY: uncorrected labels, full fit ===')
pred_unc, _ = run(train, corrected=False)
tabu, ptu = brier_table(pred_unc)
print('overall Brier:', {k: round(v, 4) for k, v in tabu.items()})
for t, v in ptu.items(): print(t, v)
pred_unc.to_pickle('pred_uncorr.pkl')
json.dump({'train_rows': len(train), 'train_ex_rows': len(train_ex)}, open('run_meta.json', 'w'))
print('done')
