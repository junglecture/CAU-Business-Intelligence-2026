"""TheLook placed-intent sensitivity, separate from gross delivered demand."""
import json
import time

import pandas as pd

from src.common import ROOT,checksum,json_write,now,save_table,settings
from src.evaluation.experiments import check_frozen,validation_state
from src.evaluation.metrics import metrics
from src.evaluation.split import partition
from src.evaluation.target import Target
from src.recommendations.models import Hybrid,MarketModel


def main():
    started=time.perf_counter()
    protocol=check_frozen('thelook')
    config=settings()
    source=ROOT/'data/processed/thelook_placed.parquet'
    data=pd.read_parquet(source)
    rows=[]
    for origin in protocol['origins']:
        print('Placed-intent sensitivity',origin['origin_id'],flush=True)
        train=partition(data,origin['start'],origin['validation_start'])
        val=partition(data,origin['validation_start'],origin['test_start'])
        history=partition(data,origin['start'],origin['test_start'])
        target=partition(data,origin['test_start'],origin['end'])
        trained=MarketModel(train,origin['validation_start'],origin['origin_id'],config,fit_community=False)
        state,_,_=validation_state(trained,val,origin,config)
        state=state.set_index('country')
        model=MarketModel(history,origin['test_start'],origin['origin_id'],config,fit_community=False)
        for country in sorted(set(model.countries)|set(target.country)):
            h=Hybrid(state.loc[country].hybrid_variant,float(state.loc[country].hybrid_parameter)) if country in state.index else Hybrid()
            t=Target(target[target.country==country],model.catalog)
            for method in ['global','local','hybrid']:
                for k in config['budgets']:
                    rank=model.recommend(country,k,method,h)
                    for metric,(value,num,den) in metrics(t.records(rank.product_id.tolist())).items():
                        rows.append({'dataset_id':'thelook','origin_id':origin['origin_id'],'country':country,
                            'method':method,'k':k,'metric':metric,'value':value,'numerator':num,'denominator':den,
                            'definition':'placed_intent_all_statuses','source_checksum':checksum(source),
                            'historical_orders':model.count(country),'fit_cutoff':origin['test_start']})
    save_table(ROOT/'results/thelook/semantic_sensitivity.parquet',rows)
    json_write(ROOT/'results/thelook/execution_semantic.json',{'dataset_id':'thelook','exit_code':0,
        'command':'python -m scripts.semantic_sensitivity','runtime_seconds':time.perf_counter()-started,'completed_at':now(),
        'interpretation':'All positive priced item units at the last observed creation time; includes subsequently cancelled orders. Placed intent is not fulfilled or net demand. No final status filters.'})
    print(json.dumps({'evaluation_rows':len(rows),'seconds':time.perf_counter()-started}))


if __name__=='__main__':
    main()
