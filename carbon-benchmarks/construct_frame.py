"""Build an audit-ready disclosure panel. No outcome regressions in this stage."""
from pathlib import Path
import pandas as pd
import numpy as np
import json, hashlib, datetime, re

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
RAW=ROOT/'raw'; SRC=ROOT/'licensed_inputs'
aliases={'United States of America':'United States','Korea; Republic (S. Korea)':'South Korea','Russian Federation':'Russia','Turkey':'Türkiye','Czech Republic':'Czechia','Slovak Republic':'Slovakia','Vietnam':'Viet Nam'}
EU2005=['Austria','Belgium','Cyprus','Czechia','Denmark','Estonia','Finland','France','Germany','Greece','Hungary','Ireland','Italy','Latvia','Lithuania','Luxembourg','Malta','Netherlands','Poland','Portugal','Slovakia','Slovenia','Spain','Sweden','United Kingdom']
EUother={'Bulgaria':2007,'Romania':2007,'Croatia':2013,'Iceland':2008,'Liechtenstein':2008,'Norway':2005}
EUFAMILY=set(EU2005)|set(EUother)|{'Switzerland'}
frames=[]
for name in ['environment_energy_metrics.parquet','reported_emissions.parquet']:
 d=pd.read_parquet(SRC/name);d['input_file']=name;frames.append(d)
d=pd.concat(frames,ignore_index=True)
d['country']=d.country.replace(aliases)
d['date']=pd.to_datetime(d.period_end,errors='coerce')
d['calendar_year']=d.date.dt.year
key=['organization_id','fiscal_year','field']
# Exact field values and fiscal endpoints must agree across duplicate instruments.
dups=d.groupby(key,dropna=False).agg(n=('field','size'),nv=('value_text','nunique'),np=('period_end','nunique'))
bad=dups[(dups.nv>1)|(dups.np>1)].reset_index()
bad.to_csv(OUT/'conflicting_field_keys.csv',index=False)
if len(bad):
 d=d.merge(bad[key].assign(conflict=1),on=key,how='left');d=d[d.conflict.isna()].drop(columns='conflict')
d=d.sort_values(['organization_id','fiscal_year','field','ric'],na_position='last').drop_duplicates(key)
idcols=['organization_id','name','country','economic_sector','industry_group','isin','lei','ric']
idconf=d.groupby('organization_id')[['country','economic_sector','industry_group']].nunique(dropna=True)
unstable=idconf[(idconf>1).any(axis=1)].index.tolist()
idconf.loc[unstable].to_csv(OUT/'ambiguous_identity_counts.csv')
identity=d.sort_values('fiscal_year').groupby('organization_id')[idcols[1:]].last().reset_index()
identity.to_csv(OUT/'organization_identity_private.csv',index=False)
fykey=['organization_id','fiscal_year']
periods=d.groupby(fykey).agg(date=('date','first'),date_n=('date','nunique'))
pv=d.pivot(index=fykey,columns='field',values='value_numeric')
pt=d.pivot(index=fykey,columns='field',values='value_text')
panel=periods.join(pv.add_prefix('num_')).join(pt[['TR.PolicyWaterEfficiency','TR.PolicyEnergyEfficiency']].add_prefix('txt_')).reset_index().merge(identity,on='organization_id',validate='many_to_one')
panel['end_year']=panel.date.dt.year
panel['year']=panel.fiscal_year
panel['anchor_water']=panel['txt_TR.PolicyWaterEfficiency'].isin(['True','False'])
panel['anchor_energy']=panel['txt_TR.PolicyEnergyEfficiency'].isin(['True','False'])
panel['valid_period']=(panel.date_n==1)&panel.year.between(2002,2024)&(panel.end_year-panel.fiscal_year).isin([0,1])
panel['valid_identity']=~panel.organization_id.isin(unstable)&panel.country.notna()&panel.economic_sector.notna()&panel.industry_group.notna()
panel['nonfinancial']=~panel.economic_sector.eq('Financials')
scopes={'s1':'TR.CO2DirectScope1','s2':'TR.CO2IndirectScope2','s3':'TR.CO2IndirectScope3','total':'TR.CO2EmissionTotal'}
for name,field in scopes.items():
 v=panel['num_'+field];panel[name]=np.isfinite(v)&(v>=0)
panel['s12']=panel.s1&panel.s2
panel['s123']=panel.s1&panel.s2&panel.s3
panel['scope_count']=panel[['s1','s2','s3']].sum(axis=1)
panel['intensive']=panel.economic_sector.isin(['Energy','Basic Materials','Utilities']).astype(int)
primary=panel[panel.valid_period & panel.valid_identity & panel.nonfinancial & panel.anchor_water]
assert len(primary)==24937
frame=primary[primary.year.eq(2024)].copy();assert len(frame)==1652

frame.rename(columns={'economic_sector':'sector','num_TR.CO2DirectScope1':'scope1','num_TR.CO2IndirectScope2':'scope2','num_TR.CO2IndirectScope3':'scope3'})[['organization_id','country','sector','scope1','scope2','scope3']].to_csv(OUT/'licensed_frame.csv',index=False)
from decompose import measure
calculation=pd.read_csv(OUT/'licensed_frame.csv')
for label,subset in [('Full',calculation),('Outside China',calculation[calculation.country!='China'])]:
 print(label,measure(subset))
