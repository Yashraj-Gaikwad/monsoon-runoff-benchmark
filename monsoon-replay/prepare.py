import csv,json,shutil
from pathlib import Path
D=Path('dist')
R=Path('../runoff-benchmark/results')
D.mkdir(exist_ok=True)
assert 'replay.js' in Path('replay.html').read_text(encoding='utf8')
report=json.loads((R/'results.json').read_text())
events={}
with (R/'held-out-predictions.csv').open() as f:
 reader=csv.DictReader(f)
 for r in reader:
  if r['event_id']:
   events.setdefault(r['event_id'],[]).append([r['date']]+[float(r[k+'_mm_day']) if r[k+'_mm_day'] else None for k in ['observed','persistence','gru','penalty','storage_proxy_bound']])
assert len(events)==18 and sum(map(len,events.values()))==148
Path('study.js').write_text('const study='+json.dumps(dict(diagnostics=json.loads((R/"diagnostics.json").read_text()),events=events,gauges=report['gauges'],metrics=report['metrics']),allow_nan=False))
for name in ['index.html','replay.html','study.js','explorer.js','style.css','event.js','replay.js','karnaprayag-2023-08-13.csv']: shutil.copyfile(name,D/name)
for name in ['held-out-predictions.csv','results.json']: shutil.copyfile(R/name,D/name)

shutil.copyfile(R/'diagnostics.json',D/'diagnostics.json')
for name in ['fits.json','predictions.csv']:shutil.copyfile(R/'experiments'/name,D/name)
shutil.copyfile(Path('poster.pdf'),D/'poster.pdf')

# Extension files
for f in ['daily_results.csv', 'hourly_results.csv', 'budget.csv', 'CAMP-experiment-report.pdf', 'Neamatighat_1h.csv', 'Neamatighat_6h.csv', 'Bantwal_1h.csv', 'Bantwal_6h.csv']:shutil.copyfile(f,D/f)

for f in ['network.js','network.csv']:shutil.copyfile(f,D/f)

shutil.copyfile('threshold_check.csv',D/'threshold_check.csv')

shutil.copyfile('poster-A1.pdf',D/'poster-A1.pdf')
