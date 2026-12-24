"""Vòng 8, nạp: từng HỢP ĐỒNG (kỳ, strike, call/put) theo bước 2 phút: GEX một hợp đồng, khoảng cách ngoài tiền chuẩn hoá, OI; cùng ô mẫu 1 phút.
0DTE lấy từ khung từng phút; kỳ khác nội suy IV giữa các ảnh trong phiên. Ra data/ours/vol-thu/nap8/<ngày>.pkl. Chạy: python data/ours/vol-thu/nap8.py <ngày>..."""
import datetime as dt,glob,gzip,json,os,pickle,sys,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import model as M
STEP=2
def shots(day):
    """{ngày đáo hạn: {phút: (k, số call, số put, sd, phút còn lại)}}"""
    d0=dt.date.fromisoformat(day);out={}
    if day=='2026-12-22':
        import mau1m
        for tag in ('1026','1049'):
            for e,(m,k,c,p,sd) in mau1m.snap(tag).items(): out.setdefault(e,{})[m]=(k,c,p,sd,(e-d0).days*1440+1020-m)
        return out
    import nap6
    for e,mu,v in nap6.book(day):
        if not mu: out[e]=dict(v)
    return out
def load(day):
    b=json.loads(gzip.decompress((M.ROOT/'data/trtrade/QQQ'/f'{day}.json.gz').read_bytes()));F={}
    for f in b['frames']:
        r=np.array([x[:5] for x in f['rows'] if None not in x[:5]],float)
        if f.get('spot') and len(r): r=r[np.argsort(r[:,0])];F[M.mins(f['minute'])-570]=(float(f['spot']),r)
    T=np.arange(0,390,STEP)+1;ms=np.array(sorted(F));at=lambda t:F[ms[max(np.searchsorted(ms,t,'right')-1,0)]]
    s=np.array([at(t)[0] for t in T]);d0=dt.date.fromisoformat(day);C=[]
    ks=np.unique(np.concatenate([at(t)[1][:,0] for t in T[::20]]));ks=ks[(ks>s.min()*.94)&(ks<s.max()*1.06)];n=len(T)
    # 0DTE
    U=np.zeros((n,len(ks)));SD=np.full((n,len(ks)),np.nan);NC=np.full((n,len(ks)),np.nan);NP=NC.copy()
    for j,t in enumerate(T):
        S,r=at(t);g=M.invert(r[:,:5],S)
        if not g: continue
        k,nc,np_,sd=g;i=np.searchsorted(ks,k);ok=(i<len(ks));ok[ok]&=ks[i[ok]]==k[ok];i=i[ok];u=100*M.gamma(S,k,np.maximum(sd,1e-4))[ok]*S*S*.01;U[j,i]=u;SD[j,i]=sd[ok];big=u>u.max()*.05;NC[j,i]=np.where(big,nc[ok],np.nan);NP[j,i]=np.where(big,np_[ok],np.nan)
    oc,op=(np.nan_to_num(np.nanmedian(a,0)) for a in (NC,NP));sd0=np.nanmedian(SD,1);SD=np.where(np.isnan(SD),sd0[:,None],SD);C.append((0,ks,oc,op,U,SD))
    for e,v in sorted(shots(day).items()):
        dte=(e-d0).days;tt=sorted(v);k=v[tt[0]][0]
        for m in tt: k=np.intersect1d(k,v[m][0])
        k=k[(k>s.min()*.92)&(k<s.max()*1.08)]
        if not len(k): continue
        ix=[np.searchsorted(v[m][0],k) for m in tt];iv=np.stack([v[m][3][i]/np.sqrt(v[m][4]) for m,i in zip(tt,ix)]);oc=np.median([v[m][1][i] for m,i in zip(tt,ix)],0);op=np.median([v[m][2][i] for m,i in zip(tt,ix)],0)
        IV=np.stack([np.interp(T+570,tt,iv[:,q]) for q in range(len(k))],1);SDk=IV*np.sqrt(np.maximum(dte*1440+1020-570-T,5))[:,None];C.append((dte,k,oc,op,100*M.gamma(s[:,None],k,SDk)*s[:,None]**2*.01,SDk))
    o=json.load(open(f'data/quantdecay/grid/QQQ-{day}-1m-gex.json',encoding='utf8'));K=np.array(o['strikes'],float);Q=np.full((390,len(K)),np.nan)
    for t,r in zip(o['times'],o['gex']): Q[M.mins(t)-570]=[np.nan if v is None else v for v in r]
    if not np.nan_to_num(Q[0]).any(): Q[0]=np.nan
    rows=[]
    for dte,k,oc,op,u,sd in C:
        i=np.searchsorted(K,k);ok=i<len(K);ok[ok]&=K[i[ok]]==k[ok]
        for sg,n_ in ((1,oc),(-1,op)):
            z=sg*np.log(k/s[:,None])/np.maximum(sd,1e-4);w=np.abs(u).max(0)*(np.abs(n_)+3000)/1e6
            for q in np.where(ok&(w>1.5))[0]: rows.append((dte,sg,k[q],i[q],max(n_[q],0),u[:,q]/1e6,z[:,q]))
    q=M.theirs(day) if day in M.days() else {};q={c:np.array([(q.get('%02d:%02d'%divmod(570+m,60)) or {}).get(c) or np.nan for m in range(390)],float) for c in ('cr','ps','flip')}
    S1=np.array([at(t)[0] for t in range(390)]);x=dict(day=day,s=s,S1=S1,K=K,Q=Q,q=q,dte=np.array([r[0] for r in rows]),sg=np.array([r[1] for r in rows]),k=np.array([r[2] for r in rows]),i=np.array([r[3] for r in rows]),oi=np.array([r[4] for r in rows]),u=np.array([r[5] for r in rows],np.float32),z=np.array([r[6] for r in rows],np.float32))
    os.makedirs('data/ours/vol-thu/nap8',exist_ok=True);pickle.dump(x,open(f'data/ours/vol-thu/nap8/{day}.pkl','wb'));return day,len(rows),x['u'].shape,sorted(set(x['dte'].tolist())),int(np.isnan(Q[1:]).sum())
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(load,sys.argv[1:]): print(r)
