"""Vòng 5: nạp phần Quantdecay có mà tool không có (lưới của họ trừ GEX mọi kỳ của tool), đổi ra số hợp đồng 0DTE."""
import json,pickle,sys
import numpy as np
sys.path.insert(0,'.')
from tools.parity import cumulative as C, model as M
def grid(day,D):
    ks,s,net,unit,q=D[day];d=json.load(open(f'data/quantdecay/grid/QQQ-{day}-5m-gex.json',encoding='utf8'))
    g=np.array([[np.nan if v is None else v for v in r] for r in d['gex']],float);g=g if g.shape==(len(d['times']),len(d['strikes'])) else g.T
    e=np.array([min(M.mins(t)-570+4,len(s)-1) for t in d['times']]);k=np.array(d['strikes'],float)
    i=np.searchsorted(ks,k);ok=(i<len(ks));ok[ok]&=ks[i[ok]]==k[ok]
    return dict(t=e+1,k=k[ok],s=s[e],g=1e6*g[:,ok],net=net[np.ix_(e,i[ok])],unit=unit[np.ix_(e,i[ok])])
if __name__=='__main__':
    D=pickle.load(open('data/ours/vol-thu/nap.pkl','rb'));np.set_printoptions(linewidth=230,suppress=True,precision=1)
    for day in ('2026-12-16','2026-12-18','2026-12-21'):
        x=grid(day,D);R=x['g']-x['net'];print(day,'gia',x['s'][[0,12,24,48,77]],'max unit',x['unit'].max())
        for j in (0,6,12,24,48,70,77):
            near=np.abs(x['k']-x['s'][j])<=11;N=R[j]/np.maximum(x['unit'][j],x['unit'][j].max()*.02)
            print(x['t'][j],'S%.1f'%x['s'][j]);print('  k  ',x['k'][near]);print('  QD ',x['g'][j][near]/1e6);print('  tool',x['net'][j][near]/1e6);print('  N   ',N[near])
