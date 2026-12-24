"""Vòng 7: học THẲNG phần thiếu từ lưới 1 phút (Replay) của nhiều phiên. Ô = tổng trọng số x (các phần GEX của tool + khối lượng ước lượng).
Khối lượng = tốc độ giao dịch theo khoảng cách ngoài tiền (chia cho biên độ kỳ vọng còn lại), theo giờ, theo strike tròn, nhân (OI)^a; cộng dồn từ đầu phiên.
Hồi quy ridge trên GEX CỘNG DỒN (chính là số quyết định mức). Học các phiên khác, chấm phiên để riêng; đầu vào chỉ là số trtrade1 tới phút đang xét.
Chạy: python data/ours/vol-thu/tim7.py [a] [lam] [tong]"""
import json,pickle,sys,warnings,itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings('ignore');sys.path[:0]=['.','data/ours/vol-thu']
from tools.parity import cumulative as C
W='z_ngoai z_trong gan_ngoai xa_ngoai trong trong2 muon_ngoai muon_trong'.split();PRI=np.array([1,1,1,1,1,0,0,0.]);CX=np.array([-2,-1,-.35,.0,.35,.7,1.1,1.6,2.3,3.2])
def raw(day):
    ks,s,P,q=pickle.load(open('data/ours/vol-thu/nap6.pkl','rb'))[day];n=len(s);o=json.load(open(f'data/quantdecay/grid/QQQ-{day}-1m-gex.json',encoding='utf8'))
    m=(ks>s.min()*.94)&(ks<s.max()*1.06);ks=ks[m];P={k:v[:,m].astype(float)/1e6 for k,v in P.items()};Q=np.zeros((n,len(ks)));seen=np.zeros(len(ks),bool);G=np.array([[np.nan if v is None else v for v in r] for r in o['gex']],float)
    ix=[int(t[:2])*60+int(t[3:])-570 for t in o['times']]
    for i,k in enumerate(o['strikes']):
        j=np.searchsorted(ks,k)
        if j<len(ks) and ks[j]==k: seen[j]=True;Q[[a for a in ix if a<n],j]=np.nan_to_num(G[[a for a in range(len(ix)) if ix[a]<n],i])
    if not Q[0].any(): Q[0]=Q[1]
    return day,ks,s,P,q,Q,seen
def feats(d,a):
    """(cơ sở cộng dồn [F, phút, strike], đích cộng dồn, ...) lấy mẫu mỗi 3 phút khi học."""
    day,ks,s,P,q,Q,seen=d;n=len(s);t=np.arange(n);S=s[:,None];U=P['unit'];up=ks>S
    pk=U.max(1);sd=.3989*S[:,0]*.01*100/np.maximum(pk*1e6,1)*S[:,0];sd=np.clip(sd/S[:,0]*1.0,1e-4,.05) # đỉnh gamma ATM -> sigma căn T
    sd=np.minimum.accumulate(np.maximum(sd,np.median(sd)*.25));x=(ks-S)/S/np.maximum(sd,.0012)[:,None]
    oi=lambda z:np.nan_to_num(np.nanmedian(np.where(U>U.max(1,keepdims=True)*.05,np.abs(z)/np.maximum(U,1e-9),np.nan),0),nan=300.)
    c=np.where(up,P['z_ngoai'],P['z_trong']);p=np.where(up,P['z_trong'],P['z_ngoai']);wo=[((oi(z)+200)/1500)**a for z in (c,p)]
    T=[np.ones(n),t/390,np.exp(-t/25)];rg=[(ks%5!=0)*1.,(ks%10==5)*1.,(ks%10==0)*1.];F=[np.cumsum(P[w],0) for w in W]
    for side,(sg,o_) in enumerate(((1,wo[0]),(-1,wo[1]))):
        ok=(ks>S) if side==0 else (ks<S);B=np.stack([np.exp(-((sg*x-cx)/(.28+.22*abs(cx)))**2/2) for cx in CX])
        for tw in T:
            cum=np.cumsum(B*tw[:,None],1)*o_;base=cum*(sg*U*ok)
            for r in rg: F+=[np.cumsum(b*r,0) for b in base]
    return np.stack(F).astype(np.float32),np.cumsum(Q,0)
def gram(a):
    d,al=a;F,Y=feats(d,al);w=1/np.maximum(np.abs(Y[:,d[6]]).max(1),1e-6);i=np.arange(8,len(Y),3);X=(F[:,i][:,:,d[6]]*w[i][:,None]).reshape(len(F),-1).astype(float);y=(Y[i][:,d[6]]*w[i][:,None]).ravel();return X@X.T/len(i),X@y/len(i),y@y/len(i)
def solve(Gs,lam):
    A=sum(g[0] for g in Gs)/len(Gs);b=sum(g[1] for g in Gs)/len(Gs);n=len(b);pr=np.r_[PRI,np.zeros(n-8)];sc=np.sqrt(np.maximum(np.diag(A),1e-12));D=np.diag(lam*sc**2*np.r_[np.full(8,3.),np.ones(n-8)]+1e-12);return np.linalg.solve(A+D,b+D@pr)
def lv(d,a): return np.array(C.hits(d[1],d[2],a,d[4],C.WINDOW)[:3])*100
def one(a):
    d,al,ws=a;F,Y=feats(d,al);sn=d[6];out=[]
    for w in ws:
        p=np.tensordot(w,F,1);w2=1/np.abs(Y[:,sn]).max(1)[:,None];r=((Y-p)*w2)[:,sn];b=((Y-np.tensordot(np.r_[PRI,np.zeros(len(w)-8)],F,1))*w2)[:,sn];out.append((*lv(d,p),1-(r**2).sum()/(b**2).sum()))
    Yf=np.where(sn,Y,np.cumsum(sum(d[3][k] for k in W[:5]),0));return d[0],np.array(out),lv(d,Yf),lv(d,np.tensordot(np.r_[PRI,np.zeros(len(F)-8)],F,1))
if __name__=='__main__':
    import glob
    have=sorted(p.replace('\\','/').split('/')[-1][4:14] for p in glob.glob('data/quantdecay/grid/QQQ-*-1m-gex.json'));Dk=pickle.load(open('data/ours/vol-thu/nap6.pkl','rb')).keys();days=[d for d in have if d in Dk]
    AL=[0,.3,.6] if len(sys.argv)<2 else [float(sys.argv[1])];LA=[.003,.03,.3,3] if len(sys.argv)<3 else [float(sys.argv[2])]
    with ProcessPoolExecutor(6) as ex:
        D=list(ex.map(raw,days));print(days)
        for al in AL:
            G=list(ex.map(gram,[(d,al) for d in D]));WS=[[solve([g for j,g in enumerate(G) if j!=i],l) for l in LA] for i in range(len(D))];R=list(ex.map(one,[(d,al,w) for d,w in zip(D,WS)]))
            for l,lam in enumerate(LA): print('a',al,'lam',lam,'DE RIENG CR %.1f PS %.1f flip %.1f | phan thieu giai thich %.2f'%tuple(np.mean([r[1][l] for r in R],0)),'| tung phien',[tuple(np.round(r[1][l],2).tolist()) for r in R] if len(R)<4 or len(sys.argv)>1 else '')
        print('luoi mau',np.round(np.mean([r[2] for r in R],0),1),'tool',np.round(np.mean([r[3] for r in R],0),1),[tuple(np.round(r[3],1).tolist()) for r in R])
