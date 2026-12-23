"""Lặp tìm hình dạng khối lượng 0DTE ước lượng (chỉ từ trtrade1). Chọn cấu hình trên các phiên khác, chấm trên phiên để riêng."""
import sys,json,pickle,os,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0,'.')
from tools.parity import cumulative as C, model as M
P='data/ours/vol-thu/nap.pkl'
def ld(day): return day,C.load(day)
def cfgs(n,seed):
    r=np.random.default_rng(seed);u=lambda a,b:float(np.exp(r.uniform(np.log(a),np.log(b))));o=[]
    for _ in range(n):
        o.append(dict(c=u(8,220),w=u(2,16),r5=u(1,4),r10=u(1,8),t=float(r.choice([0,.3,.6,1.])),oi=float(r.choice([0,0,.3,.6,1.])),ret=float(r.choice([0,0,1,3])),sq=float(r.choice([1,1,2])),put=u(.6,1.7),far=float(r.choice([1,1,.9,.8]))))
    return o
def job(a):
    day,(ks,s,net,unit,q),gs=a;n=len(s);t=np.arange(n)+1.;up=ks>s[:,None];sgn=np.where(up,1,-1);dk=np.abs(ks-s[:,None]);rt=np.abs(np.diff(s,prepend=s[0]));rt=rt/max(rt.mean(),1e-9)
    # OI moi strike: |net|/unit trung vi, chuan hoa
    with np.errstate(divide='ignore',invalid='ignore'): N=np.nanmedian(np.where(unit>unit.max(1,keepdims=True)*.02,np.abs(net)/unit,np.nan),0)
    N=np.nan_to_num(N,nan=0);N=np.clip(N/max(np.median(N[N>0]),1),.05,20)
    out=[]
    for g in gs:
        v=np.exp(-(dk/g['w'])**g['sq'])*(t**-g['t'])[:,None]*(1+g['ret']*rt)[:,None]
        v=np.cumsum(v,0)*np.where(ks%10==0,g['r10'],np.where(ks%5==0,g['r5'],1))*N**g['oi']*np.where(up,1,g['put'])
        # chuan hoa de c = so hop dong them trung binh moi phut
        k=1/((t**-g['t'])*(1+g['ret']*rt)).mean()
        a=net*g['far']+unit*sgn*g['c']*k*v
        out.append(C.hits(ks,s,np.cumsum(a,0),q,C.WINDOW)[:3])
    return day,out
if __name__=='__main__':
    n,seed=int(sys.argv[1]),int(sys.argv[2]);t0=time.time()
    with ProcessPoolExecutor(6) as ex:
        if os.path.exists(P): D=pickle.load(open(P,'rb'))
        else: D=dict(ex.map(ld,M.days()));pickle.dump(D,open(P,'wb'))
        G=[dict(c=0.,w=5,r5=1,r10=1,t=0,oi=0,ret=0,sq=1,put=1,far=1),dict(c=30.,w=10,r5=2.5,r10=4,t=0,oi=0,ret=0,sq=1,put=1,far=1)]+cfgs(n,seed)
        A=np.array([v for _,v in sorted(ex.map(job,[(d,x,G) for d,x in D.items()]))])
    days=sorted(D);np.save(f'data/ours/vol-thu/diem-{seed}.npy',A);json.dump(G,open(f'data/ours/vol-thu/cfg-{seed}.json','w'))
    print('phien',len(days),'cau hinh',len(G),'giay',round(time.time()-t0))
    f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v))
    print('chi OI     ',f(A[:,0].mean(0)));print('uoc luong cu',f(A[:,1].mean(0)))
    held=[];
    for i,d in enumerate(days):
        j=int(np.argmax(np.delete(A,i,0).mean((0,2))));held.append(A[i,j]);print(' ',d,f(A[i,j]),{k:round(v,2) for k,v in G[j].items()})
    print('DE RIENG   ',f(np.mean(held,0)));j=int(np.argmax(A.mean((0,2))));print('tot nhat tren tat ca (lac quan)',f(A[:,j].mean(0)),{k:round(v,2) for k,v in G[j].items()})
    print('tran tung muc: cau hinh tot nhat rieng CR, PS, flip',[round(100*A[:,:,m].mean(0).max(),1) for m in range(3)],'| moi phien tu chon tot nhat',f(A.max(1).mean(0)))
