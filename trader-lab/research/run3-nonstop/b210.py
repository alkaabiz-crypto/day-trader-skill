import sys,numpy as np,pandas as pd
sys.path.insert(0,"/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/lab")
from yload import load
rng=np.random.default_rng(8)
def run(sym):
    d=load(sym,adj=True); c=pd.Series({k:v[3] for k,v in d.items()}); c.index=pd.to_datetime(c.index); c=c[c.index>="2011-12-01"]
    v=c.values; n=len(v)
    def exit_from(i):
        for j in range(i+1,min(i+11,n)):
            if v[j]>v[j-1] or j==i+10: return j
        return None
    ents=[i for i in range(3,n-11) if v[i]<v[i-1]<v[i-2]<v[i-3]]
    # non-overlapping
    def trade(i): j=exit_from(i); return c.index[i],(v[j]/v[i]-1)
    last=-1; T=[]
    for i in ents:
        if i<=last: continue
        j=exit_from(i); last=j; T.append((c.index[i],v[j]/v[i]-1,j-i))
    T=pd.DataFrame(T,columns=["d","r","h"]).set_index("d")
    allr=[]
    for cost in (0.0008,0.0016):
        for lo,hi in (("2012","2024"),("2024","2100")):
            A=T[(T.index>=lo)&(T.index<hi)]; 
            pool=[i for i in range(3,n-11) if lo<=str(c.index[i].year)<hi]
            rm=[np.mean([ (v[exit_from(i)]/v[i]-1) for i in rng.choice(pool,len(A),replace=False)]) for _ in range(300)]
            print(sym,"cost%dbp"%(cost*1e4/2),lo,"n%d mean %.4f win %.0f%% rnd %.0f%%"%(len(A),(A.r-cost).mean(),100*((A.r-cost)>0).mean(),100*np.mean(A.r.mean()>np.array(rm))))
for s in ("EEM","EFA","EWJ","EWZ","FXI","EWG"): run(s)
