import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
def load(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,w=6): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    return pd.concat([at(575),at(930),at(958)],axis=1,keys=["a","b","x"])
S=load("SPXUSD"); Nq=load("NSXUSD"); D=S.join(Nq,lsuffix="s",rsuffix="n").dropna()
D=D[[not("2023-02"<=str(i)<"2023-08") and not R.early_close(pd.Timestamp(i)) for i in D.index]]
s=(D.bn/D.an-1)-(D.bs/D["as"]-1)
legs={"USTEC":(D.bn.values,D.xn.values,27065*.05,2.12*.05,-1),"US500(frozen)":(D.bs.values,D["xs"].values,6850*.14,.6*.14,+1)}
for name,(en,ex,N,CO,sgn) in legs.items():
    sig=np.where(s<=-.006,1,np.where(s>=.006,-1,0))*(-sgn)
    allp=(ex/en-1)*N; pnl=sig*allp-np.abs(sig)*CO
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=pnl[k]
        random.seed(166); idx=list(np.where(m)[0]); sg=sig[k]; beat=0
        for _ in range(1000): rr=random.sample(idx,len(pl)); beat+=pl.sum()>(sg*allp[rr]).sum()-len(pl)*CO
        print("%s %s n%d win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(name,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
