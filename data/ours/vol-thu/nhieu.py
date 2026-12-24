"""Khối lượng phải đoán chính xác tới đâu thì mức mới khớp trên 95%? Lấy lưới mẫu thật, làm sai phần thiếu (mẫu - tool, phía ngoài tiền) của từng strike
một hệ số ngẫu nhiên cố định cả phiên, sai số log = sg, rồi chấm so với mức của chính lưới mẫu. Chạy: python data/ours/vol-thu/nhieu.py"""
import pickle,sys,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import cumulative as C
import tim9
SG=(0,.05,.1,.2,.3,.45)
def one(d):
    x=tim9.prep(pickle.load(open(f'data/ours/vol-thu/nap8/{d}.pkl','rb')));K,s,Q=x['K'],x['S1'],np.nan_to_num(x['Q']);T0=np.repeat((x['A']@(x['usg']*x['oi'])).T,2,0);R=Q-T0;up=K>s[:,None];O=np.where(up,np.clip(R,0,None),np.clip(R,None,0));q=tim9.own(x);r=np.random.default_rng(1);out=[]
    for sg in SG:
        L=[]
        for _ in range(12 if sg else 1): eu,ed=(np.exp(sg*r.standard_normal(len(K))-sg*sg/2) for _ in '12');L.append(C.hits(K,s,np.cumsum(Q+O*(np.where(up,eu,ed)-1),0),q,C.WINDOW)[:3])
        out.append(100*np.mean(L,0))
    return d,np.array(out)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex: R=list(ex.map(one,tim9.days()))
    m=np.mean([r[1] for r in R],0)
    for sg,v in zip(SG,m): print('sai so khoi luong moi strike %2.0f%%: CR %.1f PS %.1f flip %.1f'%(100*sg,*v))
    print({r[0]:np.round(r[1][2]).tolist() for r in R})
