import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
sys.path.insert(0, "."); from b35lib import yahoo
for p,sym,px,lot,cost in (("SPXUSD","^GSPC",6850,.14,.6),("NSXUSD","^NDX",27065,.05,2.12)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date.astype(str); df["m"]=t.hour*60+t.minute
    def at(mm,w=5): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    e16=at(970,4); x16=at(959)
    Y=[y for y in yahoo(sym) if y[0]>="2011-06-01" and not R.early_close(y[0])]; c=[y[4] for y in Y]
    P,_=R.plan("DN3_UP",c,next(i for i,y in enumerate(Y) if y[0]>="2012-01-01"))
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        A=[];Bv=[]
        for k,j in P:
            if j is None or not(lo<=Y[k][0]<hi) or ("2023-02"<=Y[k][0]<"2023-08"): continue
            d0,d1=Y[k][0],Y[j][0]
            if d0 in e16.index and d1 in x16.index and not np.isnan(e16[d0]):
                A.append(((x16[d1]/e16[d0]-1)*px-cost)*lot); Bv.append(((c[j]/c[k]-1)*px-cost)*lot)
        A=np.array(A);Bv=np.array(Bv)
        print("%s %s n%d CFD 16:10->16:00: win%.0f%% $%.0f/yr t%.2f | daily closes: win%.0f%% $%.0f/yr t%.2f"%(p,lo,len(A),100*(A>0).mean(),A.sum()/yrs,A.mean()/A.std()*len(A)**.5,100*(Bv>0).mean(),Bv.sum()/yrs,Bv.mean()/Bv.std()*len(Bv)**.5))
