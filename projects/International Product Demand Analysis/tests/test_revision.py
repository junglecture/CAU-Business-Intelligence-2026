"""Independent fixtures for offline ingestion and revised research assumptions."""
from copy import deepcopy
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from scripts.run_revision import geographic_scopes, oracle_methods, summarize_market_metrics
from src.data.local_thelook import locate_tables, read_and_audit, standardize_local
from src.data.preprocessing import UCI_COLUMNS, clean_uci
from src.evaluation.robustness import local_run_identity
from src.evaluation.uncertainty import paired_bootstrap
from src.recommendations.models import MarketModel
from src.strategy.shrinkage import choose_shrunk, paired_advantage
from tests.helpers import transactions


@pytest.fixture
def local_tables():
    return {
        'orders':pd.DataFrame({'order_id':[1,2,3], 'user_id':[10,20,30],
            'created_at':['2020-01-01']*3,'delivered_at':['2020-01-03','2020-01-03',None],
            'status':['Complete','Returned','Cancelled'],'num_of_item':[1,2,1]}),
        'order_items':pd.DataFrame({'id':[1,2,3,4], 'order_id':[1,2,2,3], 'user_id':[10,20,20,30],
            'product_id':[1,2,2,1], 'created_at':['2020-01-01']*4,
            'delivered_at':['2020-01-03']*3+[None], 'sale_price':[5.,6.,6.,5.],
            'status':['Complete','Returned','Returned','Cancelled']}),
        'users':pd.DataFrame({'id':[10,20,30], 'country':['Brasil','Deutschland','China'],
            'created_at':['2019-01-01']*3}),
        'products':pd.DataFrame({'id':[1,2], 'name':['A','B'], 'category':['X','Y']})}


def test_delivery_available_after_cutoff_and_later_return_retained(local_tables):
    frame,quality,categories=standardize_local(local_tables)
    assert len(frame)==3 and frame.order_id.nunique()==2
    assert frame.quantity.sum()==3 and frame.transaction_value.sum()==17
    assert frame.order_datetime.eq(pd.Timestamp('2020-01-03')).all()
    assert set(frame.country)=={'Brazil','Germany'}
    assert quality['not_fully_delivered_orders']==1
    assert len(frame[frame.order_datetime<pd.Timestamp('2020-01-02')])==0
    assert categories.product_id.tolist()==['1','2']


def test_final_status_changes_do_not_change_historical_delivered_baskets(local_tables):
    first=standardize_local(local_tables)[0]
    local_tables['orders']['status']='Returned'
    local_tables['order_items']['status']='Processing'
    pd.testing.assert_frame_equal(first,standardize_local(local_tables)[0])


def test_max_item_availability_preserves_complete_orders(local_tables):
    local_tables['order_items'].loc[2,'created_at']='2020-02-01'
    frame,_,_=standardize_local(local_tables)
    assert frame[frame.order_id=='thelook:2'].order_datetime.eq(pd.Timestamp('2020-02-01')).all()


@pytest.mark.parametrize('problem',['missing_item','foreign_product','foreign_customer','duplicate_id','item_customer_disagrees'])
def test_invalid_local_relations_rejected(local_tables,problem):
    if problem=='missing_item':
        local_tables['order_items']=local_tables['order_items'].iloc[:-1]
    elif problem=='foreign_product':
        local_tables['order_items'].loc[0,'product_id']=999
    elif problem=='foreign_customer':
        local_tables['orders'].loc[0,'user_id']=999
    elif problem=='duplicate_id':
        local_tables['order_items'].loc[1,'id']=1
    else:
        local_tables['order_items'].loc[0,'user_id']=20
    with pytest.raises(ValueError):
        standardize_local(local_tables)


def test_zip_and_directory_ingestion_identical(tmp_path,local_tables):
    csv=tmp_path/'csv'
    csv.mkdir()
    archive=tmp_path/'fixture.zip'
    with ZipFile(archive,'w') as z:
        for name,frame in local_tables.items():
            path=csv/f'{name}.csv'
            frame.to_csv(path,index=False)
            z.write(path,'nested/'+path.name)
    paths,receipt=locate_tables(archive,tmp_path/'extracted')
    frames,audit=read_and_audit(paths)
    paths2,_=locate_tables(csv,tmp_path/'unused')
    frames2,_=read_and_audit(paths2)
    pd.testing.assert_frame_equal(standardize_local(frames)[0],standardize_local(frames2)[0])
    assert receipt['archive_sha256'] and audit['order_items']['rows']==4
    assert not any('email' in c for c in standardize_local(frames)[0])


