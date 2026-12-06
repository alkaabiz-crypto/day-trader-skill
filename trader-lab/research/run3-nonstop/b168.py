import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1000.; CO=N*2e-4
def load(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("Europe/London")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    last=lambda mm: df[(df.m<=mm)&(df.m>mm-6)].groupby("d").c.last()
    return last
S=load("SPXUSD"); s16=S(990); s08=S(480)
for p in ("UKXGBP","FRXEUR"):
    L=load(p); D=pd.concat([L(990),L(485),L(630),s16,s08],axis=1,keys=["pc","o","x","s16","s08"])
    D["pcp"]=D.pc.shift(1); D["s16p"]=D.s16.shift(1); D=D.dropna(subset=["pcp","o","x","s16p","s08"])
    D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
    xg=(D.o/D.pcp-1)-(D.s08/D.s16p-1); sig=np.where(xg<=-.004,1,np.where(xg>=.004,-1,0)); allp=((D.x/D.o)-1).values*N; pnl=sig*allp-np.abs(sig)*CO
    print(p,"days",len(D))
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=pnl[k]
        random.seed(168); idx=list(np.where(m)[0]); sg=sig[k]; beat=0
        for _ in range(1000): rr=random.sample(idx,len(pl)); beat+=pl.sum()>(sg*allp[rr]).sum()-len(pl)*CO
        print(" %s n%d (long %d) win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(lo,len(pl),(sg>0).sum(),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
