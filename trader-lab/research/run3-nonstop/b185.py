import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1100.
for p,cb in (("EURUSD",1e-4),("GBPUSD",1.5e-4)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("Europe/London")
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute; df=df[t.weekday<5]
    last=lambda mm: df[(df.m<=mm)&(df.m>mm-6)].groupby("d").c.last()
    first=lambda mm: df[(df.m>=mm)&(df.m<mm+3)].groupby("d").o.first()
    D=pd.concat([last(480),last(930),first(930),last(959)],axis=1,keys=["a","b","e","x"]).dropna()
    ym=np.array([str(i)[:7] for i in D.index]); me=np.r_[ym[1:]!=ym[:-1],True]
    keep=np.array([not("2023-02"<=str(i)<"2023-08") for i in D.index])&~me; D=D[keep]
    dm=(D.b/D.a-1).values; sig=np.where(dm>=.003,1,np.where(dm<=-.003,-1,0)); allp=(D.x/D.e-1).values*N; CO=cb*N
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=sig[k]*allp[k]-CO; sg=sig[k]
        random.seed(185); idx=list(np.where(m)[0]); beat=sum(pl.sum()>(sg*allp[random.sample(idx,len(pl))]).sum()-len(pl)*CO for _ in range(1000))
        print("%s %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%% gross/trade %.3f"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,(pl+CO).mean()))
