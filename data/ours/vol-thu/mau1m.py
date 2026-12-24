"""Chấm trên LƯỚI MẪU 1 PHÚT của Quantdecay (22/12/2026, 09:30-10:49, 80 cột). Mức mẫu tính từ chính lưới đó bằng quy tắc đã khớp.
Kỳ xa: ảnh từng kỳ 10:26 và 10:49 cùng ngày; 0DTE: khung từng phút. Không gọi API."""
import datetime as dt,glob,gzip,json,sys
import numpy as np
sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from tools.parity import cumulative as C, model as M
from server import gex
DAY=dt.date(2026,12,22)
def snap(d):
    out={}
    for p in glob.glob(f'data/ours/gex-ky-han/QQQ/{DAY}/{d}/202*.json.gz'):
        e=dt.date.fromisoformat(p.replace('\\','/').split('/')[-1][:10]);j=json.loads(gzip.open(p).read())
        if e==DAY or not (j.get('gex') or {}).get('data'): continue
        a={x[0]:x for x in j['gex']['data']};b={x[0]:x for x in j['dex']['data']};r=np.array([[k,a[k][2],a[k][3],b[k][2],b[k][3]] for k in sorted(set(a)&set(b))],float);m=M.mins(j['gex']['ts']);g=M.invert(r,float(j['gex']['spot']))
        if g: out[e]=(m,*g)
    return out
def load(o):
    k=np.array(o['strikes'],float);g=np.array([[np.nan if v is None else v for v in r] for r in o['grid_theo_strike']],float).T
    fr=[f for f in json.loads(gzip.decompress(open(f'data/trtrade/QQQ/{DAY}.json.gz','rb').read()))['frames'] if f.get('spot') and any(None not in x[:5] for x in f['rows'])]
    A,B=snap('1026'),snap('1049');ks=np.unique(np.concatenate([k]+[v[1] for v in B.values()]+[[x[0] for x in fr[0]['rows']]]));n=len(o['times']);z,far,unit,s=np.zeros((n,len(ks))),np.zeros((n,len(ks))),np.zeros((n,len(ks))),np.zeros(n);allp=[]
    for j,t in enumerate(o['times']):
        f=[x for x in fr if x['minute']<=t][-1];S=s[j]=float(f['spot']);r=np.array([x[:5] for x in f['rows'] if None not in x[:5]],float);r=r[np.argsort(r[:,0])];r=r[np.isin(r[:,0],ks)];i=np.searchsorted(ks,r[:,0]);z[j,i]=r[:,1]+r[:,2];q=M.invert(r,S)
        if q: unit[j,i]=100*M.gamma(S,r[:,0],np.maximum(q[3],1e-4))*S*S*.01
        for e in B:
            m,kk,nc,npt,sd=min((x[e] for x in (A,B) if e in x),key=lambda v:abs(v[0]-M.mins(t)));dte=(e-DAY).days;u=100*M.gamma(S,kk,sd*np.sqrt((dte*1440+1020-M.mins(t))/(dte*1440+1020-m)))*S*S*.01;i=np.isin(kk,ks);far[j,np.searchsorted(ks,kk[i])]+=((nc-npt)*u)[i]
    return k,g,ks,s,z/1e6,far/1e6,unit/1e6
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');o=json.load(open('data/ours/live/QD-QQQ-2026-12-22-1m-grid-0930-1049.json',encoding='utf-8'));k,g,ks,s,z,far,unit=load(o);g=np.nan_to_num(g)
    i=np.searchsorted(ks,k);tot=np.cumsum(g,0);fl=C.flips(k,tot,s,C.WINDOW)[0];q=dict(cr=k[tot.argmax(1)],ps=k[tot.argmin(1)],flip=fl);N=z+far
    H=lambda kk,a:'CR %5.1f PS %5.1f flip %5.1f'%tuple(100*np.array(C.hits(kk,s,np.cumsum(a,0),q,C.WINDOW)[:3]))
    run=lambda v:[(o['times'][j],v[j]) for j in range(len(v)) if j==0 or v[j]!=v[j-1]]
    print(len(g),'cột 1 phút; CR mẫu',run(q['cr']),'PS mẫu',run(q['ps']))
    sg=np.where(ks>s[:,None],1,-1);vc,vp=gex.volume_est(ks,list(s));E=unit*np.where(sg>0,vc,-vp)
    print('Tool, tắt ước lượng      ',H(ks,N));print('Tool, bật ước lượng      ',H(ks,N+E))
    G=N.copy();G[:,i]=g;R=G-N;P=np.clip(R*sg,0,None)*sg;dk=np.abs(ks-s[:,None])
    print('Cộng đúng phần thiếu ngoài tiền',H(ks,N+P))
    for w in (3,6,10,20): print('  thay ô thật cách giá <=%2d'%w,H(ks,np.where(dk<=w,G,N)),'| thay ô xa hơn',H(ks,np.where(dk>w,G,N)))
    m=(dk<=12)&np.isin(ks,k)&(dk>.3);r,e=(R*sg)[m],(E*sg)[m];print('phần thiếu cách giá <=12: R2 ước lượng %.2f, tương quan %.2f, tổng đoán/thật %.2f'%(1-((r-e)**2).sum()/((r-r.mean())**2).sum(),np.corrcoef(r,e)[0,1],e.sum()/r.sum()))
    T=lambda a:np.cumsum(a,0)[-1][np.searchsorted(ks,X)];X=np.array([650,655,660,664,665,666,667,668,669,670,675,680.])
    for n,a in (('mẫu',G),('tool',N),('tool+ước lượng',N+E)): print('cộng dồn tới 10:49 %-16s'%n,dict(zip(X.astype(int).tolist(),np.round(T(a)).astype(int).tolist())))
