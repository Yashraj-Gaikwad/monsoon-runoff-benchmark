"""Stress-test the proxy definition without fitting to evaluation data."""
import benchmark as b
import numpy as np
from pathlib import Path
from argparse import ArgumentParser

def run(data,out):
    gs=b.load_data(data)
    obs=b.table(data/'streamflow_observed.csv')
    dates=[b.timestamp(r) for r in obs]
    records=[]
    for gauge in gs:
        key=str(int(gauge.id))
        if key not in obs[0]:key=gauge.id
        q=np.array([b.nonnegative(r[key]) for r in obs])*86.4/gauge.area_km2
        rain={b.timestamp(r):b.nonnegative(r['prcp(mm/day)']) for r in b.table(data/(gauge.id+'.csv'))}
        tests=np.flatnonzero(gauge.test)+b.HISTORY
        for fast,slow in [(0.35,0.80),(0.45,0.90),(0.55,0.95)]:
            x=y=0.
            bound=[]
            for day,flow in zip(dates,q):
                p=rain.get(day,np.nan)
                bound.append(x+y+p)
                if not np.isfinite(flow+p):
                    x=y=0.
                    continue
                x,y=fast*x+.45*p,slow*y+.55*p
                total=x+y
                frac=max(0.,total-flow)/total if total else 0.
                x,y=x*frac,y*frac
            cap=np.array(bound)[tests]
            if fast==.45:np.testing.assert_allclose(cap,gauge.bound[gauge.test],atol=1e-8)
            records.append([gauge.id,fast,slow,len(tests),int((q[tests]>cap).sum())])
    b.save_csv(out/'retention.csv',['gauge','fast','slow','days','observed_above'],records)
    print([(f,sum(z[-1] for z in records if z[1]==f)) for f in [.35,.45,.55]])

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('data',type=Path)
    p.add_argument('--out',type=Path,default=Path('results/experiments'))
    run(**vars(p.parse_args()))

