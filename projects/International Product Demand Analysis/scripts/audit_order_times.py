"""Check original invoice timestamps against every chronological boundary."""
import pandas as pd

from src.common import ROOT, json_write, origins
from src.data.preprocessing import identifier


def main():
    data=pd.read_parquet(ROOT/'data/processed/uci.parquet',columns=['order_id','order_datetime'])
    orders=data.drop_duplicates('order_id').copy()
    orders['invoice']=orders.order_id.str.split(':').str[2]
    if orders.invoice.duplicated().any():
        raise ValueError('Invoice-only timestamp audit requires unique canonical invoice mapping')
    sheets=pd.read_excel(ROOT/'data/raw/uci/online_retail_II.xlsx',sheet_name=None,
                         usecols=['Invoice','InvoiceDate'],engine='calamine')
    raw=pd.concat(sheets.values(),ignore_index=True)
    raw['invoice']=identifier(raw.Invoice)
    raw=raw[raw.invoice.isin(orders.invoice)]
    dates=raw.groupby('invoice').InvoiceDate.agg(['min','max'])
    boundaries=sorted({o[field] for o in origins() for field in ['start','validation_start','test_start','end']})
    crossed={b:int(((dates['min']<pd.Timestamp(b))&(dates['max']>=pd.Timestamp(b))).sum())
             for b in boundaries}
    receipt={'dataset_id':'uci','canonical_orders':len(orders),'source_invoice_ranges_checked':len(dates),
        'invoice_ranges_with_several_timestamps':int((dates['min']!=dates['max']).sum()),
        'boundaries_crossed':crossed,'all_orders_stay_within_origin_partitions':not any(crossed.values()),
        'audit_scope':'Original timestamps of every source line belonging to a retained invoice, including excluded lines; this conservatively bounds the valid-purchase timestamp range.',
        'canonical_rule':'Earliest timestamp within the complete stable order key; original-time ranges do not cross any experimental boundary.'}
    json_write(ROOT/'results/uci/order_time_audit.json',receipt)
    print(receipt)
    if any(crossed.values()):
        raise ValueError('Original invoice timestamps cross an experimental boundary; investigate before interpreting results')


if __name__=='__main__':
    main()
