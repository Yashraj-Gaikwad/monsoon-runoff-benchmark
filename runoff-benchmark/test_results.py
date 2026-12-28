"""Offline regression checks using only the Python standard library."""
import csv,json,unittest
from statistics import mean
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parent/'results'
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def load(path):return json.loads(path.read_text())

class TestBenchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=read(R/'held-out-predictions.csv')
        cls.d=load(R/'diagnostics.json')
        cls.e=defaultdict(list)
        for row in cls.r:
            if row['event_id']:cls.e[row['event_id']].append(row)

    def test_coverage(self):
        self.assertEqual(len({(r['gauge_id'],r['date']) for r in self.r}),len(self.r))
        self.assertEqual((len(self.r),len(self.e),sum(map(len,self.e.values()))),(1913,18,148))
        self.assertEqual(max(self.e,key=lambda k:max(float(a['observed_mm_day'])/float(a['threshold_mm_day']) for a in self.e[k])),'15007_2015-06-25')
        windows=read(R/'experiments/event_eligibility.csv')
        self.assertEqual(len(windows),25)
        self.assertEqual(set(self.e),{a['gauge_id']+'_'+a['start'] for a in windows if int(a['retained'])})

    def test_scores(self):
        for key in ['persistence','gru','penalty']:
            def err(a):return abs(float(a['observed_mm_day'])-float(a[key+'_mm_day']))
            m=self.d['original'][key]
            self.assertAlmostEqual(m['all_mae'],mean(map(err,self.r)))
            self.assertAlmostEqual(m['event_mae'],mean(err(a) for a in self.r if a['event_id']))
            self.assertAlmostEqual(m['peak_day_mae'],mean(err(max(w,key=lambda a:float(a['observed_mm_day']))) for w in self.e.values()))
            for w in self.e.values():
                onset=next(a for a in w if float(a['observed_mm_day'])>=float(a['threshold_mm_day']))
                self.assertLess(float(onset[key+'_mm_day']),float(onset['threshold_mm_day']))
        self.assertEqual(sum(float(a['observed_mm_day'])>float(a['storage_proxy_bound_mm_day']) for a in self.r),438)

    def test_seeds_and_selection(self):
        fits=load(R/'experiments/fits.json')
        self.assertEqual(len(fits['fits']),27)
        self.assertEqual(min((k for k in fits['validation'] if k.startswith('stores_')),key=fits['validation'].get),fits['selected'])
        members=read(R/'experiments/members.csv')
        averaged=read(R/'experiments/predictions.csv')
        for k in fits['validation']:
            f=[a for a in fits['fits'] if a['config']==k]
            self.assertEqual(sorted(a['seed'] for a in f),[42,123,2026])
            self.assertAlmostEqual(mean(a['validation_loss'] for a in f),fits['validation'][k])
            for a,z,r in zip(members,averaged,self.r,strict=True):
                self.assertEqual((r['date'],r['gauge_id']),(a['date'],a['gauge_id']))
                self.assertAlmostEqual(mean(float(a[k+'__'+str(seed)]) for seed in [42,123,2026]),float(z[k]),delta=0.0001)
            self.assertAlmostEqual(mean(abs(float(a[k])-float(r['observed_mm_day'])) for a,r in zip(averaged,self.r) if r['event_id']),self.d['experiments'][k]['event_mae'])

    def test_auxiliary(self):
        self.assertEqual(len(read(R/'experiments/sensitivity.csv')),1913)
        self.assertEqual(len(list((R/'experiments').glob('*.pt'))),12)
        ret=read(R/'experiments/retention.csv')
        self.assertEqual([sum(int(a['observed_above']) for a in ret if float(a['fast'])==k) for k in [.35,.45,.55]],[525,438,352])

if __name__=='__main__':unittest.main()
