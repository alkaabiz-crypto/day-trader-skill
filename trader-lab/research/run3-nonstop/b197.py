import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
P={"EURUSD":0,"GBPUSD":0,"AUDUSD":0,"NZDUSD":0,"USDJPY":1,"USDCAD":1,"USDCHF":1}
C={};E={}
for p,inv in P.items():
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    v=1/a[:,4] if inv else a[:,4]
    df=pd.DataFrame({"c":v},index=t); df["sd"]=(t+pd.Timedelta(hours=7)).date; df["m"]=t.hour*60+t.minute
    C[p]=df[(df.m<=1019)&(df.m>=1000)].groupby("sd").c.last(); E[p]=df[(df.m>=1030)&(df.m<1040)].groupby("sd").c.first().shift(-1)
Cl=pd.DataFrame(C).dropna(); En=pd.DataFrame(E).reindex(Cl.index)
Cl=Cl[[pd.Timestamp(i).weekday()<5 for i in Cl.index]]; En=En.reindex(Cl.index)
r=Cl.pct_change(); fwd=(Cl.shift(-1)/En-1)   # value of 1 unit of currency vs USD from entry to next close
CO=500*1.5e-4*2*2
rows=[]
for i in range(1,len(Cl)-1):
    d=str(Cl.index[i])
    if "2023-02"<=d<"2023-08" or r.iloc[i].isna().any() or fwd.iloc[i].isna().any(): continue
    lo=r.iloc[i].idxmin(); hi=r.iloc[i].idxmax(); f=fwd.iloc[i]
    rows.append((d,500*(f[lo]-f[hi])-CO,f.values))
R=pd.DataFrame(rows,columns=["d","p","f"])
for lo,hi in (("2012","2018"),("2018","2024"),("2024","2100")):
    x=R[(R.d>=lo)&(R.d<hi)].p; print("%s n%d win%.0f%% $%.1f/yr mean%.3f t%.2f"%(lo,len(x),100*(x>0).mean(),x.sum()/((2026.9 if hi=="2100" else int(hi))-int(lo)),x.mean(),x.mean()/x.std()*len(x)**.5))
S=R[R.d<"2024"]; random.seed(197); beat=0
for _ in range(1000):
    s=0
    for f in S.f: a,b=random.sample(range(7),2); s+=500*(f[a]-f[b])-CO
    beat+=S.p.sum()>s
print("2012-23 rnd %.1f%%"%(beat/10))
