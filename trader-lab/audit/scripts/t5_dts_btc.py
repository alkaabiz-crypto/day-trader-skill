# day-trader-skill BTC books on Binance (real exchange) vs Yahoo daily bars, 0.01 lot, $11.40/BTC round trip
import numpy as np, pandas as pd, zipfile, glob, yfinance as yf
def bn(s):
    out=[]
    for f in sorted(glob.glob(f'bnd/{s}-1d-*.zip')):
        z=zipfile.ZipFile(f); d=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,2,3,4])
        if isinstance(d.iloc[0,0],str): d=d.iloc[1:].astype(float)
        ts=d[0].astype(np.int64); ts=np.where(ts>1e14,ts//1000,ts)
        out.append(pd.DataFrame({'open':d[1].values,'high':d[2].values,'low':d[3].values,'close':d[4].values},index=pd.to_datetime(ts,unit='ms').normalize()))
    X=pd.concat(out).sort_index(); return X[~X.index.duplicated()]
y=yf.Ticker('BTC-USD').history(start='2017-08-01',auto_adjust=False); y.index=y.index.tz_localize(None).normalize(); y.columns=[c.lower() for c in y.columns]
C=0.114
def books(d):
    o,h,l,c=d.open,d.high,d.low,d.close; rg=(h-l).shift(); sma=c.rolling(50).mean().shift(); pc=c.shift()
    lv=o+0.6*rg; W=np.where(h>=lv,0.01*(c-np.maximum(lv,o))-C,0.0)
    nr=((h-l)<=(h-l).rolling(4).min()).shift().fillna(False); H1,L1=h.shift(),l.shift()
    N=np.where(nr&(pc>sma)&(h>=H1),0.01*(c-np.maximum(H1,o))-C,np.where(nr&(pc<sma)&(l<=L1),0.01*(np.minimum(L1,o)-c)-C,0.0))
    sl=o-0.6*rg; S=np.where((pc<sma)&(l<=sl),0.01*(np.minimum(sl,o)-c)-C,0.0)
    return pd.DataFrame({'Williams k0.6':W,'NR4 SMA50':N,'WSHORT':S},index=d.index)
b=bn('BTCUSDT')
A=books(b).loc['2018':'2026-10-31']; Y=books(y).loc['2018':'2026-10-31']
for nm,X in (('Yahoo',Y),('Binance',A)):
    print(nm); print(X.groupby(X.index.year).sum().round(0).T.to_string())
    for col in X:
        for a in ('2018','2024'):
            t=X[col].loc[a:]; eq=t.cumsum(); yrs=(t.index[-1]-t.index[0]).days/365.25
            n=(t!=0).sum(); tt=t[t!=0]; ts=tt.mean()/tt.std()*np.sqrt(len(tt))
            print(f'  {col} since {a}: {t.sum()/yrs:+.0f}/yr drop {(eq-eq.cummax()).min():.0f} trades {n} t {ts:.2f}')
