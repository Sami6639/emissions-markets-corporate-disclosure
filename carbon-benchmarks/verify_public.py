from pathlib import Path
import pandas as pd

data = Path(__file__).resolve().parent / 'data'
audit = pd.read_csv(data / 'issuer_audit.csv')
assert len(audit) == audit.Issuer.nunique() == 120
labels = ['FY issuer aggregate', 'Later document', 'Document qualification', 'Unresolved']
assert audit['Public source status'].value_counts()[labels].tolist() == [38, 10, 48, 24]
assert len(pd.read_csv(data / 'public_vintages.csv')) == 10
china = pd.read_csv(data / 'china_filings.csv', dtype={'code': str})
assert len(china) == china.id.nunique() == 480
case = china.query('treated == 1 and post == 1')
positive = case[case.tonnes.eq(1)]
assert (len(case), len(positive), positive.code.nunique()) == (66, 7, 6)
assert positive.tonnes_page.between(1, positive.pdf_pages).all()
annual = pd.read_csv(data / 'selection.csv')
main = annual.query("year == 2024 and group == 'all' and mode == 'raw'").iloc[0]
assert (main.n, main.complete) == (1554, 1335)
assert round(100*main.mass_share, 2) == 70.10
print('Public aggregate and document-register checks passed.')
