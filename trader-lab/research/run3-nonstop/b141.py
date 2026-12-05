import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(141)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,.2),("^RUT",1000,1,.2)):
    Y=[y for y in yahoo(sym) if y[0]>="1999-01-01" and not R.early_close(y[0])]
    o=np.array([y[1] for y in Y]);h=np.array([y[2] for y in Y]);l=np.array([y[3] for y in Y]);c=np.array([y[4] for y in Y])
    tr_=np.maximum(h[1:],c[:-1])-np.minimum(l[1:],c[:-1]); atr=np.full(len(c),np.nan)
    for i in range(11,len(c)): atr[i]=tr_[i-10:i].mean()
    T=[];last=-1
    for t in range(12,len(c)-2):
        f=t+1
        if f<=last or not c[t]<c[t-1]: continue
        L=c[t]-.5*atr[t]
        if l[f]<=L-.05*atr[t] and o[f]>l[f]:
            p=min(o[f],L); j=ex(c,f); T.append((f,j,p)); last=j
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[x for x in T if a<=Y[x[0]][0]<b]
        rs=np.array([((c[j]/p-1)*px-cost)*lot for f,j,p in tr]); eq=pk=dd=0
        for (f,j,p),u in zip(tr,rs):
            lo=min(l[q] for q in range(f,j+1))/p-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>12 and i+11<len(Y)]; St=rs.sum(); beat=0
        for _ in range(1000):
            s=0
            for f in random.sample(idx,len(tr)):
                p=random.uniform(l[f],h[f]); s+=((c[ex(c,f)]/p-1)*px-cost)*lot
            beat+=St>s
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),St/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd))
