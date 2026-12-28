"""Secondary, exploratory controls. Keep all primary validation and test targets fixed."""
from pathlib import Path
from argparse import ArgumentParser
import csv,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
import benchmark as b

def audit(gs,out):
    manifest=[]
    checks={}
    for g in gs:
        ix=np.flatnonzero((g.dates>=b.TEST_START)&(g.dates<b.TEST_END)&g.monsoon&(g.q>=g.threshold))
        kept=b.test_events(g)[0]
        for v in np.split(ix,np.flatnonzero(np.diff(ix)>7)+1):
            if not v.size:continue
            w=np.arange(max(0,v[0]-3),min(len(g.q),v[-1]+4))
            issues=[]
            for flag,reason in [(~g.monsoon[w],'outside monsoon'),(~np.isfinite(g.q[w]),'missing target'),
                                (~np.isfinite(g.x[w]).all((1,2)),'missing history')]:
                if flag.any():issues.append(reason)
            retained=any(np.array_equal(a,w) for a in kept)
            assert retained==bool(not issues)
            manifest.append([g.id,g.dates[w[0]],g.dates[v[0]],g.dates[w[-1]],len(w),int(retained),' / '.join(issues)])
        checks[g.name]={}
        for split in ('train','validation','test'):
            keep=getattr(g,split)
            checks[g.name][split]=dict(days=int(keep.sum()),target_zeros=int((g.q[keep]==0).sum()),
                history_or_target_zero=int(((g.x[keep,:,1]==0).any(1)|(g.q[keep]==0)).sum()))
    b.save_csv(out/'event_eligibility.csv',['gauge_id','start','first_high','end','days','retained','reason'],manifest)
    (out/'zero_audit.json').write_text(json.dumps(checks,indent=2))
    assert len(manifest)==25 and sum(v[5] for v in manifest)==18

def linear(gs):
    # Pooled least squares with intercept and 14 days of normalised rain and flow.
    def design(g,k):
        x=g.x[getattr(g,k),:,:2].reshape(-1,28)
        return np.column_stack([np.ones(len(x)),x])
    X=np.vstack([design(g,'train') for g in gs])
    y=np.concatenate([g.q[g.train]/g.normalizer for g in gs])
    coef=np.linalg.lstsq(X,y,rcond=None)[0]
    return np.concatenate([np.maximum(0,design(g,'test')@coef)*g.normalizer for g in gs])

def worker(args):
    data,output,mode=args
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    gs=b.load_data(data)
    if mode=='positive_train':
        for g in gs:
            g.train &= (g.q>0)&(g.x[:,:,1]>0).all(1)
    tr=b.group(gs,'train')
    va=b.group(gs,'validation')
    scores={}
    logs=[]
    for w in [0,1]:
        runs=[]
        for seed in b.SEEDS:
            model,record=b.train_model(tr,va,seed,w)
            torch.save(model.state_dict(),output/f'{mode}_{w}_{seed}.pt')
            logs.append(record)
            runs.append(np.concatenate([b.predict(model,g)[g.test] for g in gs]))
            print(mode,seed,w,record['epoch'],flush=True)
        scores[mode+'_'+str(w)]=np.mean(runs,axis=0)
    return scores,logs

def run(data,output):
    output.mkdir(parents=True,exist_ok=True)
    gs=b.load_data(data)
    audit(gs,output)
    keys=[(g.id,d) for g in gs for d in g.dates[g.test]]
    forecasts={'linear':linear(gs)}
    logs={}
    modes=['reference','positive_train']
    with ProcessPoolExecutor(2) as pool:
        for mode,(series,records) in zip(modes,pool.map(worker,[(data,output,m) for m in modes])):
            forecasts.update(series)
            logs[mode]=records
    (output/'sensitivity_fits.json').write_text(json.dumps(logs,indent=2))
    b.save_csv(output/'sensitivity.csv',['gauge_id','date',*forecasts],
        ([*k,*v] for k,v in zip(keys,zip(*forecasts.values(),strict=True),strict=True)))

if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('data',type=Path)
    a.add_argument('--output',type=Path,default=Path('results/experiments'))
    run(**vars(a.parse_args()))

