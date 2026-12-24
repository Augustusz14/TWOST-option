"""Nhập lưới 1 phút đọc từ Replay của Quantdecay (chỉ để đối chiếu) vào data/quantdecay/grid/QQQ-<ngày>-1m-gex.json, đơn vị triệu USD.
Chạy: python data/ours/vol-thu/nhap1m.py <tệp kết quả> ..."""
import json,re,sys
def num(s):
    m=re.fullmatch(r'([+\-−])\$([\d.]+)([KMB]?)',s)
    if not m: return None
    return round((-1 if m[1]!='+' else 1)*float(m[2])*{'':1e-6,'K':1e-3,'M':1,'B':1e3}[m[3]],6)
def read(p):
    t=''.join(x['text'] for x in json.load(open(p,encoding='utf8')) if x['type']=='text')
    o,_=json.JSONDecoder().raw_decode(t[t.index('"'):]);return json.loads(o)
if __name__=='__main__':
    for p in sys.argv[1:]:
        o=read(p);d,m,y=o['ST']['day'].split('/');day=f'{y}-{m}-{d}';G=o['G'];T=sorted(G);K=sorted({float(k) for v in G.values() for k in v});key={float(k):k for v in G.values() for k in v}
        g=[[num(G[t][key[k]]) if key[k] in G[t] else None for k in K] for t in T];bad={v for t in T for v in G[t].values() if num(v) is None};T2=['09:30' if t=='09:00' else t for t in T]
        json.dump(dict(source='Quantdecay Replay 1m, Heat Tracker GEX, doc tren man hinh 2026-12-23',legend=o['ST']['leg'],strikes=K,times=T2,oc=[o['PX'].get(t) for t in T],gex=g),open(f'data/quantdecay/grid/QQQ-{day}-1m-gex.json','w',encoding='utf8'))
        print(day,len(T),'phut',len(K),'strike',T2[0],T2[-1],'| trong',sum(v is None for r in g for v in r),'| la',bad,'|',o['ST']['leg'],'| cot dau toan 0:',not any(g[0]))
