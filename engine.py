# tiny-chess-01 entry: the engine, packed by makefun compress into main.py.
# 0x88 board, incremental material+piece-square eval, iterative deepening negamax
# with alpha-beta, PVS, a transposition table, null move, LMR, killers and a
# capture/promotion quiescence search; a fixed node budget, never a clock.
import json,os,urllib.request as R
def po(p,b):
 return json.load(R.urlopen(R.Request(os.environ["MAKEFUN_ENV_URL"]+p,json.dumps(b).encode(),{"content-type":"application/json"})))
V=[0,100,320,330,500,900,0]
P=["gkmoomkgRUWXXWURMOQUUQOMJLNRRNLJIJLNNLJIHIJLLJIHHHHHHHHHHHHHHHHH",
">CDHHDC>CHJKKJHCHKNOONKHJMPQQPMJJMPQQPMJHKNOONKHCIKLLKIC>BDHHDB>",
"DFFFFFFDFIIIIIIFGJKKKKJGGIKLLKIGGJKLLKJGGIJKKJIGFIIIIIIFDFFFFFFD",
"HIJKKJIHNOPQQPONJKLMMLKJJKLMMLKJJKLMMLKJJKLMMLKJJKLMMLKJHIJKKJIH",
"DFFGGFFDFHIJJIHFFIJKKJIFGJKLLKJGGJKLLKJGFIJKKJIFFHIJJIHFDFFGGFFD",
"NPOMMOPNOQPNNPQOLMNNNNMLEDCBBCDEA?>==>?A=;:99:;=9765567975433457"]
W=[[]]
for s in P:
 a=[0]*256
 for q in range(120):
  if q&0x88:continue
  a[q]=ord(s[((7-(q>>4))<<3)+(q&7)])-72
  a[q+128]=ord(s[((q>>4)<<3)+(q&7)])-72
 W.append(a)
B=[0]*128
K=[4,116]
CR=15
EP=-1
SD=0
HM=0
EV=0
NB=[0,0]
NPC=0
PF=[[0]*8,[0]*8]
NPP=0
ST=[]
KN=(18,33,14,31,-18,-33,-14,-31)
KD=(17,16,15,1,-1,-15,-16,-17)
BD=(17,15,-15,-17)
RD=(16,1,-1,-16)
OF=[0,0,KN,BD,RD,BD+RD,KD]
SQ=tuple(r*16+f for r in range(8) for f in range(8))
CRM={4:3,116:12,0:2,7:1,112:8,119:4}
RK=((0,3),(7,5))
KIL=[[0,0] for _ in range(128)]
TT={}
PATH={}
NM=0
LM=62000
MP=0
BM=0
MT=30000
RL=set()
DX=(3,2,1,0,0,1,2,3)
def val(p,s):
 t=p&7
 return (V[t]+W[t][s+(128 if p&8 else 0)])*(1-2*(p>>3))
def att(sq,ec):
 b=B;e=ec<<3
 for d in (-15,-17) if ec==0 else (15,17):
  u=sq+d
  if not(u&0x88) and b[u]==1|e:return 1
 for o,c in ((KN,2),(KD,6)):
  for d in o:
   u=sq+d
   if not(u&0x88) and b[u]==c|e:return 1
 for o,c in ((BD,3),(RD,4)):
  for d in o:
   u=sq+d
   while not(u&0x88):
    q=b[u]
    if q:
     if q==c|e or q==5|e:return 1
     break
    u+=d
 return 0
def mk(m):
 global CR,EP,SD,HM,EV,NB,NPC
 f=m&255;t=m>>8&255;pr=m>>16&7
 p=B[f];cp=B[t];tp=p&7
 ST.append((f,t,pr,cp,p,CR,EP,HM,EV))
 np=p if tp!=1 or not pr else pr|(p&8)
 EV+=val(np,t)-val(p,f)
 if cp:
  EV-=val(cp,t)
  if (cp&7)==3:NB[cp>>3]-=1
  if (cp&7)==1:
   NPC-=1;c2=cp>>3
   PF[c2][t&7]&=~(1<<(t>>4))
 if tp==1:
  c2=p>>3
  PF[c2][f&7]&=~(1<<(f>>4))
  if pr:
   NPC-=1
   if pr==3:NB[c2]+=1
  else:
   PF[c2][t&7]|=1<<(t>>4)
 B[f]=0;B[t]=np
 if tp==1 and not cp and t==EP and abs(t-f)!=16:
  q=EP-(16 if p>>3==0 else -16)
  B[q]=0;EV-=val(1|((1-(p>>3))<<3),q);NPC-=1;c2=1-(p>>3)
  PF[c2][q&7]&=~(1<<(q>>4))
 if tp==6:
  K[p>>3]=t
  if t-f==2 or f-t==2:
   x,y=RK[t>f];x+=112*(p>>3);y+=112*(p>>3)
   B[x]=0;B[y]=4|(p&8);EV+=val(4|(p&8),y)-val(4|(p&8),x)
 CR&=~(CRM.get(f,0)|CRM.get(t,0))
 EP=(f+t)//2 if tp==1 and abs(t-f)==32 else -1
 HM=0 if cp or tp==1 else HM+1
 SD^=1
