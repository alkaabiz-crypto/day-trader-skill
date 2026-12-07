import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
def cl(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    return df[(df.m<=1010)&(df.m>1000)&(t.weekday<5)].groupby("d").c.last()
D=pd.concat([cl("BCOUSD"),cl("WTIUSD")],axis=1,keys=["b","w"]).dropna(); D=D[[str(i)<"2024" for i in D.index]]
s=np.log(D.b/D.w); z=((s-s.rolling(20).mean())/s.rolling(20).std()).values; b=D.b.values; w=D.w.values; d=[str(i) for i in D.index]
CO=500*4e-4*4
def trade(k,side):
    for j in range(k+1,min(k+11,len(b))):
        if abs(z[j])<.5: break
    j=min(j,len(b)-1); return j, side*500*((w[j]/w[k]-1)-(b[j]/b[k]-1))-CO   # side=+1: long WTI short Brent
T=[];last=-1
for k in range(20,len(b)-1):
    if k<=last or "2023-02"<=d[k]<"2023-08": continue
    if z[k]>=2 or z[k]<=-2:
        j,p=trade(k,1 if z[k]>=2 else -1); T.append((d[k],p,1 if z[k]>=2 else -1)); last=j
T=pd.DataFrame(T,columns=["d","p","s"])
for lo,hi in (("2012","2018"),("2018","2024")):
    x=T[(T.d>=lo)&(T.d<hi)].p; print("%s n%d win%.0f%% $%.1f/yr mean%.2f t%.2f"%(lo,len(x),100*(x>0).mean(),x.sum()/6,x.mean(),x.mean()/x.std()*len(x)**.5))
idx=[k for k in range(20,len(b)-11) if not("2023-02"<=d[k]<"2023-08")]; random.seed(192)
beat=sum(T.p.sum()>sum(trade(k,s)[1] for k,s in zip(random.sample(idx,len(T)),T.s)) for _ in range(1000))
print("full 2012-23 n%d $%.1f/yr rnd%.1f%%"%(len(T),T.p.sum()/11.5,beat/10))
