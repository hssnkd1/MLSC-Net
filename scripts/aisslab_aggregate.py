"""Descriptive analysis of published AISSLab aggregate grade counts.
No patient-level inference, prediction, or independence assumptions.
"""
import csv
import json
from download_data import ROOT

def main():
    with (ROOT/'data'/'aisslab_published_counts.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    grades=('normal','mild','moderate','severe')
    results={}
    totals={k:0 for k in grades}
    for r in rows:
        c={k:int(r[k]) for k in grades}
        if min(c.values())<0 or not sum(c.values()): raise ValueError('Invalid counts')
        n=sum(c.values())
        for k,v in c.items(): totals[k]+=v
        results[r['level']]={'n':n,**c,'any_stenosis_pct':100*(n-c['normal'])/n,
          'moderate_or_severe_pct':100*(c['moderate']+c['severe'])/n,
          'mean_normalized_ordinal_burden':sum(i*c[k] for i,k in enumerate(grades))/(3*n)}
    n=sum(totals.values())
    report={'source':'https://github.com/AISSLab2025/LSS-MRI-AISSLab-Dataset',
      'dataset_doi':'10.17632/rgb77xm3jf.4','n_annotations':n,'grade_totals':totals,
      'by_level':results,'any_stenosis_pct':100*(n-totals['normal'])/n,
      'moderate_or_severe_pct':100*(totals['moderate']+totals['severe'])/n,
      'mean_normalized_ordinal_burden':sum(i*totals[k] for i,k in enumerate(grades))/(3*n),
      'scope':'Published aggregate annotation counts transcribed from official README table. No patient-level records accessed; not independent validation or direct neural compression. Ordinal score assumes equally spaced research categories.'}
    out=ROOT/'results'/'aisslab_aggregate.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__': main()
