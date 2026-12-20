"""Isolated project checks without modifying shared repository CI workflows."""
import subprocess
import re
import sys
import time

from src.common import ROOT,json_write,now


def main():
    checks=[('tests',['-m','pytest','-q','--junitxml=results/private/final-tests.xml',
                      '--basetemp=results/private/final-pytest']),
            ('lint',['-m','ruff','check','src','scripts','dashboard','tests']),
            ('compile',['-m','compileall','-q','src','scripts','dashboard']),
            ('dependencies',['-m','pip','check'])]
    receipts=[]
    for name,args in checks:
        started=time.perf_counter()
        result=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
        log=ROOT/'results/private'/f'final_{name}.log'
        log.parent.mkdir(parents=True,exist_ok=True)
        log.write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
        receipt={'check':name,'command':'python '+' '.join(args),'exit_code':result.returncode,
                 'runtime_seconds':time.perf_counter()-started,'completed_at':now()}
        if name=='tests':
            counts=re.findall(r'(\d+) warnings?\b',result.stdout)
            receipt['warning_count']=int(counts[-1]) if counts else 0
            receipt['warning_categories']=sorted(set(re.findall(r'\b(\w+Warning):',result.stdout)))
        receipts.append(receipt)
        print(f'{name}: exit {result.returncode}; {receipt["runtime_seconds"]:.2f}s',flush=True)
        if result.returncode:
            print(result.stdout+result.stderr)
            json_write(ROOT/'results/private/quality_checks.json',receipts)
            raise SystemExit(result.returncode)
    json_write(ROOT/'results/private/quality_checks.json',receipts)


if __name__=='__main__':
    main()
