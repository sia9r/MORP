import numpy as np
from scipy.stats import friedmanchisquare, rankdata, wilcoxon

def holm_adjust(p_values):
    p=np.asarray(p_values,dtype=float)
    if p.ndim!=1 or np.any((p<0)|(p>1)): raise ValueError("p-values must be in [0,1]")
    m=len(p)
    if not m: return []
    order=np.argsort(p)
    adj=np.minimum(1,np.maximum.accumulate((m-np.arange(m))*p[order]))
    out=np.empty(m); out[order]=adj
    return out.tolist()

def wilcoxon_paired(a,b,alternative="two-sided"):
    x,y=np.asarray(a,float),np.asarray(b,float)
    if x.ndim!=1 or x.shape!=y.shape or x.size<2: raise ValueError("paired 1-D arrays of equal length >= 2 required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)): raise ValueError("finite data required")
    d=x-y; nz=d!=0
    if not np.any(nz): return {"n":int(x.size),"statistic":0.0,"p_value":1.0,"rank_biserial":0.0}
    ranks=rankdata(np.abs(d[nz])); pos=float(ranks[d[nz]>0].sum()); neg=float(ranks[d[nz]<0].sum())
    res=wilcoxon(x,y,alternative=alternative,method="auto")
    return {"n":int(x.size),"statistic":float(res.statistic),"p_value":float(res.pvalue),
            "rank_biserial":(pos-neg)/(pos+neg)}

def friedman_test(*samples):
    arrays=[np.asarray(s,float) for s in samples]
    if len(arrays)<3 or any(a.ndim!=1 for a in arrays): raise ValueError("Friedman requires 3+ 1-D related samples")
    if len({a.size for a in arrays})!=1 or arrays[0].size<2: raise ValueError("equal sample lengths >= 2 required")
    if any(not np.all(np.isfinite(a)) for a in arrays): raise ValueError("finite data required")
    res=friedmanchisquare(*arrays)
    return {"n_blocks":int(arrays[0].size),"n_treatments":len(arrays),
            "statistic":float(res.statistic),"p_value":float(res.pvalue)}
