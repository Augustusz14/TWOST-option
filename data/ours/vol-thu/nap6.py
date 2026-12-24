"""Vòng 6: tách GEX của tool thành từng phần (0DTE, kỳ xa ngoài/trong tiền, kỳ thiếu mượn hợp đồng phiên sau) để tìm trọng số cùng lúc với khối lượng ước lượng."""
import datetime as dt,gzip,json,pickle,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0,'.')
from tools.parity import model as M
END=dt.date(2027,1,22)
def book(day):
    """[(kỳ, mượn?, ảnh)] tới 22/01; kỳ thiếu lấy ảnh của phiên sau gần nhất có kỳ đó."""
    d0=dt.date.fromisoformat(day);out={}
    for later in M.days():
        if later<day: continue
        l0=dt.date.fromisoformat(later);sn=M.snapshots('QQQ',later)
        for m,v in sn.items():
            for dte,x in v.items():
                e=l0+dt.timedelta(dte)
                if e>d0 and e<=END: out.setdefault(e,{}).setdefault(later,{})[m]=x
    return [(e,min(v)!=day,v[min(v)]) for e,v in sorted(out.items())]
def load(day):
    b=json.loads(gzip.decompress((M.ROOT/'data/trtrade/QQQ'/f'{day}.json.gz').read_bytes()));q=M.theirs(day);B=book(day);d0=dt.date.fromisoformat(day);C=[]
    for f in b['frames']:
        r=np.array([x[:5] for x in f['rows'] if None not in x[:5]],float)
        if f.get('spot') and len(r): r=r[np.argsort(r[:,0])];C.append((f['minute'],float(f['spot']),r,M.invert(r,float(f['spot']))))
    s=np.array([c[1] for c in C]);ks=np.unique(np.concatenate([c[2][:,0] for c in C]+[x[0] for _,_,v in B for x in v.values()]));ks=ks[(ks>s.min()*.9)&(ks<s.max()*1.1)]
    P={n:np.zeros((len(C),len(ks)),np.float32) for n in ('z_ngoai','z_trong','unit','gan_ngoai','xa_ngoai','trong','trong2','muon_ngoai','muon_trong')}
    for j,(hm,S,r,g) in enumerate(C):
        m=np.isin(r[:,0],ks);i=np.searchsorted(ks,r[m,0]);up=r[m,0]>S;cg,pg=r[m,1],r[m,2]
        P['z_ngoai'][j,i]=np.where(up,cg,pg);P['z_trong'][j,i]=np.where(up,pg,cg)
        if g: P['unit'][j,i]=100*M.gamma(S,r[m,0],np.maximum(g[3][m],1e-4))*S*S*.01
        t=M.mins(hm)
        for e,mu,v in B:
            k,nc,np_,sd0,left0=v[min(v,key=lambda a:abs(a-t))];dte=(e-d0).days;m=np.isin(k,ks);i=np.searchsorted(ks,k[m]);k=k[m];up=k>S
            u=100*M.gamma(S,k,sd0[m]*np.sqrt(max(dte*1440+1020-t,5)/left0))*S*S*.01;c,p=nc[m]*u,-np_[m]*u;o,n=np.where(up,c,p),np.where(up,p,c);dep=np.exp(-np.abs(k/S-1)*100/2)
            if mu: P['muon_ngoai'][j,i]+=o;P['muon_trong'][j,i]+=n*dep
            else: P['gan_ngoai' if dte<=4 else 'xa_ngoai'][j,i]+=o;P['trong'][j,i]+=n;P['trong2'][j,i]+=n*dep
    return day,(ks,s,P,{c:np.array([(q.get(x[0]) or {}).get(c) or np.nan for x in C],float) for c in ('cr','ps','flip')})
if __name__=='__main__':
    with ProcessPoolExecutor(10) as ex: D=dict(ex.map(load,M.days()))
    pickle.dump(D,open('data/ours/vol-thu/nap6.pkl','wb'));print({d:(x[2]['unit'].shape,[str(e) for e,mu,_ in book(d) if mu]) for d,x in D.items()})
