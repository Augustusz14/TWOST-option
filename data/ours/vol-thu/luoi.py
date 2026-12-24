"""Vòng 7: nạp lưới 1 phút (Replay) của nhiều phiên, so từng ô với tool, tách phần thiếu theo phía ngoài/trong tiền, và mức khi thay từng phần.
Chạy: python data/ours/vol-thu/luoi.py"""
import glob,json,pickle,sys,warnings
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import cumulative as C, model as M
def tool(day,o):
    """(ks, s, net, unit) triệu USD theo phút của tool; 22/12 lấy từ bộ ảnh từng kỳ riêng."""
    if day=='2026-12-22':
        import mau1m
        k,g,ks,s,z,far,unit=mau1m.load(dict(strikes=o['strikes'],times=o['times'],grid_theo_strike=np.array(o['gex'],float).T.tolist()));return ks,s,z+far,unit
    ks,s,net,unit,_=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'))[day];import gzip
    hm=[f['minute'] for f in json.loads(gzip.decompress((M.ROOT/'data/trtrade/QQQ'/f'{day}.json.gz').read_bytes()))['frames'] if f.get('spot') and any(None not in x[:5] for x in f['rows'])]
    e=[max((i for i,h in enumerate(hm) if h<=t),default=0) for t in o['times']];return ks,s[e],net[e]/1e6,unit[e]/1e6
def load(day):
    o=json.load(open(f'data/quantdecay/grid/QQQ-{day}-1m-gex.json',encoding='utf8'));o['gex']=[[np.nan if v is None else v for v in r] for r in o['gex']]
    if not np.nan_to_num(np.array(o['gex'][0])).any(): o['times'],o['gex'],o['oc']=o['times'][1:],o['gex'][1:],o['oc'][1:]
    ks,s,N,U=tool(day,o);k=np.array(o['strikes'],float);g=np.nan_to_num(np.array(o['gex'],float));al=np.unique(np.r_[ks,k]);up=lambda a,b:(lambda z:(z.__setitem__((slice(None),np.searchsorted(al,b)),a),z)[1])(np.zeros((len(s),len(al))))
    Q=up(g,k);seen=np.isin(al,k);q=M.theirs(day) if day in M.days() else {}
    q={c:np.array([(q.get(t) or {}).get(c) or np.nan for t in o['times']],float) for c in ('cr','ps','flip')}
    N,U=up(N,ks),up(U,ks);t=np.cumsum(Q,0);own=dict(cr=al[t.argmax(1)],ps=al[t.argmin(1)],flip=C.flips(al,t,s,C.WINDOW)[0])
    return dict(day=day,t=o['times'],k=al,s=s,Q=Q,N=N,U=U,seen=seen,q=q if np.isfinite(q['cr']).any() else own,own=own)
def hit(x,a): return tuple(round(100*v,1) for v in C.hits(x['k'],x['s'],np.cumsum(a,0),x['q'],C.WINDOW)[:3])
def days(): return sorted(p.replace('\\','/').split('/')[-1][4:14] for p in glob.glob('data/quantdecay/grid/QQQ-*-1m-gex.json'))
if __name__=='__main__':
    for d in sys.argv[1:] or days():
        x=load(d);s,k=x['s'][:,None],x['k'];up=k>s;sg=np.where(up,1,-1);R=np.where(x['seen'],x['Q']-x['N'],0);dk=np.abs(k-s);O=np.clip(R*sg,0,None)*sg;I=R-O
        print(d,len(x['t']),'phut | luoi mau, quy tac cua minh so voi muc mau',hit(x,x['Q']+np.where(x['seen'],0,x['N'])),'| tool',hit(x,x['N']),'| + phan thieu ngoai tien',hit(x,x['N']+O),'| + phan con lai',hit(x,x['N']+I))
        print('   tong |thieu| ngoai tien %.0f, phan con lai %.0f, |mau| %.0f, |tool| %.0f'%(np.abs(O).sum(),np.abs(I).sum(),np.abs(x['Q']).sum(),np.abs(x['N']).sum()),'| thay o that trong 5/10/20 diem:',[hit(x,np.where((dk<=w)&x['seen'],x['Q'],x['N'])) for w in (5,10,20)])
