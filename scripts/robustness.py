"""Exploratory association and sensitivity analysis on verified mask geometry.
Patient-cluster bootstrap; no patient-level data published.
"""
import json
import numpy as np
import pandas as pd
from download_data import ROOT
from multilevel_cv import design, GEO, score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

AREA=GEO[2]

def adjusted_effect(df, n_boot=2000):
    d=df.loc[df[AREA].notna() & (df[AREA]>0)].copy()
    y=np.log(d[AREA].to_numpy())
    h=d.herniation.to_numpy()
    lev=d.level.to_numpy()
    groups=d.patient.to_numpy()
    levels=sorted(d.level.unique())
    x=np.column_stack([np.ones(len(d)),h]+[(lev==l).astype(float) for l in levels[1:]])
    def effect(idx):
        z=x[idx]
        if np.linalg.matrix_rank(z)<z.shape[1]:
            return None
        coef=np.linalg.lstsq(z,y[idx],rcond=None)[0][1]
        return float(100*np.expm1(coef))
    estimate=effect(np.arange(len(d)))
    if estimate is None: raise ValueError('Rank deficient observed design')
    ids=np.unique(groups)
    index={g:np.flatnonzero(groups==g) for g in ids}
    rng=np.random.default_rng(2026)
    boot=[]
    for _ in range(n_boot):
        idx=np.concatenate([index[g] for g in rng.choice(ids,len(ids),replace=True)])
        v=effect(idx)
        if v is not None: boot.append(v)
    if len(boot)<.95*n_boot: raise ValueError('Too many rank deficient bootstrap samples')
    return {'n_patients':len(ids),'n_discs':len(d),'n_herniated':int(h.sum()),
            'adjusted_geometric_mean_difference_pct':estimate,
            'patient_cluster_bootstrap_ci95_pct':np.quantile(boot,[.025,.975]).tolist(),
            'valid_bootstrap':len(boot)}

def sensitivity_cv(df):
    y=df.herniation.to_numpy(); groups=df.patient.to_numpy()
    splits=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=2026).split(df,y,groups))
    configs={'level_only':['level'],'local_full':['level']+GEO,
             'local_without_si_extent':['level',GEO[0],AREA],
             'multilevel_full':['level']+GEO+[c for c in df if '_neighbor_' in c],
             'multilevel_without_si_extent':['level',GEO[0],AREA]+[c for c in df if '_neighbor_' in c and GEO[1] not in c]}
    result={}
    for name,cols in configs.items():
        p=np.full(len(df),np.nan)
        for tr,te in splits:
            if set(groups[tr]) & set(groups[te]): raise ValueError('Group leakage')
            if len(set(y[tr]))!=2 or len(set(y[te]))!=2: raise ValueError('Single class fold')
            model=make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler(),LogisticRegression(C=1,max_iter=2000))
            model.fit(df.iloc[tr][cols],y[tr])
            p[te]=model.predict_proba(df.iloc[te][cols])[:,1]
        if not np.isfinite(p).all(): raise ValueError('Incomplete OOF predictions')
        result[name]=score(y,p)
    return {'n_patients':len(set(groups)),'n_discs':len(df),'n_herniated':int(y.sum()),'models':result}

def main():
    raw=pd.read_csv(ROOT/'data'/'processed'/'geometry.csv')
    if raw.duplicated(['patient','level']).any() or set(raw.herniation.unique())!={0,1}:
        raise ValueError('Invalid input')
    all_levels=design(raw)
    # Exclude level 1 before building neighbors, to remove its geometry entirely.
    upper=design(raw.loc[raw.level!=1])
    missing=raw.groupby('level')[AREA].agg(['size','count'])
    report={'association_all_levels':adjusted_effect(raw),
            'association_exclude_level_1':adjusted_effect(raw.loc[raw.level!=1]),
            'cv_all_levels':sensitivity_cv(all_levels),
            'cv_exclude_level_1':sensitivity_cv(upper),
            'canal_availability_by_level':{str(k):{'total':int(r['size']),'available':int(r['count'])} for k,r in missing.iterrows()},
            'interpretation':'Association, not causal effect or direct neural compression. Complete-case log area; adjustment for relative level only. Sensitivity models fixed hyperparameters and internal grouped cross-validation. No external validation.'}
    out=ROOT/'results'/'robustness.json'
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':
    main()
