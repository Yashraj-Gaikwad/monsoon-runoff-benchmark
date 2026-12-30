from pathlib import Path
__file__=str(Path(__file__).resolve())
exec((Path(__file__).parent/'daily.py').read_text().split('b.RunoffGRU=Budget')[0])
with torch.no_grad():
 for seed in b.SEEDS:
  m=Budget();m.load_state_dict(torch.load(D/f'budget{seed}.pt',weights_only=True));m.eval()
  o=[];res=[]
  for g in gs:
   o.extend(b.predict(m,g)[g.test]);res.append(m.error)
  assert np.allclose(o,[float(r[str(seed)]) for r in csv.DictReader((D/'budget.csv').open())])
  print(seed,max(res));assert max(res)<0.001
