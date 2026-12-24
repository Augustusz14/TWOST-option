"""Trần của vòng 6: chỉnh 15 tham số riêng cho từng phiên khi ĐÃ BIẾT đáp án (không dùng được ngoài đời), rồi bootstrap sai số của điểm để riêng."""
import sys;sys.path.insert(0,'data/ours/vol-thu');sys.path.insert(0,'.')
from tim6 import *
def one(a):
    h,T=a;X,Z=load();x,z=X[h],Z[h];r=np.random.default_rng(5);n=len(LO);P=r.uniform(LO,HI,(30,n));F=lambda g:np.mean(sc(pred(z,g),z['q']));S=np.array([F(g) for g in P]);t0=time.time()
    while time.time()-t0<T:
        i=r.integers(30);a,b=P[r.integers(0,30,2)];y=np.clip(np.where(r.random(n)<.6,P[i]+.5*(P[S.argmax()]-P[i])*r.random()+.6*(a-b),P[i]),LO,HI);s=F(y)
        if s>=S[i]: P[i],S[i]=y,s
    return h,sc(pred(x,P[S.argmax()]),x['q'])
if __name__=='__main__':
    days=sorted(pickle.load(open('data/ours/vol-thu/nap6.pkl','rb')));f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v))
    with ProcessPoolExecutor(10) as ex: R=list(ex.map(one,[(d,25) for d in days]))
    for h,v in R: print(h,f(v))
    print('BIET DAP AN, tham so rieng tung phien',f(np.mean([v for _,v in R],0)))
    H={'ban trong tool':None,'vong 6':np.array([[82.5,66.8,67.1],[100,31.1,77.9],[100,100,60.7],[81,100,52.7],[61.4,63,63.5],[46.8,100,78.9],[6.2,100,57.6],[72.2,39.1,81.7],[96.4,100,77.4],[86.1,84.6,93.8]])}
    print('vong 6 sai so chuan theo phien',np.round(H['vong 6'].std(0,ddof=1)/10**.5,1))
