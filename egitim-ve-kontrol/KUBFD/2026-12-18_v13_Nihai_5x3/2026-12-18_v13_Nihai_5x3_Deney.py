from pathlib import Path
import sys,os,json,gzip
B=Path(__file__).resolve().parent
R=B.parents[1]
F=R/'Bilimsel_Revizyon/Final_20261116'
def out(s):return B/(B.name+'_'+s)
sys.path[:0]=[str(R/'.runtime'),str(F)]
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']: os.environ[k]='1'
import pandas as pd,numpy as np
d=pd.read_csv(F/'semaglutide_FAERS_cleaned.csv')
assert d.report_id.is_unique and d.serious.isin([1,2]).all()
g=d.country.fillna('BOŞ').str.upper().str.strip()
ok=g.str.fullmatch('[A-Z]{2}') & g.ne('EU')
import hashlib,concurrent.futures as cf,warnings
from deney_yenile import *
from sklearn.model_selection import GroupKFold
from sklearn.exceptions import ConvergenceWarning
from analiz import metrics
spec=json.loads(out('Plan.json').read_text())
assert hashlib.sha256((F/'semaglutide_FAERS_cleaned.csv').read_bytes()).hexdigest()==spec['data_sha256']
X=prepare_features(d);Z=X.drop(columns='country_clean')
y=d.serious.map({1:1,2:0})
tr,te=train_test_split(np.arange(len(d)),test_size=.2,stratify=y,random_state=42)
idx=np.flatnonzero(ok)
folds=[(idx[a],idx[b]) for a,b in GroupKFold(5).split(idx,groups=g.iloc[idx])]
assert all(not set(g.iloc[a])&set(g.iloc[b]) for a,b in folds)
import sqlite3,io,datetime,msvcrt,traceback
from importlib.metadata import version
assert len(tr)+len(te)==len(d) and len(idx)==ok.sum()
previous=pd.read_csv(F/'sonuclar/tum_test_tahminleri.csv')
assert np.array_equal(previous.row,te) and np.array_equal(previous.report_id,d.report_id.iloc[te])
assert np.array_equal(previous.y,y.iloc[te])
def split(rows,k):
 return [(rows[a],rows[b]) for a,b in StratifiedKFold(k,shuffle=True,random_state=42).split(rows,y.iloc[rows])]
outer=split(tr,5)+[(tr,te)]
inner=[split(a,3) for a,b in outer]
sha=hashlib.sha256()
for (a,b),sub in zip(outer,inner):
 assert not np.intersect1d(a,b).size and not np.intersect1d(a,te).size
 assert np.array_equal(np.sort(np.concatenate([v for u,v in sub])),np.sort(a))
 for u,v in [(a,b)]+sub:
  assert not np.intersect1d(u,v).size
  sha.update(u.tobytes());sha.update(v.tobytes())
 for u,v in sub:assert np.array_equal(np.sort(np.r_[u,v]),np.sort(a))
assert np.array_equal(np.sort(np.concatenate([v for u,v in outer[:5]])),np.sort(tr))
names=list(spec['grid'])
for n in names:
 q=spec['candidates'][n]
 assert len(q)==len({json.dumps(p,sort_keys=True) for p in q})==10
 for k,vals in spec['grid'][n].items():assert {str(p[k]) for p in q}==set(map(str,vals))
assert all(p['max_iter']==500 and p['early_stopping'] for p in spec['candidates']['MLP'])
v12=next(B.parent.glob('*v12*'))
ref=next(v12.glob('*_Sonuc.csv'))
grp=pd.read_csv(ref).query('experiment == 3')
assert len(grp)==25 and grp.roc_auc.notna().all()
for k,(a,b) in enumerate(folds,1):
 h=grp[grp.fold==k]
 assert set(h.model)==set(names) and (h.n==len(b)).all() and ((h.TN+h.FP)==int((y.iloc[b]==0).sum())).all()
def fingerprint():
 files=[Path(__file__),F/'analiz.py',F/'deney_yenile.py',out('Plan.json'),out('Protokol.txt'),ref]
 return dict(files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},data=spec['data_sha256'],splits=sha.hexdigest(),python=sys.version,versions={n:version(n) for n in ['scikit-learn','numpy','pandas','scipy','catboost','lightgbm','xgboost']})
def test(job):
 o,n,e,j,k,s=job
 p=spec['candidates'][n][j]
 a,b=inner[o-1][k-1] if k else outer[o-1]
 x=X if e==1 else Z
 u,v=x.iloc[a],x.iloc[b];t=y.iloc[a]
 cats=[c for c in CAT if c in x];nums=[c for c in x if c not in cats]
 with threadpool_limits(limits=1),warnings.catch_warnings(record=True) as ww:
  warnings.simplefilter('always')
  if n=='CatBoost':
   model=CatBoostClassifier(**p,random_seed=s,thread_count=1,verbose=False,allow_writing_files=False)
   model.fit(u,t,cat_features=cats);pr=model.predict_proba(v)[:,1]
  elif n in ['LightGBM','XGBoost']:
   m=FoldModel(n,p);m.vocab={c:sorted(u[c].unique().tolist()) for c in cats}
   m.model=XGBClassifier(**p,n_jobs=1,random_state=s,tree_method='hist',enable_categorical=True,feature_types=['c' if c in cats else 'q' for c in x],eval_metric='auc') if n=='XGBoost' else LGBMClassifier(**p,n_jobs=1,random_state=s,subsample=.8,subsample_freq=1,verbosity=-1)
   m.model.fit(m.encode(u),t.to_numpy());pr=m.predict_proba(v)[:,1]
  else:
   pre=ColumnTransformer([('num',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),nums),('cat',OneHotEncoder(handle_unknown='ignore',min_frequency=20),cats)])
   model=LogisticRegression(**p,solver='liblinear',max_iter=2000,random_state=s) if n!='MLP' else MLPClassifier(**p,random_state=s,validation_fraction=.1,n_iter_no_change=10)
   pipe=make_pipeline(pre,model).fit(u,t);pr=pipe.predict_proba(v)[:,1]
  r=dict(outer=o,model=n,experiment=e,candidate=j+1,fold=k,seed=s,epochs=model.n_iter_ if n=='MLP' else 0,convergence=sum(issubclass(w.category,ConvergenceWarning) for w in ww),train=len(a),**metrics(y.iloc[b],pr))
  assert np.isfinite(r['roc_auc'])
  if o==6 and k==0 and s==42:
   trained=model if n=='CatBoost' else m if n in ['XGBoost','LightGBM'] else pipe
   dest=out('D%d_%s.joblib'%(e,n.replace(' ','_')))
   tmp=dest.with_suffix('.part')
   joblib.dump(trained,tmp,compress=1);tmp.replace(dest)
  return r,None if k else np.asarray(pr,dtype='<f8').tobytes()
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def progress(tag,done,note):
 txt=f'{now()} | {tag} | {done}/1884 | {note}'
 print(txt,flush=True)
 with out('Gunluk.txt').open('a',encoding='utf8') as h:h.write(txt+'\n')
