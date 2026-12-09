import sys,glob,numpy as np,pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix")
from dataguard_v2 import require
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/BTCUSDT-*.csv"))])
ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
B=pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index(); B=B[~B.index.duplicated()]
fri=B[(B.index.weekday==4)&(B.index.hour==21)]; sun=B[(B.index.weekday==6)&(B.index.hour==21)]
W={}
for t,v in fri.items():
    s=t+pd.Timedelta(days=2)
    if s in sun.index: W[(t+pd.Timedelta(days=3)).normalize().tz_localize(None).date()]=sun[s]/v-1   # key = Monday
W=pd.Series(W); W.index=pd.to_datetime(W.index); thr=W.abs().rolling(52,min_periods=26).median().shift(1)
rng=np.random.default_rng(3)
def run(p,cost):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4]},index=t); df["d"]=pd.to_datetime(t.date); df["m"]=t.hour*60+t.minute
    e=df[(df.m>=575)&(df.m<581)].groupby("d").o.first(); x=df[(df.m>=955)&(df.m<961)].groupby("d").c.last()
    last=df.c.iloc[-1]; rows=[]
    for d in W.index:
        if d.weekday()!=0 or d not in e.index or d not in x.index or (d.year==2023 and 2<=d.month<=7): continue
        sel=abs(W[d])>=thr[d] if thr[d]==thr[d] else False
        ret=x[d]/e[d]-1; rows.append((d,np.sign(W[d]),ret,sel))
    T=pd.DataFrame(rows,columns=["d","s","r","sel"]).set_index("d")
    T["p"]=1000*(T.s*T.r)-cost/ (e.mean())*1000   # $ per $1000 notional
    for lo,hi in (("2018","2024"),("2024","2100")):
        A=T[(T.index>=lo)&(T.index<hi)]; K=A[A.sel]
        if not len(K): continue
        rm=[]; 
        for _ in range(1000):
            ix=rng.choice(len(A),len(K),replace=False); rm.append(np.mean(A.p.values[ix]*0+ (A.s.values[ix]*0+rng.choice(A.s.values,len(K))*A.r.values[ix]*1000-cost/e.mean()*1000)))
        print(p,lo,hi,"n%d mean/trade$ %.2f win %.0f%% rnd %.0f%% | all-Mondays signed mean %.2f"%(len(K),K.p.mean(),100*(K.p>0).mean(),100*np.mean(K.p.mean()>np.array(rm)),A.p.mean()))
run("SPXUSD",0.4); run("NSXUSD",1.1)
