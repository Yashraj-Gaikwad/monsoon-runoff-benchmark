from score import *
import duckdb,hashlib
from datetime import timedelta
M=list(csv.DictReader((D/'metrics.csv').open()))
coverage=list(csv.DictReader((D/'quality_coverage.csv').open()))
flags=np.load(D/'flagged.npy')
def at(k,s='ALL',l='danger',h=6):
 return next(r for r in M if (r['site'],r['model'],r['level'],r['lead'])==(s,k,l,str(h)))
dn=dates[issue+6];yr=dn.astype('datetime64[Y]').astype(int)+1970
river=np.array([r['river'] for r in sites])[site]
assert (dates[issue[ds['time'][te]>=0]]>=np.datetime64('2025-06-01')).all()
assert dates[ds['time'][ds['split']==0]+24].max()<np.datetime64('2024-09-01')
assert dates[ds['time'][ds['split']==1]].min()>=np.datetime64('2024-09-01')
assert np.isfinite(ds['X']).all()
g=duckdb.connect()
g.execute(f"create view hourly as select * from '{(D/'hourly.parquet').as_posix()}'")
rows=g.execute("select station_code,datetime,min(value) from hourly where datatype_code='HHS' and year(datetime)>=2025 group by all having min(value)=max(value)").fetchall()
raw={(k,t):v for k,t,v in rows}
results=[];checks=[]
forecasts={k:base+np.load(D/(k+'.npy'))[:,2] for k in names}
o=np.array([raw[sites[i]['code'],t] for i,t in zip(site,dn.astype('datetime64[s]').astype(object))])
assert np.allclose(o,actual[:,2])
for typ in ['warning','danger']:
 th=np.array([float(t[typ]) for t in sites])[site]
 high=o>=th
 fresh=np.zeros(len(site),bool)
 for j in np.where(high)[0]:
  t=dn[j].astype('datetime64[s]').astype(object)
  fresh[j]=all(raw.get((sites[site[j]]['code'],t-timedelta(hours=i)),9999)<th[j] for i in range(1,25))
 assert fresh.sum()==sum(int(r['covered24']) for r in coverage if r['threshold']==typ)
 masks={'all':np.ones(len(o),bool),'no_jumps':~flags,'new_targets':~np.isin(site,[i for i,r in enumerate(sites) if r['target'].lower() in ['neamatighat','bantwal']])}
 for r in sorted(set(river)):masks[r]=river==r
 for y in [2025,2026]:masks[str(y)]=yr==y
 for k,p in forecasts.items():
  full=at(k,l=typ);al=p>=th
  for key,calc in [('caught24',np.sum(fresh&al)),('false_hours',np.sum(al&~high)),('hits',sum(al&high)),('missed',sum(~al&high))]:assert int(full[key])==calc
  assert abs(float(full['mae_cm'])-100*np.abs(o-p).mean())<1e-8
  for group,m in masks.items():
   results.append(dict(threshold=typ,group=group,model=k,n=m.sum(),mae_cm=round(100*np.abs(o[m]-p[m]).mean(),5),fresh=sum(fresh&m),caught=sum(al&fresh&m),false_high=sum(al&~high&m)))
for x,y in [('gru5','gru3'),('ridge5','ridge3'),('gru5','last'),('lstm5','gru5')]:
 wins=sum(float(at(x,t['target'])['mae_cm'])<float(at(y,t['target'])['mae_cm']) for t in sites)
 print(x,y,wins)
write('sensitivity.csv',results)
for r in results:
 if r['threshold']=='danger' and r['model'] in ['gru3','gru5','lstm5','ridge5'] and (r['group'] in ['no_jumps','new_targets'] or r['model']=='gru5'):print(*r.values())
print('Verified raw records against 6-hour scores.')

