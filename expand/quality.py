"""Post-hoc sensitivity. Flag, do not edit, jumps >1 m/h in model input and target path.
Secondary independent cross-check of all fresh crossing masks using calendar dates.
"""
from score import *
import duckdb
def quality():
 db=duckdb.connect()
 db.execute(f"create view h as select * from '{(D/'hourly.parquet').as_posix()}'")
 series={}
 for code,dt,v in db.execute("select station_code,datetime,min(value) from h where datatype_code='HHS' group by all having min(value)=max(value)").fetchall():
  if dt.minute==0:series.setdefault(code,{})[np.datetime64(dt,'h')]=v
 flags=np.zeros(len(issue),bool);z=[];jumps=[];counts=[];cluster=[]
 for i,r in enumerate(sites):
  sel=site==i;idx=issue[sel];target=series[r['code']];up=series[r['upstream_code']]
  x=np.array([target.get(t,np.nan) for t in dates]);u=np.array([up.get(t,np.nan) for t in dates])
  assert np.all(np.diff(dates[idx[:,None]+np.arange(-12,25)],axis=1)==np.timedelta64(1,'h'))
  assert np.all(x[idx]==base[sel]) and np.all(x[idx[:,None]+H]==actual[sel])
  hist=np.arange(-11,1)
  assert np.allclose(ds['X'][te][sel,:,3],u[idx[:,None]+hist]-float(db.execute(f"select warning_level from '{(D/'stations.parquet').as_posix()}' where station_code=?",[r['upstream_code']]).fetchone()[0]))
  path=x[idx[:,None]+np.arange(-12,25)];u_hist=u[idx[:,None]+np.arange(-12,1)]
  flags[sel]=(abs(np.diff(path,axis=1)).max(1)>1)|(abs(np.diff(u_hist,axis=1)).max(1)>1)
  jump=np.flatnonzero((abs(np.diff(x))>1)&(np.diff(dates)==np.timedelta64(1,'h'))&(dates[1:]>=np.datetime64('2025-01-01')))
  for j in jump:jumps.append(dict(site=r['target'],date=str(dates[j+1]),before=x[j],after=x[j+1]))
  for typ in ['warning','danger']:
   cut=float(r[typ]);raw=[]
   for t,v in target.items():
    if t<np.datetime64('2025-01-01') or v<cut:continue
    if target.get(t-np.timedelta64(1,'h'),np.inf)<cut:
     gap=next((n-1 for n in range(1,73) if not target.get(t-np.timedelta64(n,'h'),np.inf)<cut),72)
     raw.append((t,gap))
   scorable=set(dates[idx+6]);fresh=[t for t,g in raw if g>=24 and t in scorable]
   for t in fresh:cluster.append([r['river'],typ,t,r['target']])
   counts.append(dict(site=r['target'],river=r['river'],threshold=typ,starts=len(raw),covered=sum(t in scorable for t,g in raw),fresh24=sum(g>=24 for t,g in raw),covered24=len(fresh),covered72=sum(g>=72 and t in scorable for t,g in raw),quality_excluded=flags[sel].sum()))
 print('excluded windows',flags.sum())
 write('quality_coverage.csv',counts);write('jumps.csv',jumps)
 groups=[]
 for river,typ in sorted(set((a,b) for a,b,t,n in cluster)):
  prev=None
  for t,n in sorted((t,n) for a,b,t,n in cluster if (a,b)==(river,typ)):
   if prev is None or t-prev>np.timedelta64(72,'h'):
    groups.append(dict(river=river,threshold=typ,first=str(t),last=str(t),stations=n,count=1))
   else:
    g=groups[-1];g['count']+=1;g['last']=str(t);g['stations']+='; '+n
   prev=t
 write('clusters.csv',groups)
 np.save(D/'flagged.npy',flags)
 for typ in ['warning','danger']:
  rows=[r for r in counts if r['threshold']==typ]
  print(typ,*[sum(r[k] for r in rows) for k in ['starts','covered','fresh24','covered24','covered72']],len([r for r in groups if r['threshold']==typ]))
if __name__=='__main__':quality()
