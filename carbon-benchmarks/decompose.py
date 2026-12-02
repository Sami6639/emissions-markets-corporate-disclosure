"""Input columns in the eligible single-year issuer frame: country, sector, scope1, scope2, scope3."""
import pandas as pd
import numpy as np
def measure(frame):
    flag = np.isfinite(frame.scope3) & frame.scope3.ge(0)
    both = np.isfinite(frame.scope1) & frame.scope1.ge(0) & np.isfinite(frame.scope2) & frame.scope2.ge(0)
    flow = pd.crosstab(both, flag).reindex(index=[False,True],columns=[False,True],fill_value=0)
    q=frame.loc[both,['country','sector']].copy()
    q['amount']=(frame.scope1+frame.scope2)[both]
    q['selected']=flag[both]
    q['retained']=q.amount*q.selected
    cells=q.groupby(['country','sector'],dropna=False).agg(n=('selected','size'),k=('selected','sum'),mass=('amount','sum'),retained=('retained','sum'))
    count=q.selected.mean()
    emissions=q.retained.sum()/q.amount.sum()
    standardized=((cells.k/cells.n)*cells.mass).sum()/cells.mass.sum()
    return flow,[count,standardized,emissions,count-standardized,standardized-emissions,count-emissions]
