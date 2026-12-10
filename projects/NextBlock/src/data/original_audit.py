#!/usr/bin/env python3
"""Audit Seoul Commercial Area sales/store ZIP/CSV files and next-quarter YoY labels.
Usage: python audit_seoul_cafe_feasibility.py --sales <sales_files_dir> --stores <store_files_dir>
Accepts annual .zip or .csv files; supports 2025 English store schema; does not train a model. Requires pandas.
"""
import argparse
from pathlib import Path
import io
import re
import sys
import zipfile
import pandas as pd

KEYS = {
    'quarter': ['기준_년분기_코드', '기준년분기코드', '기준년분기', '기준_년분기', 'stdr_yyqu_cd'],
    'area': ['상권_코드', '상권코드', 'trdar_cd'],
    'industry': ['서비스_업종_코드', '서비스업종코드', 'svc_induty_cd'],
    'industry_name': ['서비스_업종_코드_명', '서비스업종코드명', '서비스_업종_명', '서비스업종명', 'svc_induty_cd_nm'],
    'sales': ['당월_매출_금액', '당월매출금액', '분기당_매출_금액', '분기당매출금액', '분기_매출_금액', '분기매출금액'],
    'stores': ['점포_수', '점포수', '전체_점포_수', '전체점포수', 'stor_co'],
}

def norm(s):
    return re.sub(r'[^0-9a-z가-힣]', '', str(s).strip().lower().replace('\ufeff',''))

def identify(cols, role):
    lookup = {norm(c):c for c in cols}
    found = {}
    for key in ('quarter','area','industry','industry_name', role):
        for alias in KEYS[key]:
            if norm(alias) in lookup:
                found[key] = lookup[norm(alias)]
                break
    return found

def read_text_bytes(raw, origin):
    for enc in ('utf-8-sig','cp949','euc-kr','utf-8'):
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=enc, dtype=str, low_memory=False),enc
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            print(f'[ERROR] {origin}: {exc}')
            return None,None
    print(f'[ERROR] unable to decode {origin}')
    return None,None

def collect(path):
    p=Path(path)
    if p.is_file(): return [p]
    if p.is_dir(): return sorted([x for x in p.rglob('*') if x.suffix.lower() in ('.zip','.csv')])
    raise SystemExit(f'Cannot find {p}')

def load(path, role):
    frames=[]; report=[]
    for file in collect(path):
        members=[]
        if file.suffix.lower()=='.zip':
            with zipfile.ZipFile(file) as z:
                for n in z.namelist():
                    if n.lower().endswith('.csv') and not n.startswith('__MACOSX'):
                        members.append((f'{file.name}:{n}',z.read(n)))
        elif file.suffix.lower()=='.csv':
            members=[(file.name,file.read_bytes())]
        for name,raw in members:
            df,enc=read_text_bytes(raw,name)
            if df is None: continue
            mapping=identify(df.columns,role)
            report.append({'source':name,'rows':len(df),'encoding':enc,'detected_columns':str(mapping), 'all_columns':str(list(df.columns))[:700]})
            if not all(x in mapping for x in ('quarter','area','industry',role)):
                print(f'[SKIP] Required fields missing in {name}: {mapping}')
                continue
            use={k:df[v] for k,v in mapping.items()}
            part=pd.DataFrame(use)
            part['source_file']=name
            frames.append(part)
            print(f'[READ] {name}: {len(part):,} rows, encoding={enc}, columns={mapping}')
    return (pd.concat(frames,ignore_index=True) if frames else pd.DataFrame()), pd.DataFrame(report)

def get_quarter(s):
    t=re.sub(r'[^0-9]', '',str(s))
    if len(t)==5 and t[:4].isdigit() and t[-1] in '1234':
        return pd.Period(year=int(t[:4]),quarter=int(t[-1]),freq='Q')
    return pd.NaT

