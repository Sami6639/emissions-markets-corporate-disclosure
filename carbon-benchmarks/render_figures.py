from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZIP_DEFLATED
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
root=Path(__file__).resolve().parent
o=root/'generated'
o.mkdir(exist_ok=True)
def read(name): return pd.read_csv(root/'data'/name)
v=read('selection.csv');g=read('china_geography.csv').query('year==2024');base=v.query("group=='all' and year==2024").set_index('mode');hist=v.query("group=='all' and mode=='raw'")
assert (base.loc['raw',['n','complete']].values==[1554,1335]).all()
a,b='#164969','#A13F13'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':'#202c36','legend.frameon':False,'savefig.facecolor':'white'})
def save(f,i):
 f.savefig(o/f'Figure_{i}.png',dpi=400);plt.close(f)
f,ax=plt.subplots(figsize=(6,3.2));f.subplots_adjust(left=.22,right=.94,top=.81,bottom=.23)
for j,(k,c,m,lab) in enumerate([('issuer_share',a,'o','Companies'),('mass_share',b,'s','Operational emissions')]):
 vals=[base.at['raw',k],*g[k].values];ys=np.arange(3)+(j-.5)*.29
 ax.scatter(vals,ys,color=c,marker=m,s=47,label=lab,zorder=3)
 for x,y in zip(vals,ys):ax.text(x-.017,y,f'{100*x:.1f}%',ha='right',va='center',fontsize=9,color=c)
ax.set(yticks=range(3),yticklabels=['All issuers','China','Outside China'],xlim=(0,1),ylim=(2.4,-.45),xlabel='Share retained');ax.xaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='x',alpha=.2);ax.legend(loc='lower center',bbox_to_anchor=(.45,1.01),ncol=2);save(f,1)
f,ax=plt.subplots(figsize=(6,3.15));f.subplots_adjust(left=.315,right=.92,top=.96,bottom=.22)
labels=['Reported Scope 1 + 2','Largest issuer omitted','Weights capped at 99th percentile','Scope 1 weights','Scope 2 weights']
for y,(x,lab) in enumerate(zip(base.loc[['raw','drop_largest','cap99','scope1','scope2'],'mass_share'],labels)):
 ax.barh(y,x,color=a if y==0 else '#7395a8',height=.53);ax.text(x+.018,y,f'{x:.2%}',va='center',fontsize=9)
ax.set(yticks=range(5),yticklabels=labels,xlim=(0,1),ylim=(4.55,-.55),xlabel='Share of weighted emissions retained');ax.tick_params(axis='y',length=0,labelsize=8.5);ax.xaxis.set_major_formatter(PercentFormatter(1));save(f,3)

# Historical coverage and the fixed endpoint comparison (Figure 2).
plt.rcdefaults()
data = hist.sort_values('year')[['year','issuer_share','mass_share']].to_numpy()
fixed = read('sensitivity.csv').query("group == 'fixed denominator' and mode == 'raw'").set_index('year').loc[[2015, 2024]]
assert fixed.n.eq(650).all()
c=['#164969','#A13F13']; fig,(a,b)=plt.subplots(1,2,figsize=(7.3,2.9),gridspec_kw={'width_ratios':[1.55,1]});fig.subplots_adjust(left=.085,right=.985,bottom=.18,top=.72,wspace=.33)
for i,(s,l) in enumerate(zip(['o','s'],['Companies','Operational emissions'])):
 a.plot(data[:,0],100*data[:,i+1],marker=s,color=c[i],label=l,lw=1.7,ms=3)
for ax,title in [(a,'A   Annual peer groups'),(b,'B   Fixed group of 650 issuers')]:
 ax.set_title(title,loc='left',fontsize=9,fontweight='bold',pad=7);ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=8);ax.set_axisbelow(True);ax.grid(axis='y',alpha=.17)
a.set(ylim=(40,100),xticks=[2015,2018,2021,2024],ylabel='Share retained (%)',xlabel='Fiscal year')
for i,vals in enumerate((100 * fixed[['issuer_share','mass_share']]).round(2).to_numpy().T):
 x=np.arange(2)+(i-.5)*.38
 b.bar(x,vals,.35,color=c[i]); 
 for k,v in zip(x,vals):b.text(k,v+2,f'{v:.2f}',ha='center',fontsize=7)
b.set(ylim=(0,108),yticks=[0,25,50,75,100],xticks=[0,1],xticklabels=['2015','2024'],xlabel='Fiscal year')
fig.legend(*a.get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False,fontsize=9);fig.savefig(o/'Figure_2.png',dpi=320);plt.close(fig)
