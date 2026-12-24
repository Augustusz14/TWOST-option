"""Vòng 6: tiến hoá 15 tham số (trọng số từng phần GEX + hình khối lượng), học 9 phiên, chấm phiên để riêng."""
import sys,pickle,time,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from tools.parity import cumulative as C
from tim2 import sc
NM='c w r5 r10 put tp | z_ngoai z_trong gan_ngoai xa_ngoai trong trong2 muon_ngoai muon_trong tang'.replace('| ','').split()
LO=np.array([5,3,1,1,.6,.5,.8,.5,.8,.6,0,0,0,0,0.]);HI=np.array([90,20,4,9,1.6,1.6,1.6,1.2,1.5,1.3,1,1,1.2,1,1.5]);W=NM[6:14]
def load():
    D=pickle.load(open('data/ours/vol-thu/nap6.pkl','rb'));return {d:thin(x,1) for d,x in D.items()},{d:thin(x,4) for d,x in D.items()}
def thin(x,b):
    ks,s,P,q=x;n=len(s);m=(ks>s.min()*.93)&(ks<s.max()*1.07);i=np.arange(b-1,n,b);bl=lambda a:np.add.reduceat(a[:,m],np.arange(0,n,b),0)[:len(i)]
    ks,s=ks[m],s[i];t=i+1.;return dict(ks=ks,s=s,t=t,b=b,up=np.where(ks>s[:,None],1,-1).astype(np.float32),dk=np.abs(ks-s[:,None]).astype(np.float32),q={c:v[i] for c,v in q.items()},
        S=np.stack([np.cumsum(bl(P[n]),0) for n in W]),Z=np.cumsum(bl(P['z_ngoai'])*(t/195)[:,None],0).astype(np.float32),U=bl(P['unit']))
def pred(x,g):
    c,w,r5,r10,put,tp=g[:6];ks=x['ks'];v=np.cumsum(np.exp(-x['dk']/np.float32(w))*((x['t']/195)**(tp-1)).astype(np.float32)[:,None],0)*(x['b']*c*np.where(ks%10==0,r10,np.where(ks%5==0,r5,1))).astype(np.float32)
    a=np.tensordot(g[6:14].astype(np.float32),x['S'],1)+np.float32(g[14])*x['Z']+np.cumsum(x['U']*x['up']*v*np.where(x['up']>0,1,np.float32(put)),0)
    return ks[a.argmax(1)],ks[a.argmin(1)],C.flips(ks,a.astype(float),x['s'],C.WINDOW)[0]
def vote(L):
    md=lambda j:np.array([max(set(c),key=list(c).count) for c in np.array([l[j] for l in L]).T.tolist()]);fl=np.array([l[2] for l in L]);return md(0),md(1),np.where(np.isnan(fl).mean(0)>.5,np.nan,np.nanmedian(fl,0))
def evo(a):
    h,T,seed=a;X,Z=load();tr=[d for d in Z if d!=h];r=np.random.default_rng(seed);n=len(LO);t0=time.time()
    P=r.uniform(LO,HI,(36,n));P[0]=[30,10,2,4,1.1,1,1,1,1,1,1,0,0,0,0];P[1]=[30,10,2,4,1.1,1,1,1,1,1,.4,.6,1,.6,0];F=lambda g:np.mean([sc(pred(Z[d],g),Z[d]['q']) for d in tr]);S=np.array([F(g) for g in P]);k=0
    while time.time()-t0<T:
        i=r.integers(len(P));a,b=P[r.integers(0,len(P),2)];y=np.where(r.random(n)<.6,P[i]+.5*(P[S.argmax()]-P[i])*r.random()+.6*(a-b),P[i]);y=np.clip(y,LO,HI);z=F(y);k+=1
        if z>=S[i]: P[i],S[i]=y,z
    top=np.argsort(-S)[:9];L=[pred(X[h],P[i]) for i in top] if h else [];return h,S.max(),k,sc(vote(L),X[h]['q']) if h else None,P[top]
if __name__=='__main__':
    T=float(sys.argv[1]);f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v));days=sorted(pickle.load(open('data/ours/vol-thu/nap6.pkl','rb')))
    with ProcessPoolExecutor(10) as ex: R=list(ex.map(evo,[(d,T,int(sys.argv[2])) for d in days]))
    for h,m,k,b,P in R: print(h,k,'hoc %.1f'%(100*m),'| de rieng gop',f(b))
    print('DE RIENG',f(np.mean([r[3] for r in R],0)),'| hoc %.1f'%(100*np.mean([r[1] for r in R])));print(dict(zip(NM,np.round(np.median([r[4][0] for r in R],0),2).tolist())))
