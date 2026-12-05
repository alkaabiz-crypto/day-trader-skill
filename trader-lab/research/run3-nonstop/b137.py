import sys, os, numpy as np, random
sys.path.insert(0,"."); from b35lib import binance, D
random.seed(137)
coins=sorted(set(f.split("USDT")[0] for f in os.listdir(D+"/bn1d")))
C={c:{d:cl for d,o,h,l,cl in binance(c)} for c in coins}
def ex(c,k,m=5):
    for j in range(k+1,min(k+m+1,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+m,len(c)-1)
for coin,cost in (("BTC",3),("ETH",4)):
    Y=binance(coin); ds=[y[0] for y in Y]; c=[y[4] for y in Y]; l=[y[3] for y in Y]; b=[C["BTC"].get(d) for d in ds]
    def sig(k):
        d,p=ds[k],ds[k-1]; v=[C[x][d]<C[x][p] for x in coins if x!="BTC" and d in C[x] and p in C[x]]
        if len(v)<15 or None in b[k-3:k+1]: return False
        return np.mean(v)>=.9 and sum(b[k-q]<b[k-q-1] for q in range(3))>=2
    T=[];last=-1
    for k in range(4,len(c)-1):
        if k>last and sig(k): j=ex(c,k); T.append((k,j)); last=j
    for a,bb,yrs in (("2018","2024",6),("2024","2100",2.92)):
        tr=[(k,j) for k,j in T if a<=ds[k]<bb]
        rs=np.array([1000*(c[j]/c[k]-1)-cost*.2 for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,rs):
            lo=min(l[q] for q in range(k+1,j+1))/c[k]-1; dd=min(dd,eq+1000*lo-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i,d in enumerate(ds) if a<=d<bb and i+6<len(ds)]; St=rs.sum(); beat=0
        for _ in range(1000): beat+=St>sum(1000*(c[ex(c,k)]/c[k]-1)-cost*.2 for k in random.sample(idx,len(tr)))
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(coin,a,len(rs),100*(rs>0).mean(),St/yrs,rs.mean()/rs.std()*len(rs)**.5,beat/10,dd))
