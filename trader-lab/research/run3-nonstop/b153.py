import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
np.random.seed(153)
def run(p,tz,op,mid,cl,px,lot,cost,us):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm): x=df[(df.m<=mm)&(df.m>mm-6)]; return x.groupby("d").c.last()
    o=df[(df.m>=op)&(df.m<op+3)].groupby("d").o.first()
    S=pd.concat([o.rename("op"),at(mid).rename("mid"),at(cl-1).rename("cl")],axis=1).dropna(); s=S.index.astype(str)
    S=S[~((s>="2023-02-01")&(s<"2023-08-01"))]
    if us: S=S[[not R.early_close(str(d)) for d in S.index]]
    mv=S.mid/S.op-1; rr=S.cl/S.mid-1; out={}
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); sig=sel&(mv<=-.01).values
        pl=(rr[sig]*px-cost)*lot; A=rr[sel].values; beat=0
        for _ in range(1000): beat+=pl.sum()>((np.random.choice(A,len(pl),replace=False)*px-cost)*lot).sum()
        out[lo]=(rr[sig].values-cost/px,A-cost/px)
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%%"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
    return out
run("SPXUSD","America/New_York",570,719,960,6850,.14,.6,True)
run("NSXUSD","America/New_York",570,719,960,27065,.05,2.12,True)
P=[run("FRXEUR","Europe/Paris",540,809,1050,1,1,2e-4,False),run("HKXHKD","Asia/Hong_Kong",570,779,960,1,1,2e-4,False)]
for lo in ("2012","2024"):
    L=[x[lo] for x in P]; S=sum(x.sum() for x,_ in L); beat=0
    for _ in range(2000): beat+=S>sum(np.random.choice(A,len(x),replace=False).sum() for x,A in L)
    print("FROZEN POOLED",lo,"n",sum(len(x) for x,_ in L),"rnd %.1f%%"%(beat/20))
