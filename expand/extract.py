import duckdb,csv
from pathlib import Path
D=Path(__file__).resolve().parent
chains=["Ganga|012-MGD2LKN 003-MGD3VNS 005-MGD3VNS 006-MGD3VNS 007-MGD3VNS 001-MGD5PTN 008-MGD3VNS 002-MGD5PTN 003-MGD5PTN 004-MGD5PTN 006-MGD5PTN 007-MGD5PTN 008-MGD5PTN","Brahmaputra|010-UBDDIB 019-UBDDIB 031-UBDDIB 001-MBDGHY 002-MBDGHY 005-LBDJPG","Godavari|025-UGDHYD 014-LGDHYD 017-LGDHYD 024-LGDHYD","Netravathi|037_CDBNG 027-CDBNG"]
db=duckdb.connect()
ids=[k.replace('_',' ') for chain in chains for k in chain.split('|')[1].split()]
for file in ['stations','hourly']:
 path=(D.parent/'camp_extension'/(file+'.parquet')).as_posix()
 sql=f"select * from '{path}' where station_code in {tuple(ids)}"
 if file=='hourly':sql+=" and datatype_code in ('HHS','MPS') and year(datetime) between 2023 and 2026 and month(datetime) between 6 and 9"
 db.sql(sql).write_parquet(str(D/(file+'.parquet')))
db.sql(f"create view h as select * from '{(D/'hourly.parquet').as_posix()}'")
db.sql(f"create view s as select * from '{(D/'stations.parquet').as_posix()}'")
for r in db.sql("""select name,warning_level, count(*) filter(datatype_code='HHS'),count(*) filter(datatype_code='MPS'),round(median(value) filter(datatype_code='HHS'),2),min(value) filter(datatype_code='HHS'),max(value) filter(datatype_code='HHS'),mode(minute(datetime)) filter(datatype_code='MPS') from s join h using(station_code) group by all""").fetchall():print(*r)
with (D/'pairs.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['river','target','upstream'])
 for chain in chains:
  river,ls=chain.split('|');ls=ls.split()
  for up,target in zip(ls,ls[1:]):w.writerow([river,target,up.replace('_',' ')])