@pytest.mark.parametrize('case',['missing','unsafe','duplicate_table','wrong_type','malformed_schema'])
def test_bad_local_sources_clear_errors(tmp_path,local_tables,case):
    source=tmp_path/'source.zip'
    if case=='wrong_type':
        source=tmp_path/'source.txt'
        source.write_text('invalid')
    else:
        with ZipFile(source,'w') as z:
            if case=='unsafe':
                z.writestr('../orders.csv','x')
            elif case=='duplicate_table':
                z.writestr('a/orders.csv','x')
                z.writestr('b/orders.csv','x')
            elif case=='malformed_schema':
                for name,frame in local_tables.items():
                    z.writestr(name+'.csv','bad\n1' if name=='orders' else frame.to_csv(index=False))
    with pytest.raises(ValueError):
        paths,_=locate_tables(source,tmp_path/'out')
        read_and_audit(paths)


def test_duplicate_sensitivity_preserves_binary_baskets_but_changes_quantity():
    raw=pd.DataFrame([['1','10000','A',2,'2020-01-01',3,'1','X']]*2,columns=UCI_COLUMNS)
    primary,q=clean_uci(raw)
    alternative,qa=clean_uci(raw,deduplicate=False)
    assert len(primary)==1 and len(alternative)==2
    assert q['exact_duplicate_lines_removed']==1 and qa['exact_duplicate_lines_removed']==0
    assert primary[['order_id','product_id']].drop_duplicates().equals(alternative[['order_id','product_id']].drop_duplicates())
    assert alternative.transaction_value.sum()==2*primary.transaction_value.sum()


def test_equal_market_and_transaction_weighting_differ_without_resampling():
    rows=pd.DataFrame([{'dataset_id':'fixture','country':c,'method':'global','k':10,'metric':'hit_rate',
        'numerator':num,'denominator':den,'support_band':'1000+'} for c,num,den in [('United Kingdom',10,100),('X',1,1)]])
    summary=summarize_market_metrics(geographic_scopes(rows))
    all_rows=summary[summary.scope=='all'].set_index('aggregation')
    assert all_rows.loc['micro','value']==pytest.approx(11/101)
    assert all_rows.loc['macro','value']==pytest.approx(.55)
    assert summary[summary.scope=='non_UK'].value.eq(1).all()


def test_paired_shrinkage_and_cluster_standard_error():
    ids=list(map(str,range(100)))
    baseline=pd.DataFrame({'order_id':ids,'hit':[False]*100})
    local=pd.DataFrame({'order_id':ids,'customer_id':ids,'hit':[True]*50+[False]*50})
    e=paired_advantage(local,baseline)
    assert e['raw_gain']==.5 and e['shrunk_gain']==pytest.approx(1/3)
    assert e['standard_error']==pytest.approx(np.sqrt(.25/99))
    e['eligible']=True
    assert choose_shrunk({'local':e})[0]=='local'
    e['clusters']=2
    assert choose_shrunk({'local':e})[0]=='global'
    assert choose_shrunk({})[0]=='global'


def test_customer_bootstrap_keeps_orders_dependent():
    data=pd.DataFrame({'order_id':['1','2','3','4'],'customer_id':['a','a','b','b'],
                       'country':['X']*4,'difference':[1,1,-1,-1]})
    result=paired_bootstrap(data,1000,42)
    assert result['clusters']==2 and result['orders']==4
    assert result['difference']==0 and result['lower']==-1 and result['upper']==1


def test_macro_bootstrap_never_drops_a_market_to_define_its_mean():
    records=pd.DataFrame({'order_id':['a','b'],'customer_id':['one','two'],
        'country':['X','Y'],'difference':[1.,-1.]})
    result=paired_bootstrap(records,1000,42,'macro')
    assert result['difference']==0
    assert result['valid_replicates']<950
    assert np.isnan(result['lower']) and np.isnan(result['upper'])
    assert result['minimum_market_clusters']==1 and result['low_support']


def test_effective_checkpoint_dependencies_and_overrides():
    protocol={'source_checksum':'raw1','source_files':{'m':'old'},'effective_source_files':{'m':'new'},
        'validation_artifacts':{'v':'fixed'},'preprocessing_fingerprint':'prep'}
    config={'seed':42,'resolved_override':5}
    periods=[{'start':'2020-01-01'}]
    first=local_run_identity(protocol,config,periods)
    for key,value in [('source_checksum','raw2'),('effective_source_files',{'m':'newer'}),
                      ('validation_artifacts',{'v':'changed'}),('preprocessing_fingerprint','other')]:
        changed=deepcopy(protocol)
        changed[key]=value
        assert local_run_identity(changed,config,periods)!=first
    assert local_run_identity(protocol,{**config,'resolved_override':6},periods)!=first
    assert local_run_identity(protocol,config,[{'start':'2020-02-01'}])!=first
    changed=deepcopy(protocol)
    changed['unrelated_report_text']='edit'
    assert local_run_identity(changed,config,periods)==first
    changed['effective_source_files']['src/evaluation/uncertainty.py']='reporting-only-change'
    changed['effective_source_files']['src/evaluation/personalized.py']='separate-task-change'
    assert local_run_identity(changed,config,periods)==first


