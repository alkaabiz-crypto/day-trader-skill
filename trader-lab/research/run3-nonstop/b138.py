import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(138)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,.2),("^RUT",1000,1,.2)):
    Y=[y for y in yahoo(sym) if y[0]>="1999-01-01" and not R.early_close(y[0])]; c=np.array([y[4] for y in Y]); l=[y[3] for y in Y]
    lb=np.full(len(c),np.nan)
    for i in range(19,len(c)): w=c[i-19:i+1]; lb[i]=w.mean()-2*w.std()
    T=[];last=-1
    for k in range(21,len(c)-1):
        if k>last and c[k-1]<lb[k-1] and c[k]>lb[k]: j=ex(c,k); T.append((k,j)); last=j
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b]
        if len(tr)<3: print(sym,a,"n",len(tr)); continue
        rs=np.array([((c[j]/c[k]-1)*px-cost)*lot for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>0 and i+11<len(Y)]; St=rs.sum(); beat=0
        for _ in range(1000): beat+=St>sum(((c[ex(c,k)]/c[k]-1)*px-cost)*lot for k in random.sample(idx,len(tr)))
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),St/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd))
