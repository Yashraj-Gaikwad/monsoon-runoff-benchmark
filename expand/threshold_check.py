"""Post-hoc scoring sensitivity only. Run data.py first. No refitting."""
from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
# CWC April 2025 SOP, PDF p.16. Only these five danger levels change.
printed=dict(Allahabad=84.73,Mirzapur=77.72,Varanasi=71.26,Ghazipur=63.10,Ballia=57.62)
stations=[r for r in csv.DictReader((root/'coverage.csv').open()) if r['included']=='True']
ds=np.load(root/'input.npz')
test=ds['split']==2
s=ds['site'][test]
t=ds['time'][test]+6
obs=ds['obs']
with (root/'threshold_check.csv').open('w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['threshold','model','starts','hits','false_hours'])
 for kind in ['danger','warning','five_printed_danger_values']:
  cuts=np.array([float(r[kind]) if kind!='five_printed_danger_values' else printed.get(r['target'],float(r['danger'])) for r in stations])[s]
  high=obs[s,t]>=cuts
  prior=obs[s[:,None],t[:,None]-np.arange(1,25)]
  fresh=high&((t%2928)>=24)&(prior<cuts[:,None]).all(axis=1)
  for model in ['last','ridge5','tree','gru5','lstm5','ct5','gru3']:
   predicted=obs[s,t-6]+np.load(root/(model+'.npy'))[:,2]>=cuts
   writer.writerow([kind,model,fresh.sum(),(fresh&predicted).sum(),(~high&predicted).sum()])
