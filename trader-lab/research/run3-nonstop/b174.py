import glob, zipfile, io, numpy as np, pandas as pd, random
D="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b174d/"
B="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b35d/bn1h/"
def frame(x):
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    t=pd.to_datetime(ts,unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":x[1].values.astype(float),"c":x[4].values.astype(float),"h":t.hour,"d":t.date},index=t); df=df[t.weekday<5]
    o9=df[df.h==9].groupby("d").o.first(); c10=df[df.h==10].groupby("d").c.last(); c15=df[df.h==15].groupby("d").c.last()
    return pd.concat([o9,c10,c15],axis=1,keys=["a","b","x"]).dropna()
def zload(c):
    fs=sorted(glob.glob(D+c+"USDT-1h-*.zip"))
    if not fs: return None
    parts=[]
    for f in fs:
        with zipfile.ZipFile(f) as z: parts.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,usecols=[0,1,4]))
    x=pd.concat(parts); x=x[pd.to_numeric(x[0],errors="coerce").notna()]; return frame(x.astype(float))
def csvload(c): return frame(pd.concat([pd.read_csv(f,header=None,usecols=[0,1,4]) for f in sorted(glob.glob(B+c+"-*.csv"))]))
def stats(name,Ds,CO):
    tot=0;n=0;parts=[];worst=0
    for c,X in Ds:
        X=X[[str(i)>="2024" for i in X.index]]
        r=(X.b/X.a-1).values; sig=np.where(r>=.01,1,np.where(r<=-.01,-1,0)); allp=(X.x/X.b-1).values*1000
        k=sig!=0; pl=sig[k]*allp[k]-CO; tot+=pl.sum(); n+=len(pl); parts.append((list(range(len(X))),sig[k],allp))
        eq=np.cumsum(pl); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min() if len(pl) else 0; worst=min(worst,dd)
        print("   %s n%d mean$%.2f t%.2f drop$%.0f"%(c,len(pl),pl.mean(),pl.mean()/pl.std()*len(pl)**.5,dd))
    random.seed(174); beat=0
    for _ in range(500): beat+=tot>sum((sg*allp[random.sample(idx,len(sg))]).sum()-len(sg)*CO for idx,sg,allp in parts)
    print("%s cost%.0fbp n%d mean$%.2f/trade rnd%.1f%% worst-coin-drop$%.0f"%(name,CO/.1,n,tot/n,beat/5,worst))
U=[]
for c in "LINK LTC ADA XRP BNB BCH UNI AAVE ICP APT ARB OP INJ SUI".split():
    X=zload(c); 
    if X is not None: U.append((c,X))
P=zload("POL"); M=zload("MATIC")
if P is not None or M is not None: U.append(("POL/MATIC",pd.concat([z for z in (M,P) if z is not None]).groupby(level=0).last()))
stats("UNSEEN",U,1.0); stats("UNSEEN",U,2.0)
stats("BTC+ETH",[(c,csvload(c)) for c in ("BTCUSDT","ETHUSDT")],1.0)
