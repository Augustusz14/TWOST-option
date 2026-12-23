"""Bản để đưa vào tool: chỉ dùng giá tới phút đang xem, gộp 15 cấu hình bằng TRUNG BÌNH số hợp đồng. Chọn trên phiên khác, chấm phiên để riêng."""
import sys,json,pickle,time,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from tools.parity import cumulative as C
from tim2 import sc
def cfgs(n,seed):
    r=np.random.default_rng(seed);l=lambda a,b:float(np.exp(r.uniform(np.log(a),np.log(b))))
    return [dict(c=l(10,120),w=l(3,16),r5=l(1.2,4),r10=l(1.5,8),t=float(r.choice([0,.3])),put=l(.75,1.35)) for _ in range(n)]
def add(ks,s,g):
    t=np.arange(len(s))+1.;f=t**-g['t']/(np.arange(1,391.)**-g['t']).mean()
    return g['c']*np.cumsum(np.exp(-np.abs(ks-s[:,None])/g['w'])*f[:,None],0)*np.where(ks%10==0,g['r10'],np.where(ks%5==0,g['r5'],1))*np.where(ks>s[:,None],1,g['put'])
def ev(x,G):
    ks,s,net,unit,q=x;v=sum(add(ks,s,g) for g in G)/max(len(G),1) if G else 0
    a=np.cumsum(net+unit*np.where(ks>s[:,None],1,-1)*v,0);return sc((ks[a.argmax(1)],ks[a.argmin(1)],C.flips(ks,a,s,C.WINDOW)[0]),q)
def one(a): return [ev(a[0],[g]) for g in a[1]]
def held(a): return ev(*a)
if __name__=='__main__':
    t0=time.time();D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));days=sorted(D);G=cfgs(500,11)
    f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v))
    with ProcessPoolExecutor(6) as ex:
        A=np.array(list(ex.map(one,[(D[d],G) for d in days])));print('chi OI',f(np.mean([ev(D[d],[]) for d in days],0)))
        for k in (1,15,40):
            top=[[G[j] for j in np.argsort(-np.delete(A,i,0).mean((0,2)))[:k]] for i in range(len(days))]
            H=np.array(list(ex.map(held,[(D[d],t) for d,t in zip(days,top)])));print('gop',k,'DE RIENG',f(H.mean(0)))
            if k==15: [print('  ',d,f(h),'| chi OI',f(ev(D[d],[]))) for d,h in zip(days,H)]
    best=[{a:round(b,3) for a,b in G[j].items()} for j in np.argsort(-A.mean((0,2)))[:15]]
    json.dump(best,open('data/ours/vol-thu/chon.json','w'),indent=0);print(best);print(round(time.time()-t0),'giay')
