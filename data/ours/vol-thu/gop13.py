"""Vòng 13: giữ khối lượng 0DTE đang có trong tool, chỉ đổi phần kỳ xa theo từng nhóm hợp đồng (ngoài tiền / trong tiền, call / put) nhân p "có mặt" (p học không có phiên đang chấm).
Chạy: python data/ours/vol-thu/gop13.py"""
import pickle,sys,warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
import tim10 as T
from server import gex
def one(d):
    x=T.rd(d);b=pickle.load(open(f'data/ours/vol-thu/fold/v10-1-.05-0-{d}.pkl','rb'));K,s=x['K'],x['s'];c,p=gex.volume_est(K,np.repeat(s,2)[:390]);z=x['dte']==0
    u=np.zeros((len(K),len(s)));np.maximum.at(u,x['i'][z],x['u'][z]);v0=u.T*np.where(K>s[:,None],c[1::2],-p[1::2]);h=T.parts(x,b)[2];P=1-np.exp(-h);O=x['oi']*x['usg'];su=lambda m:T.SU(x,m.astype(np.float32)).T
    z=z[:,None];far=~z;call=(x['sg']>0)[:,None];otm=x['z']>0;near=np.abs(x['k'][:,None]/s-1)<.03;base=v0+su(O*z);f=lambda w:base+su(O*far*np.where(w,P,1))
    med=np.median(P[(far&otm)]);R={'dang co':f(far&False),'moi ky xa x p':f(far),'put x p':f(~call),'put ngoai tien x p':f(~call&otm),'trong tien x p':f(~otm),'put moi loai + call trong tien':f(~call|~otm),'xa gia 3%% x p':f(~near),
       'bo trong tien':base+su(O*far*otm),'p co dinh 0.5 cho put ngoai tien':base+su(O*far*np.where(~call&otm,.5,1)),'0DTE trong tien x p them':v0+su(O*np.where(~otm|~call,P,1))}
    b2=pickle.load(open(f'data/ours/vol-thu/fold/v10-1-.05-2-{d}.pkl','rb'));n2=T.cell(x,b2);n1=T.cell(x,b);A,B=R['dang co'],R['moi ky xa x p']
    R['vong 10 nang o gan gia']=n2;R['gop deu 3 (dang co, xa x p, vong 10 gan gia)']=(A+B+n2)/3;R['gop deu 2 (dang co, xa x p)']=(A+B)/2;R['gop deu 4']=(A+B+n1+n2)/4
    return d,{k:T.score(x,v)[:3] for k,v in R.items()}
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: O=list(ex.map(one,T.days()))
    for k in O[0][1]: print('%-46s'%k,'CR %.1f PS %.1f flip %.1f TB %.1f'%(*np.mean([o[1][k] for o in O],0),np.mean([o[1][k] for o in O])),[np.round(o[1][k]).astype(int).tolist() for o in O])
