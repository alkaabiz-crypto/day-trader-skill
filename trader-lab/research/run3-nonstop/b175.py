import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
M={"SPXUSD":("America/New_York",900,958,.6/6850),"UKXGBP":("Europe/London",930,988,2e-4),"FRXEUR":("Europe/Paris",990,1048,2e-4)}
out={}
for p,(tz,e0,e1,co) in M.items():
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    df=df[t.weekday<5]
    D=pd.concat([df[(df.m>=e0)&(df.m<e0+5)].groupby("d").o.first(),df[(df.m<=e1)&(df.m>e1-6)].groupby("d").c.last()],axis=1,keys=["e","x"]).dropna()
    if p=="SPXUSD": D=D[[not R.early_close(pd.Timestamp(i)) for i in D.index]]
    ym=np.array([str(i)[:7] for i in D.index]); me=np.r_[ym[1:]!=ym[:-1],False]
    ok=np.array([not("2023-02"<=str(i)<"2023-08") for i in D.index]); allp=(D.x/D.e-1).values*1000; CO=co*1000
    out[p]=(me&ok,(~me)&ok,allp,CO,np.array([str(i)[:4] for i in D.index]))
def ev(ps,lo,hi):
    tot=n=0;parts=[]
    for p in ps:
        me,nme,allp,CO,yr=out[p]; m=(yr>=lo)&(yr<hi); pl=allp[me&m]-CO; tot+=pl.sum(); n+=len(pl); parts.append((list(np.where(nme&m)[0]),len(pl),allp,CO))
        print("  %s %s n%d win%.0f%% mean$%.2f t%.2f $%.0f/yr"%(p,lo,len(pl),100*(pl>0).mean(),pl.mean(),pl.mean()/pl.std()*len(pl)**.5,pl.sum()/(11.5 if lo=="2012" else 2.9)))
    random.seed(175); beat=0
    for _ in range(2000): beat+=tot>sum(allp[random.sample(idx,k)].sum()-k*CO for idx,k,allp,CO in parts)
    return n,tot/n,beat/20
for name,ps in (("US500",["SPXUSD"]),("FROZEN UK+CAC",["UKXGBP","FRXEUR"])):
    for lo,hi in (("2012","2024"),("2024","2100")):
        n,m,b=ev(ps,lo,hi); print("%s %s n%d mean$%.2f rnd%.1f%%"%(name,lo,n,m,b))
