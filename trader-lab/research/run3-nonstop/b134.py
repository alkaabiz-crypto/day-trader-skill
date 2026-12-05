import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo, binance
random.seed(134)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
M=[("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,.2),("^RUT",1000,1,.2),("BTC",1000,1,.3),("ETH",1000,1,.4)]
for sym,px,lot,cost in M:
    Y=binance(sym) if sym in("BTC","ETH") else [y for y in yahoo(sym) if y[0]>="1999-06-01" and not R.early_close(y[0])]
    c=[y[4] for y in Y]; h=[y[2] for y in Y]; l=[y[3] for y in Y]
    sig=[k for k in range(7,len(c)-1) if l[k]<l[k-1] and c[k]>h[k-1] and c[k-1]<c[k-6]]
    T=[];last=-1
    for k in sig:
        if k>last: j=ex(c,k); T.append((k,j)); last=j
    eras=(("2000","2012",12),("2012","2024",12),("2024","2100",2.92)) if sym[0]=="^" else (("2018","2024",6),("2024","2100",2.92))
    for a,b,yrs in eras:
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b]
        if len(tr)<3: print(sym,a,"n",len(tr)); continue
        rs=np.array([((c[j]/c[k]-1)*px-cost)*lot for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>0 and i+11<len(Y)]; S=rs.sum(); beat=0
        for _ in range(1000): beat+=S>sum(((c[ex(c,k)]/c[k]-1)*px-cost)*lot for k in random.sample(idx,len(tr)))
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),S/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd))
