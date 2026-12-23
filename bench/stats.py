"""Paired, stratified device bootstrap. No simulator or controller imports."""
from collections import defaultdict
import math
import numpy as np


def kl(p,q):
    if q<=0 or q>=1:
        return 0. if p==q else math.inf
    return ((p*math.log(p/q) if p else 0.) +
            ((1-p)*math.log((1-p)/(1-q)) if p<1 else 0.))


def endpoint(p,n,tail,upper):
    # Invert the one-sided Chernoff bound for independent variables in [0,1].
    low,high = (p,1.) if upper else (0.,p)
    for _ in range(70):
        q = (low+high)/2
        if (n*kl(p,q)>-math.log(tail))==upper:
            high=q
        else:
            low=q
    return high if upper else low


def interval(deltas,seed,tail,draws=50000):
    """deltas maps stratum -> device -> list of paired, binary score changes."""
    count = sum(map(len,deltas.values()))
    if not count or not 0<tail<.5:
        raise ValueError("empty or invalid comparison")
    rng = np.random.default_rng(seed)
    replicates = np.zeros(draws)
    point = finite = 0.
    sparse = False
    support = {}
    for family,groups in sorted(deltas.items()):
        values = np.array([sum(v)/len(v) for v in groups.values()])
        n = len(values)
        wt = n/count
        point += values.mean()*wt
        # Equal within-stratum cluster weights. Sampling the histogram of
        # group means is exactly the empirical cluster bootstrap distribution.
        unique,freq = np.unique(values,return_counts=True)
        replicates += rng.multinomial(n,freq/n,size=draws)@unique/count
        pos,neg = int((values>0).sum()),int((values<0).sum())
        sparse |= min(pos,neg)<12
        support[family] = dict(n=n,positive=pos,negative=neg)
        p,m = np.maximum(values,0).mean(),np.maximum(-values,0).mean()
        share = tail/(2*len(deltas))
        finite += wt*(endpoint(p,n,share,False)-endpoint(m,n,share,True))
    replicates.sort()
    bound = float(replicates[math.floor(tail*(draws-1))])
    return dict(clusters=count,support=support,delta_pp=float(point*100),
                ci95_pp=[float(replicates[math.floor(.025*(draws-1))]*100),
                         float(replicates[math.ceil(.975*(draws-1))]*100)],
                bootstrap_lower_pp=bound*100,sparse=bool(sparse),finite_lower_pp=float(finite*100),
                adjusted_lower_pp=float((min(finite,bound) if sparse else bound)*100))
