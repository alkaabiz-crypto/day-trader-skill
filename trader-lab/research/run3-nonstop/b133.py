import sys, numpy as np, datetime as dt
sys.path.insert(0,"."); from b35lib import yahoo, binance
B={d:c for d,o,h,l,c in binance("BTC")}
for sym in ("^GSPC","^NDX"):
    Y=[y for y in yahoo(sym) if y[0]>="2017-09-01"]; ix={y[0]:i for i,y in enumerate(Y)}
    rows=[]
    for i,y in enumerate(Y[:-1]):
        d=dt.date.fromisoformat(y[0])
        if d.weekday()!=0: continue
        fri=(d-dt.timedelta(3)).isoformat(); sun=(d-dt.timedelta(1)).isoformat()
        if fri not in B or sun not in B: continue
        w=B[sun]/B[fri]-1; oc=y[4]/y[1]-1; cc=Y[i+1][4]/y[4]-1
        rows.append((y[0],w,oc,cc))
    for lo,hi in (("2018","2024"),("2024","2100")):
        R=np.array([r[1:] for r in rows if lo<=r[0]<hi])
        for k,nm in ((1,"Mon open->close"),(2,"Mon->Tue close")):
            x,yv=R[:,0],R[:,k]; b=np.polyfit(x,yv,1)[0]; res=yv-np.polyval(np.polyfit(x,yv,1),x); se=res.std()/x.std()/len(x)**.5
            big=R[np.abs(x)>=.05]; dn=big[big[:,0]<0][:,k]; up=big[big[:,0]>0][:,k]
            print("%s %s %-16s n%d beta%.3f t%.2f | w<=-5%% n%d mean%.2f%% | w>=5%% n%d mean%.2f%%"%(sym,lo,nm,len(x),b,b/se,len(dn),100*dn.mean() if len(dn) else 0,len(up),100*up.mean() if len(up) else 0))
