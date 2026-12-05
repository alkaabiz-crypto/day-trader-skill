import sys, numpy as np, random
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
random.seed(129)
def tom(Y):
    out=[]
    for i in range(2,len(Y)-4):
        if Y[i][0][:7]!=Y[i+1][0][:7]: continue
        if Y[i+1][0][:7]!=Y[i+2][0][:7] and Y[i][0][:7]==Y[i+1][0][:7]:  # i = 2nd-to-last day
            out.append((i,i+4))
    return out
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12),("^DJI",1000,1,0.2),("^RUT",1000,1,0.2)):
    Y=[y for y in yahoo(sym) if y[0]>="1999-06-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]
    T=tom(Y)
    for a,b,yrs in (("2000","2012",12),("2012","2024",12),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=Y[k][0]<b and j<len(Y)]
        rs=np.array([(c[j]/c[k]-1)*px*lot-cost*lot for k,j in tr])
        eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(Y[q][3] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+(lo*px-cost)*lot-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,y in enumerate(Y) if a<=y[0]<b and i+4<len(Y)]
        S=rs.sum(); beat=0
        for _ in range(1000):
            rr=sum((c[k+4]/c[k]-1)*px*lot-cost*lot for k in random.sample(idx,len(tr)))
            beat+=S>rr
        t=rs.mean()/rs.std()*np.sqrt(len(rs))
        print("%-6s %s-%s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(sym,a,b[2:],len(rs),100*(rs>0).mean(),S/yrs,t,beat/10,dd))
