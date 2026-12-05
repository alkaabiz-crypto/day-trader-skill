import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(132)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,0.2),("^RUT",1000,1,0.2)):
    Y=[y for y in yahoo(sym) if y[0]>="1998-06-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]
    hi=[i>=252 and c[i]>=max(c[i-251:i+1]) for i in range(len(c))]
    sig=[k for k in range(260,len(c)-1) if c[k]<c[k-1] and any(hi[k-5:k])]
    T=[];last=-1
    for k in sig:
        if k>last: j=ex(c,k); T.append((k,j)); last=j
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b]
        if len(tr)<3: print(sym,a,"n",len(tr)); continue
        rs=np.array([((c[j]/c[k]-1)*px-cost)*lot for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(Y[q][3] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>0 and i+11<len(Y)]; S=rs.sum(); beat=0
        for _ in range(1000):
            beat+=S>sum(((c[ex(c,k)]/c[k]-1)*px-cost)*lot for k in random.sample(idx,len(tr)))
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),S/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd))
