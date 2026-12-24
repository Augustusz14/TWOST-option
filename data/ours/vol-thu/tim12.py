"""Vòng 12: kỳ xa chỉ tính hợp đồng "có mặt trong phút" (p của vòng 10), rồi dò LẠI hằng số khối lượng 0DTE trên nền đó, chấm phiên để riêng.
Mỗi phiên để riêng h dùng p học KHÔNG có h cho mọi phiên. Mỗi cấu hình: c (hợp đồng/phút), w (điểm), r5, r10, t (giảm dần), put, m (nhân mức có mặt),
z0 (0DTE cũng nhân p hay không), vf (cộng khối lượng kỳ xa hay không). Chạy: python data/ours/vol-thu/tim12.py [số cấu hình] [gộp mấy cái]"""
import pickle,sys,time,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
import tim10 as T
from tools.parity import cumulative as C
TAG='v10-1-.05-0';MS=(0,.5,1,2,4)   # 0: không dùng p, chỉ OI như tool
def cfgs(n,seed):
    r=np.random.default_rng(seed);l=lambda a,b:float(np.exp(r.uniform(np.log(a),np.log(b))))
    return [dict(c=l(8,90),w=l(2.5,16),r5=l(1.,4),r10=l(1.3,7),t=float(r.choice([0,.3])),put=l(.7,1.4),m=int(r.integers(len(MS))),z0=int(r.integers(2)),vf=int(r.integers(2))) for _ in range(n)]
def base(d,b):
    x=T.rd(d);K,s=x['K'],x['s'];r,V,h=T.parts(x,b);z=(x['dte']==0)[:,None];u=np.zeros((len(K),len(s)));np.maximum.at(u,x['i'][z[:,0]],x['u'][z[:,0]]);su=lambda m:np.repeat(T.SU(x,m.astype(np.float32)).T,2,0);B={}
    for j,m in enumerate(MS):
        p=1-np.exp(-m*h) if m else np.ones_like(h);g=p*x['usg']
        for z0 in (0,1):
            for vf in (0,1): B[j,z0,vf]=su(np.where(z,(g if z0 else x['usg'])*x['oi'],g*(x['oi']+(V if vf else 0)))).astype(np.float32)
    s1=x['S1'];q=x['q'] if np.isfinite(x['q']['cr']).any() else T.own(x);return dict(K=K,s=s1,B=B,G=np.repeat(u.T,2,0).astype(np.float32)*np.where(K>s1[:,None],1,-1),aw=np.abs(K-s1[:,None]).astype(np.float32),q=q)
def half(x): return dict(K=x['K'],s=x['s'][1::2],B={k:v[1::2] for k,v in x['B'].items()},G=x['G'][1::2],aw=x['aw'][1::2],q={k:np.asarray(v)[1::2] for k,v in x['q'].items()},st=2)   # dò cho nhanh: cột cách 2 phút
def vol(x,g):
    n=x.get('st',1);t=np.arange(390)+1.;f=(t**-g['t']/(t**-g['t']).mean()).astype(np.float32)[n-1::n]*n;K=x['K']
    return g['c']*np.cumsum(np.exp(-x['aw']/g['w'])*f[:,None],0)*np.where(K%10==0,g['r10'],np.where(K%5==0,g['r5'],1))*np.where(K>x['s'][:,None],1,g['put'])
def ev(x,G): return 100*np.array(C.hits(x['K'],x['s'],np.cumsum(sum(x['B'][g['m'],g['z0'],g['vf']]+x['G']*vol(x,g) for g in G)/len(G),0)*x.get('st',1),x['q'],C.WINDOW)[:3])
def fold(a):
    h,D,n,k=a;t=time.time();b=pickle.load(open(f'data/ours/vol-thu/fold/{TAG}-{h or "het"}.pkl','rb'));X={h:base(h,b)} if h else {};Y={d:half(base(d,b)) for d in D if d!=h};G=cfgs(n,12);tr=[d for d in D if d!=h]
    A=np.array([[ev(Y[d],[g]) for d in tr] for g in G]).mean(1);out={}
    for nm,w in (('chung',(1,1,1)),('CR',(1,0,0)),('PS',(0,1,0)),('flip',(0,0,1))):
        top=[G[j] for j in np.argsort(-(A*w).sum(1))[:k]];out[nm]=(ev(X[h],top) if h else None,top,(A*w).sum(1).max()/sum(w))
    return h,out,time.time()-t
if __name__=='__main__':
    n=int((sys.argv+[''])[1] or 240);k=int((sys.argv+['',''])[2] or 10);D=T.days();t0=time.time()
    with ProcessPoolExecutor(6) as ex: O=list(ex.map(fold,[(h,D,n,k) for h in D+[None]]))
    H=O[:-1]
    for nm in ('chung','CR','PS','flip'): print('chon theo',nm,'| DE RIENG CR %.1f PS %.1f flip %.1f'%tuple(np.mean([o[1][nm][0] for o in H],0)),'| luc hoc tot nhat %.1f'%np.mean([o[1][nm][2] for o in H]),[np.round(o[1][nm][0]).astype(int).tolist() for o in H])
    print({a:(round(float(np.mean([g[a] for g in O[-1][1]['chung'][1]])),2)) for a in O[-1][1]['chung'][1][0]});pickle.dump(O[-1][1],open('data/ours/vol-thu/chon12.pkl','wb'));print(round(time.time()-t0),'giay',[round(o[2]) for o in O])
