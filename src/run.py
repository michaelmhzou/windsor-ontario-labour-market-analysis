"""Run from the repository root. Use --download for new archives."""
from pathlib import Path
from monitor import periods, summary, download
import hashlib, shutil, subprocess, sys, sysconfig, urllib.request, zipfile
import pandas as pd
import numpy as np

raw=Path('data/raw')
tables=Path('outputs/tables')
for directory in (raw,tables,Path('outputs/figures'),Path('data/processed'),Path('report')):
    directory.mkdir(exist_ok=True,parents=True)
log=[]
def check(ok, label):
    if not ok:
        raise ValueError(label)
    log.append('PASS  '+label)
for id in ['14100461','14100327','14100459']:
    archive=raw/(id+'-eng.zip')
    url='https://www150.statcan.gc.ca/n1/tbl/csv/'+archive.name
    if '--download' in sys.argv or not archive.exists():
        tmp=archive.with_suffix('.part')
        download(url,tmp)
        check(zipfile.is_zipfile(tmp),'Valid ZIP. If blocked, use browser instructions in README.')
        tmp.replace(archive)
    with zipfile.ZipFile(archive) as z:
        check(id+'.csv' in z.namelist(),id+' CSV present')
        for f in z.namelist():
            if f.startswith(id) and Path(f).name==f and f.endswith('.csv'):
                z.extract(f,raw)
    log.append(f'{url} | SHA256 '+hashlib.sha256(archive.read_bytes()).hexdigest())
db=shutil.which('duckdb') or shutil.which('duckdb',path=sysconfig.get_path('scripts'))
if not db:
    raise RuntimeError('Install duckdb-cli')
previous=Path('data/processed/observations.csv')
old=pd.read_csv(previous).period if previous.exists() else []
subprocess.run([db,'-batch','-bail',':memory:', '.read sql/labour_market_analysis.sql'],check=True)
d=pd.read_csv('data/processed/observations.csv')
regions={'Ontario':'2021A000235','Windsor, Ontario':'2021S0503559'}
rates=['Unemployment rate','Employment rate','Participation rate']
counts=['Population','Employment','Labour force','Unemployment']
years,months=periods(d.period,old)
dates=years+months
key=['period','region','metric']
check(not d.duplicated(key).any(),'Unique period, region and indicator')
check(set(pd.MultiIndex.from_product([dates,regions,counts+rates]))==set(pd.MultiIndex.from_frame(d[key])),f'Complete periods, regions and categories ({len(d)} observations)')
check(d.region.map(regions).eq(d.DGUID).all(),'Stable geography codes')
check(d.SCALAR_FACTOR.eq('units').all() and d.UOM.eq(np.where(d.metric.isin(rates),'Percent','Persons in thousands')).all(),'Units and scale')
check(d[['STATUS','SYMBOL','TERMINATED']].isna().all().all() and np.isfinite(d.estimate).all(),'No missing, suppressed, terminated or flagged observations')
x=d.pivot(index=key[:2],columns='metric',values='estimate')
check((x[counts]>0).all().all(),'Positive counts and denominators')
err=(x['Labour force']-x.Employment-x.Unemployment).abs().max()
check(err<=.100001,f'Labour force reconciliation, max error {err:.2f} thousand')
for k,n,m in zip(rates,['Unemployment','Employment','Labour force'],['Labour force','Population','Population']):
    err=(x[k]-100*x[n]/x[m]).abs().max()
    check(err<=.050001,f'{k} = 100 x {n} / {m}, max difference {err:.5f} pp')
a=pd.read_csv(tables/'annual.csv',dtype={'period':str})
g=pd.read_csv(tables/'gaps.csv')
r=pd.read_csv(tables/'rolling.csv')
check(len(r)==2*(len(months)-12) and len(a)==2*len(years) and len(g)==len(years),'Output sizes')
for k,j in zip(rates,['ur','er','pr']):
    t=a.pivot(index='period',columns='region',values=k)
    check(np.allclose(t['Windsor, Ontario']-t.Ontario,g[j+'_gap_pp']),k+' gaps')
for k in ['Employment','Population']:
    check(np.allclose(100*a[k]/a.groupby('region')[k].transform('first'),a[k.lower()+'_index'],atol=.000051),k+' index')
for _,row in r.iterrows():
    prev=x.loc[(str(int(row.period[:4])-1)+row.period[4:],row.region),'Unemployment rate']
    if not np.isclose(row['Unemployment rate']-prev,row.yoy_ur_pp):
        raise ValueError('Rolling comparison')
log.append('PASS  All rolling unemployment changes vs same window last year')
Path('outputs/validation_report.txt').write_text('\n'.join(log)+'\n')
print('\n'.join(log))
subprocess.run([sys.executable,'src/charts.py'],check=True)
summary(a,r)