def test_unseen_market_all_strategies_have_explicit_fallback():
    model=MarketModel(transactions([['A'],['B']]*30), '2020-02-01',fit_community=False)
    for method in ['local','hybrid','behavioral','transfer','similarity_product','similarity_category','greedy_local']:
        result=model.recommend('UNSEEN',2,method)
        assert result.actual_method.eq('global').all()
        assert result.fallback_reason.notna().all()


def test_checkpoint_compatibility_requires_the_exact_audited_source():
    name='src/evaluation/robustness.py'
    protocol={'source_checksum':'canonical','source_files':{name:'original'},
              'validation_artifacts':{},'preprocessing_fingerprint':'fixed'}
    expected=local_run_identity(protocol,{},[])
    protocol['effective_source_files']={name:'scheduler-edit'}
    assert local_run_identity(protocol,{},[])!=expected
    protocol['local_history_source_compatibility']={name:{
        'effective_sha256':'scheduler-edit','compatible_sha256':'original'}}
    assert local_run_identity(protocol,{},[])==expected
    protocol['effective_source_files'][name]='later-analytical-edit'
    assert local_run_identity(protocol,{},[])!=expected


def test_direct_applicability_uses_requested_prefix_and_policy_action():
    from scripts.run_revision import availability_flags
    rows=pd.DataFrame({'method':['local','local','policy_shrinkage','local','global'],
        'actual_method':['local','local','global','global','global'],
        'k':[5,20,10,10,20],'actual_k':[5,20,10,10,10],
        'fallback_count':[0,7,0,10,0]})
    flags=availability_flags(rows)
    assert flags.strict_direct.tolist()==[True,False,True,False,False]
    assert flags.fallback_activated.tolist()==[False,True,False,True,False]


def test_non_uk_global_does_not_fill_with_uk_only_products():
    frame=transactions([['A']]*100+[['B']]*2,countries=['United Kingdom']*100+['X']*2)
    model=MarketModel(frame,'2020-02-01',fit_community=False)
    assert model.recommend('X',2,'global_no_uk').product_id.tolist()==['B']


def test_continuous_donors_exclude_target_and_use_historical_counts():
    frame=transactions([['A','B']]*60+[['A','C']]*60+[['D']]*60,
                       countries=['X']*60+['Y']*60+['Z']*60)
    model=MarketModel(frame,'2020-02-01',fit_community=False)
    score,actual,reason,donors=model.continuous_transfer('X')
    assert actual=='similarity_product' and not reason
    assert [c for _,c,_ in donors]==['Y']
    assert np.isfinite(score).all()


def test_hindsight_oracle_uses_same_market_period_budget():
    rows=pd.DataFrame([{'origin_id':'F','country':'X','k':10,'metric':'hit_rate','method':m,'value':v}
                       for m,v in [('global',.1),('local',.2),('hybrid',.15)]])
    assert oracle_methods(rows).method.tolist()==['local']


def test_displayed_aggregates_hide_profiles_and_small_communities(monkeypatch):
    from dashboard import views
    displayed=[]
    monkeypatch.setattr(views.st,'dataframe',lambda frame,**kwargs:displayed.append(frame))
    frame=pd.DataFrame({'community':[0,1],'orders':[4,10],'customer_id':['secret','secret'],
                        'order_id':['invoice','invoice'],'profile_products':['private','private']})
    views.table(frame)
    assert displayed[0].community.tolist()==[1]
    assert not set(displayed[0]) & {'customer_id','order_id','profile_products'}


def test_personalized_order_cache_preserves_novel_exclusions_and_prefixes():
    frame=transactions([['A','B'],['A','C'],['B','D']]*30,
        customers=['one','two','three']*30)
    model=MarketModel(frame,'2020-02-01',fit_community=False)
    for method in ['global','local','collaborative']:
        for novel in [False,True]:
            first,_=model.personalized('one',3,novel,method)
            second,_=model.personalized('one',1,novel,method)
            assert second==first[:1]
            if novel:
                assert not set(first)&{'A','B'}
            assert len(set(first))==len(first)


