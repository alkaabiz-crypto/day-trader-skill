import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(148)
def run(p,tz,op,mid,ent,cl,cl2=None):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm): x=df[(df.m<=mm)&(df.m>mm-10)]; return x.groupby("d").c.last()
    o=df[(df.m>=op)&(df.m<op+5)].groupby("d").o.first()
    clo=at(cl-1)
    if cl2: idx=[d for d in clo.index if str(d)>="2024-11-05"]; clo.loc[idx]=at(cl2-1).reindex(idx)
    S=pd.concat([o.rename("op"),at(mid).rename("mid"),at(ent).rename("en"),clo.rename("cl")],axis=1).dropna()
    s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))]
    mv=S.mid/S.op-1; rr=S.cl/S.en-1-2e-4
    for side,cond in ((1,mv<=-.01),(-1,mv>=.01)):
        for lo,hi in (("2012","2024"),("2024","2100")):
            sel=((S.index.astype(str)>=lo)&(S.index.astype(str)<hi)); sig=sel&cond.values
            x=side*(rr[sig].values+2e-4)-2e-4; allr=rr[sel].values+2e-4; beat=0
            for _ in range(1000): beat+=x.sum()>(side*np.random.choice(allr,len(x),replace=False)-2e-4).sum()
            print("%s side%+d %s n%d win%.0f%% mean%.1fbp t%.2f rnd%.1f%%"%(p,side,lo,len(x),100*(x>0).mean(),1e4*x.mean(),x.mean()/x.std()*len(x)**.5,beat/10))
run("JPXJPY","Asia/Tokyo",540,689,749,900,930)
run("UKXGBP","Europe/London",480,719,779,990)
