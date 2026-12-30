from pathlib import Path
import duckdb as db,numpy as np,csv
from datetime import datetime,timedelta
D=Path(__file__).resolve().parent
H=[1,3,6,12,24]
def build():
 con=db.connect()
 for k in ['hourly','stations']:con.execute(f"create view {k} as select * from '{(D/(k+'.parquet')).as_posix()}'")
 info={k:(n.strip().title() if n.isupper() else n.strip(),w,d) for k,n,w,d in con.sql('select station_code,name,warning_level,danger_level from stations').fetchall()}
 t=[datetime(y,6,1)+timedelta(hours=j) for y in range(2023,2027) for j in range(122*24)]
 ix={v:i for i,v in enumerate(t)}
 series={k:np.full((len(t),2),np.nan) for k in info}
 for k,f,date,v in con.sql('select station_code,datatype_code,datetime,min(value) from hourly group by all having min(value)=max(value)').fetchall():
  if f=='HHS' and date in ix and abs(v-info[k][1])<=25:series[k][ix[date],0]=v
  if f=='MPS' and date.minute==30 and date.hour%3==2 and 0<=v<=300:
   u=date+timedelta(minutes=30)
   if u in ix:series[k][ix[u],1]=v
 times=np.array(t,dtype='datetime64[h]')
 out=[];log=[];obs=[]
 for row in csv.DictReader((D/'pairs.csv').open()):
  target,up=row['target'],row['upstream'];name,w,d=info[target]
  a,rain=series[target].T;b=series[up][:,0];rain=np.where(np.arange(len(t))%3==0,rain,0.)
  j=np.arange(12,len(t)-24)
  j=j[(times[j+24]-times[j-12])==np.timedelta64(36,'h')]
  hist=j[:,None]+np.arange(-11,1);future=j[:,None]+np.arange(1,25)
  X=np.stack([a[hist]-w,a[hist]-a[hist-1],np.log1p(rain[hist]),b[hist]-info[up][1],b[hist]-b[hist-1]],-1)
  valid=np.isfinite(X).all((1,2))&np.isfinite(a[future]).all(1)
  cutoff=np.datetime64('2024-09-01')
  masks=[valid&(times[j+24]<cutoff),valid&(times[j]>=cutoff)&(times[j]<np.datetime64('2025-01-01')),valid&(times[j]>=np.datetime64('2025-01-01'))]
  counts=[int(m.sum()) for m in masks]
  ok=all(x>=l for x,l in zip(counts,[1000,200,1000]))
  log.append([row['river'],target,name,up,info[up][0],w,d,*counts,ok])
  print(name,counts,ok,flush=True)
  if not ok:continue
  obs.append(a)
  for k,mask in enumerate(masks):
   pos=j[mask]
   out.append((X[mask],a[pos[:,None]+H]-a[pos,None],a[pos],pos,np.full(len(pos),len(obs)-1),np.full(len(pos),k)))
 with (D/'coverage.csv').open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow('river code target upstream_code upstream warning danger train validation test included'.split());writer.writerows(log)
 np.savez(D/'input.npz',**dict(zip(['X','y','base','time','site','split'],[np.concatenate(t) for t in zip(*out)])),obs=obs,dates=times)
if __name__=='__main__':build()
