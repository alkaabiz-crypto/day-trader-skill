import sys, numpy as np, random
sys.path.insert(0,"."); from b35lib import binance
random.seed(130)
B={d:c for d,o,h,l,c in binance("BTC")}
def test(coin,cost_bp,show=True):
    A={d:c for d,o,h,l,c in binance(coin)}; ds=sorted(set(A)&set(B)); a=np.array([A[d] for d in ds]); b=np.array([B[d] for d in ds])
    lr=np.log(a/b); out={}
    for side in (1,-1):
        tr=[]; i=20
        while i<len(ds)-1:
            w=lr[i-19:i+1]; z=(lr[i]-w.mean())/w.std()
            if (side==1 and z<=-2) or (side==-1 and z>=2):
                j=i
                for j in range(i+1,min(i+11,len(ds))):
                    w=lr[j-19:j+1]; zz=(lr[j]-w.mean())/w.std()
                    if (side==1 and zz>=0) or (side==-1 and zz<=0): break
                tr.append((i,j)); i=j+1
            else: i+=1
        def pnl(i,j): return side*1000*((a[j]/a[i]-1)-(b[j]/b[i]-1))-1000*(cost_bp+3)*2/1e4
        for lo,hi in (("2018","2024"),("2024","2100")):
            T=[(i,j) for i,j in tr if lo<=ds[i]<hi]
            if not T: continue
            r=np.array([pnl(i,j) for i,j in T]); S=r.sum()
            eq=pk=dd=0
            for x in r: eq+=x; pk=max(pk,eq); dd=min(dd,eq-pk)
            idx=[k for k,d in enumerate(ds) if lo<=d<hi and k>=20]; H=[j-i for i,j in T]; beat=0
            for _ in range(500):
                ks=random.sample(idx,len(T)); hs=random.sample(H,len(H))
                beat+=S>sum(pnl(k,min(k+h,len(ds)-1)) for k,h in zip(ks,hs))
            out[(side,lo)]=(len(r),S,beat/5)
            if show: print("%-5s side%+d %s n%d win%.0f%% $%.0f total t%.2f rnd%.1f%% drop$%.0f"%(coin,side,lo,len(r),100*(r>0).mean(),S,r.mean()/r.std()*len(r)**.5 if len(r)>2 else 0,beat/5,dd))
    return out
test("ETH",3.5)
for c in "SOL LTC XRP ADA BNB LINK DOGE BCH".split(): test(c,15)