def test_manifest_rejects_implementation_change(tmp_path,monkeypatch):
    import src.artifacts as artifacts
    from src.common import json_write
    folder=tmp_path/'fixture'
    folder.mkdir()
    json_write(folder/'summary.json',{'is_fixture':True})
    artifacts.build_manifest(folder,source_checksum='fixture-source',fixture=True,origins=[])
    monkeypatch.setattr(artifacts,'pipeline_identity',lambda:'changed-analytical-implementation')
    with pytest.raises(artifacts.ArtifactError,match='implementation changed'):
        artifacts.load_manifest(folder,allow_fixture=True)


def test_personalized_public_examples_never_include_purchase_profiles():
    from src.evaluation.personalized import evaluate_personalized
    history=transactions([['A','B'],['A','C']]*30,customers=['one','two']*30)
    model=MarketModel(history,'2020-02-01',fit_community=False)
    target=transactions([['C'],['B']],customers=['one','two'],dates=['2020-02-02']*2)
    metrics,examples=evaluate_personalized(model,target)
    assert len(metrics) and len(examples)
    assert not set(examples)&{'profile_products','customer_id','order_id'}


def test_unseen_selection_does_not_copy_another_markets_validation_evidence():
    import json
    from src.common import settings
    from src.evaluation.experiments import evaluate_market,validation_state
    train=transactions([['A']]*60,countries=['X']*60)
    validation=transactions([['A']]*60,countries=['X']*60,
        dates=['2020-02-01']*30+['2020-03-01']*30)
    model=MarketModel(train,'2020-02-01',fit_community=False)
    origin={'origin_id':'FIXTURE-1','start':'2020-01-01','validation_start':'2020-02-01',
            'test_start':'2020-04-01','end':'2020-06-01'}
    state,_,_=validation_state(model,validation,origin,settings())
    future=transactions([['A']],countries=['UNSEEN'],dates=['2020-04-02'])
    results=evaluate_market(model,future,origin,state)
    unseen=results['selection'].set_index('country').loc['UNSEEN']
    assert unseen.validation_orders==0
    assert np.isnan(json.loads(unseen.evidence)['global']['pooled'])
    values=results['evaluation']
    values=values[(values.country=='UNSEEN')&(values.metric=='hit_rate')&(values.cohort_id=='operational')]
    assert values.denominator.eq(1).all()


def test_validation_only_market_gets_real_fallback_without_test_outcomes(tmp_path,monkeypatch):
    import scripts.complete_contexts as completion
    from src.common import save_table,settings
    from src.evaluation.experiments import evaluate_market,validation_state
    origin={'origin_id':'FIXTURE-1','start':'2020-01-01','validation_start':'2020-02-01',
            'test_start':'2020-04-01','end':'2020-06-01'}
    train=transactions([['A']]*60,countries=['X']*60)
    val=transactions([['B']],countries=['Y'],dates=['2020-03-01'])
    val['order_id']='validation-only'
    target=transactions([['A']],countries=['X'],dates=['2020-04-02'])
    target['order_id']='future'
    frame=pd.concat([train,val,target],ignore_index=True)
    train_model=MarketModel(train,'2020-02-01',origin['origin_id'],fit_community=False)
    state,_,_=validation_state(train_model,val,origin,settings())
    state=state.assign(origin_id=origin['origin_id'],experiment_id='primary')
    model=MarketModel(pd.concat([train,val]),'2020-04-01',origin['origin_id'],fit_community=False)
    original=evaluate_market(model,target,origin,state)
    folder=tmp_path/'results/fixture'
    save_table(tmp_path/'data/processed/fixture.parquet',frame)
    for name in ['recommendations','evaluation','selection']:
        save_table(folder/(name+'.parquet'),original[name])
    save_table(folder/'selection_validation.parquet',state)
    monkeypatch.setattr(completion,'ROOT',tmp_path)
    monkeypatch.setattr(completion,'check_frozen',lambda _:{'origins':[origin]})
    monkeypatch.setattr(completion,'fit',lambda history,cutoff,oid,config:MarketModel(history,cutoff,oid,config,fit_community=False))
    completion.complete('fixture')
    result=pd.read_parquet(folder/'evaluation.parquet')
    new=result[result.country=='Y']
    assert len(new) and new.denominator.eq(0).all() and new.value.isna().all()
    ranking=pd.read_parquet(folder/'recommendations.parquet')
    assert ranking[(ranking.country=='Y')&ranking.method.eq('global')].product_id.tolist()==['A','B']
    completion.complete('fixture')
    assert len(pd.read_parquet(folder/'evaluation.parquet'))==len(result)
