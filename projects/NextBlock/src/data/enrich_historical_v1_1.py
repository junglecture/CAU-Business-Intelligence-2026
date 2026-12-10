#!/usr/bin/env python3
"""Add district display metadata from audited original data to historical v1.
Does not modify numeric values, eligibility, labels, or the original v1 file.
Usage:
 python enrich_historical_v1_1.py historical_cafe_dataset_v1.csv district_names_by_quarter.csv historical_cafe_dataset_v1_1.csv
"""
import sys
from pathlib import Path
import pandas as pd

if len(sys.argv)!=4:
    raise SystemExit('Usage: python enrich_historical_v1_1.py historical_v1.csv district_names_by_quarter.csv output.csv')
h=pd.read_csv(sys.argv[1],dtype={'area':'string','quarter':'string','industry':'string'})
n=pd.read_csv(sys.argv[2],dtype={'area':'string','quarter':'string'})
assert not n.duplicated(['area','quarter']).any()
assert not h.duplicated(['area','quarter']).any()
o=h.merge(n,on=['area','quarter'],how='left',validate='one_to_one')
assert len(o)==len(h)
assert o[['area_name','area_type']].notna().all().all()
assert ((o.sales/o.stores-o.per_store_sales).abs()<1e-6).all()
o=o[['area','area_name','area_type','quarter','industry','sales','stores','per_store_sales']]
o.to_csv(sys.argv[3],index=False,encoding='utf-8-sig')
print('rows',len(o),'cols',o.columns.tolist())
