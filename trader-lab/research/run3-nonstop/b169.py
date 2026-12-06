import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=4200.; CO=N*3e-4
for p,th in (("XAUUSD",.003),("XAGUSD",.005)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    last=lambda mm: df[(df.m<=mm)&(df.m>mm-3)].groupby("d").c.last()
    first=lambda mm: df[(df.m>=mm)&(df.m<mm+3)].groupby("d").o.first()
    D=pd.concat([last(509),last(515),first(516),last(600)],axis=1,keys=["a","b","e","x"]).dropna()
    D=D[[not("2023-02"<=str(i)<"2023-08") and pd.Timestamp(i).weekday()<5 for i in D.index]]
    mv=(D.b/D.a-1).values; sig=np.where(mv>=th,1,np.where(mv<=-th,-1,0)); allp=(D.x/D.e-1).values*N; pnl=sig*allp-np.abs(sig)*CO
    print(p,"days",len(D))
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=pnl[k]
        random.seed(169); idx=list(np.where(m)[0]); sg=sig[k]; beat=0
        for _ in range(1000): rr=random.sample(idx,len(pl)); beat+=pl.sum()>(sg*allp[rr]).sum()-len(pl)*CO
        print(" %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%% gross/trade$%.2f"%(lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,(pl+CO).mean()))
