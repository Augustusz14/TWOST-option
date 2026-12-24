"""Vòng 9: như vòng 8 nhưng "có mặt trong phút" (p) và "khối lượng" (V) có hai bộ tham số riêng, đạo hàm giải tích.
Ô = tổng p x gamma x (OI + V) x dấu; p = 1 - exp(-exp(Lp)), V = tổng exp(Lv). Mỗi phiên để riêng chạy một tiến trình.
Chạy: python data/ours/vol-thu/tim9.py [số vòng] [trọng số phần cộng dồn] [lam]"""
import datetime as dt,glob,pickle,sys,time,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import cumulative as C
ST='1 oi d0 d1 logd far r5 r10 d0r5 d0r10 put fri tron_quy'.split();DY='otm otm2 itm itm2 d0otm d0itm oiitm oiotm putotm'.split();TM='dau hai_dau d0gio rv d0rv'.split();NM=ST+DY+TM;NS,ND,NT=len(ST),len(DY),len(TM);N=len(NM)
pri=lambda **k:np.array([k.get(n if n!='1' else 'one',0.) for n in NM])
BV=pri(one=2.7,oi=.4,d0=1.6,d1=.7,logd=-.4,r5=.4,r10=.8,otm=-.7,otm2=-.05,itm=-1.3,dau=.6);BP=pri(one=-.3,oi=.4,d0=1.6,d1=.7,logd=-.3,r5=.4,r10=.8,otm=-.5,itm=-.9,dau=.4)
SD=np.array([1,.3,1,.7,.4,.5,.5,.6,.5,.6,.3,.3,.5]+[.5,.1,.7,.2,.5,.7,.2,.15,.3]+[.5,.4,.5,.4,.4]);B0=np.r_[BV,BP];SC=np.r_[SD,SD]
STEP,BL=2,5;M_=np.arange(0,390,STEP)+1.
def prep(x):
    d,k,oi=x['dte'],x['k'],x['oi'];z=x['z'].clip(-6,8);o=z.clip(0,None);t=(-z).clip(0,None);r5,r10=(k%10==5)*1.,(k%10==0)*1.;d0=(d==0)*1.;day=dt.date.fromisoformat(x['day']);E=[day+dt.timedelta(int(a)) for a in d]
    fri=np.array([e.weekday()==4 for e in E])*1.;m3=np.array([e.weekday()==4 and 15<=e.day<=21 for e in E])*1.;lo=np.log(oi+50)-7
    x['st']=np.stack([np.ones(len(d)),lo,d0,(d==1)*1.,np.where(d>=2,np.log(np.maximum(d,1)/7),0),(d>=20)*1.,r5,r10,d0*r5,d0*r10,(x['sg']<0)*1.,fri*(1-d0),m3]).astype(np.float32)
    a=d0[:,None];l=lo[:,None];pu=(x['sg']<0)[:,None]*1.;x['dy']=np.stack([o,o*o,t,t*t,a*o,a*t,l*t,l*o,pu*o]).astype(np.float32)
    s=x['s'];mv=np.abs(np.diff(np.log(s),prepend=np.log(s[0])));at=np.array([np.median(np.abs(x['z'][d==0,j])) for j in range(len(s))]);rv=np.array([mv[max(0,j-7):j+1].mean() for j in range(len(s))]);rv=np.log(np.maximum(rv,3e-5)/4e-4)
    x['tm']=np.stack([np.exp(-M_/20),((M_-200)/190)**2,M_/390,rv,rv]).astype(np.float32);x['d0']=d0.astype(np.float32);x['usg']=x['u']*x['sg'][:,None].astype(np.float32);x['oi']=oi.astype(np.float32)[:,None]
    Q=x['Q'];x['q2']=np.nan_to_num(np.nanmean(np.stack([Q[0::2],Q[1::2]]),0));x['b']=bl(x['q2']);x['w']=np.float32(1/np.sqrt((x['b']**2).mean()));cb=np.cumsum(x['b'],0);x['wc']=np.float32(1/np.sqrt((cb**2).mean()));A=np.zeros((len(x['K']),len(d)),np.float32);A[x['i'],np.arange(len(d))]=1;x['A']=A;return x
def bl(c): n=c.shape[0]//BL;return c[:n*BL].reshape(n,BL,-1).mean(1)
def L_(x,b):
    b=b.astype(np.float32);d0=x['d0'][:,None];tm=x['tm'];e=b[NS+ND:]
    return (b[:NS]@x['st'])[:,None]+np.tensordot(b[NS:NS+ND],x['dy'],1)+e[0]*tm[0]+e[1]*tm[1]+e[3]*tm[3]+d0*(e[2]*tm[2]+e[4]*tm[4])
def parts(x,b):
    r=np.exp(np.clip(L_(x,b[:N]),-14,9));V=STEP*np.cumsum(r,1)-r*STEP/2;h=np.exp(np.clip(L_(x,b[N:]),-14,6));return r,V,h
