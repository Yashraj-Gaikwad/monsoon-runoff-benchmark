"""Matched daily GRU experiments. No test metric is used in selection."""
from pathlib import Path
import argparse, csv, json, platform
from concurrent.futures import ProcessPoolExecutor
import benchmark as b
import numpy as np
import torch

GRID = (0, 0.01, 0.1, 0.5, 1, 2, 5)
CONFIGS = [(True,w) for w in GRID] + [(False,w) for w in (0,1)]

def label(stores,w):
    return ('stores' if stores else 'masked') + '_' + str(w)

def setup(data,threads):
    global gauges, training, validation
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    gauges=b.load_data(data)
    training=b.group(gauges,'train')
    validation=b.group(gauges,'validation')

def fit(config):
    stores,w,seed=config
    def mask(t):
        x,y,c=t
        if not stores:
            x=x.clone()
            x[:,:,2:]=0
        return x,y,c
    model,record=b.train_model(mask(training),mask(validation),seed,w)
    series=[]
    for g in gauges:
        x=g.x[g.test].copy()
        if not stores:
            x[:,:,2:]=0
        with torch.no_grad():
            series.extend((model(torch.as_tensor(x,dtype=torch.float32)).numpy()*g.normalizer).tolist())
    name=label(stores,w)
    print(name,seed,record['epoch'],record['validation_loss'],flush=True)
    return name,record,series

def run(data,output,jobs,threads):
    out=output
    out.mkdir(exist_ok=True,parents=True)
    configs=[(stores,w,s) for s in b.SEEDS for stores,w in CONFIGS]
    with ProcessPoolExecutor(jobs,initializer=setup,initargs=(data,threads)) as pool:
        runs=list(pool.map(fit,configs))
    losses={label(*k):float(np.mean([r['validation_loss'] for n,r,_ in runs if n==label(*k)])) for k in CONFIGS}
    winner=min((label(True,w) for w in GRID),key=losses.get)
    info=dict(python=platform.python_version(),numpy=np.__version__,torch=torch.__version__,
              threads=threads,selection='minimum mean best validation Smooth L1 across three seeds, storage grid only',
              validation=losses,selected=winner,fits=[dict(config=n,**r) for n,r,_ in runs])
    (out/'fits.json').write_text(json.dumps(info,indent=2))
    # Retain every member so results can be rescored without retraining.
    gs=b.load_data(data)
    keys=[(g.id,d) for g in gs for d in g.dates[g.test]]
    with (out/'members.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['gauge_id','date']+[n+'__'+str(r['seed']) for n,r,_ in runs])
        for k,values in zip(keys,zip(*(v for _,_,v in runs),strict=True),strict=True):
            writer.writerow([*k,*values])
    print('Validation choice',winner,flush=True)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('data',type=Path)
    arg.add_argument('--output',type=Path,default=Path('results/experiments'))
    arg.add_argument('--jobs',type=int,default=3)
    arg.add_argument('--threads',type=int,default=3)
    run(**vars(arg.parse_args()))