def um():
 global CR,EP,SD,HM,EV,NB,NPC
 f,t,pr,cp,p,c,e,h,v=ST.pop()
 EV=v;CR=c;EP=e;HM=h
 if f<0:SD^=1;return
 B[f]=p;B[t]=cp
 if (cp&7)==3:NB[cp>>3]+=1
 if (cp&7)==1:
  NPC+=1;c2=cp>>3
  PF[c2][t&7]|=1<<(t>>4)
 if (p&7)==1:
  c2=p>>3
  PF[c2][f&7]|=1<<(f>>4)
  if pr:
   NPC+=1
   if pr==3:NB[c2]-=1
  else:
   PF[c2][t&7]&=~(1<<(t>>4))
 if (p&7)==1 and not cp and t==e and abs(t-f)!=16:
  q=e-(16 if p>>3==0 else -16)
  B[q]=1|((1-(p>>3))<<3);NPC+=1;c2=1-(p>>3)
  PF[c2][q&7]|=1<<(q>>4)
 if (p&7)==6:
  K[p>>3]=f
  if t-f==2 or f-t==2:
   x,y=RK[t>f];x+=112*(p>>3);y+=112*(p>>3)
   B[y]=0;B[x]=4|(p&8)
 SD^=1
def mv(sd,co,ply=0):
 global NPP
 b=B
 NPP=0
 CP=[];QU=[]
 for f in SQ:
  p=b[f]
  if not p or (p>>3)!=sd:continue
  t=p&7
  if t>2 and t<6:NPP+=1
  if t==1:
   d=16 if sd==0 else -16
   pl=[]
   u=f+d
   if not b[u]:pl.append((u,0))
   for e in (d+1,d-1):
    u=f+e
    if u&0x88:continue
    q=b[u]
    if q:
     if (q>>3)!=sd:pl.append((u,q))
    elif u==EP and EP>=0 and b[EP-d]==1|((1-sd)<<3):pl.append((u,9))
   for u,q in pl:
    if u>>4==(7 if sd==0 else 0):
     for pr in (5,4,3,2):CP.append((-V[pr],f|u<<8|pr<<16|(q&7)<<19))
    elif q:CP.append((-V[q&7],f|u<<8|(q&7)<<19))
    elif not co:QU.append(f|u<<8)
   if not co and f>>4==(1 if sd==0 else 6) and not b[f+d] and not b[f+2*d]:QU.append(f|(f+2*d)<<8)
  else:
   for d in OF[t]:
    u=f+d
    while not(u&0x88):
     q=b[u]
     if q:
      if (q>>3)!=sd:CP.append((-V[q&7],f|u<<8|(q&7)<<19))
      break
     if not co:QU.append(f|u<<8)
     if t==2 or t==6:break
     u+=d
 CP.sort()
 C=[c[1] for c in CP]
 if not co:
  k1,k2=KIL[ply]
  if k1 or k2:
   QU=[m for m in QU if m==k1]+[m for m in QU if m==k2]+[m for m in QU if m!=k1 and m!=k2]
  C+=QU
  kc=4+112*sd;eo=1-sd
  if B[kc]==6|(sd<<3) and not att(kc,eo):
   for bit,rf,ds,cr,x in ((1,7,6,(5,6),()),(2,0,2,(3,2),(1,))):
    if CR&(bit<<(2*sd)) and B[rf+112*sd]==4|(sd<<3) and not any(B[q+112*sd] for q in cr+x):
     B[kc]=0
     if not any(att(q+112*sd,eo) for q in cr):C.append(kc|(ds+112*sd)<<8)
     B[kc]=6|(sd<<3)
 return C
def ev():
 e=EV
 if NB[SD]>1 and NB[1-SD]<2:e+=30
 if NPC<6:
  k=K[SD]
  g=(3-max(DX[k&7],DX[k>>4]))*(6-NPC)*3
  e+=g if SD==0 else -g
 k=K[SD];r=(k>>4)+(1 if SD==0 else -1);f=k&7;pen=0
 for df in (-1,0,1):
  ff=f+df
  if 0<=ff<8 and 0<=r<8 and PF[SD][ff]>>r&1:pen+=8
 e+=pen if SD==0 else -pen
 return e if SD==0 else -e
def qse(a,b,ply):
 global NM
 NM+=1
 if NM>LM:return 0
 if HM>=100:return 0
 s=ev()
 if s>=b:return s
 if s>a:a=s
 sd=SD
 ck=att(K[sd],1-sd)
 for m in mv(sd,0 if ck else 1,ply):
  g=(m>>19)&7
  if not ck and g and not(m>>16&7) and V[g]+200<a:continue
  mk(m)
  if not att(K[1-SD],SD):
   v=-qse(-b,-a,ply+1)
   if v>=b:um();return v
   if v>a:a=v
  um()
 return a
