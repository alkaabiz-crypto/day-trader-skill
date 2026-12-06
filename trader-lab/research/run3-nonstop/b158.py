import sys, numpy as np, random
sys.path.insert(0,"."); from b35lib import yahoo
random.seed(158)
M7="AAPL MSFT NVDA AMZN META GOOGL TSLA".split()
OTH="ABBV ABT ADBE AMD AMGN AVGO BA BAC BMY C CAT CMCSA COST CRM CSCO CVX DIS F FDX GE GILD GM GS HD HON IBM INTC JNJ JPM KO LLY LMT MA MCD MRK MS NFLX NKE ORCL PEP".split()
def run(U,tag):
    D={s:{y[0]:y[4] for y in yahoo(s)} for s in U}
    days=sorted(set().union(*[set(v) for v in D.values()])); days=[d for d in days if d>="2011-01-01"]
    idx={d:i for i,d in enumerate(days)}
    C={s:np.array([D[s].get(d,np.nan) for d in days]) for s in U}
    def ex(s,k):
        c=C[s]
        for j in range(k+1,min(k+6,len(days))):
            if c[j]>c[j-1]: return j
        return min(k+5,len(days)-1)
    tr=[];k=250
    while k<len(days)-1:
        best=None
        for s in U:
            c=C[s]
            if np.isnan(c[k-200:k+1]).any(): continue
            if c[k]>c[k-199:k+1].mean() and c[k]<c[k-1]<c[k-2]:
                r=c[k]/c[k-2]-1
                if best is None or r<best[1]: best=(s,r)
        if best: j=ex(best[0],k); tr.append((k,j,best[0])); k=j+1
        else: k+=1
    for lo,hi,yrs in (("2012","2024",12),("2024","2100",2.92)):
        T=[(k,j,s) for k,j,s in tr if lo<=days[k]<hi]
        pl=np.array([1000*(C[s][j]/C[s][k]-1)-1 for k,j,s in T]); eq=np.cumsum(pl); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        cand=[(k,s) for k in range(250,len(days)-6) if lo<=days[k]<hi for s in U if not np.isnan(C[s][k])]
        beat=0
        for _ in range(500):
            beat+=pl.sum()>sum(1000*(C[s][ex(s,k)]/C[s][k]-1)-1 for k,s in random.sample(cand,len(pl)))
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(tag,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/5,dd))
run(M7,"M7"); run(OTH,"FROZEN40")
