import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
def load(p,tz):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=pd.to_datetime(t.date); df["m"]=t.hour*60+t.minute; return df[t.weekday<5]
def leg(df,e,x,wd,side,CO,us):
    D=pd.concat([df[(df.m>=e)&(df.m<e+5)].groupby("d").o.first(),df[(df.m<=x)&(df.m>x-6)].groupby("d").c.last()],axis=1,keys=["e","x"]).dropna()
    D=D[[not("2023-02"<=str(i)<"2023-08") and not(us and R.early_close(i)) for i in D.index]]
    allp=side*(D.x/D.e-1).values*1000; w=np.array([i.weekday() for i in D.index]); yr=np.array([str(i)[:4] for i in D.index])
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=(yr>=lo)&(yr<hi); k=m&(w==wd); pl=allp[k]-CO; idx=list(np.where(m&(w!=wd))[0])
        random.seed(178); beat=sum(pl.sum()>allp[random.sample(idx,len(pl))].sum()-len(pl)*CO for _ in range(1000))
        print("   %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
S=load("SPXUSD","America/New_York"); U=load("UKXGBP","Europe/London"); cs=.6/6850*1000
print("US500 Fri long 14:00-15:58"); leg(S,840,958,4,1,cs,True)
print("UK100 Fri long 14:30-16:28 (frozen)"); leg(U,870,988,4,1,.2,False)
print("US500 Mon short 09:35-11:30"); leg(S,575,690,0,-1,cs,True)
print("UK100 Mon short 08:05-10:00 (frozen)"); leg(U,485,600,0,-1,.2,False)
