import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
def load(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute; return df[t.weekday<5]
def at(df,mm): return df[(df.m<=mm)&(df.m>mm-6)].groupby("d").c.last()
S=load("SPXUSD"); J=load("USDJPY"); N=1000.; CO=N*1.5e-4
D=pd.concat([at(S,960),at(S,900),at(J,900),at(J,1200)],axis=1,keys=["sc","s15","j15","j20"])
D["scp"]=D.sc.shift(1); D=D.dropna(); D=D[[not("2023-02"<=str(i)<"2023-08") and not R.early_close(pd.Timestamp(i)) for i in D.index]]
s=(D.s15/D.scp-1).values; allp=(D.j20/D.j15-1).values*N
for name,sig in (("SHORT on US500<=-1%",np.where(s<=-.01,-1,0)),("LONG on US500>=+1% (mirror)",np.where(s>=.01,1,0))):
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=sig[k]*allp[k]-CO; sg=sig[k]
        random.seed(184); idx=list(np.where(m)[0]); beat=sum(pl.sum()>(sg*allp[random.sample(idx,len(pl))]).sum()-len(pl)*CO for _ in range(2000))
        print("%s %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(name,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/20))
