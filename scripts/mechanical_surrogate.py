"""Dimensionless Euler-Bernoulli/Winkler surrogate, NOT a clinical nerve model.
Simply supported ends; imposed transverse loads, no contact or tissue calibration.
"""
import json
import numpy as np
from scipy.fft import dst,idst
from download_data import ROOT

def solve(n,k,q):
    # n intervals, interior points; squared Dirichlet Laplacian imposes w=w''=0.
    x=np.arange(1,n)/n
    lam=4*n*n*np.sin(np.pi*np.arange(1,n)/(2*n))**2
    u=idst(dst(q(x),type=1,norm='ortho')/(lam**2+k),type=1,norm='ortho')
    curvature=-idst(lam*dst(u,type=1,norm='ortho'),type=1,norm='ortho')
    return x,u,curvature

def load(x,centers,width=.08):
    return sum(np.exp(-.5*((x-c)/width)**2) for c in centers)

def main():
    k=100.
    convergence=[]
    for n in (32,64,128,256,512):
        x,u,_=solve(n,k,lambda x:(np.pi**4+k)*np.sin(np.pi*x))
        e=float(np.linalg.norm(u-np.sin(np.pi*x))/np.linalg.norm(np.sin(np.pi*x)))
        convergence.append({'intervals':n,'relative_l2_error':e})
    rates=[float(np.log2(a['relative_l2_error']/b['relative_l2_error'])) for a,b in zip(convergence,convergence[1:])]
    if min(rates)<1.9:raise ValueError('Manufactured solution convergence failed')
    scenarios=[]
    for k in (0.,100.,1000.):
        for width in (.04,.08,.12):
            for name,centers in [('single',[.35]),('two',[.35,.65])]:
                x,u,c=solve(512,k,lambda x:load(x,centers,width))
                _,fine,_=solve(1024,k,lambda x:load(x,centers,width))
                e=float(np.linalg.norm(u-fine[1::2])/np.linalg.norm(fine[1::2]))
                scenarios.append({'foundation_kappa':k,'width_fraction':width,'case':name,
                    'peak_normalized_response':float(np.max(np.abs(u))),
                    'peak_normalized_curvature':float(np.max(np.abs(c))),
                    'relative_grid_difference':e})
    x,a,_=solve(512,100.,lambda x:load(x,[.35]))
    _,b,_=solve(512,100.,lambda x:load(x,[.65]))
    _,ab,_=solve(512,100.,lambda x:load(x,[.35,.65]))
    superposition=float(np.linalg.norm(ab-a-b)/np.linalg.norm(ab))
    if superposition>1e-12:raise ValueError('Superposition test failed')
    ref=json.loads((ROOT/'results'/'nerve_reference_geometry.json').read_text())
    # An observed SI span provides a plotting scale only, not a physical beam length.
    scales={l:ref['by_level'][l+'|si_span_mm']['median'] for l in ('L1','L2','L3','L4','L5','S1','S2')}
    report={'convergence':convergence,'observed_orders':rates,'scenarios':scenarios,
            'superposition_relative_error':superposition,'reference_si_span_mm':scales,
            'scope':'Dimensionless illustrative transverse beam response, with arbitrary normalized loads and support stiffness. SI span is a coordinate scale, not a measured beam length. No calibrated displacement, strain, stress, pressure, or diagnosis. Two loads act on one idealized domain, not measured multi-disc interactions.'}
    (ROOT/'results'/'mechanical_surrogate.json').write_text(json.dumps(report,indent=2)+'\n')
    # Retain normalized profile for reproducible figures.
    import csv
    with (ROOT/'results'/'mechanical_profiles.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['xi','single','double','single_right'])
        w.writerows(zip(np.r_[0,x,1],np.r_[0,a,0],np.r_[0,ab,0],np.r_[0,b,0]))
    print(json.dumps(report))

if __name__=='__main__':main()
