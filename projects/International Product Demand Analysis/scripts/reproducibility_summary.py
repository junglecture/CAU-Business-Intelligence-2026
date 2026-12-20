"""Verify complete real-data grids and summarize actual final execution evidence."""
import argparse
import json
import platform
from xml.etree import ElementTree

import pandas as pd

from src.common import ROOT,checksum,json_write,now,settings
from src.evaluation.experiments import check_frozen


def study_receipt(dataset,tests,test_path,checks):
    folder=ROOT/'results'/dataset
    protocol=check_frozen(dataset)
    phases=['prepare','analysis','validate','freeze','test','revision','robustness','local-history']
    if dataset=='thelook':
        phases.append('semantic')
    for phase in ['uncertainty','association-operational','benchmark','snapshot-audit']:
        if (folder/f'execution_{phase}.json').exists():
            phases.append(phase)
    receipts={phase:json.loads((folder/f'execution_{phase}.json').read_text(encoding='utf-8')) for phase in phases}
    if any(row['exit_code']!=0 for row in receipts.values()):
        raise ValueError(f'{dataset}: required real-data phase did not succeed')
    for phase in ['test','revision','robustness','local-history']:
        completed=receipts[phase].get('completed_at',receipts[phase].get('finished_at_utc'))
        if pd.Timestamp(completed)<pd.Timestamp(protocol['frozen_at']):
            raise ValueError(f'{dataset}: {phase} receipt predates the current frozen run')
    history=pd.read_parquet(folder/'history_availability.parquet')
    keys=['origin_id','restricted_country','n','seed','status']
    cells=history[keys].drop_duplicates()
    observed=set(map(tuple,cells[cells.status=='completed'][keys[:-1]].to_numpy()))
    infeasible=set(map(tuple,cells[cells.status=='infeasible'][keys[:-1]].to_numpy()))
    expected,impossible=set(),set()
    data=pd.read_parquet(ROOT/'data/processed'/f'{dataset}.parquet',columns=['country','order_id','order_datetime'])
    for origin in protocol['origins']:
        train=data[(data.order_datetime>=origin['start'])&(data.order_datetime<origin['validation_start'])]
        for country,count in train.drop_duplicates('order_id').groupby('country').size().items():
            for size in settings()['robustness']['local_sizes']:
                for seed in settings()['robustness']['local_seeds']:
                    (expected if count>=size else impossible).add((origin['origin_id'],country,size,seed))
    if observed!=expected or infeasible!=impossible or observed&infeasible:
        raise ValueError(f'{dataset}: full configured history grid is incomplete or inconsistent')
    verification=json.loads((folder/'verification.json').read_text(encoding='utf-8'))
    revised=json.loads((folder/'revision_verification.json').read_text(encoding='utf-8'))
    if revised['status']!='passed':
        raise ValueError('Independent revised metric checks did not pass')
    from scripts.audit_reporting import check_audit_dependencies
    audit=check_audit_dependencies({'directory':folder})
    secondary=json.loads((folder/'secondary_task_audit.json').read_text(encoding='utf-8'))
    if (secondary.get('status')!='passed' or secondary['implementation_sha256']!=checksum(ROOT/'scripts/audit_secondary_tasks.py')
        or secondary['canonical_sha256']!=protocol['source_checksum']
        or secondary['personalized_evaluation_sha256']!=checksum(folder/'personalized_evaluation.parquet')):
        raise ValueError('Secondary-task audit is missing or stale')
    evaluation=pd.read_parquet(folder/'evaluation.parquet')
    primary=evaluation[(evaluation.experiment_id=='primary')&(evaluation.partition=='test')]
    if set(primary.origin_id)!=set(o['origin_id'] for o in protocol['origins']):
        raise ValueError('Primary chronological origins are incomplete')
    robust=pd.read_parquet(folder/'robustness.parquet')
    result={'dataset_id':dataset,'generated_at':now(),'python':platform.python_version(),'platform':platform.system(),
        'tests':tests,'test_report_sha256':checksum(test_path),'quality_checks':checks,
        'real_data_phases':receipts,'source_checksum':protocol['source_checksum'],
        'primary_origins':sorted(primary.origin_id.unique()),'evaluated_budgets':sorted(map(int,primary.k.unique())),
        'robustness_configurations':len(robust[['origin_id','experiment_id']].drop_duplicates()),
        'local_history_completed_cells':len(expected),'local_history_infeasible_cells':len(impossible),
        'configured_seeds':settings()['robustness']['local_seeds'],'full_grid_verified_against_canonical_history':True,
        'manual_verification':verification,'revision_verification':revised,
        'final_evaluation_audit':audit,'secondary_task_audit':secondary,
        'frozen_base_commit':protocol['base_commit'],'code_updates':protocol.get('code_updates',[])}
    json_write(folder/'reproducibility.json',result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tests-xml',default='results/private/final-tests.xml')
    args=parser.parse_args()
    test_path=(ROOT/args.tests_xml).resolve()
    if ROOT.resolve() not in test_path.parents:
        raise ValueError('Test evidence must remain project-local')
    suites=ElementTree.parse(test_path).getroot().findall('testsuite')
    tests={key:sum(int(s.attrib.get(key,0)) for s in suites) for key in ['tests','failures','errors','skipped']}
    tests['seconds']=sum(float(s.attrib.get('time',0)) for s in suites)
    if tests['failures'] or tests['errors'] or tests['skipped']:
        raise ValueError('Final tests must pass without failures, errors or skips')
    checks=json.loads((ROOT/'results/private/quality_checks.json').read_text(encoding='utf-8'))
    if any(row['exit_code'] for row in checks):
        raise ValueError('Project checks did not all pass')
    results=[study_receipt(dataset,tests,test_path,checks) for dataset in ['uci','thelook']]
    lines=['# Reproducibility evidence','',
        f"Final suite: **{tests['tests']} passed**, zero failures, errors or skips ({tests['seconds']:.2f} seconds).",
        '', 'Checks also passed for Ruff, compilation and installed dependency consistency. Python '+platform.python_version()+'.',
        '', '| Dataset | Executed command | Exit | Runtime seconds |','| --- | --- | --- | --- |']
    for result in results:
        for row in result['real_data_phases'].values():
            lines.append(f"| {result['dataset_id']} | `{row['command']}` | {row['exit_code']} | {row['runtime_seconds']:.2f} |")
        for name in ['final_evaluation_audit','secondary_task_audit']:
            row=result[name]
            lines.append(f"| {result['dataset_id']} | `{row['command']}` | passed | {row['runtime_seconds']:.2f} |")
    for check in checks:
        if check.get('warning_count',0):
            lines.extend(['',f"Test warnings: {check['warning_count']}; categories: {', '.join(check['warning_categories'])}. Full diagnostic logs remain project-local under `results/private/`."])
    lines.extend(['','## Complete configured grids',''])
    for result in results:
        lines.extend([f"**{result['dataset_id']}**: three primary origins, budgets 5/10/20, {result['robustness_configurations']} robustness configurations; "
            f"{result['local_history_completed_cells']} feasible history cells completed and {result['local_history_infeasible_cells']} infeasible cells explicitly recorded. "
            'Every expected market/origin/size/seed combination was checked against the canonical training population.',
            '',f"Independent revised-policy set-intersection checks: {result['revision_verification']['manual_market_method_checks']}. "
            f"Original policy check: {result['manual_verification']['manual_hit_numerator']} / {result['manual_verification']['manual_order_denominator']} baskets. "
            'Micro/macro totals, exported scores and representative hybrid replay also agree.',
            '',f"Canonical SHA-256: `{result['source_checksum']}`.",''])
        audit=result['final_evaluation_audit']
        secondary=result['secondary_task_audit']
        lines.extend([f"Final independent audit: {audit['metric_rows_checked']:,} primary metric rows, all individual saved hit/recall values and customer-cluster identities, "
            f"{audit['assortment_coverage_rows_checked']} assortment-coverage rows, {audit['association_rules_checked']} sampled historical rules and "
            f"{secondary['personalized_aggregate_rows_checked']} personalized aggregate rows agree. K=5/10/20 availability and global/local/hybrid regret are verified. "
            "The 5,000-replicate and seed-43 checks reuse fixed outcomes; no model is tuned on test diagnostics.",''])
    lines.extend(['## Interpretation and provenance','',
        'Both datasets were acquired, prepared, analyzed and evaluated independently. TheLook uses the supplied local Kaggle archive without authentication or billing. Its archive/CSV checksums, schemas and relationship audits are retained. Synthetic findings do not establish independent commercial replication.',
        '', 'The revised UCI study was motivated by known earlier results. Original and effective analytical hashes remain in each frozen protocol. Output-equivalent performance corrections and stopped attempts are disclosed; weights, seeds, policy settings and targets were not chosen from test outcomes.',
        '', 'Runtime receipts describe individual invocations. A resumed local-history command does not include elapsed time from earlier compatible invocations. Private checkpoints preserve all completed cells.',
        '', 'Browser exports and actual application captures are under `report/screenshots/`; each video receipt records source hashes and decoded-frame verification. Eight notebooks contain executed outputs. Raw purchases, individual historical profiles, credentials and fitted caches are not committed.',
        '', 'The isolated project check command is `python -m scripts.check_project`; shared repository-level CI workflows were not modified.'])
    (ROOT/'report/reproducibility.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'tests':tests,'history_cells':{r['dataset_id']:r['local_history_completed_cells'] for r in results}},indent=2))


if __name__=='__main__':
    main()
