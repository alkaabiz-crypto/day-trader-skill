import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(1362)
def ex(c,k):
    for j in range(k+1,min(k+11,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+10,len(c)-1)
SEC={s:{y[0]:y[4] for y in yahoo(s)} for s in "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()}
G=[y for y in yahoo("^GSPC") if y[0]>="1999-01-01"]; gd=[y[0] for y in G]; gc=[y[4] for y in G]
def ndown(i):
    d,p=gd[i],gd[i-1]; return sum(d in v and p in v and v[d]<v[p] for v in SEC.values())
ND={gd[i]:ndown(i) for i in range(1,len(G))}; G2={gd[i]:sum(gc[i-q]<gc[i-q-1] for q in range(3))>=2 for i in range(4,len(G))}
VAR={"base9+g2":lambda d:ND.get(d,0)==9 and G2.get(d), "8of9+g2":lambda d:ND.get(d,0)>=8 and G2.get(d), "all9 only":lambda d:ND.get(d,0)==9}
def run(sym,px,lot,cost,f,show):
    Y=[y for y in yahoo(sym) if y[0]>="1999-06-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]; l=[y[3] for y in Y]
    T=[];last=-1
    for k in range(1,len(c)-1):
        if f(Y[k][0]) and k>last: j=ex(c,k); T.append((k,j)); last=j
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b]
        rs=np.array([((c[j]/c[k]-1)*px-cost)*lot for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i>0 and i+11<len(Y)]; St=rs.sum(); beat=0
        for _ in range(500): beat+=St>sum(((c[ex(c,k)]/c[k]-1)*px-cost)*lot for k in random.sample(idx,len(tr)))
        print("%-10s %-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(show,sym,a,b[2:],len(rs),100*(rs>0).mean(),St/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/5,dd))
for s in ("^DJI","^RUT"): run(s,1000,1,.2,VAR["base9+g2"],"frozen")
for v in ("8of9+g2","all9 only"): run("^NDX",27065,.05,2.12,VAR[v],v)
