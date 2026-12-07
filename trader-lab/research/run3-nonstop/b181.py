import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1100.
for p,cb in (("EURUSD",1e-4),("GBPUSD",1.5e-4)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("Europe/London")
    m=(t.hour*60+t.minute).values; keep=(m>=480)&(m<=960)&(t.weekday<5); a=a[keep]; m=m[keep]; d=np.array(t[keep].date)
    rows=[]
    br=np.r_[0,np.where(d[1:]!=d[:-1])[0]+1,len(d)]
    for i in range(len(br)-1):
        s,e=br[i],br[i+1]; mm=m[s:e]; o,h,l,c=a[s:e,1],a[s:e,2],a[s:e,3],a[s:e,4]; ds=str(d[s])
        if "2023-02"<=ds<"2023-08": continue
        r=mm<540
        if r.sum()<50: continue
        hi,lo=h[r].max(),l[r].min(); w=np.where((mm>=540)&(mm<720))[0]; ex=np.where(mm>=955)[0]
        if len(w)<100 or len(ex)==0: continue
        f=[j for j in w if c[j]>hi or c[j]<lo]
        if not f or f[0]+1>=e-s: continue
        j=f[0]; sd=-1 if c[j]>hi else 1; ep=o[j+1]; xp=c[ex[-1]]
        rows.append((ds,sd,(xp/ep-1)*N))
    R=pd.DataFrame(rows,columns=["d","s","r"]); CO=cb*N
    print(p,"trade days",len(R))
    for lo_,hi_,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        k=(R.d>=lo_)&(R.d<hi_); s=R.s[k].values; r=R.r[k].values; pl=s*r-CO
        random.seed(180); beat=sum(pl.sum()>(np.array([random.choice((1,-1)) for _ in r])*r).sum()-len(r)*CO for _ in range(1000))
        print(" %s n%d (long %d) win%.0f%% $%.1f/yr t%.2f rnd%.1f%%"%(lo_,len(pl),(s>0).sum(),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
