"""Vòng 5a: thay từng phần của tool bằng số thật của Quantdecay trên ba lưới 5m để biết phần nào làm lệch mức."""
import json,pickle,sys
import numpy as np
sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from tools.parity import cumulative as C
from du import grid
D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));f=lambda v:'CR %3.0f PS %3.0f flip %3.0f'%tuple(100*np.array(v)[:3])
def lv(day):
    d=json.load(open(f'data/quantdecay/grid/QQQ-{day}-5m-levels.json',encoding='utf8'));v=np.array([[np.nan if x is None else x for x in r[1:]] for r in d['rows']],float);return dict(cr=v[:,1],ps=v[:,2],flip=v[:,3])
for day in ('2026-12-16','2026-12-18','2026-12-21'):
    x=grid(day,D);q=lv(day);k,s=x['k'],x['s'];G=np.nan_to_num(x['g']);N=x['net'];U=x['unit'];h=lambda a:f(C.hits(k,s,np.cumsum(a,0),q,C.WINDOW))
    dk=np.abs(k-s[:,None]);otm=np.where(k>s[:,None],1,-1);R=G-N
    print(day,'luoi mau',h(G),'| tool',h(N))
    for w in (3,6,10,20): print('   thay o cach gia <=%d'%w,h(np.where(dk<=w,G,N)),'| thay o xa hon',h(np.where(dk>w,G,N)))
    P=np.clip(R*otm,0,None)*otm;print('   cong phan thieu dung dau ngoai tien',h(N+P),'| chi strike chan 5',h(np.where(k%5==0,G,N)),'| chi strike le',h(np.where(k%5!=0,G,N)))
    print('   du theo cach gia (tr USD/cot): '+'  '.join('%d-%d: call %+.0f put %+.0f'%(a,b,*(1e-6*np.where((dk>=a)&(dk<b)&(otm==o),R,0).sum(1).mean() for o in (1,-1))) for a,b in ((0,2),(2,5),(5,10),(10,20),(20,60))))
    # hop dong 0DTE du (cong don hay muc?) o phia ngoai tien
    n=np.where(U>U.max(1,keepdims=True)*.08,R*otm/np.maximum(U,1),np.nan)
    for a,b in ((0,12),(12,30),(30,54),(54,78)): print('   cot %d-%d so hop dong du trung vi: '%(a,b)+' '.join('%s:%6.0f'%(nm,np.nanmedian(np.where(m&(dk<8),n,np.nan)[a:b])) for nm,m in (('call10',(k%10==0)&(otm>0)),('call5',(k%10==5)&(otm>0)),('call1',(k%5>0)&(otm>0)),('put10',(k%10==0)&(otm<0)),('put5',(k%10==5)&(otm<0)),('put1',(k%5>0)&(otm<0)))))
