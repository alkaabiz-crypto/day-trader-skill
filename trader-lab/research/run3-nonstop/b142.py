import sys, numpy as np, random
sys.path.insert(0,"."); from b35lib import yahoo
random.seed(142)
G={y[0]:y[4] for y in yahoo("GLD")}; S={y[0]:y[4] for y in yahoo("SLV")}
ds=sorted(set(G)&set(S)); g=np.array([G[d] for d in ds]); s=np.array([S[d] for d in ds]); lr=np.log(g/s)
def z(i): w=lr[i-19:i+1]; return (lr[i]-w.mean())/w.std()
for name,leg,cost,cond,exitc in (("SILVER on z>=2",s,5,lambda v:v>=2,lambda v:v<=0),("GOLD on z<=-2",g,3,lambda v:v<=-2,lambda v:v>=0)):
    T=[];i=20
    while i<len(ds)-1:
        if cond(z(i)):
            j=i
            for j in range(i+1,min(i+11,len(ds))):
                if exitc(z(j)): break
            T.append((i,j)); i=j+1
        else: i+=1
    for lo,hi,yrs in (("2007","2012",5),("2012","2024",12),("2024","2100",2.92)):
        tr=[(i,j) for i,j in T if lo<=ds[i]<hi]
        if len(tr)<3: print(name,lo,"n",len(tr)); continue
        r=np.array([1000*(leg[j]/leg[i]-1)-cost*.2 for i,j in tr]); eq=np.cumsum(r); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        idx=[k for k,d in enumerate(ds) if lo<=d<hi and k+11<len(ds)]; H=[j-i for i,j in tr]; beat=0
        for _ in range(1000): beat+=r.sum()>sum(1000*(leg[k+h]/leg[k]-1)-cost*.2 for k,h in zip(random.sample(idx,len(tr)),random.sample(H,len(H))))
        print("%-15s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(name,lo,len(r),100*(r>0).mean(),r.sum()/yrs,r.mean()/r.std()*len(r)**.5,beat/10,dd))
