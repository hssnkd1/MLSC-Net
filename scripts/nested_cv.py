"""Nested patient-grouped CV with inner-only feature and regularization selection.
Exploratory reanalysis of an already studied cohort, not independent validation.
"""
import json
from collections import Counter
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from multilevel_cv import design, GEO, score
from download_data import ROOT

def model(c):
    return make_pipeline(SimpleImputer(strategy='median',add_indicator=True),
                         StandardScaler(),LogisticRegression(C=c,max_iter=2000))

def folds(d,y,g,n,seed):
    out=list(StratifiedGroupKFold(n_splits=n,shuffle=True,random_state=seed).split(d,y,g))
    for tr,te in out:
        if set(g[tr]) & set(g[te]) or len(set(y[tr]))!=2 or len(set(y[te]))!=2:
            raise ValueError('Invalid group split or single-class fold')
    return out

def main():
    d=design(pd.read_csv(ROOT/'data'/'processed'/'geometry.csv'))
    y=d.herniation.to_numpy(); g=d.patient.to_numpy()
    if set(y)!={0,1}: raise ValueError('Invalid labels')
    near=[k for k in d if '_neighbor_' in k]
    options={'level':{'level':['level']},
             'local':{'full':['level']+GEO,'reduced':['level',GEO[0],GEO[2]]},
             'multilevel':{'full':['level']+GEO+near,
                 'reduced':['level',GEO[0],GEO[2]]+[k for k in near if GEO[1] not in k]}}
    grid=(.01,.1,1.,10.)
    outer=folds(d,y,g,5,2026)
    preds={k:np.full(len(d),np.nan) for k in options}
    selected={k:[] for k in options}
    for fold,(tr,te) in enumerate(outer):
        train=d.iloc[tr].reset_index(drop=True)
        yi=y[tr]; gi=g[tr]
        inner=folds(train,yi,gi,4,2030+fold)
        for name,feature_sets in options.items():
            candidates=[]
            for fs,cols in feature_sets.items():
                for c in grid:
                    p=np.full(len(tr),np.nan)
                    for it,iv in inner:
                        m=model(c);m.fit(train.iloc[it][cols],yi[it])
                        p[iv]=m.predict_proba(train.iloc[iv][cols])[:,1]
                    candidates.append((average_precision_score(yi,p),fs,c))
            ap,fs,c=max(candidates,key=lambda r:(r[0],-r[2],r[1]=='reduced'))
            cols=feature_sets[fs]
            m=model(c);m.fit(d.iloc[tr][cols],y[tr])
            preds[name][te]=m.predict_proba(d.iloc[te][cols])[:,1]
            selected[name].append({'outer_fold':fold+1,'features':fs,'C':c,'inner_ap':float(ap)})
    if not all(np.isfinite(p).all() for p in preds.values()): raise ValueError('Incomplete OOF')
    ids=np.unique(g); ix={k:np.flatnonzero(g==k) for k in ids}
    rng=np.random.default_rng(2026); draws=[]; by={k:[] for k in preds}
    for _ in range(2000):
        idx=np.concatenate([ix[k] for k in rng.choice(ids,len(ids),replace=True)])
        if len(set(y[idx]))<2: continue
        v={k:score(y[idx],p[idx]) for k,p in preds.items()}
        for k in preds: by[k].append(v[k])
        draws.append({m:v['multilevel'][m]-v['local'][m] for m in v['local']})
    results={k:{'pooled_oof':score(y,p),
                'ci95':{m:np.quantile([v[m] for v in by[k]],[.025,.975]).tolist() for m in score(y,p)},
                'selected':selected[k]} for k,p in preds.items()}
    report={'n_patients':len(ids),'n_discs':len(d),'n_positive':int(y.sum()),
            'models':results,'paired_multilevel_minus_local':{m:{'estimate':results['multilevel']['pooled_oof'][m]-results['local']['pooled_oof'][m],
               'ci95':np.quantile([v[m] for v in draws],[.025,.975]).tolist()} for m in score(y,preds['local'])},
            'scope':'Nested CV with feature set and C selection restricted to inner folds. Candidate sets informed by prior analyses on same cohort; not an untouched external test. Bootstrap on fixed OOF predictions.'}
    out=ROOT/'results'/'nested_cv.json';out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
