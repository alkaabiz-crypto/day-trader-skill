import glob, csv, numpy as np, datetime as dt
D="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/b35d/bn1h/"
def load(c):
    R=[]
    for f in sorted(glob.glob(D+c+"USDT-*.csv")):
        for x in csv.reader(open(f)):
            if not x or not x[0].isdigit(): continue
            t=int(x[0]); t=t//1000 if t>1e14 else t
            R.append((t//1000,float(x[1]),float(x[4])))
    R=sorted(set(R)); return R
def stats(R,h,lo,hi,cost):
    r=np.array([(c/o-1)*1e4-cost for t,o,c in R if dt.datetime.utcfromtimestamp(t).hour==h and lo<=dt.datetime.utcfromtimestamp(t).year<hi])
    return r
B=load("BTC")
m=[stats(B,h,2018,2022,0).mean() for h in range(24)]
best=int(np.argmax(m)); print("2018-21 hour means bp:",[round(x,1) for x in m]); print("picked hour",best)
for lo,hi in ((2018,2022),(2022,2024),(2024,2100)):
    r=stats(B,best,lo,hi,3); eq=np.cumsum(r*0.1); dd=(eq-np.maximum.accumulate(eq)).min()  # $1k -> 0.1 $/bp
    print("BTC %d-%d n%d mean%.1fbp t%.2f $%.0f total drop$%.0f"%(lo,hi,len(r),r.mean(),r.mean()/r.std()*len(r)**.5,r.sum()*.1,dd))
pool={2022:[],2024:[]}
for c in ["ETH"]+"ALGO ATOM AVAX DASH DOGE DOT EOS ETC FIL NEAR NEO SOL TRX VET XLM ZEC".split():
    R=load(c); cost=4 if c=="ETH" else 15
    for lo,hi in ((2022,2024),(2024,2100)):
        r=stats(R,best,lo,hi,cost); pool[lo]+=list(r)
        if c=="ETH": print("ETH %d n%d mean%.1fbp t%.2f"%(lo,len(r),r.mean(),r.mean()/r.std()*len(r)**.5))
for k,v in pool.items(): v=np.array(v); print("pooled", k, "mean %.1fbp gross %.1f t%.2f"%(v.mean(), v.mean()+15, v.mean()/v.std()*len(v)**.5))
