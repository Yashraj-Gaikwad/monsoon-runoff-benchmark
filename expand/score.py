from pathlib import Path
import numpy as np,csv
D=Path(__file__).resolve().parent
sites=[r for r in csv.DictReader((D/'coverage.csv').open()) if r['included']=='True']
H=[1,3,6,12,24]
ds=np.load(D/'input.npz');te=ds['split']==2
site,issue,base,Y=[ds[k][te] for k in ['site','time','base','y']]
obs=ds['obs'];dates=ds['dates'];actual=base[:,None]+Y
assert np.allclose(actual,obs[site[:,None],issue[:,None]+H])
actual=obs[site[:,None],issue[:,None]+H]
names=['last','ridge2','ridge3','ridge5','tree','gru2','gru3','gru5','lstm5','ct5']
def ratio(a,b):return a/b if b else ''
def write(name,rows):
 with (D/name).open('w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def score():
 pred={k:base[:,None]+np.load(D/(k+'.npy')) for k in names}
 for k in ['gru5','lstm5','ct5']:
  for seed,v in zip([42,123,2026],np.load(D/(k+'_runs.npy'))):pred[k+'_'+str(seed)]=base[:,None]+v
 assert all(np.isfinite(v).all() and v.shape==actual.shape for v in pred.values())
 rows=[];coverage=[];starts=[];peak=[];blocks=[];extreme=[]
 for h,lead in enumerate(H):
  tm=issue+lead;out=actual[:,h];hour=dates[tm]
  for level in ['warning','danger']:
   cuts=np.array([float(r[level]) for r in sites])
   high=out>=cuts[site]
   prior=obs[site[:,None],tm[:,None]-np.arange(1,73)]
   prior[(tm%2928)[:,None]<np.arange(1,73)]=np.nan
   prev=prior[:,0]<cuts[site]
   first=high&prev
   fresh=high&(prior[:,:24]<cuts[site,None]).all(1)
   long=high&(prior<cuts[site,None]).all(1)
   for ii,r in enumerate(sites):
    if lead!=6:continue
    ob=obs[ii];u=np.flatnonzero((dates>=np.datetime64('2025-01-01'))&(ob>=cuts[ii]))
    window=ob[u[:,None]-np.arange(1,73)]
    window[(u%2928)[:,None]<np.arange(1,73)]=np.nan
    raw=(window[:,0]<cuts[ii]).sum();eligible=(window[:,:24]<cuts[ii]).all(1).sum()
    coverage.append(dict(site=r['target'],level=level,raw_starts=raw,scored_starts=first[site==ii].sum(),raw_fresh=eligible,scored_fresh=fresh[site==ii].sum()))
   for i in np.where(first)[0]:
    starts.append(dict(target=sites[site[i]]['target'],river=sites[site[i]]['river'],lead=lead,time=str(hour[i]),level=level,threshold=cuts[site[i]],measured=out[i],fresh24=int(fresh[i]),fresh72=int(long[i]),**{k:v[i,h] for k,v in pred.items()}))
   for k,z in pred.items():
    forecast=z[:,h];error=forecast-out;above=forecast>=cuts[site]
    for idx in [-1]+(list(range(len(sites))) if k in names else []):
     m=site==idx if idx>=0 else np.full(len(site),True)
     hit=int((m&above&high).sum());fp=int((m&above&~high).sum());fn=int((m&~above&high).sum())
     rows.append(dict(site=sites[idx]['target'] if idx>=0 else 'ALL',lead=lead,level=level,model=k,n=m.sum(),mae_cm=np.abs(error[m]).mean()*100,rmse_cm=np.sqrt((error[m]**2).mean())*100,bias_cm=error[m].mean()*100,hits=hit,false_hours=fp,missed=fn,precision=ratio(hit,hit+fp),recall=ratio(hit,hit+fn),csi=ratio(hit,hit+fn+fp),false_alarm_ratio=ratio(fp,hit+fp),crossings=int((m&first).sum()),caught=int((m&first&above).sum()),fresh24=int((m&fresh).sum()),caught24=int((m&fresh&above).sum()),fresh72=int((m&long).sum()),caught72=int((m&long&above).sum())))
  if lead==6:
   # Group matches by river and year to keep co-occurring gauge observations together.
   rivers=np.array([r['river'] for r in sites])[site];yrs=hour.astype('datetime64[Y]').astype(int)+1970
   for river in np.unique(rivers):
    for yr in [2025,2026]:
     mask=(rivers==river)&(yrs==yr)
     blocks.append(dict(river=river,year=yr,n=mask.sum(),**{k:np.abs(v[mask,h]-out[mask]).sum()*100 for k,v in pred.items() if k in names}))
   for idx,r in enumerate(sites):
    for yr in [2025,2026]:
     m=np.flatnonzero((site==idx)&(yrs==yr))
     if len(m):
      i=m[np.argmax(out[m])]
      peak.append(dict(site=r['target'],year=yr,peak_time=str(hour[i]),observed=out[i],**{k:v[i,h] for k,v in pred.items() if k in names}))
   for i in np.argsort(abs(out-base))[-25:]:
    extreme.append(dict(site=sites[site[i]]['target'],date=str(hour[i]),start=base[i],end=out[i]))
 write('metrics.csv',rows);write('crossings.csv',starts);write('crossing_coverage.csv',coverage);write('six_hour_peaks.csv',peak);write('largest_changes.csv',extreme)
 b=np.random.default_rng(2027).integers(0,len(blocks),(10000,len(blocks)))
 samples=lambda k:np.array([r[k] for r in blocks])[b].sum(1)
 diffs=[]
 for a,c in [('gru5','gru3'),('ridge5','ridge3'),('gru5','last'),('ct5','last'),('tree','last'),('lstm5','last'),('ridge5','last')]:
  dist=(samples(a)-samples(c))/samples('n')
  diffs.append(dict(model=a,reference=c,low_cm=np.quantile(dist,.025),high_cm=np.quantile(dist,.975)))
 write('bootstrap.csv',diffs);write('block_sums.csv',blocks)
 for row in rows:
  if row['site']=='ALL' and row['lead']==6 and row['level']=='danger':print(row['model'],*[round(row[k],3) for k in ['mae_cm','precision','recall','false_hours','crossings','caught','fresh24','caught24','fresh72','caught72']])
 print(len(site),len(sites),len(blocks))
if __name__=='__main__':score()
