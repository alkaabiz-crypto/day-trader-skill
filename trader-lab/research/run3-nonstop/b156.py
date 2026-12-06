import sys, json, numpy as np
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
r=json.load(open("../b35d/y_ya_TLT.json")) if False else None
import os, datetime as dt
D="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b35d/"
def adj(f):
    r=json.load(open(D+f)); ts=r["timestamp"]; ac=r["indicators"]["adjclose"][0]["adjclose"]
    return {dt.datetime.utcfromtimestamp(t).date().isoformat():v for t,v in zip(ts,ac) if v}
TLT=adj("ya_TLT.json")
G={y[0]:y[4] for y in yahoo("^GSPC")}
gd=sorted(d for d in G if d in TLT and d>="2002-08-01"); g=np.array([G[d] for d in gd]); b=np.array([TLT[d] for d in gd])
rg=np.diff(np.log(g)); rb=np.diff(np.log(b)); RHO={}
for i in range(60,len(rg)): RHO[gd[i+1]]=np.corrcoef(rg[i-59:i+1],rb[i-59:i+1])[0,1]
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12)):
    Y=[y for y in yahoo(sym) if y[0]>="2002-01-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]; l=[y[3] for y in Y]
    P,_=R.plan("DN3_UP",c,next(i for i,y in enumerate(Y) if y[0]>="2002-11-01"))
    for nm,f in (("all",lambda k:True),("rho<0",lambda k:RHO.get(Y[k][0],0)<0),("rho>=0",lambda k:RHO.get(Y[k][0],0)>=0)):
        for a,bb,yrs in (("2002","2012",9.2),("2012","2024",12),("2024","2100",2.92)):
            eq=pk=dd=0;n=0
            for k,j in P:
                if j is None or not (a<=Y[k][0]<bb) or not f(k): continue
                lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); u=((c[j]/c[k]-1)*px-cost)*lot; eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk); n+=1
            print("%-6s %-6s %s n%d $%.0f/yr drop$%.0f $/drop %.2f"%(sym,nm,a,n,eq/yrs,dd,(eq/yrs)/max(-dd,1)))
