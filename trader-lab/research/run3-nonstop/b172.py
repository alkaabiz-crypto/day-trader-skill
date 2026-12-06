import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=4200.; CO=N*3e-4
for p,th in (("XAUUSD",.02),("XAGUSD",.03)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=pd.to_datetime(t.date); df["m"]=t.hour*60+t.minute; df["wd"]=t.weekday
    fri=df[(df.wd==4)&(df.m<=1010)&(df.m>1000)].groupby("d").c.last()
    mon=df[(df.wd==0)&(df.m<=600)&(df.m>594)].groupby("d").c.last()
    rows=[]
    fl=list(fri.index)
    for i in range(1,len(fl)):
        f=fl[i]; m=f+pd.Timedelta(days=3)
        if m in mon.index and (f-fl[i-1]).days==7: rows.append((f,fri[f]/fri[fl[i-1]]-1,mon[m]/fri[f]-1))
    D=pd.DataFrame(rows,columns=["d","w","r"]).set_index("d"); D=D[[not("2023-02"<=str(i)<"2023-08") for i in D.index]]
    sig=np.where(D.w<=-th,1,np.where(D.w>=th,-1,0)); allp=D.r.values*N; pnl=sig*allp-np.abs(sig)*CO
    print(p,"weeks",len(D))
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        m=np.array([lo<=str(i)<hi for i in D.index]); k=m&(sig!=0); pl=pnl[k]
        random.seed(172); idx=list(np.where(m)[0]); sg=sig[k]; beat=0
        for _ in range(1000): beat+=pl.sum()>(sg*allp[random.sample(idx,len(pl))]).sum()-len(pl)*CO
        print(" %s n%d (long %d) win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(lo,len(pl),(sg>0).sum(),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
