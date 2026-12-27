"""Offline consistency check. Does not reconstruct prices."""
import csv
from collections import Counter

def load(name):
    with open(name, newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))

rows = load('flow.csv')
masks = load('masks.csv')
counts = Counter()
for m in masks:
    flags = [int(m[k]) for k in ('0','2','3','4','5','6')]
    if flags[0] != 1 or not set(flags) <= {0,1} or flags != sorted(flags, reverse=True):
        raise ValueError('Broken nesting')
    for band, flag in zip((0,1,1.5,2,2.5,3), flags):
        counts[m['feed'], m['lag'], band] += flag
keys = set()
for r in rows:
    key = r['feed'], r['lag'], float(r['band'])
    keys.add((*key, r['window']))
    if r['window'] in ('All','Duka','Recon') and counts[key] != int(r['n']):
        raise ValueError(key)
    if int(r['missing']) and (r['normal'] or r['stress']):
        raise ValueError('Unresolved fill priced')
if len(keys) != 96 or len(rows) != len(keys):
    raise ValueError('Incomplete comparison grid')
print(len(rows), 'comparisons;', len(masks), 'slots;', sum(r['passes']=='True' for r in rows), 'local passes')
