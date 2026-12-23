import os,sys;sys.path.insert(0,os.environ['TEMP'])
from gwc import *
days=sorted(D);prev={b:a for a,b in zip(days,days[1:])}
def build(x):
    d=D[x];s,g,Nc,Np=F[x];n=d['n'];K=d['K'];P=d['P'];t=np.arange(n);N=Nc+Np;out={}
    cum=lambda c,v:np.cumsum(c*v)/np.cumsum(v)
    cen=lambda W:(W@K)/np.maximum(W.sum(1),1e-9)
    base={'gia':P,'g':cen(g),'gN':cen(g*N),'gNput':cen(g*Np),'gNcall':cen(g*Nc),'g.sqrtN':cen(g*N**.5)}
    for w in (3,8):
        b=np.exp(-.5*((K-P[:,None])/w)**2);A=d['A'];base[f'gexw{w}']=cen(b*(A[...,0]+A[...,1]));base[f'dexw{w}']=cen(b*(A[...,2]+A[...,3]))
    for pw in (0,.5,-.5):
        v=(t+1.)**-pw;tw=cum(P,v)
        out[f'TWAP^{pw}']=tw-P
        for k,c in base.items():
            if k!='gia': out[f'{k}^{pw}']=cum(c,v)-tw
    pc=D[prev[x]]['P'][-1] if x in prev else np.nan
    out['mo cua']=P[0]-P;out['gap']=np.full(n,P[0]-pc if pc==pc else 0.);out['gap/t']=out['gap']/np.sqrt(t+1);out['cao']=np.maximum.accumulate(P)-P;out['thap']=np.minimum.accumulate(P)-P
    pc_=np.log((Np.sum(1)+1)/(Nc.sum(1)+1));out['put/call']=pc_;out['put/call/t']=pc_/np.sqrt(t+1);out['sig']=s*100;out['1']=np.ones(n);out['1/t']=1/np.sqrt(t+1)
    return out
B={x:build(x) for x in days};names=list(B[days[0]])
Y={x:D[x]['y']-D[x]['P'] for x in days}
def loso(fs,ds,lam=1e-2):
    M={};R={}
    for x in ds:
        ok=np.isfinite(Y[x]);X=np.column_stack([B[x][f][ok] for f in fs]);M[x]=(X,Y[x][ok]);w=1/ok.sum();R[x]=(X.T@X*w,X.T@Y[x][ok]*w)
    r={}
    for x in ds:
        H=sum(R[z][0] for z in ds if z!=x);b=sum(R[z][1] for z in ds if z!=x);c=np.linalg.solve(H+lam*np.eye(len(fs)),b);e=np.abs(M[x][0]@c-M[x][1]);r[x]=(e.mean(),(e<=.25).mean()*100)
    return r
def fit_test(fs,lam=1e-2):
    H=0;b=0
    for x in TR:
        ok=np.isfinite(Y[x]);X=np.column_stack([B[x][f][ok] for f in fs]);H=H+X.T@X/ok.sum();b=b+X.T@Y[x][ok]/ok.sum()
    c=np.linalg.solve(H+lam*np.eye(len(fs)),b);o={}
    for grp in (TR,TE):
        for x in grp:
            ok=np.isfinite(Y[x]);e=np.abs(np.column_stack([B[x][f][ok] for f in fs])@c-Y[x][ok]);o[x]=(e.mean(),(e<=.25).mean()*100)
    return o
fs=[]
for step in range(6):
    best=min(((np.mean([v[0] for v in loso(fs+[f],TR).values()]),f) for f in names if f not in fs));fs.append(best[1]);o=fit_test(fs)
    print(len(fs),best[1],'| hoc lech %.2f khop %.0f%%'%tuple(np.mean([o[x] for x in TR],0)),'| rieng lech %.2f khop %.0f%%'%tuple(np.mean([o[x] for x in TE],0)))
al=loso(fs[:3],days);print('bo tung phien, 3 dac trung',{x[-2:]:(round(a,2),round(b)) for x,(a,b) in al.items()},'TB khop %.1f%%'%np.mean([v[1] for v in al.values()]))
# gioi han: biet truoc do lech cua chinh phien do luc 10:00 thi con khop bao nhieu
print('N call+put thay doi trong ngay (trung vi |N(15:00)/N(10:00)-1|):',{x[-2:]:round(float(np.median(np.abs((F[x][2]+F[x][3])[330][q]/(F[x][2]+F[x][3])[30][q]-1))),3) for x in days if D[x]['n']>331 for q in [((F[x][2]+F[x][3])[30]>500)&((F[x][2]+F[x][3])[330]>500)] if q.any()})
