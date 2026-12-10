#!/usr/bin/env python3
"""Postprocess the output of original audit_seoul_cafe_feasibility_fixed.py.
Inputs: seoul_label_audit_rows.csv, seoul_join_coverage.csv, seoul_input_audit.csv
Outputs: historical_cafe_dataset_v1.csv, modeling_label_audit_v1.csv, quality_report_v1.csv.
The original raw integration is intentionally NOT reimplemented here.
"""
import argparse
from pathlib import Path
import pandas as pd

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--audit-dir',required=True,type=Path)
    ap.add_argument('--out-dir',required=True,type=Path)
    a=ap.parse_args(); a.out_dir.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(a.audit_dir/'seoul_label_audit_rows.csv',dtype={'area':'string','quarter':'string'})
    cov=pd.read_csv(a.audit_dir/'seoul_join_coverage.csv')
    df['industry']='CS100010'
    df['sales']=pd.to_numeric(df.sales)
    df['stores']=pd.to_numeric(df.stores)
    df['per_store_sales']=pd.to_numeric(df.per_store_sales)
    df['eligible_yoy_feature_and_label']=df['eligible_yoy_feature_and_label'].astype(bool)
    hist=df[['area','quarter','industry','sales','stores','per_store_sales']].sort_values(['quarter','area']).reset_index(drop=True)
    audits=df[['area','quarter','industry','sales','stores','per_store_sales','per_store_sales_yoy_base_at_t','per_store_sales_t_plus_1','per_store_sales_t_minus_3','label_next_quarter_yoy_down','eligible_yoy_feature_and_label']].sort_values(['quarter','area']).reset_index(drop=True)
    hist.to_csv(a.out_dir/'historical_cafe_dataset_v1.csv',index=False,encoding='utf-8-sig')
    audits.to_csv(a.out_dir/'modeling_label_audit_v1.csv',index=False,encoding='utf-8-sig')
    checks={
      'rows_historical':len(hist),
      'rows_matched_before_filters':int(cov['both'].sum()),
      'rows_excluded_after_join':int(cov['both'].sum())-len(hist),
      'sales_only':int(cov['left_only'].sum()),
      'stores_only':int(cov['right_only'].sum()),
      'quarter_count':int(hist.quarter.nunique()),
      'district_count':int(hist.area.nunique()),
      'duplicate_area_quarter':int(hist.duplicated(['area','quarter']).sum()),
      'null_key_fields':int(hist[['area','quarter','industry']].isna().sum().sum()),
      'null_sales_or_stores':int(hist[['sales','stores']].isna().sum().sum()),
      'nonpositive_stores':int((hist.stores<=0).sum()),
      'negative_sales':int((hist.sales<0).sum()),
      'per_store_sales_mismatch_gt_1e_minus_6':int(((hist.sales/hist.stores-hist.per_store_sales).abs()>1e-6).sum()),
      'nonmissing_labels':int(audits.label_next_quarter_yoy_down.notna().sum()),
      'eligible_yoy_feature_and_label':int(audits.eligible_yoy_feature_and_label.sum()),
    }
    pd.DataFrame({'check':list(checks),'value':list(checks.values())}).to_csv(a.out_dir/'quality_report_v1.csv',index=False,encoding='utf-8-sig')
    assert checks['rows_matched_before_filters']==21572
    assert checks['eligible_yoy_feature_and_label']==15451
    assert checks['duplicate_area_quarter']==0
    assert checks['per_store_sales_mismatch_gt_1e_minus_6']==0
    assert hist.quarter.min()=='2021Q1' and hist.quarter.max()=='2025Q4'
    print(checks)
if __name__=='__main__':main()
