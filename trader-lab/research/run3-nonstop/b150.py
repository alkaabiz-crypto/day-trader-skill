import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(150)
for p,px,lot,cost,fcl in (("SPXUSD",6850,.14,1.2,959),("NSXUSD",27065,.05,4.24,959),("XAUUSD",4200,1,.6,1019)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); wd=t.weekday; m=t.hour*60+t.minute
    rows=[]
    fri=df[(wd==4)&(m<=fcl)&(m>fcl-15)]; fc=fri.groupby(fri.index.date).c.last()
    sun=df[wd==6]; sd=sun.groupby(sun.index.date)
    mon=df[(wd==0)&(m<=599)&(m>589)]; mc=mon.groupby(mon.index.date).c.last()
    for d,g in sd:
        if len(g)<10: continue
        t0=g.index[0]; e=g[g.index>=t0+pd.Timedelta(minutes=5)].c.iloc[0]
        f=pd.Timestamp(d)-pd.Timedelta(days=2); m1=pd.Timestamp(d)+pd.Timedelta(days=1)
        if f.date() not in fc.index or m1.date() not in mc.index: continue
        rows.append((str(d),e/fc[f.date()]-1,mc[m1.date()]/e-1))
    R=pd.DataFrame(rows,columns=["d","gap","r"]); R=R[~((R.d>="2023-02-01")&(R.d<"2023-08-01"))]
    for side,cond in ((1,R.gap<=-.0075),(-1,R.gap>=.0075)):
        for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
            sel=(R.d>=lo)&(R.d<hi); X=R[sel&cond]; pl=(side*X.r*px-cost)*lot; A=R[sel].r.values
            if len(pl)<4: print(p,side,lo,"n",len(pl)); continue
            beat=0
            for _ in range(1000): beat+=pl.sum()>((side*np.random.choice(A,len(pl),replace=False)*px-cost)*lot).sum()
            print("%s side%+d %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%%"%(p,side,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
