import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(152)
B="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b35d/"
M=[("FRXEUR","Europe/Paris",540,1050,"y_I_FCHI.json"),("AUXAUD","Australia/Sydney",600,960,"y_I_AXJO.json"),("HKXHKD","Asia/Hong_Kong",570,960,"y_I_HSI.json")]
pool={}
for p,tz,op,cl,yf in M:
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,w=6): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    # 2nd-source check: Yahoo official close vs our price at close minute and +-60, by DST season
    r=json.load(open(B+yf)); q=r["indicators"]["quote"][0]
    Y=pd.Series({pd.Timestamp(ts,unit="s",tz="UTC").tz_convert(tz).date():c for ts,c in zip(r["timestamp"],q["close"]) if c})
    for L in (-60,0,60):
        o=at(cl-1+L); J=pd.concat([o,Y],axis=1,join="inner").dropna(); J=J[J.index>=pd.Timestamp("2012-01-01").date()]
        err=(J.iloc[:,0]/J.iloc[:,1]-1).abs().median()*1e4; rc=J.pct_change().dropna().corr().iloc[0,1]
        print(f"  {p} audit shift{L:+d}: median |ours/yahoo-1| {err:.1f} bp, daily ret corr {rc:.3f}")
    S=pd.concat([at(cl-31).rename("a"),at(cl-1).rename("b"),at(cl+10,4).rename("e"),at(op+30).rename("x")],axis=1)
    S["nx"]=S.x.shift(-1); S=S.dropna(subset=["a","b","e","nx"]); s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))]
    mv=S.b/S.a-1; rr=S.nx/S.e-1-2e-4
    for lo,hi in (("2012","2024"),("2024","2100")):
        sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); sig=sel&(mv<=-.005).values
        x=rr[sig].values; A=rr[sel].values; pool.setdefault(lo,[]).append((x,A))
        print("%s %s n%d win%.0f%% mean%.1fbp t%.2f"%(p,lo,len(x),100*(x>0).mean(),1e4*x.mean(),x.mean()/x.std()*len(x)**.5))
for lo,L in pool.items():
    S=sum(x.sum() for x,_ in L); n=sum(len(x) for x,_ in L); beat=0
    for _ in range(2000): beat+=S>sum(np.random.choice(A,len(x),replace=False).sum() for x,A in L)
    print("POOLED",lo,"n",n,"mean %.1fbp"%(1e4*S/n),"rnd %.1f%%"%(beat/20))
