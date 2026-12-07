import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1000.; CO=N*4e-4
for p in ("WTIUSD","BCOUSD"):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=pd.to_datetime(t.date); df["m"]=t.hour*60+t.minute; df=df[t.weekday<5]
    last=lambda mm: df[(df.m<=mm)&(df.m>mm-3)].groupby("d").c.last()
    first=lambda mm: df[(df.m>=mm)&(df.m<mm+3)].groupby("d").o.first()
    D=pd.concat([last(629),last(635),first(636),last(865)],axis=1,keys=["a","b","e","x"]).dropna()
    D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
    wed=np.array([i.weekday()==2 for i in D.index]); mv=(D.b/D.a-1).values; sig=np.where(mv>=.005,1,np.where(mv<=-.005,-1,0)); allp=(D.x/D.e-1).values*N
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&wed&(sig!=0); pl=sig[k]*allp[k]-CO; sg=sig[k]
        random.seed(191); idx=list(np.where(m&~wed)[0]); beat=sum(pl.sum()>(sg*allp[random.sample(idx,len(pl))]).sum()-len(pl)*CO for _ in range(2000))
        print("%s %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/20))
