from pathlib import Path
import csv,json
import numpy as np
from datetime import datetime,timedelta
D=Path(__file__).resolve().parent
def read(f):
 with f.open() as stream:return list(csv.DictReader(stream))
a=read(D.parent/'runoff-benchmark/results/held-out-predictions.csv');b=read(D/'budget.csv')
assert [(r['date'],r['gauge_id']) for r in a]==[(r['date'],r['gauge']) for r in b]
def col(k,rows=a):return np.array([float(r[k]) for r in rows])
o,t,u=[col(k+'_mm_day') for k in ['observed','threshold','storage_proxy_bound']]
ids=np.array([r['event_id'] for r in a]);e=[np.where(ids==k)[0] for k in dict.fromkeys(ids) if k]
ix=np.concatenate(e);h=o>=t;peaks=[i[o[i].argmax()] for i in e];first=[i[h[i]][0] for i in e]
daily={}
for k in ['persistence','gru','penalty','mean','42','123','2026']:
 m=col(k,b) if k in b[0] else col(k+'_mm_day');err=abs(m-o)
 daily[k]=[float(err.mean()),float(err[ix].mean()),float(err[peaks].mean()),int(sum((m>=t)&h)),int(sum((m>=t)&~h)),int(sum(m[first]>=t[first])),int(sum(m>u))]
 print(k,np.round(daily[k],3))
hourly=[]
for f in sorted(D.glob('*_*h.csv')):
 rows=read(f);o=col('observed',rows);before=col('previous',rows);issue=col('issue',rows)
 days=np.array([datetime.fromisoformat(r['date_ist']) for r in rows])
 assert np.all(days[1:]>days[:-1])
 for k in ['persistence','ridge','gru']:
  m=col(k,rows);er=abs(m-o)
  for sev in ['warning','danger']:
   th=col(sev,rows)[0];h=o>=th;pred=m>=th;first=h&(before<th)
   # First crossing after a below-threshold issue with no intervening high
   hist={d:v for d,v in zip(days,o)}
   lead=int(f.stem.split('_')[1][:-1])
   clean=np.array([all(hist.get(d-timedelta(hours=i),np.inf)<th for i in range(1,lead)) for d in days])
   new=first&(issue<th)&clean
   stat=[f.stem,k,len(rows),float(er.mean()),sev,float(th),int(h.sum()),int(sum(h&pred)),int(sum(~h&pred)),int(sum(h&~pred)),int(first.sum()),int(sum(first&pred)),int(new.sum()),int(sum(new&pred))]
   hourly.append(stat);print(*stat[:3],round(stat[3],4),*stat[4:])
with (D/'scores.json').open('w') as out:json.dump(dict(daily_columns='all_mae event_mae peak_date_mae hits false_highs first_hits above_proxy',daily=daily,hourly_columns='station_lead model count mae_m level threshold_m observed_high hits false_highs misses onsets onset_hits clean_onsets clean_hits',hourly=hourly),out,indent=2)

