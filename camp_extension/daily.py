"""Exploratory test fixed before fitting. Original splits, events, training parameters and three seeds.
Primary: observed peak-date MAE, secondary event MAE, first hits and false highs.
Two learned stores, no target-day rain, 14-day rolling reset with estimated initial state.
Conservation only within model window, no claim of basin closure or full MC-LSTM.
"""
import sys,csv,json
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'runoff-benchmark'))
import benchmark as b
import torch,numpy as np
from torch import nn
torch.set_num_threads(2)
class Budget(nn.Module):
 def __init__(self):
  super().__init__()
  self.net=nn.Sequential(nn.Linear(4,20),nn.Tanh(),nn.Linear(20,9))
 def forward(self,x):
  # replace final two storage channels? retain original proxy as auxiliary input
  h=self.net(x[:,:,:4])
  rain=x[:,:,0:1]*20
  init=x[:,0,2:4]*20
  # Initial state is end of first day. Add rain for remaining observed days only.
  split=h[:,:,0:2].softmax(-1)
  # shares of each pool released as historic flow, other sinks or retained storage
  gate=h[:,:,2:8].reshape(len(x),14,2,3).softmax(-1)
  state=init
  spent=torch.zeros_like(state)
  for j in range(1,14):
   avail=state+rain[:,j]*split[:,j]
   spent=spent+avail*gate[:,j,:,:2].sum(-1)
   state=avail*gate[:,j,:,2]
  # no unknown future rain input, forecast releases part of remaining mass
  release=state*torch.sigmoid(h[:,-1,8:9])
  if not self.training:
   self.error=((init.sum(-1)+rain[:,1:,0].sum(-1))-spent.sum(-1)-release.sum(-1)-(state-release).sum(-1)).abs().max().item()
  return release.sum(-1)/x[:,0,4]
gs=b.load_data(R/'camels-input')
for g in gs:g.x=np.concatenate([g.x,np.full((*g.x.shape[:2],1),g.normalizer)],axis=2)
b.RunoffGRU=Budget
tr,va=[b.group(gs,k) for k in ['train','validation']]
print(len(tr[0]),len(va[0]),flush=True)
pred=[];fits=[]
for seed in b.SEEDS:
 m,fit=b.train_model(tr,va,seed,0)
 pred.append(np.concatenate([b.predict(m,g)[g.test] for g in gs]))
 fits.append(fit);print(fit,flush=True)
 torch.save(m.state_dict(),D/f'budget{seed}.pt')
with (R/'runoff-benchmark/results/held-out-predictions.csv').open() as f:rows=list(csv.DictReader(f))
assert [(r['gauge_id'],r['date']) for r in rows]==[(g.id,str(day)) for g in gs for day in g.dates[g.test]]
with (D/'budget.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['gauge','date',*b.SEEDS,'mean'])
 for r,v in zip(rows,np.array(pred).T):w.writerow([r['gauge_id'],r['date'],*v,v.mean()])
(D/'fits.json').write_text(json.dumps(fits))
print('last test balance residual',m.error)