def run():
 lock=out('Kilit.lock').open('a+b')
 lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 stamp=out('Sabit.json')
 if '--freeze' in sys.argv:
  assert not stamp.exists()
  stamp.write_text(json.dumps(dict(date=now(),config=fingerprint()),indent=2),encoding='utf8')
  grp.to_csv(out('D3.csv'),index=False)
  print('OK',len(tr),len(te),[(len(a),len(b),len(sub[0][0])) for (a,b),sub in zip(outer,inner)],len(grp),sha.hexdigest())
  return
 assert json.loads(stamp.read_text())['config']==fingerprint()
 db=sqlite3.connect(out('Kayit.sqlite'))
 db.execute('CREATE TABLE IF NOT EXISTS fits (id TEXT PRIMARY KEY, result TEXT NOT NULL, probs BLOB)')
 cache={key:json.loads(v) for key,v in db.execute('SELECT id,result FROM fits')}
 progress('BASLADI',len(cache),f'PID {os.getpid()} | 5x3 | 65620 + 16406')
 def batch(pool,jobs):
  todo={pool.submit(test,z):z for z in jobs if str(z) not in cache}
  for task in cf.as_completed(todo):
   z=todo[task];key=str(z)
   try:r,pr=task.result()
   except Exception:
    progress('HATA',len(cache),key);raise
   with db:db.execute('INSERT INTO fits VALUES(?,?,?)',(key,json.dumps(r,default=lambda x:x.item()),pr))
   cache[key]=r
   progress('KAYIT',len(cache),key+' | n='+str(r['train'])+' | uyari='+str(r['convergence']))
  return [cache[str(z)] for z in jobs]
 def save():
  frame=pd.DataFrame(cache.values())
  frame.sort_values(['outer','model','experiment','candidate','fold','seed']).to_csv(out('Egitimler.csv'),index=False)
  return frame
 with cf.ProcessPoolExecutor(6) as pool:
  for o in range(1,7):
   progress('ARAMA',len(cache),f'Blok {o} | 300 ic egitim')
   jobs=[(o,n,e,j,k,42) for j in range(10) for n in names for k in (1,2,3) for e in (1,2)]
   rows=pd.DataFrame(batch(pool,jobs))
   assert len(rows)==300 and rows.convergence.notna().all()
   scores=rows.groupby(['model','experiment','candidate']).roc_auc.mean()
   final=[(o,n,e,int(scores.loc[n,e].idxmax())-1,0,s) for n in names for e in (1,2) for s in ([42,17,73] if n=='MLP' else [42])]
   batch(pool,final)
   df=save()
   progress('BLOK BITTI',len(cache),str(o))
 assert len(df)==1884
 ev=df.query('fold==0').copy()
 assert len(ev)==84
 keys=['roc_auc','average_precision','f1','accuracy','precision','recall','specificity','brier']
 cv=ev.query('outer<=5 and seed==42')
 cv.groupby(['model','experiment'])[keys].agg(['mean','std']).to_csv(out('DisKatOzet.csv'))
 pair=cv.set_index(['model','outer','experiment'])[keys]
 (pair.xs(1,level=2)-pair.xs(2,level=2)).to_csv(out('EslesmisFark.csv'))
 ev.query('outer==6').to_csv(out('Test.csv'),index=False)
 ev.query("model=='MLP'").groupby(['outer','experiment'])[keys].agg(['mean','std']).to_csv(out('Tohum.csv'))
 preds=[]
 for key,row,raw in db.execute('SELECT id,result,probs FROM fits WHERE probs IS NOT NULL'):
  rec=json.loads(row);ix=outer[rec['outer']-1][1];pr=np.frombuffer(raw,dtype='<f8')
  assert len(ix)==len(pr) and abs(roc_auc_score(y.iloc[ix],pr)-rec['roc_auc'])<1e-10
  preds.append(pd.DataFrame(dict(row=ix,prob=pr,model=rec['model'],experiment=rec['experiment'],outer=rec['outer'],seed=rec['seed'])))
 pd.concat(preds).to_csv(out('Tahminler.csv.gz'),index=False,compression='gzip')
 db.close()
 progress('TAMAMLANDI',len(df),'Kontroller gecti')
if __name__=='__main__':
 try:run()
 except BaseException:
  with out('Hata.txt').open('a',encoding='utf8') as h:traceback.print_exc(file=h)
  raise
