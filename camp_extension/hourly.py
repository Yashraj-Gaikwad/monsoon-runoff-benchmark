"""Fixed exploratory protocol before training. Check archive dates, station coverage and ranges first.
June-Sept. 2023 to Aug 2024 train, Sep 2024 validation, 2025-26 held out.
Separate stations. Direct 1 and 6 hour changes. Primary MAE vs persistence and ridge.
12 hourly steps of stage at both gauges and newly reported rain since last step.
Only on-hour readings; rain increments reported at half-past are assigned to the next hour.
Complete local histories; target change scored only on valid records.
Warning and danger use fixed archive levels; onset = below one hour earlier and >= at target.
No model selection by test. This models stage, not a water balance.
"""
from pathlib import Path
import csv,duckdb,torch,numpy as np,json
from torch import nn
from datetime import timedelta
D=Path(__file__).resolve().parent
torch.set_num_threads(2)
db=duckdb.connect()
db.execute('set threads=3')
db.execute("create view h as select * from read_parquet('"+(D/'hourly.parquet').as_posix()+"')")
db.execute("create view st as select * from read_parquet('"+(D/'stations.parquet').as_posix()+"')")
step=timedelta(hours=1)
def series(code,kind,lo,hi):
 rows=db.execute("select datetime,avg(value) from h where station_code=? and datatype_code=? and month(datetime) between 6 and 9 and year(datetime) between 2023 and 2026 group by datetime having min(value)=max(value) order by datetime",[code,kind]).fetchall()
 return {t:v for t,v in rows if lo<=v<=hi}
class Forecast(nn.Module):
 def __init__(self):
  super().__init__();self.gru=nn.GRU(3,16,batch_first=True);self.head=nn.Linear(16,1)
 def forward(self,x):return self.head(self.gru(x)[0][:,-1]).flatten()
fits=[]
def run(name,code,up,limits,ulimits):
 warn,danger=db.execute('select warning_level,danger_level from st where station_code=?',[code]).fetchone()
 level=series(code,'HHS',*limits);upstream=series(up,'HHS',*ulimits);rain=series(code,'MPS',0,300)
 for lead in [1,6]:
  X=[];meta=[]
  for t,obs in level.items():
   issue=t-lead*step
   try:
    times=[issue-j*step for j in range(11,-1,-1)]
    x=[[level[u],upstream[u],rain[u-step/2] if u.hour%3==0 else 0.] for u in times]
    if any(t-j*step not in level for j in range(lead)):continue
   except KeyError:continue
   X.append(x);meta.append((t,level[issue],obs,level[t-step],max(level[t-j*step] for j in range(lead))))
  X=np.array(X);Y=np.array([o-b for t,b,o,_,_ in meta])
  tr=np.array([t.year<2024 or (t.year==2024 and t.month<9) for t,*_ in meta])
  va=np.array([t.year==2024 and t.month==9 for t,*_ in meta]);te=~(tr|va)
  print(name,lead,tr.sum(),va.sum(),te.sum(),flush=True)
  assert min(tr.sum(),va.sum(),te.sum())>100
  X=(X-X[tr].mean((0,1)))/X[tr].std((0,1));scale=Y[tr].std()
  flat=np.c_[np.ones(len(X)),X.reshape(len(X),-1)]
  ridge=flat@np.linalg.solve(flat[tr].T@flat[tr]+np.eye(flat.shape[1]),flat[tr].T@Y[tr])
  x=torch.tensor(X,dtype=torch.float32);y=torch.tensor(Y/scale,dtype=torch.float32)
  preds=[]
  for seed in [42,123,2026]:
   torch.manual_seed(seed);m=Forecast();opt=torch.optim.AdamW(m.parameters(),lr=.004)
   best=float('inf')
   for epoch in range(24):
    for ix in torch.randperm(int(tr.sum())).split(128):
     loss=nn.functional.smooth_l1_loss(m(x[ix]),y[ix])
     opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():
     score=(m(x[va])-y[va]).abs().mean().item()
     if score<best:
      best=score;state={k:v.clone() for k,v in m.state_dict().items()};ep=epoch+1
   m.load_state_dict(state)
   with torch.no_grad():preds.append(m(x[te]).numpy()*scale)
   fits.append([name,lead,seed,ep,best*scale,int(tr.sum()),int(va.sum()),int(te.sum())])
  with (D/f'{name}_{lead}h.csv').open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['date_ist','issue','observed','previous','max_since_issue','persistence','ridge','gru','warning','danger','seed42','seed123','seed2026'])
   for i,d,r in zip(np.where(te)[0],np.array(preds).T,ridge[te]):
    t,b,o,v,peak=meta[i];w.writerow([t,b,o,v,peak,b,b+r,b+d.mean(),warn,danger,*(b+d)])
  (D/'hourly_fits.json').write_text(json.dumps(fits))
run('Neamatighat','019-UBDDIB','010-UBDDIB',(70,100),(90,120))
run('Bantwal','027-CDBNG','037 CDBNG',(0,20),(70,100))
