"""Empirical ordinal first-order dominance of published aggregate stenosis counts."""
import csv,json
from download_data import ROOT

def main():
    with (ROOT/'data'/'aisslab_published_counts.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    result=[]
    for r in rows:
        a=[int(r[k]) for k in ('normal','mild','moderate','severe')]
        n=sum(a)
        if n<=0 or min(a)<0:raise ValueError('Invalid grade counts')
        result.append({'level':r['level'],'n':n,'tail':[sum(a[k:])/n for k in (1,2,3)]})
    lead=next(r for r in result if r['level']=='L4-L5')
    others=[r for r in result if r is not lead]
    report={'source':'data/aisslab_published_counts.csv',
            'version_note':'The 2,979 annotation release is described at https://doi.org/10.17632/rgb77xm3jf.3; later releases may differ. Counts are aggregate annotations, not patients.',
            'thresholds':['any stenosis','moderate or severe','severe'],
            'levels':result,
            'comparison':{'level':lead['level'],'dominates_all_other_levels':all(all(a>b for a,b in zip(lead['tail'],r['tail'])) for r in others),
            'minimum_margin_by_threshold':[v-max(r['tail'][k] for r in others) for k,v in enumerate(lead['tail'])]},
            'scope':'Descriptive empirical first-order stochastic dominance on released aggregate counts, valid for any nondecreasing scoring of ordinal grades; no patient-level significance or inference.'}
    (ROOT/'results'/'ordinal_dominance.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
