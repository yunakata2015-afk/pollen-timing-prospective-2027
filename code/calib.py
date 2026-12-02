import pandas as pd, numpy as np, re, json
from datetime import date, timedelta

H = '/home/hatch/workspace/goals/shiga-pollen-timing-probability-model/hidden_files'
CLEAN = f'{H}/hanako-clean-2026-11-11'

def canon_pref(p):
    p = str(p).strip()
    if p in ('東京都', '京都府', '大阪府', '北海道'): return p
    base = re.sub(r'[県府]$', '', p)
    return {'東京': '東京都', '京都': '京都府', '大阪': '大阪府', '北海': '北海道'}.get(base, base + '県')

w = pd.read_csv(f'{H}/weather-2026-11-11/jma_daily_with_cumtemp.csv')
w['都道府県'] = w['都道府県'].map(canon_pref)
CUM = {(p, d): v for (p, d), v in zip(zip(w['都道府県'], w['日付']), w['積算気温'])}

PREFIXES = ['独立行政法人', '国立研究開発法人', '一般社団法人', '公益社団法人', '社団法人',
            '公益財団法人', '財団法人', '一般財団法人', '国立大学法人', '公立大学法人', '学校法人']
def canon_name(name, facility):
    base = facility if isinstance(facility, str) and facility.strip() else name
    s = re.sub(r'\s+', '', str(base))
    for px in PREFIXES: s = s.replace(px, '')
    return s

labels = pd.read_pickle(f'{CLEAN}/sites_labeled.pkl')
labels['都道府県'] = labels['都道府県'].map(canon_pref)
labels['key'] = labels.apply(lambda r: f"{r['ブロック']}|{r['都道府県']}|{canon_name(r['地点'], r['施設名'])}", axis=1)
NAME2KEY = {(r['ブロック'], r['地点']): r['key'] for _, r in labels.iterrows()}
KEYINFO = {}
for _, r in labels.iterrows():
    KEYINFO.setdefault(r['key'], {'ブロック': r['ブロック'], '都道府県': r['都道府県'], '太平洋': r['太平洋プール'] == '対象'})

on = pd.read_pickle(f'{CLEAN}/hanako_onset.pkl')
on = on[on['年'] >= 2007]
cov = pd.read_pickle(f'{CLEAN}/coverage.pkl')
covmap = {(r['年'], r['ブロック'], r['地点']): r['カバー率_2-4月'] for _, r in cov.iterrows()}
rows = []
for _, r in on.iterrows():
    key = NAME2KEY.get((r['ブロック'], r['地点']))
    info = KEYINFO[key]
    o_str, f_str = r['開始日_参考5月含む'], r['本格開始日_参考5月含む']
    if not isinstance(o_str, str) or not isinstance(f_str, str): continue
    th_o, th_f = CUM.get((info['都道府県'], o_str)), CUM.get((info['都道府県'], f_str))
    if th_o is None or th_f is None: continue
    c = covmap.get((r['年'], r['ブロック'], r['地点']), np.nan)
    if not (pd.isna(c) or c >= 0.80): continue   # exclusion adopted
    rows.append({'key': key, '年': r['年'], 'ブロック': info['ブロック'], '都道府県': info['都道府県'],
                 '太平洋': info['太平洋'], 'onset': o_str, 'full': f_str,
                 'doy_o': date.fromisoformat(o_str).timetuple().tm_yday,
                 'doy_f': date.fromisoformat(f_str).timetuple().tm_yday, 'th_o': th_o, 'th_f': th_f})
train = pd.DataFrame(rows)
print('calibration training site-years (exclusion applied):', len(train))

def fit(train_df):
    centers = {}
    for key, sub in train_df.groupby('key'):
        if len(sub) >= 3:
            centers[key] = {'doy_o': sub['doy_o'].mean(), 'doy_f': sub['doy_f'].mean(),
                            'th_o': sub['th_o'].mean(), 'th_f': sub['th_f'].mean()}
    t = train_df[train_df['key'].isin(centers)].copy()
    for c in ['doy_o', 'doy_f', 'th_o', 'th_f']:
        t['dev_' + c] = t[c] - t['key'].map(lambda k: centers[k][c])
    pools = {}
    def devs(sub): return {c: np.sort(sub['dev_' + c].values) for c in ['doy_o', 'doy_f', 'th_o', 'th_f']}
    for b in ['関東', '中部', '関西', '中四国', '九州']:
        pools[('block', b)] = devs(t[t['ブロック'] == b])
    pools[('pacific', 'all')] = devs(t[t['太平洋']])
    kd = train_df.drop_duplicates('key').set_index('key')
    cdf = pd.DataFrame(centers).T
    pref_c = {p: {c: s[c].mean() for c in ['doy_o', 'doy_f', 'th_o', 'th_f']} for p, s in cdf.groupby(kd.loc[cdf.index, '都道府県'])}
    block_c = {b: {c: s[c].mean() for c in ['doy_o', 'doy_f', 'th_o', 'th_f']} for b, s in cdf.groupby(kd.loc[cdf.index, 'ブロック'])}
    return centers, pools, pref_c, block_c

def F(arr, x): return np.searchsorted(arr, x, side='right') / len(arr)

