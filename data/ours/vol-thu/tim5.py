"""Vòng 5b: khối lượng = c x (OI ngoài tiền)^a x hình theo khoảng cách ĐO BẰNG sigma còn lại x strike chẵn x giờ. Chỉ dùng giá tới phút đang xem.
Tìm bằng tiến hoá trên 9 phiên, chấm phiên để riêng. Điểm mềm = tỉ lệ phút khớp."""
import sys,pickle,time,warnings,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from tools.parity import cumulative as C
from tim2 import sc
D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));days=sorted(D)
# c, w (điểm), w theo sigma, trộn, r5, r10, put, mũ giờ, oi, itm, kỳ xa theo khoảng cách
LO=np.log([5,2.5,1,1,.6,.5,.02,.5]);HI=np.log([150,20,5,10,1.6,2,1,1.5])
def prep(d):
    ks,s,net,unit,q=D[d];n=len(s);t=np.arange(n)+1.
    with np.errstate(all='ignore'): N=np.nanmedian(np.where(unit>unit.max(1,keepdims=True)*.02,np.abs(net)/unit,np.nan),0)
    N=np.nan_to_num(N);N=np.clip(N/max(np.median(N[N>0]),1),.1,10);return ks,s,net,unit,q,t,N
def pred(x,g):
    ks,s,net,unit,q,t,N=x;c,w,r5,r10,put,tp,oi,far=np.exp(g);up=ks>s[:,None];dk=np.abs(ks-s[:,None])
    f=(t/195)**(tp-1);v=np.cumsum(np.exp(-dk/w)*f[:,None],0)*c*np.where(ks%10==0,r10,np.where(ks%5==0,r5,1))*N**oi*np.where(up,1,put)
    a=np.cumsum(net*np.where(dk>.025*s[:,None],far,1)+unit*np.where(up,1,-1)*v,0);return ks[a.argmax(1)],ks[a.argmin(1)],C.flips(ks,a,s,C.WINDOW)[0]
def thin(x,b=3):
    ks,s,net,unit,q,t,N=x;m=(ks>s.min()*.93)&(ks<s.max()*1.07);i=np.arange(b-1,len(s),b);bl=lambda a:np.add.reduceat(a[:,m],np.arange(0,len(s),b),0)[:len(i)].astype(np.float32)
    return ks[m],s[i],bl(net),bl(unit),{c:v[i] for c,v in q.items()},t[i],N[m],b
def quick(x,g):
    ks,s,net,unit,q,t,N,b=x;c,w,r5,r10,put,tp,oi,far=np.exp(g).astype(np.float32);up=ks>s[:,None];dk=np.abs(ks-s[:,None]).astype(np.float32)
    v=np.cumsum(np.exp(-dk/w)*((t/195)**(tp-1)).astype(np.float32)[:,None],0)*b*c*(np.where(ks%10==0,r10,np.where(ks%5==0,r5,1))*N**oi).astype(np.float32)*np.where(up,1,put)
    a=np.cumsum(net*np.where(dk>.025*s[:,None],far,1)+unit*np.where(up,1,-1)*v,0);return sc((ks[a.argmax(1)],ks[a.argmin(1)],C.flips(ks,a,s,C.WINDOW)[0]),q)
def evo(h):
    X={d:prep(d) for d in days};Z={d:thin(X[d]) for d in days};tr=[d for d in days if d!=h];r=np.random.default_rng(3);P=r.uniform(LO,HI,(48,8))
    F=lambda g:np.mean([quick(Z[d],g) for d in tr]);S=np.array([F(g) for g in P])
    for _ in range(int(sys.argv[1])):
        for i in range(len(P)):
            a,b,e=P[r.integers(0,len(P),3)];y=np.where(r.random(8)<.8,P[S.argmax()]*.4+a*.6+.6*(b-e),P[i]);y=np.clip(y,LO,HI);z=F(y)
            if z>=S[i]: P[i],S[i]=y,z
    top=np.argsort(-S)[:9];L=[pred(X[h],P[i]) for i in top];md=lambda j:np.array([max(set(c),key=list(c).count) for c in np.array([l[j] for l in L]).T.tolist()])
    fl=np.array([l[2] for l in L]);v=(md(0),md(1),np.where(np.isnan(fl).mean(0)>.5,np.nan,np.nanmedian(fl,0)))
    return h,S.max(),sc(L[0],X[h][4]),sc(v,X[h][4]),np.exp(P[top[0]])
if __name__=='__main__':
    t0=time.time();f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v))
    with ProcessPoolExecutor(10) as ex: R=list(ex.map(evo,days))
    for h,m,a,b,g in R: print(h,'hoc %.1f'%(100*m),f(a),'| gop',f(b),np.round(g,2))
    print('DE RIENG',f(np.mean([r[2] for r in R],0)),'| gop',f(np.mean([r[3] for r in R],0)),round(time.time()-t0),'giay')
