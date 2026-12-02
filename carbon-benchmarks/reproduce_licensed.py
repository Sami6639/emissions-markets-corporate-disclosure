from construct_frame import primary, frame, OUT as out
import pandas as pd
import numpy as np
base=primary.copy();base['amount']=base['num_TR.CO2DirectScope1']+base['num_TR.CO2IndirectScope2']
paired=set(base.query('year==2015').organization_id)&set(base.query('year==2024').organization_id)
def check(v, year, group, mode):
 v=v[v.s12].copy()
 if mode=='drop_largest':v=v.drop(v.amount.idxmax())
 elif mode=='cap99':v['amount']=v.amount.clip(upper=v.amount.quantile(.99))
 elif mode=='scope1':v['amount']=v['num_TR.CO2DirectScope1']
 elif mode=='scope2':v['amount']=v['num_TR.CO2IndirectScope2']
 flag=v.s3
 # Under random selection within country x sector, holding the number selected per stratum fixed.
 def expected(cols):
  return (v.amount*v.groupby(cols).s3.transform('mean')).sum()/v.amount.sum()
 return dict(year=year,group=group,mode=mode,n=len(v),complete=int(flag.sum()),issuer_share=flag.mean(),mass_share=v.loc[flag,'amount'].sum()/v.amount.sum(),expected_country_sector=expected(['country','economic_sector']),expected_sector=expected(['economic_sector']),median_selected=v.loc[flag,'amount'].median(),median_omitted=v.loc[~flag,'amount'].median())
rows=[]
for y in range(2015,2025):
 for pop,sub in [('all',base),('paired',base[base.organization_id.isin(paired)])]:
  for mode in ['raw','drop_largest','cap99','scope1','scope2']:rows.append(check(sub.query('year==@y'),y,pop,mode))
r=pd.DataFrame(rows);r.to_csv(out/'selection.csv',index=False)
print(r.query("year in [2015,2024] and mode=='raw'").round(4).to_string(index=False))
# Compare endpoints on exactly the same observable emission denominator.
fixed=set(base.query('year==2015 and s12').organization_id)&set(base.query('year==2024 and s12').organization_id)
tests=[]
for y in [2015,2024]:
 v=base[(base.year==y)&base.s12]
 tests.append(check(v[v.organization_id.isin(fixed)],y,'fixed denominator','raw'))
 for col in ['country','economic_sector']:
  for val in sorted(v[col].unique()):
   tests.append(check(v[v[col]!=val],y,'omit '+col+' '+val,'raw'))
 for var in ['num_TR.CO2DirectScope1','num_TR.CO2IndirectScope2']:
  assert v[var].ge(0).all()
pd.DataFrame(tests).to_csv(out/'sensitivity.csv',index=False)
print(pd.DataFrame(tests).query("group=='fixed denominator'")[['year','n','issuer_share','mass_share']])
# Repeat within strata; a reference distribution for composition, not policy assignment.
v=base[(base.year==2024)&base.s12].reset_index(drop=True)
rng=np.random.default_rng(466);tot=v.amount.sum()
grp=[(q.amount.to_numpy(),int(q.s3.sum())) for _,q in v.groupby(['country','economic_sector'])]
sim=np.zeros(5000)
for amounts,k in grp:
 if k==len(amounts):sim+=amounts.sum()
 elif k:
  for start in range(0,len(sim),125):
   draw=rng.random((125,len(amounts))).argpartition(k-1,axis=1)[:,:k]
   sim[start:start+125]+=amounts[draw].sum(axis=1)
sim/=tot
p_obs=v.loc[v.s3,'amount'].sum()/tot
pd.Series({'observed':p_obs,'expected':sum(a.sum()*k/len(a) for a,k in grp)/tot,'q025':np.quantile(sim,.025),'q975':np.quantile(sim,.975),'strata':len(grp),'mixed_strata':sum(0<k<len(a) for a,k in grp)}).to_csv(out/'composition_reference.csv')
results=[]
for y in [2015,2024]:
 for group,q in [('China',base[base.country=='China']),('Outside China',base[base.country!='China'])]:
  v=q[q.year==y]
  results.append(check(v,y,group,'raw'))
pd.DataFrame(results).to_csv(out/'china_geography.csv',index=False)


import random
samples=[]
for flag in [False,True]:
 g=frame[frame.s3==flag].sort_values('organization_id')
 ids=random.Random(20261202+int(flag)).sample(range(len(g)),60)
 v=g.iloc[ids].copy();v['N_h']=len(g);v['probability']=60/len(g);samples.append(v)
sample=pd.concat(samples)
sample[['name','year','date','country','s3','N_h','probability']].to_csv(out/'private_sampling_key.csv',index=False)
sample[['name','country','year','date']].sample(frac=1,random_state=123).to_csv(out/'global_review.csv',index=False)

# Paired fiscal endpoints (Tables S1 and S2).
early = base[base.year.eq(2015)].set_index('organization_id')
late = base[base.year.eq(2024)].set_index('organization_id')
ids = sorted(early.index.intersection(late.index))
early, late = early.loc[ids], late.loc[ids]
for field in ['s12', 's3']:
    first, last = early[field], late[field]
    print(field, len(ids), first.sum(), last.sum(), (~first & last).sum(), (first & ~last).sum())
change = late[['s12','s3']].astype(int) - early[['s12','s3']].astype(int)
print(change.groupby(late.economic_sector).agg(['size','mean']))
# Between- and within-group differences in percentage points (Table 2).
eligible = base.loc[base.year.eq(2024) & base.s12]
observed = eligible.loc[eligible.s3, 'amount'].sum() / eligible.amount.sum()
for fields in [['country'], ['economic_sector'], ['country','economic_sector']]:
    standardized = eligible.amount.dot(eligible.groupby(fields).s3.transform('mean')) / eligible.amount.sum()
    print(fields, 100*(eligible.s3.mean()-standardized), 100*(standardized-observed))
