"""Vòng 6 học trên 10 phiên (08-21/12), chấm trên LƯỚI MẪU 1 PHÚT 22/12 (phiên chưa từng dùng để học), và trần khi chỉnh thẳng trên 80 phút đó."""
import sys;sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
import mau1m as A
from tim6 import *
from tools.parity import model as M
import datetime as dt,gzip,json
def x22():
    o=json.load(open('data/ours/live/QD-QQQ-2026-12-22-1m-grid-0930-1049.json',encoding='utf-8'));k,g,ks,s,z,far,unit=A.load(o);g=np.nan_to_num(g);tot=np.cumsum(g,0)
    q=dict(cr=k[tot.argmax(1)],ps=k[tot.argmin(1)],flip=C.flips(k,tot,s,C.WINDOW)[0]);P={n:np.zeros((len(s),len(ks)),np.float32) for n in ('z_ngoai','z_trong','unit','gan_ngoai','xa_ngoai','trong','trong2','muon_ngoai','muon_trong')};P['unit']=(unit*1e6).astype(np.float32)
    fr=[f for f in json.loads(gzip.decompress(open('data/trtrade/QQQ/2026-12-22.json.gz','rb').read()))['frames'] if f.get('spot') and any(None not in x[:5] for x in f['rows'])];a,b=A.snap('1026'),A.snap('1049')
    for j,t in enumerate(o['times']):
        f=[x for x in fr if x['minute']<=t][-1];S=s[j];r=np.array([x[:5] for x in f['rows'] if None not in x[:5]],float);r=r[np.isin(r[:,0],ks)];i=np.searchsorted(ks,r[:,0]);up=r[:,0]>S;P['z_ngoai'][j,i]=np.where(up,r[:,1],r[:,2]);P['z_trong'][j,i]=np.where(up,r[:,2],r[:,1])
        for e in b:
            m,kk,nc,npt,sd=min((x[e] for x in (a,b) if e in x),key=lambda v:abs(v[0]-M.mins(t)));dte=(e-A.DAY).days;w=np.isin(kk,ks);i=np.searchsorted(ks,kk[w]);u=(100*M.gamma(S,kk,sd*np.sqrt((dte*1440+1020-M.mins(t))/(dte*1440+1020-m)))*S*S*.01)[w];c,p=nc[w]*u,-npt[w]*u;up=kk[w]>S;n=np.where(up,p,c)
            P['gan_ngoai' if dte<=4 else 'xa_ngoai'][j,i]+=np.where(up,c,p);P['trong'][j,i]+=n;P['trong2'][j,i]+=n*np.exp(-np.abs(kk[w]/S-1)*50)
    return thin((ks,s,P,q),1)
def tune(seed):
    x=x22();r=np.random.default_rng(seed);n=len(LO);P=r.uniform(LO,HI,(30,n));F=lambda g:np.mean(sc(pred(x,g),x['q']));S=np.array([F(g) for g in P]);t0=time.time()
    while time.time()-t0<20:
        i=r.integers(30);a,b=P[r.integers(0,30,2)];y=np.clip(np.where(r.random(n)<.6,P[i]+.5*(P[S.argmax()]-P[i])*r.random()+.6*(a-b),P[i]),LO,HI);v=F(y)
        if v>=S[i]: P[i],S[i]=y,v
    return sc(pred(x,P[S.argmax()]),x['q'])
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v));x=x22();base=np.array([5,5,1,1,1,1,1,1,1,1,1,0,0,0,0.]);base[0]=0
    print('chỉ OI (kiểm lại phải bằng mau1m.py)',f(sc(pred(x,base),x['q'])))
    with ProcessPoolExecutor(9) as ex:
        a=[ex.submit(evo,(None,38,s)) for s in range(1,7)];b=[ex.submit(tune,s) for s in range(3)]
        for y in a:
            _,m,k,_,P=y.result();print('học 10 phiên %.1f'%(100*m),'| lưới 1 phút 22/12',f(sc(vote([pred(x,g) for g in P]),x['q'])))
        print('trần, chỉnh thẳng trên 80 phút này',f(max((y.result() for y in b),key=lambda v:v.mean())))
