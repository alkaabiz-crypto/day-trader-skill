import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1000.; CO=N*1.5e-4
def bars(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("Asia/Tokyo")
    return pd.Series(a[:,4],index=t)
J=bars("USDJPY"); E=bars("EURUSD"); EJ=(E.reindex(J.index).ffill()*J).dropna()
def gotobi(dates):
    out=set()
    for d in pd.date_range(dates.min(),dates.max()):
        if d.day%5==0 or (d+pd.Timedelta(days=1)).day==1:
            x=d
            while x.weekday()>=5: x-=pd.Timedelta(days=1)
            out.add(x.date())
    return out
for name,S in (("USDJPY",J),("EURJPY(frozen)",EJ)):
    df=pd.DataFrame({"c":S.values},index=S.index); df["d"]=S.index.date; df["m"]=S.index.hour*60+S.index.minute; df=df[S.index.weekday<5]
    e=df[(df.m>=480)&(df.m<485)].groupby("d").c.first(); x=df[(df.m<=594)&(df.m>589)].groupby("d").c.last()
    D=pd.concat([e,x],axis=1,keys=["e","x"]).dropna(); D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
    G=gotobi(pd.to_datetime(list(D.index))); g=np.array([i in G for i in D.index]); allp=(D.x/D.e-1).values*N
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); pl=allp[m&g]-CO; idx=list(np.where(m&~g)[0])
        random.seed(183); beat=sum(pl.sum()>allp[random.sample(idx,len(pl))].sum()-len(pl)*CO for _ in range(2000))
        print("%s %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%% | non-gotobi mean %.3f"%(name,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/20,allp[idx].mean()))
