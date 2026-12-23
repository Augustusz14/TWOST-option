"""Ghi (ghi nối, không ghi đè) khối `hau` và `drift` của endpoint atas (trtrade1) mỗi phút tới 16:01 NY. Chạy từ thư mục dự án."""
import datetime as dt,gzip,json,sys,time
from pathlib import Path
sys.path.insert(0,'.')
import requests
from server import trtrade as T
from server.base import ET
seen={}
while dt.datetime.now(ET).time()<dt.time(9,29): time.sleep(20)  # bật sớm thì chờ tới giờ mở cửa
while (now:=dt.datetime.now(ET)).time()<dt.time(16,1):
    for t in ('QQQ','SPY'):
        try:
            r=requests.get(T.BASE+'atas',params={'ticker':t},headers={'X-API-Key':T._key()},timeout=25,allow_redirects=False)
            j=r.json();h=j.get('hau') or {}
            if r.ok and seen.get(t)!=h.get('ts'):
                seen[t]=h.get('ts');f=Path(f'data/ours/atas/{t}-{now:%Y-%m-%d}.jsonl.gz')
                with gzip.open(f,'at',encoding='utf-8') as o:o.write(json.dumps({'read':f'{now:%H:%M:%S}','meta':j['meta'],'hau':h,'front':{a:j['exposure']['front'][a] for a in('gex_c','gex_p')},'all':{a:j['exposure']['all'][a] for a in('gex_c','gex_p')},'strikes':j['exposure']['strikes'],'drift':j['drift']['rows'][-8:]})+'\n')
                print(t,f'{now:%H:%M:%S}',h.get('ts'),h.get('net'),flush=True)
        except Exception as e: print(t,type(e).__name__,flush=True)
    time.sleep(60)
