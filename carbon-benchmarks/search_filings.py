from pathlib import Path
import re,pandas as pd,io,zipfile,glob,urllib.request,hashlib,fitz,concurrent.futures as cf
p=Path(__file__).resolve().parent/'results'
out=p/'filings'
out.mkdir(parents=True,exist_ok=True)
rows=pd.read_csv(p.parent/'data/china_filings.csv',dtype={'code':str})
reg=re.compile(r'配[额額]|履[约約]|清[缴繳]|清算[额額]|碳排放[权權]|碳指标|核[证證]减排量|碳交易|碳资产|CCER|\bCEA\b',re.I)
phys=re.compile(r'\d[\d,.，．]*\s*(?:万|萬|百萬|千|亿|億)?\s*(?:公?[吨噸]|[tT](?=CO|二氧化)|份(?:配额|碳))|(?:单位|單位)[:：]?\s*(?:万|萬)?[吨噸]')
def run(r):
 f=out/(r.id+'.pdf')
 try:
  if not f.exists():f.write_bytes(urllib.request.urlopen(r.url,timeout=15).read())
  assert hashlib.sha256(f.read_bytes()).hexdigest()==r.pdf_hash
  lines=[];d=fitz.open(f); img=[]
  for pg,page in enumerate(d):
   b=''.join(page.get_text('text',sort=True).split());marks=list(reg.finditer(b));quant=list(phys.finditer(b))
   if len(b)<30 and page.get_images():img.append(str(pg+1))
   for m in marks:
    nearest=min(quant,key=lambda k:abs(k.start()-m.start()),default=None)
    if nearest and abs(nearest.start()-m.start())<=220:
     l=min(m.start(),nearest.start());h=max(m.end(),nearest.end());lines.append((r.id,pg+1,m.group(),nearest.group(),b[max(0,l-50):h+50]))
  return (r.id,'ok',len(d),','.join(img),lines)
 except Exception as e:return (r.id,str(e),0,'',[])
with cf.ThreadPoolExecutor(4) as ex:ds=list(ex.map(run,rows.itertuples()))
pd.DataFrame([r[:4] for r in ds],columns=['id','status','pages','image_pages']).to_csv(p/'all_status.csv',index=False)
a=pd.DataFrame([l for r in ds for l in r[4]],columns=['id','page','term','quantity','context']).drop_duplicates(['id','page','quantity','context']);a.to_csv(p/'all_candidates.csv',index=False)
print(pd.Series([x[1] for x in ds]).value_counts().to_dict(),len(a),a.id.nunique())

if any(r[1]!='ok' for r in ds): raise SystemExit('Incomplete corpus. Inspect results/all_status.csv and retry failed downloads.')
