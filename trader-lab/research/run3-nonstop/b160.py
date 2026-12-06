import sys, numpy as np
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
for sym,px,lot,cost in (("^GSPC",6850,.14,.6),("^NDX",27065,.05,2.12)):
    Y=[y for y in yahoo(sym) if y[0]>="2000-01-01" and not R.early_close(y[0])]; c=np.array([y[4] for y in Y]); l=[y[3] for y in Y]
    r=np.r_[0,np.diff(np.log(c))]; v=np.array([r[max(0,i-19):i+1].std() for i in range(len(c))])
    med=np.array([np.median(v[max(0,i-251):i+1]) for i in range(len(c))])
    P,_=R.plan("DN3_UP",list(c),next(i for i,y in enumerate(Y) if y[0]>="2002-01-01"))
    for nm,sz in (("fixed",lambda k:1),("calm x2",lambda k:2 if v[k]<med[k] else 1)):
        for a,b,yrs in (("2002","2012",10),("2012","2024",12),("2024","2100",2.92)):
            eq=pk=dd=0
            for k,j in P:
                if j is None or not(a<=Y[k][0]<b): continue
                L=lot*sz(k); lo=min(l[q] for q in range(k+1,j+1))/c[k]-1
                dd=min(dd,eq+(lo*px-cost)*L-pk); eq+=((c[j]/c[k]-1)*px-cost)*L; pk=max(pk,eq); dd=min(dd,eq-pk)
            print("%-6s %-8s %s $%.0f/yr drop$%.0f $/drop %.2f"%(sym,nm,a,eq/yrs,dd,eq/yrs/max(-dd,1)))
