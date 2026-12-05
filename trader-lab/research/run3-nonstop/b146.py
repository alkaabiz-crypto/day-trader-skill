import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(146)
M={"UKXGBP":("Europe/London",480,990),"JPXJPY":("Asia/Tokyo",540,900)}
def sess(p,tz,op,cl):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,w=10): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    clo=at(cl,10)
    if p=="JPXJPY":
        c2=at(930,10); idx=[d for d in clo.index if str(d)>="2024-11-05"]; clo.loc[idx]=c2.reindex(idx)
    S=pd.concat([at(op-90).rename("pre"),at(op+30).rename("ex"),clo.rename("cl")],axis=1)
    S["prev"]=S.cl.shift(1)
    S=S.dropna(subset=["pre","ex","prev"]); s=S.index.astype(str)
    return S[~((s>="2023-02-01")&(s<"2023-08-01"))]
pool={}
for p,(tz,op,cl) in M.items():
    S=sess(p,tz,op,cl); g=S.pre/S.prev-1; rr=S.ex/S.pre-1-2e-4
    for lo,hi in (("2012","2024"),("2024","2100")):
        sel=((S.index.astype(str)>=lo)&(S.index.astype(str)<hi)); sig=sel&(g<=-.015).values
        x=rr[sig].values; allr=rr[sel].values; pool.setdefault(lo,[]).append((x,allr))
        print("%s %s n%d win%.0f%% mean%.1fbp t%.2f"%(p,lo,len(x),100*(x>0).mean() if len(x) else 0,1e4*x.mean() if len(x) else 0,x.mean()/x.std()*len(x)**.5 if len(x)>2 else 0))
for lo,L in pool.items():
    S=sum(x.sum() for x,_ in L); beat=0
    for _ in range(2000): beat+=S>sum(np.random.choice(a,len(x),replace=False).sum() for x,a in L)
    print("POOLED",lo,"n",sum(len(x) for x,_ in L),"mean %.1fbp"%(1e4*S/sum(len(x) for x,_ in L)),"rnd %.1f%%"%(beat/20))
