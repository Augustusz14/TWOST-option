"""Các phiên sai nặng: tool chọn strike nào, mẫu chọn strike nào, hai strike đó cách nhau bao nhiêu trên GEX cộng dồn của tool."""
import sys
import numpy as np
from collections import Counter
sys.path.insert(0,'data/ours/vol-thu');sys.argv=['x','0']
from tim5 import *
g=np.log([18.5,14,2,3.6,1.2,.54,.1,.9])
for d in days:
    x=prep(d);ks,s,net,unit,q,t,N=x;c,w,r5,r10,put,tp,oi,far=np.exp(g);up=ks>s[:,None];dk=np.abs(ks-s[:,None])
    v=np.cumsum(np.exp(-dk/w)*((t/195)**(tp-1))[:,None],0)*c*np.where(ks%10==0,r10,np.where(ks%5==0,r5,1))*N**oi*np.where(up,1,put)
    a=np.cumsum(net+unit*np.where(up,1,-1)*v,0);A0=np.cumsum(net,0);print(d,'gia %.0f %.0f-%.0f %.0f'%(s[0],s.min(),s.max(),s[-1]))
    for nm,p,sg in (('cr',ks[a.argmax(1)],1),('ps',ks[a.argmin(1)],-1)):
        y=q[nm];ok=~np.isnan(y);c=Counter((int(m),int(u)) for m,u in zip(y[ok],p[ok]) if m!=u).most_common(3)
        o=[]
        for (m,u),n in c:
            j=np.where(ok&(y==m)&(p==u))[0];im,iu=np.searchsorted(ks,m),np.searchsorted(ks,u)
            if im>=len(ks) or ks[im]!=m: o.append(f'mau {m} tool {u}: {n}p (khong co strike)');continue
            o.append('mau %d tool %d: %dp tu %d-%d, uoc luong %.0f%%, chi OI %.0f%%'%(m,u,n,t[j[0]],t[j[-1]],100*np.median(a[j,im]/a[j,iu]),100*np.median(A0[j,im]/A0[j,iu])))
        print('  ',nm,'khop %.0f%%'%(100*(p==y)[ok].mean()),' | '.join(o))
