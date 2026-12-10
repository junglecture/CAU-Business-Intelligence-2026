"""Report the populations affected by the executed volume sensitivities."""
import argparse
import json

import pandas as pd

from src.common import ROOT,digest,ratio,save_table,settings
from src.evaluation.robustness import volume_filter
from src.evaluation.split import partition


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',choices=['uci','thelook'],default='uci')
    dataset=parser.parse_args().dataset
    directory=ROOT/'results'/dataset
    protocol=json.loads((directory/'protocol.json').read_text(encoding='utf-8'))
    data=pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet')
    executed=pd.read_parquet(directory/'robustness.parquet')
    rows=[]
    for origin in protocol['origins']:
        history=partition(data,origin['start'],origin['test_start'])
        target=partition(data,origin['test_start'],origin['end'])
        for kind in ('high_volume','dominant_customer'):
            retained,future,extra=volume_filter(history,target,settings(),kind)
            removed=history[~history.order_id.isin(retained.order_id.unique())]
            historical_orders=history.order_id.nunique()
            removed_orders=removed.order_id.nunique()
            historical_customers=history.customer_id.nunique()
            affected_customers=removed.customer_id.nunique()
            record={'dataset_id':dataset,'origin_id':origin['origin_id'],'experiment_id':kind,
                'fit_cutoff':origin['test_start'],'config_id':digest(settings()),
                'threshold':extra['threshold'],'tie_rule':extra['tie_rule'],
                'historical_orders':historical_orders,'removed_historical_orders':removed_orders,
                'historical_order_share':ratio(removed_orders,historical_orders),
                'historical_identified_customers':historical_customers,'affected_identified_customers':affected_customers,
                'identified_customer_share':ratio(affected_customers,historical_customers),
                'historical_quantity_share':ratio(removed.quantity.sum(),history.quantity.sum()),
                'historical_recorded_value_share':ratio(removed.transaction_value.sum(),history.transaction_value.sum()),
                'target_orders':target.order_id.nunique(),
                'removed_target_orders':target.order_id.nunique()-future.order_id.nunique(),
                'target_order_share':ratio(target.order_id.nunique()-future.order_id.nunique(),target.order_id.nunique()),
                'anonymous_historical_orders_removed':removed[removed.customer_id.isna()].order_id.nunique()}
            evidence=executed[(executed.origin_id==origin['origin_id'])&(executed.experiment_id==kind)]
            assert evidence.historical_flagged_orders.dropna().unique().tolist()==[removed_orders]
            assert evidence.target_flagged_orders.dropna().unique().tolist()==[record['removed_target_orders']]
            rows.append(record)
    save_table(directory/'volume_sensitivity.parquet',rows)
    print(pd.DataFrame(rows)[['origin_id','experiment_id','threshold','historical_order_share',
                              'identified_customer_share','historical_recorded_value_share']].to_string(index=False))


if __name__=='__main__':
    main()
