import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
M=[("FRXEUR","Europe/Paris",17*60+30),("UKXGBP","Europe/London",16*60+30),("JPXJPY","Asia/Tokyo",15*60),("HKXHKD","Asia/Hong_Kong",16*60)]
N=1000.0; CO=N*2e-4; ERAS=(("2000","2012",12),("2012","2024",11.5),("2024","2100",2.9))
allT={e[0]:[] for e in ERAS}; allR={e[0]:[] for e in ERAS}
for p,tz,C in M:
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4],"l":a[:,3]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    cl=df[(df.m<=C)&(df.m>C-6)].groupby("d").c.last(); en=df[(df.m>=C+10)&(df.m<C+20)].groupby("d").c.first()
    S=pd.concat([cl.rename("cl"),en.rename("en")],axis=1).dropna(subset=["cl"]); d=[str(x) for x in S.index]; c=S.cl.values; e=S.en.values
    print(p,"days",len(c),"entry-missing %.0f%%"%(100*np.isnan(e).mean()))
    def ex(k,c=c):
        for j in range(k+1,min(k+11,len(c))):
            if c[j]>c[j-1]: return j
        return min(k+10,len(c)-1)
    def r(k,c=c,e=e,ex=ex): j=ex(k); return (c[j]-e[k])/e[k]*N-CO
    T=[];last=-1
    for k in range(3,len(c)-1):
        if k>last and c[k]<c[k-1]<c[k-2]<c[k-3] and not np.isnan(e[k]): T.append(k); last=ex(k)
    for lo,hi,yrs in ERAS:
        ok=lambda k: lo<=d[k]<hi and not ("2023-02"<=d[k]<"2023-08")
        tr=[k for k in T if ok(k)]
        if len(tr)<5: continue
        pl=np.array([r(k) for k in tr]); idx=[i for i in range(3,len(c)-11) if ok(i) and not np.isnan(e[i])]
        allT[lo]+=list(pl); allR[lo].append((idx,len(pl),r))
        eq=pk=dd=0
        for u in pl: eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        print(" %s %s n%d win%.0f%% $%.1f/yr t%.2f closedrop$%.0f"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,dd))
random.seed(164)
for lo,_,_ in ERAS:
    if not allR[lo]: continue
    tot=sum(allT[lo]); beat=0
    for _ in range(1000): beat+=tot>sum(sum(f(k) for k in random.sample(idx,n)) for idx,n,f in allR[lo])
    print("POOLED %s n%d mean$%.2f rnd%.1f%%"%(lo,len(allT[lo]),np.mean(allT[lo]),beat/10))
