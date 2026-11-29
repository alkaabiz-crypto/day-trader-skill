# Independent re-check of the day-trader-skill 7-bot minimum-lot mix (rules as in mix_paper.py, Nov 29-30 2026).
# Own loaders: histdata 1-min (NY local time with DST) for FX/US500/USTEC paths, Yahoo official ^GSPC/^NDX daily bars for the
# index signals, Binance ETHUSDT 1-min. Own engine (eng.py). Index and ETH baskets sized at today's price.
import sys, glob, zipfile, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0, '/home/user/aud'); sys.path.insert(0, '/home/user/aud/indep')
from load import load_hd
from eng import basket
BOOKS = {  # cfg = (step ATR, extra orders, lot mult, gap growth, tp ATR, stop ATR from first fill)
 'GBPUSD_MON':  dict(kind='fx', p='GBPUSD', sig='MON', d=1, hold=1, lot=0.01, spr=0.00015, slp=0.00002, cfg=(0.5, 1, 2.0, 1.0, 0.1, 1.0)),
 'EURUSD_IBS':  dict(kind='fx', p='EURUSD', sig='IBS', d=1, hold='up', lot=0.01, spr=0.00012, slp=0.00002, cfg=(0.75, 4, 2.0, 1.0, 0.1, 0.0)),
 'USDJPY_DN3':  dict(kind='fx', p='USDJPY', sig='DN3', d=1, hold='up', lot=0.01, spr=0.013, slp=0.002, cfg=(0.75, 3, 1.0, 1.0, 0.2, 2.5)),
 'USDCAD_RSI2': dict(kind='fx', p='USDCAD', sig='RSI2', d=1, hold='up', lot=0.01, spr=0.00022, slp=0.00002, cfg=(0.75, 1, 2.0, 1.0, 0.0, 1.5)),
 'ETH_VOLSP':   dict(kind='eth', sig='VOLSP', d=1, hold='up', lot=0.1, spr=1.5e-4, slp=1e-4, cfg=(0.2, 2, 1.5, 1.0, 0.2, 2.5)),
 'ETH_IBSS':    dict(kind='eth', sig='IBSS', d=-1, hold='up', lot=0.1, spr=1.5e-4, slp=1e-4, cfg=(0.75, 4, 2.0, 1.5, 0.1, 0.5)),
 'USTEC_BO20':  dict(kind='idx', p='NSXUSD', y='^NDX', sig='BO20', d=1, hold=5, lot=0.05, spr=1.30, slp=0.30, cfg=(0.1, 2, 1.0, 1.5, 0.1, 1.0)),
 'US500_TRDN3': dict(kind='idx', p='SPXUSD', y='^GSPC', sig='TRDN3', d=1, hold='up', lot=0.14, spr=0.40, slp=0.10, cfg=(0.75, 3, 1.5, 1.5, 0.6, 2.5)),
}
SPM = 1.0
def eth_1m():
    out = []
    for f in sorted(glob.glob('/home/user/aud/bne/ETHUSDT-1m-*.zip')):
        z = zipfile.ZipFile(f); d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4])
        if isinstance(d.iloc[0, 0], str): d = d.iloc[1:].astype(float)
        ts = d[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({'o': d[1].values, 'h': d[2].values, 'l': d[3].values, 'c': d[4].values}, index=pd.to_datetime(ts, unit='ms')))
    X = pd.concat(out).sort_index(); return X[~X.index.duplicated()].astype(float)
def daily_from(X, label):
    g = pd.DataFrame({'h': X.h.values, 'l': X.l.values, 'c': X.c.values, 'd': label, 'n': 1}).groupby('d').agg(h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), n=('n', 'sum'))
    return g
def prep(b):
    """returns minute arrays, daily frame with columns h,l,c and per-day entry time / end time (UTC naive)"""
    if b['kind'] == 'eth':
        X = eth_1m(); lab = X.index.normalize(); D = daily_from(X, lab); D = D[D.n >= 1200]
        D['end'] = D.index + pd.Timedelta(days=1); D['ent'] = D.end + pd.Timedelta(minutes=5)
    elif b['kind'] == 'fx':
        X = load_hd(b['p']); ny = X.index.tz_localize('UTC').tz_convert('America/New_York')
        lab = (ny + pd.Timedelta(hours=7)).tz_localize(None).normalize(); D = daily_from(X, lab); D = D[D.n >= 600]
        endny = [(pd.Timestamp(d) - pd.Timedelta(hours=7) + pd.Timedelta(days=1)) for d in D.index]  # 17:00 NY of the label day
        D['end'] = [pd.Timestamp(e).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None) for e in endny]
        D['ent'] = D.end + pd.Timedelta(minutes=5)
    else:
        X = load_hd(b['p']); y = yf.Ticker(b['y']).history(start='2011-01-01', auto_adjust=False)
        y.index = y.index.tz_localize(None).normalize(); D = pd.DataFrame({'h': y.High, 'l': y.Low, 'c': y.Close})
        D['end'] = [(d + pd.Timedelta(hours=16)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None) for d in D.index]
        D['ent'] = D.end + pd.Timedelta(minutes=10)
    X = X['2011-06-01':]; D = D[D.index >= '2011-06-01']
    return X, D
