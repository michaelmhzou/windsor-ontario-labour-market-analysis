import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
a=pd.read_csv('outputs/tables/annual.csv')
last=int(a.period.max())
ink,grey,blue,orange='#122E46','#40566A','#006C75','#A54112'
plt.rcParams.update({'font.size':11,'text.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#BBC8CF','xtick.color':grey,'ytick.color':grey,'axes.axisbelow':True})
for name,title,panels,limits in [
 ('unemployment','Unemployment rate (% of the labour force)',[('','Unemployment rate')],(4,13)),
 ('rates','Share of residents aged 15 and over (%)',[('Employment rate','Employment rate'),('Participation rate','Participation rate')],(48,68)),
 ('growth','Employment and population aged 15+ (2019 = 100)',[('Windsor CMA','Windsor, Ontario'),('Ontario','Ontario')],(84,118))]:
    fields={'growth':['employment_index','population_index'],'rates':['Employment rate','Participation rate'],'unemployment':['Unemployment rate']}[name]
    values=a[fields].to_numpy()
    limits=(min(limits[0],values.min()-1),max(limits[1],values.max()+1))
    fig,axes=plt.subplots(1,len(panels),figsize=(10,3.75),squeeze=False)
    fig.subplots_adjust(left=.06,right=.925,bottom=.22,top=.77 if len(panels)==1 else .70,wspace=.32)
    fig.text(.015,.90,title,size=14,weight='bold')
    growth=name=='growth'
    for ax,(caption,key) in zip(axes[0],panels):
        for i,(region,label,color) in enumerate(zip(['Windsor, Ontario','Ontario'],['Employment','Population 15+'] if growth else ['Windsor CMA','Ontario'],[blue,orange])):
            s=a[a.region==(key if growth else region)]
            v=s[['employment_index','population_index'][i] if growth else key]
            ax.plot(s.period,v,'--' if i else '-',color=color,marker='s' if i else 'o',lw=2.5,ms=5,label=label)
            offset=(7 if v.iloc[-1]>other else -7) if i and abs(v.iloc[-1]-other)<(limits[1]-limits[0])*.11 else 0
            if not i:
                other=v.iloc[-1]
                second=s.population_index.iloc[-1] if growth else a[a.region=='Ontario'][key].iloc[-1]
                if abs(other-second)<(limits[1]-limits[0])*.11:
                    offset=7 if other>second else -7
            ax.annotate(f'{v.iloc[-1]:.1f}',(last,v.iloc[-1]),xytext=(6,offset),textcoords='offset points',va='center',color=color,weight='bold',clip_on=False)
        ax.set_title(caption,loc='left',weight='bold',fontsize=12,color=ink)
        ax.set(xlim=(2018.9,last+.1),ylim=limits,xticks=sorted(set(range(2019,last+1,1+(last-2019)//8))|{last}))
        ax.grid(axis='y',color='#DEE6EB')
        ax.tick_params(length=0,pad=6,labelsize=10)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.997,.974),frameon=False,ncol=2,fontsize=11)
    fig.text(.015,.035,'Source: Statistics Canada, Labour Force Survey, tables 14-10-0461-01 and 14-10-0327-01. Annual averages.',color=grey,size=9.8)
    fig.savefig('outputs/figures/'+name+'.png',dpi=220)
    plt.close(fig)
