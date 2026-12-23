import csv,sys,datetime as dt,json
import numpy as np
from types import SimpleNamespace as NS
from math import erf
norm=NS(pdf=lambda x:np.exp(-x*x/2)/2.5066282746,cdf=np.vectorize(lambda x:.5*(1+erf(x/2**.5))))
def minimize(f,x0,n=260,seed=1,**k):
    r=np.random.default_rng(seed);x=np.array(x0,float);b=f(x);s=.4
    for i in range(n):
        z=x*np.exp(s*r.standard_normal(len(x))*(r.random(len(x))<.5));v=f(z)
        if v<b: x,b=z,v;s=min(s*1.3,.8)
        else: s=max(s*.97,.03)
    return NS(x=x,fun=b)
sys.path.insert(0,'.')
from server import trtrade as T
TR=['2026-12-08','2026-12-10','2026-12-14','2026-12-16','2026-12-18'];TE=['2026-12-09','2026-12-11','2026-12-15','2026-12-17','2026-12-21','2026-12-22']
def load(day):
    fr=T._replay('QQQ',dt.date.fromisoformat(day))['frames']
    if day=='2026-12-22': g=json.load(open('data/ours/live/QD-QQQ-2026-12-22-1m-gwap.json'))['gwap'].items()
    else: g=[(r['time_ny'],float(r['gwap'])) for r in csv.DictReader(open(f'data/quantdecay/gwap/{day}.csv'))]
    y=np.full(390,np.nan)
    for t,v in g: y[int(t[:2])*60+int(t[3:])-570]=v
    ks=np.array(sorted({r[0] for f in fr for r in f['rows']}));ix={k:i for i,k in enumerate(ks)}
    A=np.full((390,len(ks),4),np.nan);P=np.full(390,np.nan)
    for f in fr:
        m=int(f['minute'][:2])*60+int(f['minute'][3:])-570
        if not 0<=m<390: continue
        P[m]=f['spot'];A[m]=0
        for r in f['rows']: A[m,ix[r[0]]]=[abs(x or 0) for x in r[1:5]]
    n=np.nanmax(np.where(np.isfinite(P))[0])+1
    for m in range(1,n):
        if np.isnan(P[m]): P[m]=P[m-1];A[m]=A[m-1]
    if np.isnan(P[0]): j=np.where(np.isfinite(P))[0][0];P[:j]=P[j];A[:j]=A[j]
    return dict(y=y[:n],P=P[:n],A=A[:n],K=ks,n=n)
D={d:load(d) for d in TR+TE}
if __name__=='__main__':
    # so hop dong suy ra: dex/gex -> d1 -> N
    for day in ('2026-12-10','2026-12-18'):
        d=D[day];sg=np.linspace(.001,.03,1200)
        for k in (640.,) if day=='2026-12-10' else (670.,675.):
            j=int(np.where(d['K']==k)[0][0]);o=[]
            for m in (5,30,60,120,180,240,300):
                S=d['P'][m];g,dx=d['A'][m,j,0],d['A'][m,j,2]
                d1=np.log(S/k)/sg+sg/2;r=norm.pdf(d1)*S*.01/sg/np.maximum(norm.cdf(d1),1e-12)
                i=np.argmin(np.abs(r-g/max(dx,1)));o.append(int(min(dx/max(100*S*float(norm.cdf(d1[i])),1),1e9)))
            print(day,'call',k,'N suy ra theo phut',o)
    def pred(d,p,kind):
        t=np.arange(d['n']);P=d['P'];K=d['K'];ret=np.abs(np.diff(P,prepend=P[0]))
        v=(t+1.)**-abs(p[0])*np.exp(-abs(p[1])*t/390)+abs(p[2])*np.exp(-t/3.)
        c=P
        if kind>=1: v=v*(1+abs(p[3])*ret/.3)
        if kind>=2:
            s=.3+abs(p[4]);w=np.exp(-.5*((K-P[:,None])/s)**2)*((d['A'][...,0]+d['A'][...,1])**abs(p[5])+1e-9);c=(w@K)/w.sum(1)
        return np.cumsum(c*v)/np.cumsum(v)
    def score(d,q,a=0): e=np.abs(q-d['y']);e=e[np.isfinite(e)][a:];return (e<=.25).mean()*100,e.mean()
    X={k:[] for k in ('TWAP','thoi gian','+|dP|','+strike,GEX')}
    for kind,nm in ((0,'thoi gian'),(1,'+|dP|'),(2,'+strike,GEX')):
        f=lambda p:np.mean([np.nanmean(np.abs(pred(D[x],p,kind)-D[x]['y'])) for x in TR])
        b=min((minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=400)) for x0 in ([.3,.5,.1,.5,.5,.5],[.7,.1,2,.1,1,.2])),key=lambda r:r.fun)
        print(nm,'tham so',b.x.round(3))
        for grp,ds in (('hoc',TR),('de rieng',TE)):
            s=[score(D[x],pred(D[x],b.x,kind)) for x in ds];print('  ',grp,'khop %.1f%%, lech TB %.3f'%tuple(np.mean(s,0)),[(x[-2:],round(a),round(e,2)) for x,(a,e) in zip(ds,s)])
    for grp,ds in (('hoc',TR),('de rieng',TE)):
        s=[score(D[x],np.cumsum(D[x]['P'])/np.arange(1,D[x]['n']+1)) for x in ds];print('gia TB deu',grp,'khop %.1f%%, lech TB %.3f'%tuple(np.mean(s,0)))