def srch(d,a,b,ply):
 global NM,BM,SD,HM
 NM+=1
 if NM>LM:return 0
 if HM>=100:return 0
 sd=SD
 ck=att(K[sd],1-sd)
 if ck:d+=1
 if d<=0:return qse(a,b,ply)
 key=bytes(B)+bytes((SD,CR,EP&255))
 if key in PATH:return 0
 PATH[key]=1
 e=TT.get(key)
 tm=0
 if e is not None:
  td,ts,tf,tm=e
  if td>=d:
   if tf==0 or (tf==1 and ts>=b) or (tf==2 and ts<=a):
    if ply==0:BM=tm
    del PATH[key]
    return ts
 ms=mv(sd,0,ply)
 if tm and tm in ms:
  ms.remove(tm);ms.insert(0,tm)
 if ply==0:
  ms=[m for m in ms if uci(m) in RL]
  if not ms:
   del PATH[key]
   return 0
 if d>=3 and not ck and HM==0 and NPP:
  ST.append((-1,0,0,0,0,CR,EP,HM,EV))
  SD^=1;HM=1
  v=-srch(d-3,-b,-b+1,ply+1)
  um()
  if v>=b:
   del PATH[key]
   return b
 best=-MT-1;nleg=0;first=1;bm=0;a0=a
 for i,m in enumerate(ms):
  mk(m)
  if att(K[1-SD],SD):
   um();continue
  nleg+=1
  if first:v=-srch(d-1,-b,-a,ply+1);first=0
  else:
   if d>=3 and i>=3 and ply and not ck and not((m>>19)&7):v=-srch(d-2,-a-1,-a,ply+1)
   else:v=-srch(d-1,-a-1,-a,ply+1)
   if v>a and v<b:v=-srch(d-1,-b,-a,ply+1)
  um()
  if v>best:
   best=v;bm=m
   if ply==0:BM=m
  if v>a:
   a=v
   if a>=b:
    if not((m>>19)&7):KIL[ply]=[m,KIL[ply][1]]
    break
  if NM>LM:break
 if not nleg and NM<=LM:
  del PATH[key]
  return 0 if not ck else -MT+ply
 if best>-MT+100 and best<MT-100 and NM<=LM:
  fl=1 if a>=b else (2 if best<=a0 else 0)
  o=TT.get(key)
  if o is None or d>=o[0]:TT[key]=(d,best,fl,bm)
 del PATH[key]
 return best
def uci(m):
 f=m&255;t=m>>8&255;pr=m>>16&7
 return "abcdefgh"[f&7]+str((f>>4)+1)+"abcdefgh"[t&7]+str((t>>4)+1)+(" nbrq"[pr-1] if pr else "")
def load(f):
 global B,CR,EP,SD,HM,EV,K,NB,NPC
 p=f.split();b=[0]*128;k=0;EV=0;K=[0,0];NB=[0,0];NPC=0
 PF[0]=[0]*8;PF[1]=[0]*8
 for c in p[0]:
  if c=="/":pass
  elif c.isdigit():k+=int(c)
  else:
   t=" PNBRQK".index(c.upper());q=t if c.isupper() else t|8
   s=((7-(k>>3))<<4)+(k&7)
   b[s]=q;EV+=val(q,s)
   if t==6:K[q>>3]=s
   if t==3:NB[q>>3]+=1
   if t==1:
    NPC+=1;PF[q>>3][s&7]|=1<<(s>>4)
   k+=1
 B=b
 SD=0 if p[1]=="w" else 1
 CR=0
 for c in p[2]:
  if c!="-":CR|=1<<"KQkq".index(c)
 EP=0 if p[3]=="-" else (int(p[3][1])-1)*16+ord(p[3][0])-97
 HM=int(p[4])
while 1:
 g=po("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  load(g["fen"]);RL=set(g["legal_moves"]);best=None
  if len(TT)>200000:TT.clear()
  MP+=1
  LM=62000 if MP<=120 else (48000 if MP<=300 else 32000)
  pv=None
  for d in range(1,10):
   NM=0;BM=0;PATH.clear()
   if pv is None:v=srch(d,-MT-1,MT-1,0)
   else:
    v=srch(d,pv-50,pv+50,0)
    if v<=pv-50 or v>=pv+50:
     NM=0;BM=0;PATH.clear()
     v=srch(d,-MT-1,MT-1,0)
   if NM>LM:break
   if BM:best=BM
   pv=v
   if v>MT-100 or v<-MT+100:break
  g=po("/move",{"game":g["game"],"move":uci(best) if best is not None else g["legal_moves"][0]})