def signals(b, D):
    c, h, l = D.c, D.h, D.l; tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    A = tr.rolling(14).mean(); ibs = (c - l) / (h - l); dn = c < c.shift(); n = b['sig']
    if n == 'IBS': s = ibs < 0.2
    elif n == 'IBSS': s = ibs > 0.8
    elif n == 'DN3': s = dn & dn.shift(1, fill_value=False) & dn.shift(2, fill_value=False)
    elif n == 'RSI2':
        ch = c.diff().fillna(0); u = ch.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dd = (-ch).clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
        s = (dd > 0) & ((100 - 100 / (1 + u / dd)) < 10) & (pd.Series(np.arange(len(c)), index=c.index) >= 20)
    elif n == 'MON': s = pd.Series(D.index.dayofweek == 4, index=D.index)
    elif n == 'VOLSP': s = (tr.rolling(5).mean() > 1.5 * tr.rolling(50).mean()) & dn
    elif n == 'BO20': s = c > h.rolling(20).max().shift()
    elif n == 'TRDN3': s = (c > c.rolling(200).mean()) & dn & dn.shift(1, fill_value=False) & dn.shift(2, fill_value=False)
    return A, s.fillna(False)
def run(name, b):
    X, D = prep(b); A, S = signals(b, D)
    t = X.index.values; o, h, l, c = (X[k].values.astype(np.float64) for k in 'ohlc'); P_NOW = c[-1]
    st, ext, mult, g, tp, sl = b['cfg']; d = b['d']; lots = [b['lot']]
    for _ in range(ext): lots.append(round(lots[-1] * mult, 2))
    lots = np.array(lots); days = list(D.index); C = D.c.values; out = []; busy = np.datetime64('1900-01-01')
    ok = np.ones(len(t), np.bool_)
    for k in range(len(days)):
        if not S.iloc[k] or np.isnan(A.iloc[k]) or days[k] < pd.Timestamp('2012-01-01'): continue
        te = np.datetime64(D.ent.iloc[k]);
        if te < busy: continue
        e = np.searchsorted(t, te)
        if e >= len(t) or t[e] - te > np.timedelta64(4, 'D'): continue
        if b['hold'] == 'up':
            xd = None
            for j in range(k + 1, min(k + 11, len(days))):
                if (d > 0 and C[j] > C[j - 1]) or (d < 0 and C[j] < C[j - 1]) or j == k + 10: xd = j; break
        else: xd = k + b['hold'] if k + b['hold'] < len(days) else None
        xi = np.searchsorted(t, np.datetime64(D.end.iloc[xd])) if xd is not None else -1
        if xi >= len(t): xi = -1
        px0 = o[e]
        if b['kind'] == 'eth': spr, slp, cv = b['spr'] * px0 * SPM, b['slp'] * px0 * SPM, 1.0
        elif b['kind'] == 'fx': spr, slp, cv = b['spr'] * SPM, b['slp'] * SPM, (100000.0 / px0 if b['p'] in ('USDJPY', 'USDCAD') else 100000.0)
        else: spr, slp, cv = b['spr'] * SPM, b['slp'] * SPM, 1.0
        xb, p, w, n = basket(o, h, l, c, e, d, float(A.iloc[k]), spr, slp, cv, lots, st, g, sl, True, tp, xi, 0, ok, 0)
        f = 1.0 if b['kind'] == 'fx' else P_NOW / o[e]
        out.append((pd.Timestamp(t[e]), pd.Timestamp(t[xb]) if xb >= 0 else pd.Timestamp(t[-1]), name, p, w, p * f, w * f, n))
        busy = t[xb] if xb >= 0 else t[-1]
    return pd.DataFrame(out, columns=['t0', 't1', 'book', 'pnl', 'worst', 'spnl', 'sworst', 'n'])
if __name__ == '__main__':
    SPM = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    Rs = []
    for nm, b in BOOKS.items():
        R = run(nm, b); Rs.append(R)
        for a, z in (('2012', '2024'), ('2024', '2027')):
            x = R[(R.t0 >= a) & (R.t0 < z)]
            print(f'{nm} {a}-: {len(x)} baskets {100*(x.spnl>0).mean():.0f}% won total ${x.spnl.sum():+.0f}')
    R = pd.concat(Rs); R.to_pickle(f'/home/user/aud/indep/dts_mix_{SPM}.pkl')
    print('years:', R.groupby(R.t1.dt.year).spnl.sum().round(0).astype(int).to_dict())
    from combo import combo
    for a, z in (('2012-01-01', '2024-01-01'), ('2024-01-01', '2026-12-01')):
        y, dd, dc = combo(Rs, a, z); x = R[(R.t0 >= a) & (R.t0 < z)]
        print(f'MIX {a[:4]}: ${y:+.0f}/yr, {len(x)} baskets, {100*(x.spnl>0).mean():.0f}% won, worst drop conservative ${dd:.0f} (closed-only ${dc:.0f})')
