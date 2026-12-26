"""Render data-driven companion previews. Power BI Desktop renders the interactive project."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter,MaxNLocator
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parents[1]
df=pd.read_csv(root/'data/processed/observations.csv')
data=df.pivot(index=['period','region'],columns='metric',values='estimate').reset_index()
navy,teal,orange,purple,grey='#102F43','#006F68','#AB4918','#485899','#465D6D'
for annual in (False,True):
    series=data[data.period.str.len()==(4 if annual else 7)]
    w,o=[series[series.region==k].set_index('period').drop(columns='region') for k in ('Windsor, Ontario','Ontario')]
    last=w.index[-1]
    d=pd.Period(last if not annual else last+'-12',freq='M')
    when=last+'   /   Annual average' if annual else (d-2).strftime('%b %Y')+' – '+d.strftime('%b %Y')
    fig=plt.figure(figsize=(14,8.75),dpi=120,facecolor='#EFF4F6')
    def box(x,y,b,h,c='white'):
        fig.add_artist(Rectangle((x/1400,1-(y+h)/875),b/1400,h/875,transform=fig.transFigure,color=c,zorder=-1))
    def txt(x,y,s,size=11,c=navy,b=False,align='left'):
        fig.text(x/1400,1-y/875,s,fontsize=size,color=c,weight='bold' if b else 'normal',va='center',ha=align)
    box(20,16,1360,62,navy)
    txt(40,46,'Windsor labour market   /   '+('Annual trends' if annual else 'Latest conditions'),20,'white',True)
    txt(1357,46,when,15,'white',True,'right')
    txt(31,114,'ANNUAL AVERAGES     /     Population aged 15 and over' if annual else 'THREE-MONTH AVERAGES     /     Seasonally adjusted',12,navy,True)
    txt(1360,114,'Reporting year   ·   '+last if annual else 'Window ending   ·   '+d.strftime('%B %Y'),12,grey,True,'right')
    a,h=w.iloc[-1],o.iloc[-1]
    u='Unemployment rate'
    for i,(name,val,col) in enumerate([('Windsor unemployment',f'{a[u]:.1f}%',teal),('Ontario unemployment',f'{h[u]:.1f}%',orange),('Windsor minus Ontario',f'{a[u]-h[u]:+.1f} pp',navy),('Windsor employment rate',f'{a["Employment rate"]:.1f}%',teal),('Windsor participation',f'{a["Participation rate"]:.1f}%',teal)]):
        x=20+i*275
        box(x,151,260,110)
        txt(x+130,177,name,11,navy,True,'center')
        txt(x+130,222,val,25,col,True,'center')
    for i in [0,1]:
        x=20+687*i
        box(x,275,673,323)
        txt(x+18,302,['Unemployment rate   /   Share of the labour force','Windsor CMA   /   Growth since 2019  (2019 = 100)' if annual else 'Windsor CMA   /   Share of residents aged 15+'][i],12,navy,True)
        ax=fig.add_axes([(x+68)/1400,325/875,565/1400,185/875])
        pairs=[(w[u],'Windsor CMA'),(o[u],'Ontario')] if not i else [(100*w.Employment/w.Employment.iloc[0],'Employment'),(100*w.Population/w.Population.iloc[0],'Population 15+')] if annual else [(w['Employment rate'],'Employment rate'),(w['Participation rate'],'Participation rate')]
        for j,(s,label) in enumerate(pairs):
            if not annual:s=s.tail(12)
            ax.plot(range(len(s)),s.values,label=label,color=[teal,purple if i else orange][j],lw=2.4,marker=['o','s'][j],ms=4)
        ax.set_xticks(range(len(s)),s.index if annual else [pd.Period(p).strftime('%b') for p in s.index])
        ax.tick_params(length=0,labelsize=9,pad=8,colors=grey)
        ax.grid(axis='y',color='#DAE5EB')
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.legend(loc='lower left',bbox_to_anchor=(-.07,1.015),frameon=False,ncol=2,fontsize=10)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        if not (i and annual):ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}%'))
    box(20,611,1360,143)
    txt(39,635,'Regional comparison   /   People aged 15+     •     Annual change in the unemployment rate is in percentage points',11,navy,True)
    box(30,712,1340,33,'#F1F6F7')
    for k,row in enumerate([['Area','Population','Labour force','Employed','Unemployed','Unemp. rate','Emp. rate','Participation','Annual change']]+[[place]+[f'{t.iloc[-1][f]*1000:,.0f}' for f in ['Population','Labour force','Employment','Unemployment']]+[f'{t.iloc[-1][f]:.1f}%' for f in [u,'Employment rate','Participation rate']]+[f'{t.iloc[-1][u]-t.iloc[-(2 if annual else 13)][u]:+.1f} pp'] for place,t in [('Windsor CMA',w),('Ontario',o)]]):
        for n,(x,cell) in enumerate(zip([39,300,450,598,747,890,1025,1177,1356],row)):
            txt(x,666+31*k,cell,10,teal if not k else navy,not k,'right' if n else 'left')
    box(20,767,1360,53,'#075E60')
    delta=a-w.iloc[-(2 if annual else 13)]
    txt(700,793,'Windsor CMA    /    Year over year      •      '+'      •      '.join(f'{s}   {delta[f]*1000:+,.0f}' for s,f in [('Labour force','Labour force'),('Employment','Employment'),('Unemployed','Unemployment')]),12,'white',True,'center')
    txt(30,847,'Statistics Canada   /   '+('14-10-0461-01 and 14-10-0327-01' if annual else '14-10-0459-01   •   Adjacent windows overlap.')+'    /    Ontario includes Windsor CMA.',10,grey)
    txt(1365,847,'DATA PREVIEW',9,grey,True,'right')
    fig.savefig(root/'powerbi'/('annual.png' if annual else 'rolling.png'))
    plt.close(fig)