def preprocess(df,role):
    if df.empty: return df
    df=df.copy()
    df['quarter_p']=df['quarter'].apply(get_quarter)
    df['area']=df['area'].fillna('').astype(str).str.strip()
    df['industry']=df['industry'].fillna('').astype(str).str.strip()
    df[role]=pd.to_numeric(df[role].str.replace(',','',regex=False),errors='coerce')
    if 'industry_name' in df.columns:
        names=df[['industry','industry_name']].drop_duplicates().sort_values('industry')
        names.to_csv(f'seoul_industry_codes_{role}.csv',index=False,encoding='utf-8-sig')
        mask=df['industry_name'].fillna('').str.contains(r'커피|음료|카페',regex=True)
        codes=sorted(df.loc[mask,'industry'].dropna().unique().tolist())
        print(f'[{role}] Coffee/beverage industry codes matched by name: {codes}')
        print(df.loc[mask,['industry','industry_name']].drop_duplicates().head(20).to_string(index=False))
    else:
        codes=[]
    if not codes:
        print(f'[WARNING] No coffee industry codes identified in {role}; inspect seoul_industry_codes_{role}.csv and set --code.')
    return df

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sales',required=True,help='sales annual zip/csv, or directory')
    ap.add_argument('--stores',required=True,help='store annual zip/csv, or directory')
    ap.add_argument('--code',default=None,help='Exact cafe industry code; recommended after checking code lists')
    a=ap.parse_args()
    s,srep=load(a.sales,'sales'); t,trep=load(a.stores,'stores')
    pd.concat([srep.assign(dataset='sales'),trep.assign(dataset='stores')],ignore_index=True).to_csv('seoul_input_audit.csv',index=False,encoding='utf-8-sig')
    if s.empty or t.empty:
        sys.exit('[STOP] Missing readable data. Check seoul_input_audit.csv and ZIP contents.')
    s=preprocess(s,'sales'); t=preprocess(t,'stores')
    print(f'All records: sales={len(s):,}, stores={len(t):,}')
    if a.code:
        s=s[s.industry==a.code];t=t[t.industry==a.code]
    else:
        # choose only matching cafe codes shared across both datasets
        sn=set(s.loc[s.get('industry_name',pd.Series('',index=s.index)).fillna('').str.contains(r'커피|음료|카페'),'industry'])
        tn=set(t.loc[t.get('industry_name',pd.Series('',index=t.index)).fillna('').str.contains(r'커피|음료|카페'),'industry'])
        codes=sn & tn
        if len(codes)!=1:
            sys.exit(f'[STOP] Cannot unambiguously choose one coffee industry code. Sales={sn}, Stores={tn}, common={codes}. Inspect code CSV and rerun with --code.')
        code=next(iter(codes));print(f'[SELECT] code={code}')
        s=s[s.industry==code];t=t[t.industry==code]
    for df,name in ((s,'sales'),(t,'stores')):
        missing=int(df.quarter_p.isna().sum())
        print(f'[{name}] matched rows={len(df):,}, bad quarter={missing:,}, periods={df.quarter_p.min()}..{df.quarter_p.max()}, unique areas={df.area.nunique():,}')
        if missing: print(f'[{name}] Examples of invalid quarter:',df.loc[df.quarter_p.isna(),'quarter'].head(5).tolist())
        df.dropna(subset=['quarter_p'],inplace=True)
    keys=['quarter_p','area','industry']
    for df,name in ((s,'sales'),(t,'stores')):
        duplicated=int(df.duplicated(keys,keep=False).sum())
        print(f'[{name}] duplicate key rows={duplicated:,}')
        if duplicated:
            df[df.duplicated(keys,keep=False)].sort_values(keys).head(300).to_csv(f'seoul_duplicate_{name}.csv',index=False,encoding='utf-8-sig')
            sys.exit(f'[STOP] Duplicate {name} keys found. Inspect seoul_duplicate_{name}.csv; no silent aggregation.')
    m=s[keys+['sales']].merge(t[keys+['stores']],on=keys,how='outer',indicator=True,validate='one_to_one')
    coverage=m.groupby(['quarter_p','_merge'],observed=False).size().unstack(fill_value=0)
    coverage.index=coverage.index.astype(str)
    coverage['sales_join_rate']=coverage.get('both',0)/(coverage.get('both',0)+coverage.get('left_only',0)).replace(0,float('nan'))
    coverage.to_csv('seoul_join_coverage.csv',encoding='utf-8-sig')
    print('\nJOIN COVERAGE BY QUARTER:\n',coverage.to_string())
    only=m[m._merge=='both'].copy()
    only=only[(only.stores>0)&(only.sales>=0)].copy()
    only['per_store_sales']=only.sales/only.stores
    only=only.sort_values(['area','quarter_p'])
    if only.empty: sys.exit('[STOP] No matched rows with positive store counts.')
    # Exact calendar-quarter matching, not shift(-1): missing quarters must not become "next" quarter.
    asof=only[['area','quarter_p','per_store_sales','sales','stores']].copy()
    q_prev=only[['area','quarter_p','per_store_sales']].copy()
    q_prev['quarter_p']=q_prev['quarter_p']+4
    q_prev=q_prev.rename(columns={'per_store_sales':'per_store_sales_yoy_base_at_t'})
    asof=asof.merge(q_prev,on=['area','quarter_p'],how='left',validate='one_to_one')
    # Label: at t+1 vs t-3 (same calendar quarter previous year).
    future=only[['area','quarter_p','per_store_sales']].copy()
    future['quarter_p']=future['quarter_p']-1
    future=future.rename(columns={'per_store_sales':'per_store_sales_t_plus_1'})
    asof=asof.merge(future,on=['area','quarter_p'],how='left',validate='one_to_one')
    future_prev_year=only[['area','quarter_p','per_store_sales']].copy()
    future_prev_year['quarter_p']=future_prev_year['quarter_p']+3
    future_prev_year=future_prev_year.rename(columns={'per_store_sales':'per_store_sales_t_minus_3'})
    asof=asof.merge(future_prev_year,on=['area','quarter_p'],how='left',validate='one_to_one')
    asof['label_next_quarter_yoy_down']=pd.NA
    ok=asof.per_store_sales_t_plus_1.notna()&asof.per_store_sales_t_minus_3.gt(0)
    asof.loc[ok,'label_next_quarter_yoy_down']=(asof.loc[ok,'per_store_sales_t_plus_1']<asof.loc[ok,'per_store_sales_t_minus_3']).astype(int)
    asof['eligible_yoy_feature_and_label']=ok & asof.per_store_sales_yoy_base_at_t.gt(0)
    asof['quarter']=asof.quarter_p.astype(str)
    asof.to_csv('seoul_label_audit_rows.csv',index=False,encoding='utf-8-sig')
    summary=asof.groupby('quarter',sort=True).agg(areas=('area','nunique'),valid_future_yoy_labels=('label_next_quarter_yoy_down',lambda x:x.notna().sum()),eligible_with_yoy_feature=('eligible_yoy_feature_and_label','sum'),down_labels=('label_next_quarter_yoy_down',lambda x:(x==1).sum()))
    summary['down_share']=summary.down_labels/summary.valid_future_yoy_labels.replace(0,float('nan'))
    summary.to_csv('seoul_label_feasibility_summary.csv',encoding='utf-8-sig')
    print('\nLABEL FEASIBILITY BY PREDICTION QUARTER:\n',summary.to_string())
    print('\nSaved: seoul_input_audit.csv, seoul_join_coverage.csv, seoul_label_feasibility_summary.csv, seoul_label_audit_rows.csv and industry code files.')
    print('IMPORTANT: This is a retrospective data audit, not proof that past releases had these exact revised values available in real time.')

if __name__=='__main__':main()
