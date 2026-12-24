"""Cột 3 x OI, /gamma...: cái nào giải thích phần Quantdecay lớn hơn tool (22/12, trung bình 10:35-10:49) so với ảnh `hau` 10:51. R2 bỏ từng strike."""
import gzip,json,sys,datetime as dt
import numpy as np
sys.path.insert(0,'.')
from tools.parity import model as M
from server import trtrade as T
o=json.load(open('data/ours/live/QD-QQQ-2026-12-22-1m-grid-0930-1049.json',encoding='utf8'));k=np.array(o['strikes'],float);g=np.nan_to_num(np.array(o['grid_theo_strike'],float).T)
fr={f['minute']:f for f in T._replay('QQQ',dt.date(2026,12,22))['frames']};tm=o['times'];J=[j for j,t in enumerate(tm) if t>='10:35']
r=np.array([x[:5] for x in fr[tm[-1]]['rows'] if None not in x[:5]],float);r=r[np.argsort(r[:,0])];S=float(fr[tm[-1]]['spot']);kk,nc,npt,sd=M.invert(r,S)
import glob
def toolnet(K):
    t=dict.fromkeys(K,0.)
    for p in sorted(glob.glob('data/ours/gex-ky-han/QQQ/2026-12-22/1049/202*.json.gz')):
        for x in (json.loads(gzip.open(p).read()).get('gex') or {}).get('data') or []:
            if x[0] in t: t[x[0]]+=x[1]/1e6
    return np.array([t[x] for x in K])
h=json.loads(next(gzip.open('data/ours/atas/QQQ-2026-12-22.jsonl.gz','rt',encoding='utf8')))['hau']['rows'];H={x[0]:x[1:] for x in h}
z=dict(zip(r[:,0],range(len(r))));K=[x for x in k if x in H and x in z and abs(x-S)<=16 and abs(x-S)>.3]
i=np.array([z[x] for x in K]);K=np.array(K);up=K>S;u=100*M.gamma(S,K,np.maximum(sd[i],1e-4))*S*S*.01/1e6
otm=np.where(up,r[i,1],-r[i,2])/1e6;ge=max(np.abs(g).max(),1);sc=1 if ge<1e5 else 1e-6
q=g[J].mean(0)[np.searchsorted(k,K)]*sc;tot=toolnet(K);y=(q-tot)*np.where(up,1,-1);oi=np.where(up,nc[i],npt[i]);all_=nc[i]+npt[i]
c=np.array([[v if v is not None else 0 for v in H[x]] for x in K]);print('so strike',len(K),'S',S,'du TB',y.mean().round(1),'lech chuan',y.std().round(1))
print('   k      du   0DTEngoai   OI   tongOI  unit   do  chuan  cot3');[print('%5.0f %7.1f %7.1f %7.0f %7.0f %6.3f %7.1f %7.1f %6.2f'%(a,b,d,e,f_,u_,*cc)) for a,b,d,e,f_,u_,cc in zip(K,y,otm,oi,all_,u,c)]
loo=lambda X:1-((y-np.array([X[j]@np.linalg.lstsq(np.delete(X,j,0),np.delete(y,j),rcond=None)[0] for j in range(len(y))]))**2).sum()/((y-y.mean())**2).sum()
v={'0DTE ngoai tien':otm,'unit':u,'|cot3|':-c[:,2],'|cot3| x OI ngoai':-c[:,2]*oi/1e3,'|cot3| x tong OI':-c[:,2]*all_/1e3,'|cot3| x |chuan|':-c[:,2]*np.abs(c[:,1]),'do':c[:,0],'do - chuan':c[:,0]-c[:,1],'|do|':np.abs(c[:,0]),'(do-chuan) theo phia':(c[:,0]-c[:,1])*np.where(up,1,-1)}
one=np.ones(len(K));print('trung binh do lech/unit (hop dong)',np.round(y/np.maximum(u,1e-3)).astype(int))
for n,x in v.items(): print('%-22s mot minh %.2f | cung 0DTE ngoai + unit %.2f'%(n,loo(np.c_[x,one]),loo(np.c_[x,otm,u,one])))