def cell(x,b): r,V,h=parts(x,b);return (x['A']@((1-np.exp(-h))*x['usg']*(x['oi']+V))).T
def jac(x,b,wc):
    r,V,h=parts(x,b);eh=np.exp(-h);p=1-eh;G=x['usg']*(x['oi']+V);A=x['A'];c=(A@(p*G)).T;D=np.empty((2*N,)+x['b'].shape,np.float32);pu=p*x['usg'];M1=eh*h*G;M2=pu*V;cs=lambda a:STEP*np.cumsum(a,1)-a*STEP/2
    for i in range(NS): AF=A*x['st'][i];D[i]=bl((AF@M2).T);D[N+i]=bl((AF@M1).T)
    for i in range(ND): f=x['dy'][i];D[NS+i]=bl((A@(pu*cs(r*f))).T);D[N+NS+i]=bl((A@(M1*f)).T)
    A0=A*x['d0']
    for i in range(NT):
        a=A0 if TM[i] in('d0gio','d0rv') else A;f=x['tm'][i];D[NS+ND+i]=bl((a@(pu*cs(r*f))).T);D[N+NS+ND+i]=bl((a@M1).T*f[:,None])
    e=bl(c)-x['b'];n=e.size;J=D.reshape(2*N,-1).astype(float);w2=float(x['w'])**2/n;H=J@J.T*w2;g=J@e.ravel()*w2;f=(e**2).sum()*w2
    if wc: J=np.cumsum(D,1).reshape(2*N,-1).astype(float);ec=np.cumsum(e,0);w3=wc*float(x['wc'])**2/n;H+=J@J.T*w3;g+=J@ec.ravel()*w3;f+=(ec**2).sum()*w3
    return H,g,f
def loss(x,b,wc):
    e=bl(cell(x,b))-x['b'];f=(e**2).mean()*x['w']**2
    return float(f+(wc*(np.cumsum(e,0)**2).mean()*x['wc']**2 if wc else 0))
def fit(X,it,wc,lam,b=B0):
    b=b.copy();mu=1e-2;P=np.diag(lam/len(b)/SC**2);cur=1e9
    for _ in range(it):
        R=[jac(x,b,wc) for x in X];H=np.mean([r[0] for r in R],0)+P;g=np.mean([r[1] for r in R],0)+P@(b-B0);f0=np.mean([r[2] for r in R])+(b-B0)@P@(b-B0);ok=False
        for _ in range(5):
            c=b-np.clip(np.linalg.solve(H+mu*np.diag(np.diag(H)),g),-1.2,1.2);f=np.mean([loss(x,c,wc) for x in X])+(c-B0)@P@(c-B0)
            if f<f0: ok=True;break
            mu*=6
        if not ok: break
        b=c;mu=max(mu*.2,1e-5);cur=f
        if f>f0*.9985: break
    return b,cur
def own(x):
    T=np.cumsum(np.nan_to_num(x['Q']),0);return dict(cr=x['K'][T.argmax(1)],ps=x['K'][T.argmin(1)],flip=C.flips(x['K'],T,x['S1'],C.WINDOW)[0])
def score(x,c):
    a=np.cumsum(np.repeat(c,2,0),0);o=own(x);q=x['q'] if np.isfinite(x['q']['cr']).any() else o;h=lambda q:[100*v for v in C.hits(x['K'],x['S1'],a,q,C.WINDOW)[:3]];return h(q)+h(o)
def rd(d): return prep(pickle.load(open(f'data/ours/vol-thu/nap8/{d}.pkl','rb')))
def fold(a):
    h,days,it,wc,lam=a;t=time.time();b,f=fit([rd(d) for d in days if d!=h],it,wc,lam);r=None
    if h: x=rd(h);c=cell(x,b);r=score(x,c)+[1-((c-x['q2'])**2).sum()/(x['q2']**2).sum()]
    return h,b,f,r,time.time()-t
def days(): return sorted(p.replace('\\','/').split('/')[-1][:10] for p in glob.glob('data/ours/vol-thu/nap8/*.pkl'))
if __name__=='__main__':
    a=sys.argv+['']*4;it=int(a[1] or 12);wc=float(a[2] or 0);lam=float(a[3] or .02);D=days();out=[]
    with ProcessPoolExecutor(7) as ex:
        for h,b,f,r,s in ex.map(fold,[(h,D,it,wc,lam) for h in D+[None]]):
            if h: out.append(r);print('DE RIENG',h,'theo muc mau',np.round(r[:3],1),'theo luoi mau',np.round(r[3:6],1),'R2 o %.3f'%r[6],'| %.0fs'%s,flush=True)
            else: print('TB       theo muc mau',np.round(np.mean(out,0)[:3],1),'theo luoi mau',np.round(np.mean(out,0)[3:6],1),'R2 o %.3f'%np.mean(out,0)[6],'\nhoc het, sai so %.3f'%f);print(' V',dict(zip(NM,np.round(b[:N],2).tolist())));print(' p',dict(zip(NM,np.round(b[N:],2).tolist())));pickle.dump(b,open('data/ours/vol-thu/chon9.pkl','wb'))
