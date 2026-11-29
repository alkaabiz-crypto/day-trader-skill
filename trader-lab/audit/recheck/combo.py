import pandas as pd, numpy as np, sys
def combo(Rs, a, b):
    R=pd.concat(Rs); R=R[(R.t0>=a)&(R.t0<b)]
    days=pd.date_range(pd.Timestamp(a), min(pd.Timestamp(b), R.t1.max()), freq='D')
    t0=R.t0.values; t1=R.t1.values; p=R.spnl.values; w=R.sworst.values
    eq=[]
    for d in days:
        de=np.datetime64(d+pd.Timedelta(days=1))
        real=p[t1<de].sum(); op=(t0<de)&(t1>=np.datetime64(d)); eq.append(real+np.minimum(w[op],0).sum())
    eq=np.array(eq); closed=np.array([p[t1<np.datetime64(d+pd.Timedelta(days=1))].sum() for d in days])
    pk=np.maximum.accumulate(np.r_[0,closed])[1:]
    yrs=(days[-1]-days[0]).days/365.25
    return p.sum()/yrs, (eq-pk).min(), (closed-pk).min()
if __name__=='__main__':
    allR=pd.read_pickle('ta_res.pkl')
    for names in (list(allR), ['IBS long DCA','IBS<0.1 all-day DCA'], ['A  %R2-80 calm DCA','B  %R2-80 calm 5-day DCA']):
        for a,b in (('2012-01-01','2024-01-01'),('2024-01-01','2026-12-01')):
            y,dd,dc=combo([allR[n] for n in names],a,b); print(names, a[:4], f'${y:+.0f}/yr, worst drop conservative ${dd:.0f} (closed-only ${dc:.0f})')
