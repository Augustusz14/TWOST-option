"""Cột 3 của `hau` có phải khối lượng không: có tăng dần giữa các ảnh, và quan hệ với gamma, GEX chuẩn, GEX đo."""
import gzip,json,numpy as np
np.set_printoptions(suppress=True,linewidth=220,precision=1)
for tk in ('QQQ','SPY'):
  for day in ('2026-12-22','2026-12-23'):
    L=[json.loads(l) for l in gzip.open(f'data/ours/atas/{tk}-{day}.jsonl.gz','rt',encoding='utf8')];print('==',tk,day,[l['hau']['ts'][11:] for l in L],[round(l['meta'].get('spot') or 0,1) for l in L])
    R=[{r[0]:r[1:] for r in l['hau']['rows']} for l in L];S=L[-1]['meta'].get('spot');k=sorted(set.intersection(*map(set,R)));k=[x for x in k if abs(x-S)<=9];print('  k',np.array(k))
    for c,n in ((0,'do'),(1,'chuan'),(2,'cot3')):
        for l,r in zip(L,R): print('  ',n,l['hau']['ts'][11:],np.array([r[x][c] if r[x][c] is not None else np.nan for x in k],float))
    for a,b,l in zip(R,R[1:],L[1:]):
        d=np.array([[abs(b[x][2] or 0)-abs(a[x][2] or 0),abs(a[x][2] or 0)] for x in set(a)&set(b)]);print('  toi',l['hau']['ts'][11:],'|cot3| tang o %.0f%% strike, tong %+.1f%%'%(100*(d[:,0]>0).mean(),100*d[:,0].sum()/max(d[:,1].sum(),1e-9)))
