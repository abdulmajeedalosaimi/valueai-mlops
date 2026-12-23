"""ValueAI empirical feasibility. Run from repo root after downloading Stata PUFs.
Only aggregate output is written; no row-level predictions or model weights."""
import json, pathlib, hashlib
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, roc_auc_score, average_precision_score
from scipy.stats import ks_2samp
P=pathlib.Path
NUM=['AGEY1X','TOTEXPY1','OBTOTVY1','ERTOTY1','IPDISY1','RXTOTY1','VPCS2','VMCS2']
CAT=['SEX','RACETHX','POVCATY1','INSCOVY1','RTHLTH2','MNHLTH2','DIABDXY1_M18','HIBPDXY1','CHDDXY1','ASTHDXY1','ARTHDXY1']
OUT=['TOTEXPY2','VPCS4','VMCS4']
VR=['VPCS2','VMCS2','VPCS4','VMCS4']
FLAGS=['YEARIND','ALL5RDS','SAQRDS24','VRFLAG2','VRFLAG4','SAQELIY1','SAQELIY2','DIED','LONGWT','LSAQWT','AGEY2X']
cols=['DUPERSID','DUID']+NUM+CAT+OUT+FLAGS
def describe(s):
 s=s.dropna()
 return dict(n=len(s),mean=s.mean(),sd=s.std(),median=s.median(),p05=s.quantile(.05),p25=s.quantile(.25),p75=s.quantile(.75),p90=s.quantile(.90),p95=s.quantile(.95),p99=s.quantile(.99),min=s.min(),max=s.max(),zero_pct=100*(s==0).mean(),skew=s.skew())
def load(n):
 file=P(f'data/raw/h{n}.dta')
 with pd.io.stata.StataReader(file) as r: labels=r.variable_labels()
 raw=pd.read_stata(file,columns=cols,convert_categoricals=False)
 d=raw.copy()
 for c in NUM+CAT+OUT+['AGEY2X']: d[c]=d[c].mask(d[c]<0)
 adult=d[(d.ALL5RDS==1)&(d.AGEY1X>=18)].copy()
 cost=adult.dropna(subset=['TOTEXPY1','TOTEXPY2'])
 joint=cost[(cost.SAQRDS24==1)&(cost.LSAQWT>0)].dropna(subset=VR)
 out={'rows':len(d),'variables':len(labels),'unique_ids':d.DUPERSID.nunique(),'both_years':int((d.YEARIND==1).sum()),'all5':int((d.ALL5RDS==1).sum()),'all5_adult':len(adult),'cost_n':len(cost),'saq_both_all':int((d.SAQRDS24==1).sum()),'saq_both_adult':int((adult.SAQRDS24==1).sum()),'paired_pcs_adult':len(adult.dropna(subset=['VPCS2','VPCS4'])),'paired_mcs_adult':len(adult.dropna(subset=['VMCS2','VMCS4'])),'joint_n':len(joint),'adult_coverage_pct':100*len(joint)/len(adult),'deaths_all':int((d.DIED==1).sum()),'missing_all':{c:int(d[c].isna().sum()) for c in NUM+CAT+OUT},'missing_adult':{c:int(adult[c].isna().sum()) for c in NUM+CAT+OUT},'missing_joint_features':{c:int(joint[c].isna().sum()) for c in NUM+CAT},'vr_codes':{c:raw[c][raw[c]<0].value_counts().to_dict() for c in VR},'vrflag_joint':{c:joint[c].value_counts().to_dict() for c in ['VRFLAG2','VRFLAG4']},'sex_age_selection':{k:{'age_mean':v.AGEY1X.mean(),'female_pct':100*(v.SEX==2).mean(),'year1_expenditure_mean':v.TOTEXPY1.mean(),'year1_expenditure_median':v.TOTEXPY1.median()} for k,v in [('adult',adult),('joint',joint),('excluded',adult.loc[~adult.index.isin(joint.index)])]},'cost_describe':{c:describe(cost[c]) for c in ['TOTEXPY1','TOTEXPY2']},'joint_describe':{c:describe(joint[c]) for c in NUM+OUT},'joint_weighted_means':{c:float(np.average(joint[c],weights=joint.LSAQWT)) for c in ['TOTEXPY1','TOTEXPY2']+VR},'change':{k:describe(joint[b]-joint[a]) for k,a,b in [('pcs','VPCS2','VPCS4'),('mcs','VMCS2','VMCS4'),('cost','TOTEXPY1','TOTEXPY2')]},'weights':{'joint_ess':joint.LSAQWT.sum()**2/(joint.LSAQWT**2).sum()},'top10_share_cost':100*cost.TOTEXPY2.nlargest(int(np.ceil(.1*len(cost)))).sum()/cost.TOTEXPY2.sum()}
 out['joint_spearman']=joint[NUM+OUT+['RTHLTH2','MNHLTH2']].corr(method='spearman')[OUT].round(4).to_dict()
 out['joint_pearson']=joint[NUM+OUT].corr()[OUT].round(4).to_dict()
 out['adult_cost_corr']=cost[[c for c in NUM if c not in VR]+['TOTEXPY2']].corr(method='spearman')['TOTEXPY2'].to_dict()
 return d,cost,joint,out
