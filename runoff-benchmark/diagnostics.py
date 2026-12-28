"""Recompute metrics and paired event bootstrap from saved forecasts."""
import csv,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent/'results'
E=R/'experiments'

def read(f):
    with f.open() as fp:
        return list(csv.DictReader(fp))

def analyze():
    r=read(R/'held-out-predictions.csv')
    report=json.loads((R/'results.json').read_text())
    col=lambda k:np.array([float(a[k+'_mm_day']) for a in r])
    obs,threshold,bound=map(col,['observed','threshold','storage_proxy_bound'])
    assert np.isfinite(bound).all()
    high=obs>=threshold
    ids=np.array([a['event_id'] for a in r])
    mask=ids!=''
    events=[np.flatnonzero(ids==k) for k in sorted(set(ids)-{''})]
    first=np.array([w[high[w]][0] for w in events])
    peaks=np.array([w[obs[w].argmax()] for w in events])
    def score(z):
        err=z-obs
        ae=abs(err)
        alarm=z>=threshold
        tp=int(sum(high&alarm))
        return dict(precision=tp/max(1,int(alarm.sum())),recall=tp/int(high.sum()),csi=tp/int(sum(high|alarm)),
            all_bias=err.mean(),all_mae=ae.mean(),event_mae=ae[mask].mean(),event_bias=err[mask].mean(),
            peak_day_mae=ae[peaks].mean(),timing_mae=np.mean([abs(z[w].argmax()-obs[w].argmax()) for w in events]),
            hits=int(sum(high&alarm)),false=int(sum(~high&alarm)),miss=int(sum(high&~alarm)),
            first=int(alarm[first].sum()),any_hit=sum(bool(np.any((alarm&high)[w])) for w in events),
            early=sum(bool(alarm[j-3:j].any()) for j in first),above=int(sum(z>bound)),above_pct=100*np.mean(z>bound))
    baseline={k:col(k) for k in ['persistence','gru','penalty']}
    original={k:score(z) for k,z in baseline.items()}
    diffs=abs(baseline['penalty']-obs)-abs(baseline['gru']-obs)
    sums=np.array([diffs[w].sum() for w in events])
    lengths=np.array(list(map(len,events)))
    samples=np.random.default_rng(2027).integers(len(events),size=(20000,len(events)))
    dist=sums[samples].sum(1)/lengths[samples].sum(1)
    per_gauge={}
    for g in report['gauges']:
        sub=np.array([a['gauge_id']==g['id'] for a in r])
        per_gauge[g['name']]=dict(days=int(sub.sum()),events=g['events'],candidate=g['candidate_events'],
            observed_above=int((obs[sub]>bound[sub]).sum()),threshold=g['threshold_mm_day'],
            zeros=int((obs[sub]==0).sum()),event_zeros=int((obs[sub&mask]==0).sum()),
            event_mae_change=diffs[sub&mask].mean(),event_bias_change=(baseline['penalty']-baseline['gru'])[sub&mask].mean(),
            **{k:float(abs(z-obs)[sub&mask].mean()) for k,z in baseline.items()})
    out=dict(original=original,by_gauge=per_gauge,high=int(high.sum()),observed_above=int(sum(obs>bound)),
             observed_high_above=int(sum(high&(obs>bound))),bootstrap=np.quantile(dist,[.025,.975]).tolist(),
             delta=diffs[mask].mean(),event_wins=int(sum(sums<0)),n_events=len(events),event_days=int(mask.sum()))
    if (E/'members.csv').exists():
        m=read(E/'members.csv')
        assert [(a['gauge_id'],a['date']) for a in m]==[(a['gauge_id'],a['date']) for a in r]
        fits=json.loads((E/'fits.json').read_text())
        out['selected']=fits['selected']
        out['experiments']={}
        forecasts={}
        for k,loss in fits['validation'].items():
            z=np.mean([[float(a[k+'__'+str(seed)]) for a in m] for seed in report['seeds']],axis=0,dtype=np.float32)
            forecasts[k]=z
            out['experiments'][k]=dict(validation=loss,**score(z))
        out['replication_max_abs']={k:float(abs(forecasts[k]-baseline[v]).max()) for k,v in [('stores_0','gru'),('stores_1','penalty')]}
        with (E/'predictions.csv').open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['gauge_id','date',*forecasts])
            for i,a in enumerate(r):w.writerow([a['gauge_id'],a['date'],*[float(z[i]) for z in forecasts.values()]])
        out['seed_metrics']={k:score(np.array([float(a[k]) for a in m])) for k in list(m[0])[2:]}
    if (E/'sensitivity.csv').exists():
        aux=read(E/'sensitivity.csv')
        assert [(a['gauge_id'],a['date']) for a in aux]==[(a['gauge_id'],a['date']) for a in r]
        out['sensitivity']={k:score(np.array([float(a[k]) for a in aux])) for k in list(aux[0])[2:]}
    (R/'diagnostics.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    return out

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--results',type=Path,default=R)
    R=parser.parse_args().results
    E=R/'experiments'
    d=analyze()
    print(d['bootstrap'],d.get('replication_max_abs'))

