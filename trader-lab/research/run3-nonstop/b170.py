import glob, numpy as np, pandas as pd, random
B="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b35d/bn1h/"
coins=sorted({f.split("/")[-1].split("-")[0] for f in glob.glob(B+"*.csv")})
def load(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,1,4]) for f in sorted(glob.glob(B+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    t=pd.to_datetime(ts,unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":x[1].values,"c":x[4].values,"h":t.hour,"d":t.date},index=t)
    df=df[t.weekday<5]
    o9=df[df.h==9].groupby("d").o.first(); c10=df[df.h==10].groupby("d").c.last(); c15=df[df.h==15].groupby("d").c.last()
    return pd.concat([o9,c10,c15],axis=1,keys=["a","b","x"]).dropna()
res={}
for c in coins:
    D=load(c); CO=1000*(5e-4 if c in("BTCUSDT","ETHUSDT") else 1e-3)
    r=(D.b/D.a-1).values; sig=np.where(r>=.01,1,np.where(r<=-.01,-1,0)); allp=(D.x/D.b-1).values*1000
    yr=np.array([str(i)[:4] for i in D.index]); res[c]=(sig,allp,CO,yr)
def pool(cs,lo,hi,seed=170):
    tot=0;n=0;parts=[]
    for c in cs:
        sig,allp,CO,yr=res[c]; m=(yr>=lo)&(yr<hi); k=m&(sig!=0)
        pl=sig[k]*allp[k]-CO; tot+=pl.sum(); n+=len(pl); parts.append((list(np.where(m)[0]),sig[k],allp,CO))
    random.seed(seed); beat=0
    for _ in range(500):
        s=0
        for idx,sg,allp,CO in parts:
            if len(sg)==0 or len(idx)<len(sg): continue
            rr=random.sample(idx,len(sg)); s+=(sg*allp[rr]).sum()-len(sg)*CO
        beat+=tot>s
    return n,tot/max(n,1),beat/5
main=["BTCUSDT","ETHUSDT"]; oth=[c for c in coins if c not in main]
for name,cs in (("MAIN",main),("FROZEN16",oth)):
    for lo,hi in (("2018","2024"),("2024","2100")):
        n,m,rb=pool(cs,lo,hi); print("%s %s n%d mean$%.2f/trade rnd%.1f%%"%(name,lo,n,m,rb))
for c in main:
    sig,allp,CO,yr=res[c]
    for lo,hi in (("2018","2024"),("2024","2100")):
        k=(yr>=lo)&(yr<hi)&(sig!=0); pl=sig[k]*allp[k]-CO; print(" ",c,lo,"n",len(pl),"mean %.2f t%.2f"%(pl.mean(),pl.mean()/pl.std()*len(pl)**.5))
