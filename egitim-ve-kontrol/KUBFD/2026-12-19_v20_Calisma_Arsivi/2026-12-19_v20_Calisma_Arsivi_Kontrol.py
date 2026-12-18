"""19 Aralık kontrollerinin birleştirilmiş sürümü. Yeniden eğitim yapmaz."""
from pathlib import Path
import os,docx
os.chdir(Path(__file__).resolve().parents[2])
K=Path('KUBFD')
def makale(n):return docx.Document(next(K.glob('*v%d*/*_Makale.docx'%n)))
d=makale(19)
import sys,json,hashlib
sys.path.insert(0,str(Path('.runtime').resolve()))
import pandas as pd,numpy as np
from sklearn.metrics import roc_auc_score
def get(i,s):return next(K.glob('*v%d*/*_%s'%(i,s)))
def fmt(x):return f'{x:.4f}'.replace('.',',')
def stats(x):return fmt(x.mean())+' ± '+fmt(x.std())
def row(i,j):return [c.text for c in d.tables[i-1].rows[j].cells]
file=Path('Bilimsel_Revizyon/Final_20261116/semaglutide_FAERS_cleaned.csv')
plan=json.loads(get(13,'Plan.json').read_text())
assert hashlib.sha256(file.read_bytes()).hexdigest()==plan['data_sha256']
df=pd.read_csv(file);y=df.serious.eq(1)
ev=pd.read_csv(get(13,'Egitimler.csv'));ml=ev.query('model=="MLP"')
print(len(df),sum(y),len(ev),len(ml),ml.epochs.min(),ml.epochs.max(),ml.convergence.sum())
test=pd.read_csv(get(13,'Test.csv'));probs=pd.read_csv(get(13,'Tahminler.csv.gz'),float_precision='round_trip').query('outer==6 and seed==42')
scores=np.load(get(15,'Skorlar.npz'))
duy=pd.read_csv(get(16,'Duyarlilik.csv'),decimal=',',sep=';')
for j,n in enumerate(['Logistic Regression','XGBoost','LightGBM','CatBoost','MLP']):
 vals=[]
 for e in (1,2):
  r=test.query('model==@n and experiment==@e and seed==42').iloc[0]
  pred=probs.query('model==@n and experiment==@e')
  p=scores[str(e)+n];assert np.allclose(pred.prob,p,rtol=0,atol=1e-15)
  t=y.iloc[pred.row].values
  def metrics(th):
   u=p>=th
   a,b,c,h=[int(x.sum()) for x in (~u&~t,u&~t,~u&t,u&t)]
   return [a,b,c,h],[(a+h)/len(u),h/(h+b),h/(h+c),a/(a+b),2*h/(2*h+b+c)]
  cv=ev.query('model==@n and experiment==@e and outer<6 and fold==0 and seed==42').roc_auc
  assert len(cv)==5
  assert row(4,2*j+e)[2:]==[stats(cv),fmt(roc_auc_score(t,p))]+list(map(fmt,metrics(.5)[1])),n
  if n=='MLP':
   z=test.query('model==@n and experiment==@e')
   assert row(5,e)[1:]==[stats(z[k]) for k in ['roc_auc','accuracy','f1']]
  if n=='CatBoost':
   for i in [2*e-1,2*e]:
    rr=row(6,i);counts,met=metrics(float(rr[1].replace(',','.')))
    assert counts==[int(x.replace('.','')) for x in rr[2:6]] and list(map(fmt,met[2:]))==rr[6:]
  vals+=list(map(fmt,duy.query('model==@n and deney==@e and tohum==42').iloc[0][['tam','kalan','dusus']]))
  print(n,e,plan['candidates'][n][int(r.candidate)-1])
 assert row(7,j+1)[1:]==vals

for i,j,changes in [(16,17,[86,104]),(17,18,[2,48,58]),(18,19,[104])]:
 a,b=makale(i),makale(j)
 assert len(a.paragraphs)==len(b.paragraphs)
 assert [k for k,(p,q) in enumerate(zip(a.paragraphs,b.paragraphs)) if p.text!=q.text]==changes
 assert [t._tbl.xml for t in a.tables]==[t._tbl.xml for t in b.tables]
 assert len(b.tables)==7 and len(b.inline_shapes)==3
 print(i,j,'Değişen paragraf indeksleri',changes)
assert len(ev)==1884 and len(ml)==396
m=test.query('experiment==1 and model=="MLP"')
assert set(m.seed)=={17,42,73}
for r in test.query('experiment==1 and model in ["CatBoost","MLP"]').itertuples():
 f=2*r.TP/(2*r.TP+r.FP+r.FN)
 assert abs(f-r.f1)<1e-14
 print(r.model,r.seed,'F1',f)
print('MLP örneklem standart sapması',m.f1.std())
codes=df.country.fillna('')
masks=[codes.eq(c) for c in ['US','GB','CA','JP','TR']]+[codes.str.fullmatch('[A-Z]{2}')&~codes.isin(['US','GB','CA','JP','TR','EU']),codes.eq('EU'),~codes.str.fullmatch('[A-Z]{2}'),df.index>=0]
for i,mask in enumerate(masks,1):
 a=df.loc[mask];n=len(a);s=int(a.serious.eq(1).sum())
 assert [int(x.replace('.','')) for x in row(2,i)[1:4]]==[n,s,n-s]
 assert row(2,i)[4:]==[f'{100*v:.2f}'.replace('.',',') for v in (s/n,(~a.age_years.between(0,120)).mean(),a.route.isna().mean())]
print('Tablo 2 ve 4–7 doğrulandı. Tablo 3 adayları yukarıda listelendi.')
