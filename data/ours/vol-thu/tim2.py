"""Vòng 2: tìm rộng, giữ dự đoán từng phút, gộp top-k bằng bỏ phiếu. Chọn trên phiên khác, chấm trên phiên để riêng, rồi chấm 22/12."""
import sys,json,pickle,time,warnings,datetime as dt,urllib.request as u
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path.insert(0,'.')
from tools.parity import cumulative as C, model as M
def cfgs(n,seed):
    r=np.random.default_rng(seed);l=lambda a,b:float(np.exp(r.uniform(np.log(a),np.log(b))))
    return [dict(c=l(10,120),w=l(3,16),r5=l(1.2,4),r10=l(1.5,8),t=float(r.choice([0,0,.3])),ret=float(r.choice([0,0,1])),put=l(.75,1.35)) for _ in range(n)]
def pred(ks,s,net,unit,g):
    n=len(s);t=np.arange(n)+1.;up=ks>s[:,None];rt=np.abs(np.diff(s,prepend=s[0]));rt=rt/max(rt.mean(),1e-9);f=(t**-g['t'])*(1+g['ret']*rt)
    v=np.cumsum(np.exp(-np.abs(ks-s[:,None])/g['w'])*f[:,None],0)/f.mean()*np.where(ks%10==0,g['r10'],np.where(ks%5==0,g['r5'],1))*np.where(up,1,g['put'])
    a=np.cumsum(net+unit*np.where(up,1,-1)*g['c']*v,0);return ks[a.argmax(1)],ks[a.argmin(1)],C.flips(ks,a,s,C.WINDOW)[0]
def job(a):
    d,(ks,s,net,unit,q),G=a;return d,np.array([pred(ks,s,net,unit,g) for g in G],np.float32)
def sc(p,q):
    ok=~np.isnan(q['cr']);b=np.isnan(q['flip']);return np.array([(p[0]==q['cr'])[ok].mean(),(p[1]==q['ps'])[ok].mean(),np.where(b,np.isnan(p[2]),np.abs(p[2]-q['flip'])<=M.FLIP_TOL)[ok].mean()])
def vote(P):
    mode=lambda X:np.array([max(set(c),key=list(c).count) for c in X.T.tolist()]);f=P[:,2];return np.array([mode(P[:,0]),mode(P[:,1]),np.where(np.isnan(f).mean(0)>.5,np.nan,np.nanmedian(f,0))])
if __name__=='__main__':
    t0=time.time();D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));days=sorted(D)
    G=[dict(c=0.,w=10,r5=1,r10=1,t=0,ret=0,put=1),dict(c=30.,w=10,r5=2.5,r10=4,t=0,ret=0,put=1)]+cfgs(int(sys.argv[1]),7)
    h=json.load(u.urlopen('http://127.0.0.1:8765/api/gex/heat?ticker=QQQ&scope=all&minutes=1',timeout=50));o=json.load(open('data/ours/live/QD-QQQ-2026-12-22-1m-grid-0930-1049.json'));O=o['times'];hm=['%02d:%02d'%divmod((t//60)%1440-300,60) for t in h['times']];ix=[hm.index(t) for t in O]
    ks=np.array(h['strikes'],float);net=np.array(h['grid'],float)[ix];s=np.array([h['candles'][i][4] for i in ix]);un=np.zeros_like(net)
    from server import trtrade as T
    fr={f['minute']:f for f in T._replay('QQQ',dt.date(2026,12,22))['frames']}
    for j,t in enumerate(O):
        f=fr.get(t) or fr[max(x for x in fr if x<=t)];r=np.array([x[:5] for x in f['rows'] if None not in x[:5]],float);r=r[np.argsort(r[:,0])];g=M.invert(r,float(f['spot']))
        if g:
            sd=np.interp(ks,g[0],g[3]);un[j]=np.where((ks>=r[0,0])&(ks<=r[-1,0]),100*M.gamma(s[j],ks,np.maximum(sd,1e-4))*s[j]**2*.01,0)
    qk=np.array(o['strikes'],float);qc=np.cumsum(np.nan_to_num(np.array(o['grid_theo_strike'],float).T),0);qf=C.flips(qk,qc,s,C.WINDOW)[0];X=(ks,s,net,un,dict(cr=qk[qc.argmax(1)],ps=qk[qc.argmin(1)],flip=qf))
    with ProcessPoolExecutor(6) as ex: R=dict(ex.map(job,[(d,D[d],G) for d in days]+[('22',X,G)]))
    A=np.array([[sc(p,D[d][4]) for p in R[d]] for d in days]);f=lambda v:'CR %.1f PS %.1f flip %.1f'%tuple(100*np.asarray(v))
    print('cau hinh',len(G),'giay',round(time.time()-t0));print('chi OI',f(A[:,0].mean(0)),'| uoc luong cu',f(A[:,1].mean(0)))
    for k in (1,5,15,40):
        H=[]
        for i,d in enumerate(days):
            top=np.argsort(-np.delete(A,i,0).mean((0,2)))[:k];H.append(sc(vote(R[d][top]),D[d][4]))
        top=np.argsort(-A.mean((0,2)))[:k];print('gop',k,'DE RIENG',f(np.mean(H,0)),'| 22/12 (moi)',f(sc(vote(R['22'][top]),X[4])),'| phien thap nhat PS %.0f'%(100*min(x[1] for x in H)))
    print('22/12: chi OI',f(sc(R['22'][0],X[4])),'| uoc luong cu',f(sc(R['22'][1],X[4])))
    B=np.array([sc(p,X[4]) for p in R['22']]);print('22/12 cau hinh tot nhat (biet dap an) PS %.0f'%(100*B[:,1].max()));print('moi phien tu chon (biet dap an)',f(A.max(1).mean(0)),'| cung mot cau hinh cho ca 3 muc',f(np.mean([A[i,A[i].mean(1).argmax()] for i in range(len(days))],0)))
    json.dump([G[i] for i in np.argsort(-A.mean((0,2)))[:15]],open('data/ours/vol-thu/top15.json','w'))
