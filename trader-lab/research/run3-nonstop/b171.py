import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
M={"SPXUSD":("America/New_York",570,960,.6/6850),"NSXUSD":("America/New_York",570,960,2.12/27065),"UKXGBP":("Europe/London",480,990,2e-4),"FRXEUR":("Europe/Paris",540,1050,2e-4)}
res={}
for p,(tz,o,c,co) in M.items():
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4],"o":a[:,1]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    last=lambda mm: df[(df.m<=mm)&(df.m>mm-6)].groupby("d").c.last()
    first=lambda mm: df[(df.m>=mm)&(df.m<mm+5)].groupby("d").o.first()
    D=pd.concat([last(c),first(o),first(o+30),last(c-5)],axis=1,keys=["cl","op","e","x"]).dropna()
    if tz=="America/New_York": D=D[[not R.early_close(pd.Timestamp(i)) for i in D.index]]
    D["pc"]=D.cl.shift(1); atr=(D.cl.pct_change().abs()).rolling(14).mean().shift(1)
    D=D.assign(atr=atr).dropna(); D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
    g=(D.op/D.pc-1).values; sig=np.where(g>=D.atr.values,-1,np.where(g<=-D.atr.values,1,0))
    res[p]=(sig,(D.x/D.e-1).values*1000,co*1000,np.array([str(i)[:4] for i in D.index]))
def pool(ps,lo,hi):
    tot=n=0;parts=[]
    for p in ps:
        sig,allp,CO,yr=res[p]; m=(yr>=lo)&(yr<hi); k=m&(sig!=0); pl=sig[k]*allp[k]-CO
        tot+=pl.sum(); n+=len(pl); parts.append((list(np.where(m)[0]),sig[k],allp,CO))
        print("  %s %s n%d mean$%.2f t%.2f"%(p,lo,len(pl),pl.mean(),pl.mean()/pl.std()*len(pl)**.5))
    random.seed(171); beat=0
    for _ in range(1000): beat+=tot>sum((sg*allp[random.sample(idx,len(sg))]).sum()-len(sg)*CO for idx,sg,allp,CO in parts)
    return n,tot/n,beat/10
for name,ps in (("US",["SPXUSD","NSXUSD"]),("FROZEN-EU",["UKXGBP","FRXEUR"])):
    for lo,hi in (("2012","2024"),("2024","2100")):
        n,m,b=pool(ps,lo,hi); print("%s %s n%d mean$%.2f rnd%.1f%%"%(name,lo,n,m,b))
