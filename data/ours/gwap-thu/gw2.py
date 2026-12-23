import json,datetime as dt,itertools,sys
import numpy as np
sys.path.insert(0,'.')
from server import trtrade as T
at=[[0,131.61],[1,152.86],[3,150.41],[4,158.8],[5,152.44],[7,161.29],[9,161.25],[11,168.11],[12,180.5],[13,184],[14,182],[15,184.42],[16,190.72],[17,190.12],[18,178.04],[19,180.7],[20,183.11],[21,184],[22,183.28],[23,187.6],[24,193.48],[25,199.45],[26,205.14],[27,210],[28,210],[29,211.96],[30,214.32],[31,217],[32,220],[33,225.75],[34,231.88],[35,234.17],[36,238.35],[37,243.22],[38,246],[39,251.5],[40,254],[41,254.35],[42,258.58],[43,260.51],[44,261.39],[46,260],[47,258.24],[48,257],[49,254.39],[50,251.68],[51,248.73],[52,246.61],[53,242.43],[54,240],[55,240.19],[56,236.42],[57,235],[58,233.68],[59,231]]
g={m:670-(y-76)/64.5 for m,y in at}
json.dump({'nguon':'Quantdecay QQQ 1m, doc tu pixel, sai so ~0,02','gwap':{f'{(570+m)//60:02d}:{(570+m)%60:02d}':round(v,3) for m,v in g.items()}},open('data/ours/live/QD-QQQ-2026-12-22-1m-gwap.json','w'))
d=T._replay('QQQ',dt.date(2026,12,22));fr=d['frames'];print(d.get('fields'),len(fr),fr[0]['minute'],fr[-1]['minute'])
mi=[int(f['minute'][:2])*60+int(f['minute'][3:])-570 for f in fr];S=np.array([f['spot'] for f in fr],float)
ks=sorted({r[0] for f in fr for r in f['rows']});ix={k:i for i,k in enumerate(ks)};K=np.array(ks)
A=np.zeros((len(fr),len(K),4))
for i,f in enumerate(fr):
    for r in f['rows']: A[i,ix[r[0]]]=[abs(x or 0) for x in r[1:5]]
near=[ix[k] for k in (665.,667.,668.,670.) if k in ix]
print('GEX call+put theo phut tai',[ks[j] for j in near]);print((A[::12,near,0]+A[::12,near,1]).round(-6)/1e6)
full=np.arange(0,max(mi)+1);hold=[max(j for j,m in enumerate(mi) if m<=t) if t>=mi[0] else 0 for t in full]
P=S[hold];G=(A[...,0]+A[...,1])[hold];GC=A[...,0][hold];GP=A[...,1][hold]
cen={'gia':P}
for s in (.5,1,1.5,2,3):
    w=np.exp(-.5*((K-P[:,None])/s)**2);cen[f'chuong{s}']=(w@K)/w.sum(1)
    for nm,X in (('gex',G),('call',GC),('put',GP)):
        z=w*X;cen[f'{nm}xchuong{s}']=(z@K)/np.maximum(z.sum(1),1e-9)
cen['gex']=(G@K)/G.sum(1)
ret=np.abs(np.diff(P,prepend=P[0]))
vt={'deu':np.ones(len(P)),'|dP|':ret+.05,**{f't^-{a}':(full+1.)**-a for a in (.2,.35,.5,.7,1)},'gexATM':G.sum(1)}
ms=np.array([m for m in g if m<=full[-1]]);y=np.array([g[m] for m in ms]);tr=ms<40
out=[]
for (cn,c),(vn,v) in itertools.product(cen.items(),vt.items()):
    e=(np.cumsum(c*v)/np.cumsum(v))[ms]-y;out.append((np.abs(e[tr]).mean(),np.abs(e[~tr]).mean(),(np.abs(e)<=.1).mean()*100,cn,vn))
for r in sorted(out,key=lambda r:r[0])[:14]: print('hoc %.3f | de rieng %.3f | trong 0,1 diem %.0f%% | %s, %s'%r)
