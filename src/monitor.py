"""Refresh controls and README rendering."""
from pathlib import Path
import time
import urllib.request
import zipfile
import pandas as pd

def download(url, target):
    request = urllib.request.Request(url, headers={'User-Agent':'WindsorLabourMarket/1.0 (+https://github.com/michaelmhzou/windsor-ontario-labour-market-analysis)'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=100) as response:
                target.write_bytes(response.read())
            if not zipfile.is_zipfile(target):
                raise ValueError('Expected a Statistics Canada ZIP at '+url)
            return
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(5*(attempt+1))

def periods(current, previous):
    seen=set(current)
    if not set(previous).issubset(seen):
        raise ValueError('Previously published period missing')
    year=max(int(p) for p in seen if len(p)==4)
    month=max(p for p in seen if len(p)==7)
    if year<2025 or month<'2026-11':
        raise ValueError('Source older than baseline')
    years=list(map(str,range(2019,year+1)))
    months=list(map(str,pd.period_range('2025-01',month,freq='M')))
    if set(years+months)!=seen:
        raise ValueError('Missing or unexpected period')
    return years,months

def summary(a,r):
    year=a.period.max()
    end=r.period.max()
    month=pd.Period(end,freq='M')
    window=(month-2).strftime('%b %Y')+' – '+month.strftime('%b %Y')
    lines=['## Latest estimates','',f'**{window}** · Seasonally adjusted three-month averages','',
           '| Area | Unemployment | Change from a year earlier | Employment rate | Participation |',
           '|---|---:|---:|---:|---:|']
    for _,row in r[r.period==end].iterrows():
        place='Ontario' if row.region=='Ontario' else 'Windsor CMA'
        lines.append(f'| {place} | {row["Unemployment rate"]:.1f}% | {row.yoy_ur_pp:+.1f} pp | {row["Employment rate"]:.1f}% | {row["Participation rate"]:.1f}% |')
    rates=a[a.period==year].set_index('region')['Unemployment rate']
    lines+=['',f'**Full year {year}** · Unemployment averaged {rates["Windsor, Ontario"]:.1f}% in Windsor CMA and {rates["Ontario"]:.1f}% in Ontario.',
            '', '[Monthly series](outputs/tables/rolling.csv) · [Annual series](outputs/tables/annual.csv) · [Refresh history](https://github.com/michaelmhzou/windsor-ontario-labour-market-analysis/actions/workflows/refresh.yml)',
            '', 'Changes are in percentage points (pp). The charts below follow the latest annual data. The December 2026 briefing and commentary remain fixed.']
    file=Path('README.md')
    before,rest=file.read_text(encoding='utf-8').split('<!-- latest -->')
    _,after=rest.split('<!-- end latest -->')
    file.write_text(before+'<!-- latest -->\n'+'\n'.join(lines)+'\n<!-- end latest -->'+after,encoding='utf-8')
