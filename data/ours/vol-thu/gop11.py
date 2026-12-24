"""Vòng 11: chấm cùng một thước trên 11 phiên lưới 1m của Replay (phiên để riêng): chỉ OI, ước lượng đang có trong tool, mô hình vòng 10, và trung bình
hai cái. In thêm sai số khối lượng từng strike của mô hình (log của tổng cả phiên thật / đoán) để so với nhieu.py. Chạy: python data/ours/vol-thu/gop11.py [thẻ]"""
import glob,pickle,sys,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
import tim10 as T
from server import gex
from tools.parity import cumulative as C
TAG=sys.argv[1] if len(sys.argv)>1 else 'v10-1-.05-0'
def one(d):
    x=T.rd(d);b=pickle.load(open(f'data/ours/vol-thu/fold/{TAG}-{d}.pkl','rb'));K,s=x['K'],x['s'];p1=np.repeat(s,2)[:390]
    c,p=gex.volume_est(K,p1);oi=T.SU(x,x['usg']*x['oi']).T;z=(x['dte']==0)[:,None]
    u=np.zeros((len(K),len(s)));np.maximum.at(u,x['i'][z[:,0]],x['u'][z[:,0]]);G=u.T;up=K>s[:,None];old=oi+G*np.where(up,c[1::2],-p[1::2]);new=T.cell(x,b)
    R={'chi OI':oi,'dang co trong tool':old,'vong 10':new}
    for w in (.35,.5,.65): R['gop %.2f'%w]=w*new+(1-w)*old
    r,V,h=T.parts(x,b);pr=1-np.exp(-h);far=~z;O=x['oi'];su=lambda m:T.SU(x,m.astype(np.float32)).T;f0=su(x['usg']*O*far);f1=su(pr*x['usg']*(O+V)*far);n0=su(pr*x['usg']*(O+V)*z);o0=su(x['usg']*O*z);v0=G*np.where(up,c[1::2],-p[1::2]);pf=su(pr*x['usg']*O*far)
    R['0DTE tool, ky xa v10']=o0+v0+f1;R['0DTE tool, ky xa chi co mat']=o0+v0+pf;R['0DTE v10, ky xa OI']=n0+f0
    for w in (.35,.5,.65): R['0DTE gop %.2f, ky xa v10'%w]=w*n0+(1-w)*(o0+v0)+f1;R['0DTE gop %.2f, ky xa OI'%w]=w*n0+(1-w)*(o0+v0)+f0
    R['BIET 0DTE THAT, ky xa OI']=x['q2']-0*f0;R['BIET 0DTE THAT, ky xa OI']=np.where(np.abs(K-s[:,None])<12,x['q2'],oi)
    miss=np.where(up,x['q2']-oi,oi-x['q2']);est=np.where(up,new-oi,oi-new);m,e=(np.where(np.abs(K-s[:,None])<12,a,0).sum(0) for a in (miss,est));ok=(m>5)&(e>1)
    L=np.log(m[ok]/e[ok]);W=m[ok]/m[ok].sum();mu=(W*L).sum();return d,{k:T.score(x,v)[:3] for k,v in R.items()},L,float(np.sqrt((W*(L-mu)**2).sum()))
if __name__=='__main__':
    D=[d for d in T.days() if glob.glob(f'data/ours/vol-thu/fold/{TAG}-{d}.pkl')]
    with ProcessPoolExecutor(5) as ex: O=list(ex.map(one,D))
    for k in O[0][1]: print('%-28s'%k,'CR %.1f PS %.1f flip %.1f'%tuple(np.mean([o[1][k] for o in O],0)),'| tung phien',[np.round(o[1][k]).astype(int).tolist() for o in O])
    print(len(D),'phien; sai so khoi luong moi strike (do lech chuan log, bo lech chung ca phien): trung binh %.2f'%np.mean([o[2].std() for o in O]),{o[0][5:]:round(float(o[2].std()),2) for o in O},'co trong so theo do lon: %.2f'%np.mean([o[3] for o in O]),'lech chung',np.round([o[2].mean() for o in O],2))