def predict_row(fitobj, trow):
    centers, pools, pref_c, block_c = fitobj
    key, pref, block = trow['key'], trow['都道府県'], trow['ブロック']
    ctr = centers.get(key) or pref_c.get(pref) or block_c[block]
    pk = ('pacific', 'all') if trow['太平洋'] else ('block', block)
    arrs = pools[pk]
    o, f = date.fromisoformat(trow['onset']), date.fromisoformat(trow['full'])
    cum_series = {}
    dd = date(trow['年'], 2, 1)
    while dd <= date(trow['年'], 5, 10):
        cum_series[dd] = CUM.get((pref, dd.isoformat()))
        dd += timedelta(days=1)
    out = []
    d = date(trow['年'], 2, 1)
    while d <= date(trow['年'], 4, 30):
        doy_d = d.timetuple().tm_yday
        for ev, edate in {'onset': o, 'full': f}.items():
            if d >= edate: continue
            for k in (7, 3):
                dk = d + timedelta(days=k)
                doy_k = dk.timetuple().tm_yday + (366 if dk.year != d.year else 0)
                cc = 'doy_o' if ev == 'onset' else 'doy_f'
                ct = 'th_o' if ev == 'onset' else 'th_f'
                out.append({'sy': f"{trow['年']}|{key}", 'target': f'{ev}{k}d',
                            'y': 1.0 if edate <= dk else 0.0,
                            'clim': F(arrs[cc], doy_k - ctr[cc]) - F(arrs[cc], doy_d - ctr[cc]),
                            'rule': F(arrs[ct], cum_series[dk] - ctr[ct]) - F(arrs[ct], cum_series[d] - ctr[ct])})
        d += timedelta(days=1)
    return out

# ---- leave-one-year-out predictions within training ----
loyo = []
for y in sorted(train['年'].unique()):
    fo = fit(train[train['年'] != y])
    for _, trow in train[train['年'] == y].iterrows():
        loyo.extend(predict_row(fo, trow))
loyo = pd.DataFrame(loyo)
loyo.to_pickle('loyo_preds.pkl')
print('LOYO instances:', len(loyo))

# ---- Platt (logistic) recalibration per model x target ----
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
EPS = 0.001
def logit(p): return np.log(np.clip(p, EPS, 1 - EPS) / (1 - np.clip(p, EPS, 1 - EPS)))
maps = {}
for model in ['clim', 'rule']:
    for t in ['onset7d', 'onset3d', 'full7d', 'full3d']:
        s = loyo[loyo['target'] == t]
        X = logit(s[model].values).reshape(-1, 1)
        lr = LogisticRegression(C=1e6, solver='lbfgs')
        lr.fit(X, s['y'].values)
        iso = IsotonicRegression(out_of_bounds='clip')
        iso.fit(s[model].values, s['y'].values)
        maps[(model, t)] = {'a': float(lr.intercept_[0]), 'b': float(lr.coef_[0][0]), 'iso': iso}
        print(f'{model} {t}: Platt a={lr.intercept_[0]:+.3f} b={lr.coef_[0][0]:.3f} (LOYO n={len(s)}, base={s["y"].mean():.3f})')
json.dump({f'{m}|{t}': {'a': v['a'], 'b': v['b']} for (m, t), v in maps.items()}, open('calibration_maps.json', 'w'), indent=1)

# ---- apply to the 2024-2026 test (final config predictions) ----
pe = pd.read_pickle('pred_excl.pkl')
def sig(z): return 1 / (1 + np.exp(-z))
def auc(y, p):
    y = np.asarray(y); p = np.asarray(p)
    order = np.argsort(p, kind='mergesort')
    ranks = np.empty(len(p)); ranks[order] = np.arange(1, len(p) + 1)
    sr = pd.Series(ranks).groupby(pd.Series(p).values).transform('mean').values
    n1 = y.sum(); n0 = len(y) - n1
    return (sr[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
print('\n=== TEST 2024-2026: raw vs Platt-calibrated vs isotonic (diagnostic) ===')
print(f"{'target':9s} {'model':5s} {'raw Brier':>9s} {'raw BSS':>8s} | {'Platt Brier':>11s} {'BSS':>6s} {'AUC':>5s} | {'iso Brier':>9s}")
summary = {}
for t in ['onset7d', 'onset3d', 'full7d', 'full3d']:
    s = pe[pe['target'] == t]
    base = s['y'].mean(); ref = base * (1 - base)
    for model, col in [('clim', 'B_pacific_clim'), ('rule', 'B_pacific_rule')]:
        raw = s[col].values
        mp = maps[(model, t)]
        cal = sig(mp['a'] + mp['b'] * logit(raw))
        iso_p = mp['iso'].predict(raw)
        bs = lambda p: float(((p - s['y'].values) ** 2).mean())
        print(f"{t:9s} {model:5s} {bs(raw):9.4f} {1-bs(raw)/ref:+8.3f} | {bs(cal):11.4f} {1-bs(cal)/ref:+6.3f} {auc(s['y'], cal):5.3f} | {bs(iso_p):9.4f}")
        s = s.assign(**{col + '_cal': cal})
    pe.loc[s.index, 'B_pacific_clim_cal'] = s['B_pacific_clim_cal']
    pe.loc[s.index, 'B_pacific_rule_cal'] = s['B_pacific_rule_cal']
pe.to_pickle('pred_excl_cal.pkl')
print('\ncalibration bins after Platt (rule):')
for t in ['onset7d', 'full7d']:
    s = pe[pe['target'] == t].copy()
    s['bin'] = pd.cut(s['B_pacific_rule_cal'], [0, .1, .25, .4, .55, .7, .85, 1.0])
    print(t); print(s.groupby('bin', observed=True).agg(n=('y', 'size'), pred=('B_pacific_rule_cal', 'mean'), obs=('y', 'mean')).round(3).to_string())
