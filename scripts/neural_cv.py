"""Fixed small MLP benchmarks on reference-mask geometry, grouped by patient.
No test-fold tuning, no image-level or diagnostic claims.
"""
import json
import warnings
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from download_data import ROOT
from multilevel_cv import design,GEO,score

SEEDS=(2026,2027,2028)

def main():
    d=design(pd.read_csv(ROOT/'data'/'processed'/'geometry.csv'))
    if set(d.herniation.unique())!={0,1}: raise ValueError('Invalid labels')
    y=d.herniation.to_numpy()
    groups=d.patient.to_numpy()
    near=[c for c in d if '_neighbor_' in c]
    local=['level']+GEO
    full=local+near
    reduced=['level',GEO[0],GEO[2]]+[c for c in near if GEO[1] not in c]
    configs={'logistic_full':(full,'logistic'),
             'logistic_reduced':(reduced,'logistic'),
             'mlp_local':(local,'mlp'),
             'mlp_multilevel':(full,'mlp'),
             'mlp_multilevel_reduced':(reduced,'mlp')}
    splits=list(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=2026).split(d,y,groups))
    predictions={}; reports={}
    for name,(cols,kind) in configs.items():
        seeds=SEEDS if kind=='mlp' else (2026,)
        runs=[]; nonconverged=0
        for seed in seeds:
            p=np.full(len(d),np.nan)
            for tr,te in splits:
                if set(groups[tr]) & set(groups[te]): raise ValueError('Patient leakage')
                if len(set(y[tr]))!=2 or len(set(y[te]))!=2: raise ValueError('Single-class fold')
                # Fixed architecture and L2 penalty, no validation on held-out patients.
                est=MLPClassifier(hidden_layer_sizes=(16,8),activation='tanh',
                    solver='lbfgs',alpha=10.0,max_iter=500,max_fun=20000,
                    random_state=seed) if kind=='mlp' else LogisticRegression(C=1,max_iter=2000)
                model=make_pipeline(SimpleImputer(strategy='median',add_indicator=True),StandardScaler(),est)
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter('always',ConvergenceWarning)
                    model.fit(d.iloc[tr][cols],y[tr])
                    nonconverged+=sum(issubclass(w.category,ConvergenceWarning) for w in caught)
                p[te]=model.predict_proba(d.iloc[te][cols])[:,1]
            if not np.isfinite(p).all(): raise ValueError('Missing OOF predictions')
            runs.append(p)
        p=np.mean(runs,axis=0)
        predictions[name]=p
        reports[name]={'pooled_oof':score(y,p),'per_seed':[{'seed':s,**score(y,q)} for s,q in zip(seeds,runs)],
                       'convergence_warnings':int(nonconverged)}
    ids=np.unique(groups); ix={g:np.flatnonzero(groups==g) for g in ids}
    rng=np.random.default_rng(2026); draws={n:[] for n in predictions}
    pairs=[('mlp_multilevel','mlp_local'),('mlp_multilevel','logistic_full'),('mlp_multilevel_reduced','logistic_reduced')]
    delta={a+'_minus_'+b:[] for a,b in pairs}
    for _ in range(1000):
        idx=np.concatenate([ix[g] for g in rng.choice(ids,len(ids),replace=True)])
        if len(set(y[idx]))!=2: continue
        v={n:score(y[idx],p[idx]) for n,p in predictions.items()}
        for n in predictions: draws[n].append(v[n])
        for a,b in pairs: delta[a+'_minus_'+b].append(v[a]['roc_auc']-v[b]['roc_auc'])
    for n,r in reports.items():
        r['patient_cluster_bootstrap_95ci']={k:np.quantile([x[k] for x in draws[n]],[.025,.975]).tolist() for k in r['pooled_oof']}
    report={'n_patients':len(ids),'n_discs':len(d),'n_positive':int(y.sum()),
            'architecture':{'hidden_layers':[16,8],'activation':'tanh','solver':'lbfgs','alpha':10.0,'seeds':list(SEEDS)},
            'models':reports,'paired_auc_differences':{a+'_minus_'+b:{'estimate':reports[a]['pooled_oof']['roc_auc']-reports[b]['pooled_oof']['roc_auc'],'ci95':np.quantile(delta[a+'_minus_'+b],[.025,.975]).tolist()} for a,b in pairs},
            'scope':'Exploratory same-cohort grouped CV with fixed architecture; reduced feature set motivated by prior same-cohort ablation. Not independent validation. Bootstrap on fixed predictions. Reference mask geometry, not raw images or direct neural compression.'}
    (ROOT/'results'/'neural_cv.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
