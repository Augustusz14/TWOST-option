"""Vòng 9b: khối `hau` của trtrade1 (đo theo giao dịch?) so với ô mẫu 1 phút cùng phút. Phiên 22/12, mọi ảnh đang có."""
import glob,json,sys,zlib,pickle
import numpy as np
sys.path[:0]=['.','data/ours/vol-thu'];np.set_printoptions(suppress=True,linewidth=220,precision=1)
def lines(p):
    raw=open(p,'rb').read()
    if p.endswith('.json'): yield json.loads(raw);return
    t=b''
    while raw:
        d=zlib.decompressobj(31);t+=d.decompress(raw);raw=d.unused_data
    for l in t.decode('utf8').splitlines():
        if l.strip(): yield json.loads(l)
def snaps(day):
    out={}
    for p in glob.glob(f'data/ours/atas/**/QQQ-{day}*',recursive=True)+glob.glob(f'data/ours/live/trtrade-atas-QQQ-{day}.json'):
        for a in lines(p):
            if a.get('hau'): out[a['hau']['ts'][-5:]]=a
    return out
if __name__=='__main__':
    day=sys.argv[1];o=json.load(open(f'data/quantdecay/grid/QQQ-{day}-1m-gex.json',encoding='utf8'));K=np.array(o['strikes']);G=np.nan_to_num(np.array(o['gex'],float))
    for ts,a in sorted(snaps(day).items()):
        if ts not in o['times']: continue
        if 'exposure' in a: a={**a,**a['exposure']}
        j=o['times'].index(ts);q=G[max(j-2,0):j+3].mean(0);S=a['meta']['spot'];r=np.array([[v if v is not None else 0 for v in x] for x in a['hau']['rows']],float);st=np.array(a['strikes'],float);al=np.nan_to_num(np.array(a['all']['gex_c'],float))+np.nan_to_num(np.array(a['all']['gex_p'],float));fr=np.nan_to_num(np.array(a['front']['gex_c'],float))+np.nan_to_num(np.array(a['front']['gex_p'],float))
        ks=np.intersect1d(np.intersect1d(K,r[:,0]),st);ks=ks[abs(ks-S)<=16];q=q[np.searchsorted(K,ks)];H=r[np.searchsorted(r[:,0],ks)];al=al[np.searchsorted(st,ks)];fr=fr[np.searchsorted(st,ks)]
        print('\n',day,ts,'gia',S);print('strike',ks);print('mau   ',q);print('hau do',H[:,1]);print('hau chuan',H[:,2]);print('hau c3',H[:,3]);print('0dte  ',fr);print('moi ky',al)
        cc=lambda a,b:np.corrcoef(a,b)[0,1];print('tuong quan voi mau: hau do %.2f, hau chuan %.2f, moi ky %.2f | (mau - moi ky) voi (hau do - hau chuan) %.2f, voi c3 %.2f'%(cc(q,H[:,1]),cc(q,H[:,2]),cc(q,al),cc(q-al,H[:,1]-H[:,2]),cc(q-al,H[:,3])))
