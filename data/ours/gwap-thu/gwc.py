import os,sys;sys.path.insert(0,os.environ['TEMP'])
from gwfit import *
def phi(x):return np.exp(-x*x/2)/2.5066282746
def Phi(x):
    t=1/(1+.2316419*np.abs(x));q=phi(x)*t*(.31938153+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return np.where(x>0,1-q,q)
sg=np.geomspace(.0006,.04,220)
def feats(d):
    K,P,A,n=d['K'],d['P'],d['A'],d['n'];s=np.full(n,np.nan)
    for m in range(n):
        S=P[m];o=np.argsort(np.abs(K-S))[:8];d1=np.log(S/K[o])[:,None]/sg+sg/2
        rc=phi(d1)*S*.01/sg/100/np.maximum(Phi(d1),1e-9)*100;rp=phi(d1)*S*.01/sg/np.maximum(1-Phi(d1),1e-9)
        a=A[m,o];e=0
        # gex = N g 100 S^2 .01 ; dex = N 100 S delta -> gex/dex = phi*.01/(s*Phi)
        rc=phi(d1)*.01/sg/np.maximum(Phi(d1),1e-9);rp=phi(d1)*.01/sg/np.maximum(1-Phi(d1),1e-9)
        for r,g,x in ((rc,a[:,0],a[:,2]),(rp,a[:,1],a[:,3])):
            ok=(g>1e5)&(x>1e5)
            if ok.any(): e=e+np.abs(np.log(np.maximum(r[ok],1e-30))-np.log(g[ok]/x[ok])[:,None]).clip(0,1).sum(0)
        if not np.isscalar(e): s[m]=sg[np.argmin(e)]
    i=np.arange(n);ok=np.isfinite(s);s=np.interp(i,i[ok],s[ok]);s=np.array([np.median(s[max(0,j-3):j+4]) for j in i])
    d1=np.log(P[:,None]/K)/s[:,None]+s[:,None]/2;gam=phi(d1)/s[:,None]
    use=gam>gam.max(1,keepdims=True)*.02
    Nc=np.where(use,A[...,0]/(gam*P[:,None]),0);Np=np.where(use,A[...,1]/(gam*P[:,None]),0)
    return s,gam*use,Nc,Np
F={x:feats(d) for x,d in D.items()}
if __name__=='__main__':
    for x in ('2026-12-10','2026-12-17','2026-12-18'):
        s,g,Nc,Np=F[x];d=D[x];print(x,'sigma*sqrtT',s[[5,60,200,350]].round(4))
        for k in (640,650,660,670,675):
            j=np.where(d['K']==k)[0]
            if len(j): print('  K',k,'N call',Nc[[3,30,90,180,270,350],j[0]].round(),'put',Np[[3,30,90,180,270,350],j[0]].round())
    def sc(d,q): e=np.abs(q-d['y']);e=e[np.isfinite(e)];return (e<=.25).mean()*100,e.mean()
    res=[]
    for wn in ('gam','gam*N','gam*N^.5','gam*Nput','gam*Ncall','N','gam*|dN|','|dN|'):
        for pw in (-.5,0,.5,1):
            for nz in (0,1):
                r={}
                for x,d in D.items():
                    s,g,Nc,Np=F[x];N=Nc+Np;dN=np.abs(np.diff(Nc,axis=0,prepend=0*Nc[:1]))+np.abs(np.diff(Np,axis=0,prepend=0*Np[:1]))
                    W={'gam':g,'gam*N':g*N,'gam*N^.5':g*N**.5,'gam*Nput':g*Np,'gam*Ncall':g*Nc,'N':N,'gam*|dN|':g*dN,'|dN|':dN}[wn]
                    b=W.sum(1);a=W@d['K'];v=(np.arange(d['n'])+1.)**-pw
                    if nz: a=a/np.maximum(b,1e-9);b=(b>0)*1.
                    r[x]=sc(d,np.cumsum(a*v)/np.maximum(np.cumsum(b*v),1e-9))
                res.append((np.mean([r[x][1] for x in TR]),np.mean([r[x][0] for x in TR]),np.mean([r[x][1] for x in TE]),np.mean([r[x][0] for x in TE]),wn,pw,nz))
    for r in sorted(res,key=lambda r:r[0])[:12]: print('hoc lech %.2f khop %.0f%% | rieng lech %.2f khop %.0f%% | %s mu %s chuan %d'%r)
