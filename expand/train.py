from pathlib import Path
import numpy as np, sys, json
D=Path(__file__).resolve().parent
ds=np.load(D/'input.npz'); split=ds['split']
tr,va,te=[split==k for k in range(3)]
raw=ds['X'];y=ds['y']
scale=y[tr].std(axis=0)
x=((raw-raw[tr].mean((0,1)))/raw[tr].std((0,1))).astype('float32')
def mask(n):
 a=x.copy();a[:,:,n:]=0;return a
def simple():
 import xgboost as xgb
 np.save(D/'last.npy',np.zeros_like(y[te]))
 for n in [2,3,5]:
  a=mask(n).reshape(len(x),-1).astype(float);a=np.c_[a,np.ones(len(a))]
  b=np.linalg.solve(a[tr].T@a[tr]+np.eye(a.shape[1]),a[tr].T@y[tr])
  np.save(D/f'ridge{n}.npy',a[te]@b)
 pred=[]
 for k in range(5):
  m=xgb.train(dict(max_depth=4,eta=.07,nthread=3,seed=42,tree_method='hist',objective='reg:squarederror'),xgb.DMatrix(a[tr],label=y[tr,k],nthread=3),num_boost_round=100)
  pred.append(m.inplace_predict(a[te]));print('tree',k,flush=True)
 np.save(D/'tree.npy',np.stack(pred,1))
if __name__=='__main__' and sys.argv[1]=='simple':simple();exit()
import torch
from torch import nn
torch.set_num_threads(2)
class CT(nn.Module):
 # Continuous diagonal stable dynamics, dx/dt = rate*(drive - x);
 # analytic one-hour update for piecewise constant nonlinear input. Zero initial state.
 def __init__(self):
  super().__init__();self.drive=nn.Sequential(nn.Linear(5,24),nn.Tanh());self.lograte=nn.Parameter(torch.linspace(-3,1,24))
 def forward(self,x):
  r=torch.exp(-self.lograte.exp())
  p=torch.arange(11,-1,-1,device=x.device)[:,None]
  return (self.drive(x)*((1-r)*r**p)).sum(1)
class Net(nn.Module):
 def __init__(self,kind):
  super().__init__();self.kind=kind
  self.body=CT() if kind=='ct' else (nn.GRU if kind=='gru' else nn.LSTM)(5,24,batch_first=True)
  self.head=nn.Linear(24,5)
 def forward(self,x):
  return self.head(self.body(x) if self.kind=='ct' else self.body(x)[0][:,-1])
def fit(kind,n):
 X=torch.from_numpy(mask(n));Y=torch.tensor(y/scale,dtype=torch.float32)
 xx,yy=X[tr],Y[tr];vx,vy=X[va],Y[va]
 preds=[];stats=[]
 for seed in (42,123,2026):
  torch.manual_seed(seed);model=Net(kind);opt=torch.optim.AdamW(model.parameters(),lr=.004);best=float('inf')
  for epoch in range(12):
   for i in torch.randperm(len(xx)).split(1024):
    l=nn.functional.smooth_l1_loss(model(xx[i]),yy[i],beta=.2)
    opt.zero_grad(set_to_none=True);l.backward();nn.utils.clip_grad_norm_(model.parameters(),2);opt.step()
   with torch.no_grad():
    loss=(model(vx)-vy).abs().mean().item()
    if loss<best:
     best=loss;ep=epoch+1;state={k:v.clone() for k,v in model.state_dict().items()}
  model.load_state_dict(state)
  with torch.no_grad():preds.append(torch.cat([model(batch) for batch in X[te].split(2048)]).numpy()*scale)
  stats.append([seed,ep,best]);print(kind,n,stats[-1],flush=True)
  torch.save(state,D/f'{kind}{n}_{seed}.pt')
 np.save(D/f'{kind}{n}.npy',np.mean(preds,axis=0));np.save(D/f'{kind}{n}_runs.npy',np.array(preds))
 (D/f'{kind}{n}.json').write_text(json.dumps(stats))
if __name__=='__main__':
 for arg in sys.argv[1:]:fit(arg[:-1],int(arg[-1]))
