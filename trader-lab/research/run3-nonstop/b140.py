import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(140)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
SEC={s:{y[0]:y[4] for y in yahoo(s)} for s in "EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWU EWW EWY EWZ EZA EEM EFA".split()}
G=[y for y in yahoo("^GSPC") if y[0]>="1999-01-01"]; gd=[y[0] for y in G]; gc=[y[4] for y in G]
def alldown(i):
    d,p=gd[i],gd[i-1]
    w=[v[d]<v[p] for v in SEC.values() if d in v and p in v]; return len(w)>=15 and np.mean(w)>=.9
flag={gd[i]:(alldown(i) and sum(gc[i-q]<gc[i-q-1] for q in range(3))>=2) for i in range(4,len(G))}
dn3={gd[i]:all(gc[i-q]<gc[i-q-1] for q in range(3)) for i in range(4,len(G))}
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,.2),("^RUT",1000,1,.2)):
    Y=[y for y in yahoo(sym) if y[0]>="1999-06-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]; l=[y[3] for y in Y]
    sig=[k for k in range(1,len(c)-1) if flag.get(Y[k][0])]
    T=[];last=-1
    for k in sig:
        if k>last: j=ex(c,k); T.append((k,j)); last=j
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b]
        if len(tr)<3: print(sym,a,"n",len(tr)); continue
        rs=np.array([((c[j]/c[k]-1)*px-cost)*lot for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        nd=np.array([u for (k,j),u in zip(tr,rs) if not dn3.get(Y[k][0])])
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>0 and i+11<len(Y)]; St=rs.sum(); beat=0
        for _ in range(1000): beat+=St>sum(((c[ex(c,k)]/c[k]-1)*px-cost)*lot for k in random.sample(idx,len(tr)))
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f | nonDN3 n%d $%.0f/yr"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),St/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd,len(nd),nd.sum()/yrs))
