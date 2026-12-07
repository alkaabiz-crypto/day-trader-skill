import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=4200.; CO=N*3e-4
for p in ("XAUUSD","XAGUSD"):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":a[:,1],"h":a[:,2],"l":a[:,3],"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    df=df[(df.m>=500)&(df.m<=1010)&(t.weekday<5)]
    rows=[]
    day_rng=df.groupby("d").apply(lambda g:g.h.max()-g.l.min())
    atr=day_rng.rolling(14).mean().shift(1)
    for d,g in df.groupby("d"):
        if "2023-02"<=str(d)<"2023-08" or np.isnan(atr.get(d,np.nan)): continue
        mo=g[g.m<720]; mid=g[(g.m>=720)&(g.m<780)]; ex=g[g.m>=1005]
        if len(mo)<150 or len(mid)<30 or len(ex)==0: continue
        hi,lo=mo.h.max(),mo.l.min(); quiet=(hi-lo)<.4*atr[d]
        e=mid.reset_index(drop=True); s=0;ep=np.nan
        up=np.where(e.c.values>hi)[0]; dn=np.where(e.c.values<lo)[0]
        f=min([x for x in (up[0] if len(up) else 999,dn[0] if len(dn) else 999)])
        if f<999 and f+1<len(e):
            s=1 if (len(up) and up[0]==f) else -1; ep=e.o.values[f+1]
        x=ex.c.values[-1]; rows.append((str(d),quiet,s,ep,x))
    R=pd.DataFrame(rows,columns=["d","q","s","e","x"]).dropna()
    R["p"]=R.s*(R.x/R.e-1)*N-CO
    print(p,"days",len(R),"quiet",R.q.sum())
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=(R.d>=lo)&(R.d<hi); k=m&R.q&(R.s!=0); pl=R.p[k].values; pool=R.p[m&(~R.q)&(R.s!=0)].values
        random.seed(179); beat=sum(pl.sum()>np.random.choice(pool,len(pl),replace=False).sum() for _ in range(1000))
        print(" %s n%d win%.0f%% $%.1f/yr t%.2f rnd(vs non-quiet breaks)%.1f%%"%(lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
