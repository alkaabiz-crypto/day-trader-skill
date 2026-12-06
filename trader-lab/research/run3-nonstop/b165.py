import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
def load(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,w=6): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    return pd.concat([at(500).rename("a"),at(660).rename("b"),at(1015).rename("x")],axis=1)
G=load("XAUUSD"); S=load("XAGUSD"); D=G.join(S,lsuffix="g",rsuffix="s").dropna()
D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
rg=D.bg/D.ag-1; rs=D.bs/D.as_ if False else D.bs/D["as"]-1
N=4200; CO=N*3e-4
def run(lead,lag,ent,ext,th,name):
    sig=np.where((lead>=th)&(lag<=.001),1,np.where((lead<=-th)&(lag>=-.001),-1,0))
    pnl=sig*(ext/ent-1)*N-np.abs(sig)*CO; allp=(ext/ent-1)*N
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=pnl[k]
        if len(pl)<5: print(name,lo,"n",len(pl)); continue
        random.seed(165); idx=np.where(m)[0]; sg=sig[k]; beat=0
        for _ in range(1000):
            rr=random.sample(list(idx),len(pl)); beat+=pl.sum()>(sg*allp[rr]).sum()-len(pl)*CO
        eq=np.cumsum(pl); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(name,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
run(rg.values,rs.values,D.bs.values,D["xs"].values,.005,"SILVER-lag")
run(rs.values,rg.values,D.bg.values,D["xg"].values,.010,"GOLD-lag(frozen)")