def metrics(y,p,w):
 return {'mae':mean_absolute_error(y,p),'rmse':mean_squared_error(y,p)**.5,'r2':r2_score(y,p),'bias':np.mean(p-y),'weighted_mae':mean_absolute_error(y,p,sample_weight=w),'weighted_rmse':mean_squared_error(y,p,sample_weight=w)**.5,'weighted_bias':np.average(p-y,weights=w),'prediction_mean':np.mean(p)}
def eval_models(train,test,features,target,wcol):
 y=train[target].to_numpy(); z=test[target].to_numpy(); w=test[wcol].to_numpy()
 def pre(): return ColumnTransformer([('num',make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler()),[c for c in features if c in NUM]),('cat',make_pipeline(SimpleImputer(strategy='most_frequent',add_indicator=True),OneHotEncoder(handle_unknown='ignore',sparse_output=False)),[c for c in features if c in CAT])])
 prev={'TOTEXPY2':'TOTEXPY1','VPCS4':'VPCS2','VMCS4':'VMCS2'}[target]
 pred={'train_mean':np.full(len(z),y.mean()),'persistence':test[prev].to_numpy()}
 for name,est in [('ridge',Ridge(alpha=10)),('hist_gradient_boosting',HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=15,min_samples_leaf=40,l2_regularization=5,early_stopping=False,random_state=42))]:
  model=make_pipeline(pre(),est); model.fit(train[features],y); p=model.predict(test[features]); pred[name]=np.maximum(p,0) if target=='TOTEXPY2' else p
 res={k:metrics(z,v,w) for k,v in pred.items()}
 # Age-band diagnostic (unweighted); no model selection or clinical use.
 for k,p in pred.items():
  res[k]['age_band_mae']={str(lo)+'-'+str(hi):{'n':int(mask.sum()),'mae':float(mean_absolute_error(z[mask],p[mask]))} for lo,hi in [(18,44),(45,64),(65,85)] if (mask:=((test.AGEY1X>=lo)&(test.AGEY1X<=hi)).to_numpy()).sum()>0}
 if target!='TOTEXPY2':
  baseline=test[prev].to_numpy(); decline=(baseline-z)>=5
  for k,p in pred.items():
   score=baseline-p
   res[k]['decline_5point_auc']=roc_auc_score(decline,score)
   res[k]['decline_5point_ap']=average_precision_score(decline,score)
  res['decline_5point_rate']=float(decline.mean())
 if target=='TOTEXPY2':
  t=float(np.quantile(y,.9)); truth=z>=t
  for k,p in pred.items():
   res[k].update(auroc=roc_auc_score(truth,p),average_precision=average_precision_score(truth,p))
  res['high_cost_threshold']=t; res['high_cost_test_rate']=float(truth.mean())
 return res
a,ac,aj,ar=load(252); b,bc,bj,br=load(257)
res={'panel27':ar,'panel28':br,'cross_panel_person_overlap':len(set(a.DUPERSID)&set(b.DUPERSID)),'cross_panel_dwelling_overlap':len(set(a.DUID)&set(b.DUID)), 'drift_shared_calendar_2023':{},'models':{}}
for c,d in [('TOTEXPY2','TOTEXPY1'),('VPCS4','VPCS2'),('VMCS4','VMCS2')]:
 x=aj[c]; y=bj[d]; res['drift_shared_calendar_2023'][c]={'panel27_mean':float(x.mean()),'panel28_mean':float(y.mean()),'ks_statistic':float(ks_2samp(x,y).statistic),'median27':float(x.median()),'median28':float(y.median())}
res['models']['joint_cost_without_vr12']=eval_models(aj,bj,[c for c in NUM+CAT if c not in VR],'TOTEXPY2','LSAQWT')
res['models']['adult_cost']=eval_models(ac,bc,[c for c in NUM+CAT if c not in VR], 'TOTEXPY2','LONGWT')
for target in OUT: res['models']['joint_'+target]=eval_models(aj,bj,NUM+CAT,target,'LSAQWT')
# Sensitivity: outcome timing stricter: health predictors restricted to R2, except fixed demographics/age proxy.
for target in ['VPCS4','VMCS4']:
 res['models']['round2_only_'+target]=eval_models(aj,bj,['AGEY1X','SEX','RACETHX','RTHLTH2','MNHLTH2','VPCS2','VMCS2'],target,'LSAQWT')
P('reports').mkdir(exist_ok=True)
P('reports/feasibility_metrics.json').write_text(json.dumps(res,indent=2,default=lambda x: x.item() if isinstance(x,np.generic) else str(x),allow_nan=False))
print('Saved aggregate metrics.')
