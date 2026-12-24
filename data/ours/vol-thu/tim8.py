"""Vòng 8: mỗi hợp đồng có tốc độ giao dịch r (hợp đồng/phút) đoán từ OI, khoảng cách, kỳ hạn, strike tròn, giờ. Từ r suy ra:
khối lượng cộng dồn V = tổng r, và xác suất có mặt ở một phút p = 1 - exp(-r/kappa) (Quantdecay chỉ cộng hợp đồng có giao dịch phút đó).
Ô = tổng p x gamma x (OI + V) x dấu. Học tham số trên các phiên khác, chấm phiên để riêng. Chạy: python data/ours/vol-thu/tim8.py [số vòng]"""
import glob,pickle,sys,time,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import cumulative as C
NM='1 oi d0 d1 logd far otm otm2 itm itm2 d0otm d0itm r5 r10 d0r5 d0r10 put dau_phien hai_dau d0gio kappa fri'.split()
B0=np.array([3,.7,2,.8,-.6,.3,-.6,-.05,-1.2,.05,0,0,.5,.8,0,0,0,.6,.5,0,2.0,.2]);SC=np.array([1,.3,1,.7,.4,.5,.5,.1,.7,.2,.4,.6,.4,.5,.4,.5,.3,.5,.4,.5,1,.3])
M_=np.arange(0,390,2)+1.;BL=5
def prep(x):
    d,k,oi=x['dte'],x['k'],x['oi'];z=x['z'].clip(-6,8);o=z.clip(0,None);t=(-z).clip(0,None);r5,r10=(k%10==5)*1.,(k%10==0)*1.;d0=(d==0)*1.;import datetime as dt
    wd=np.array([(dt.date.fromisoformat(x['day'])+dt.timedelta(int(a))).weekday()==4 for a in d])*1.*(d>0)
    x['st']=np.stack([np.ones(len(d)),np.log(oi+50)-7,d0,(d==1)*1.,np.where(d>=2,np.log(np.maximum(d,1)/7),0),(d>=20)*1.,r5,r10,d0*r5,d0*r10,(x['sg']<0)*1.,wd]).astype(np.float32)
    x['o'],x['t'],x['d0']=o.astype(np.float32),t.astype(np.float32),d0.astype(np.float32);x['tm']=np.stack([np.exp(-M_/20),((M_-200)/190)**2,M_/390]).astype(np.float32)
    Q=x['Q'];q2=np.nanmean(np.stack([Q[0::2],Q[1::2]]),0);x['q2']=np.nan_to_num(q2);n=len(q2)//BL;b=x['q2'][:n*BL].reshape(n,BL,-1).mean(1);x['b']=b;x['w']=1/np.sqrt((b**2).mean());x['A']=np.zeros((len(x['K']),len(d)),np.float32);x['A'][x['i'],np.arange(len(d))]=1
    x['order']=np.argsort(x['i'],kind='stable');return x
SI=[0,1,2,3,4,5,12,13,14,15,16,21]
def cell(x,b):
    b=b.astype(np.float32);d0=x['d0'][:,None];L=(b[SI]@x['st'])[:,None]+(b[6]+b[10]*d0)*x['o']+b[7]*x['o']**2+(b[8]+b[11]*d0)*x['t']+b[9]*x['t']**2+b[17]*x['tm'][0]+b[18]*x['tm'][1]+b[19]*d0*x['tm'][2]
    r=np.exp(np.clip(L,-12,9));V=np.cumsum(r,1)*2-r;p=1-np.exp(-r*np.exp(-b[20]));return (x['A']@(p*x['u']*(x['oi'][:,None]+V)*x['sg'][:,None])).T
def block(x,c): n=len(c)//BL;return c[:n*BL].reshape(n,BL,-1).mean(1)
def resid(x,b): return ((block(x,cell(x,b))-x['b'])*x['w']).ravel()
def score(x,c):
    a=np.cumsum(np.repeat(c,2,0),0);T=np.cumsum(np.nan_to_num(x['Q']),0);own=dict(cr=x['K'][T.argmax(1)],ps=x['K'][T.argmin(1)],flip=C.flips(x['K'],T,x['S1'],C.WINDOW)[0]);q=x['q'] if np.isfinite(x['q']['cr']).any() else own
    return [100*v for v in C.hits(x['K'],x['S1'],a,q,C.WINDOW)[:3]]+[100*v for v in C.hits(x['K'],x['S1'],a,own,C.WINDOW)[:3]]
def jac(a):
    x,b=a;r=resid(x,b);J=np.stack([(resid(x,b+e)-r)/1e-2 for e in np.eye(len(b))*1e-2]);return J@J.T/len(r),J@r/len(r),r@r/len(r)
G={}
def init(days):
    for d in days: G[d]=prep(pickle.load(open(f'data/ours/vol-thu/nap8/{d}.pkl','rb')))
def jd(a): return jac((G[a[0]],a[1]))
def ld(a): return float(np.mean(resid(G[a[0]],a[1])**2))
def sd(a): x=G[a[0]];c=cell(x,a[1]);q=x['q2'];return a[0],score(x,c),1-((c-q)**2).sum()/(q**2).sum()
def fit(ex,tr,it,lam=.02,b=B0):
    b=b.copy();mu=1e-2;P=np.diag(lam/len(b)/SC**2)
    f=lambda v,L: np.mean(L)+(v-B0)@P@(v-B0);cur=None
    for _ in range(it):
        R=list(ex.map(jd,[(d,b) for d in tr]));A=np.mean([r[0] for r in R],0)+P;g=np.mean([r[1] for r in R],0)+P@(b-B0);cur=f(b,[r[2] for r in R]);best=None
        cand=[b-np.linalg.solve(A+m*np.diag(np.diag(A)),g) for m in (mu*.1,mu,mu*10,mu*100)];cand=[b+np.clip(c-b,-1.5,1.5) for c in cand]
        L=list(ex.map(ld,[(d,c) for c in cand for d in tr]));F=[f(c,L[i*len(tr):(i+1)*len(tr)]) for i,c in enumerate(cand)];i=int(np.nanargmin(F))
        if F[i]>=cur*.9999: break
        b=cand[i];mu=[mu*.1,mu,mu*10,mu*100][i]
    return b,cur
if __name__=='__main__':
    days=sorted(p.replace('\\','/').split('/')[-1][:10] for p in glob.glob('data/ours/vol-thu/nap8/*.pkl'));it=int(sys.argv[1]) if len(sys.argv)>1 else 8;t0=time.time();out=[]
    with ProcessPoolExecutor(6,initializer=init,initargs=(days,)) as ex:
        full,c=fit(ex,days,it);print('hoc tat ca: sai so',round(c,3),dict(zip(NM,np.round(full,2).tolist())),round(time.time()-t0,1),'s',flush=True)
        for r in ex.map(sd,[(d,full) for d in days]): print('  tren chinh no',r[0],np.round(r[1],1),'R2 o %.3f'%r[2])
        for h in days:
            b,_=fit(ex,[d for d in days if d!=h],it,b=full);r=ex.submit(sd,(h,b)).result();out.append(r[1]+[r[2]]);print('DE RIENG',h,np.round(r[1],1),'R2 o %.3f'%r[2],flush=True)
    print('DE RIENG trung binh',np.round(np.mean(out,0),3),round(time.time()-t0,1),'s')
