"""Verify the CAMP poster against saved forecasts. No fitting or downloads."""
import csv
from pathlib import Path
from statistics import mean

with (Path(__file__).parent/'results'/'held-out-predictions.csv').open() as f:
    rows = list(csv.DictReader(f))
def v(row, name):
    return float(row[name+'_mm_day'])
def mae(sample, model):
    return mean(abs(v(r,model)-v(r,'observed')) for r in sample)
def gain(sample):
    return len(sample)*(mae(sample,'gru')-mae(sample,'penalty'))
events = [r for r in rows if r['event_id']]
highs = [r for r in rows if v(r,'observed') >= v(r,'threshold')]
assert (len(rows),len(events),len(highs)) == (1913,148,35)
assert [(r['gauge_id'],r['date']) for r in highs if not r['event_id']] == [('15007','2017-09-06')]
positive = [r for r in events if min(v(r,'observed'),v(r,'persistence')) > 0]
assert len(positive)==126
assert [round(mae(positive,m),2) for m in ('gru','penalty')] == [7.58,8.26]
aug = [r for r in events if r['event_id']=='15008_2018-08-06']
zeros = [r for r in aug if v(r,'observed')==0]
assert len(zeros)==3 and round(100*gain(zeros)/gain(aug))==74
dry = [r for r in rows if v(r,'storage_proxy_bound')==0]
assert len(dry)==75 and sum(v(r,'observed')>0 for r in dry)==72
print('Verified event counts, Bantwal zero contribution, filtered errors and dry proxy counts.')

