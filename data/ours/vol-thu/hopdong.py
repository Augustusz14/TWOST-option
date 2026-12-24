"""Vòng 5c: số hợp đồng 0DTE thật (từ lưới mẫu 5m, 16/18/21) tăng theo giờ và theo khoảng cách ra sao; hồi quy log. Chấm phiên để riêng."""
import pickle,sys
import numpy as np
sys.path.insert(0,'.');sys.path.insert(0,'data/ours/vol-thu')
from du import grid
D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));T={}
for day in ('2026-12-16','2026-12-18','2026-12-21'):
    x=grid(day,D);k,s,U=x['k'],x['s'],x['unit'];up=k>s[:,None];dk=np.abs(k-s[:,None]);n=(x['g']-x['net'])*np.where(up,1,-1)/np.maximum(U,1)
    ok=(U>U.max(1,keepdims=True)*.1)&np.isfinite(n)&(dk>.3);ks,sp=D[day][0],D[day][1]
    # đặc trưng nhân quả: thời gian giá đã ở gần strike (nhiều bề rộng), khoảng cách, giờ, |OI ròng|
    F=[]
    for w in (1,3,8,20): F.append(np.cumsum(np.exp(-np.abs(k-sp[:,None])/w),0)[x['t']-1])
    oi=np.nanmedian(np.where(U>U.max(1,keepdims=True)*.05,np.abs(x['net'])/np.maximum(U,1),np.nan),0);oi=np.nan_to_num(oi,nan=1000)
    feat=np.stack([np.log(f+.5) for f in F]+[dk,np.sqrt(dk),np.log(x['t'])[:,None]*np.ones_like(dk),up*1.,(k%10==0)*np.ones_like(dk),(k%10==5)*np.ones_like(dk),np.log(oi+100)*np.ones_like(dk),np.ones_like(dk)],-1)
    T[day]=(feat[ok],n[ok],U[ok]*1e-6)
nm='gan1 gan3 gan8 gan20 kc can_kc gio call r10 r5 oi 1'.split();np.set_printoptions(suppress=True,precision=2,linewidth=200)
for h in list(T)+['tat ca']:
    A=np.concatenate([T[d][0] for d in T if d!=h]);y=np.concatenate([T[d][1] for d in T if d!=h]);u=np.concatenate([T[d][2] for d in T if d!=h])
    b=np.linalg.lstsq(A*u[:,None],np.log(np.clip(y,200,None))*u,rcond=None)[0]
    for _ in range(30): # Gauss-Newton trên GEX (n x unit), có hãm
        p=np.exp(np.clip(A@b,0,14))*u;J=A*p[:,None];b=b+.5*np.linalg.solve(J.T@J+1e-3*np.trace(J.T@J)/len(b)*np.eye(len(b)),J.T@(y*u-p))
    if h=='tat ca': print('he so',dict(zip(nm,np.round(b,2))));continue
    a,y,u=T[h];p=np.exp(np.clip(a@b,0,14))*u;r=y*u;print(h,'R2 GEX thieu %.2f'%(1-((r-p)**2).sum()/((r-r.mean())**2).sum()),'| tuong quan %.2f'%np.corrcoef(r,p)[0,1],'| tong doan/that %.2f'%(p.sum()/r.sum()),'| phan am %.2f'%(y<0).mean())
