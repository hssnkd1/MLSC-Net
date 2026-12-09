"""Exploratory patient-grouped herniation classification using reference masks.
No clinical grades other than the outcome, no patient ID as predictor.
"""
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from download_data import ROOT

GEO=['disc_volume_mm3','disc_si_extent_mm','canal_si_slab_area_proxy_mm2']

def design(df):
    df=df.copy().sort_values(['patient','level']).reset_index(drop=True)
    if df.duplicated(['patient','level']).any(): raise ValueError('Duplicate patient-level keys')
    for col in GEO:
        for shift in (-1,1):
            other=df[['patient','level',col]].copy()
            other['level']+=shift
            other=other.rename(columns={col:f'{col}_neighbor_{shift}'})
            df=df.merge(other,on=['patient','level'],how='left',validate='one_to_one')
    return df

def score(y,p):
    return {'roc_auc':float(roc_auc_score(y,p)),
            'average_precision':float(average_precision_score(y,p)),
            'brier':float(brier_score_loss(y,p))}

def main():
    df=design(pd.read_csv(ROOT/'data'/'processed'/'geometry.csv'))
    if not set(df.herniation.unique())=={0,1}: raise ValueError('Invalid outcome')
    y=df.herniation.to_numpy(); groups=df.patient.to_numpy()
    level=['level']
    context=[c for c in df if '_neighbor_' in c]
    configs={'level_only':(level,'lr'),'local_geometry':(level+GEO,'lr'),
             'multilevel_geometry':(level+GEO+context,'lr'),
             'random_forest_local':(level+GEO,'rf')}
    splits=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=2026).split(df,y,groups))
    predictions={}; folds=[]
    for train,test in splits:
        assert not set(groups[train]) & set(groups[test])
        if len(set(y[train]))<2 or len(set(y[test]))<2: raise ValueError('Single-class fold')
        folds.append({'train_patients':len(set(groups[train])),'test_patients':len(set(groups[test])),
                      'test_discs':len(test),'test_positive':int(y[test].sum())})
    for name,(cols,kind) in configs.items():
        x=df[cols]; p=np.full(len(df),np.nan)
        for train,test in splits:
            estimator=LogisticRegression(C=1,max_iter=2000) if kind=='lr' else RandomForestClassifier(n_estimators=200,min_samples_leaf=10,random_state=2026,n_jobs=2)
            model=make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler(),estimator)
            model.fit(x.iloc[train],y[train]); p[test]=model.predict_proba(x.iloc[test])[:,1]
        assert np.isfinite(p).all()
        predictions[name]=p
    # Patient-cluster bootstrap on fixed out-of-fold predictions; not a full training uncertainty estimate.
    unique=np.unique(groups); indices={g:np.flatnonzero(groups==g) for g in unique}
    rng=np.random.default_rng(2026)
    draws={n:[] for n in predictions}; delta=[]
    for _ in range(500):
        idx=np.concatenate([indices[g] for g in rng.choice(unique,len(unique),replace=True)])
        if len(set(y[idx]))<2: continue
        for n,p in predictions.items(): draws[n].append(score(y[idx],p[idx]))
        delta.append(roc_auc_score(y[idx],predictions['multilevel_geometry'][idx])-roc_auc_score(y[idx],predictions['local_geometry'][idx]))
    results={}
    for n,p in predictions.items():
        results[n]={'pooled_oof':score(y,p),'patient_cluster_bootstrap_95ci':{k:np.quantile([d[k] for d in draws[n]],[.025,.975]).tolist() for k in score(y,p)}}
    report={'n_patients':len(unique),'n_discs':len(df),'n_positive':int(y.sum()),'folds':folds,
            'models':results,'paired_auc_difference_multilevel_minus_local':{'estimate':score(y,predictions['multilevel_geometry'])['roc_auc']-score(y,predictions['local_geometry'])['roc_auc'],'ci95':np.quantile(delta,[.025,.975]).tolist()},
            'scope':'Exploratory internal CV on reference segmentation geometry, not image-only clinical deployment; no direct neural compression or clinical stenosis labels. Fixed hyperparameters; no external validation.',
            'bootstrap_scope':'Resamples patients on fixed out-of-fold predictions; does not repeat model fitting.'}
    out=ROOT/'results'/'multilevel_cv.json'
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
