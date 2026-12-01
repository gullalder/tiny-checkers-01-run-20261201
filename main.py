import os,json,http.client,urllib.parse
S=[(2*(i%4)+(i//4)%2,i//4) for i in range(32)]
I={p:i for i,p in enumerate(S)}
D=[(1,1),(-1,1),(1,-1),(-1,-1)]
A=[[I.get((x+u,y+v),-1) for u,v in D] for x,y in S]
J=[[I.get((x+2*u,y+2*v),-1) for u,v in D] for x,y in S]
Z=['abcdefgh'[x]+str(y+1) for x,y in S]
P={};R={}
for p in (1,2,-1,-2):
 s=1 if p>0 else -1;P[p]=[];R[p]=[]
 for i,(x,y) in enumerate(S):
  r=y if s>0 else 7-y;c=7-abs(2*x-7)-abs(2*y-7)
  P[p].append(s*((100+r*r//2+8*(r==0)+c) if abs(p)==1 else 155+3*c))
  R[p].append([k for k in (A[i] if abs(p)==2 else A[i][:2] if s>0 else A[i][2:]) if k>=0])
def gen(b,s):
 c=[];m=[]
 def jump(b,i,p,path):
  found=False
  for d in (range(4) if abs(p)==2 else range(2) if p>0 else range(2,4)):
   j=A[i][d];k=J[i][d]
   if k>=0 and b[j]*p<0 and not b[k]:
    found=True;t=b.copy();t[i]=t[j]=0;t[k]=p
    if abs(p)==1 and S[k][1]==(7 if p>0 else 0):
     t[k]=2*s;c.append((t,path+(k,),1))
    else:jump(t,k,p,path+(k,))
  if not found and len(path)>1:c.append((b,path,1))
 for i,p in enumerate(b):
  if p*s>0:
   jump(b,i,p,(i,))
   if not c:
    for d in (range(4) if abs(p)==2 else range(2) if p>0 else range(2,4)):
     k=A[i][d]
     if k>=0 and not b[k]:
      t=b.copy();t[i]=0;t[k]=2*s if abs(p)==1 and S[k][1]==(7 if p>0 else 0) else p
      m.append((t,(i,k),0))
 return c or m
def ev(b):
 v=0;mat=0;n=sum(p!=0 for p in b)
 for i,p in enumerate(b):
  if p:
   s=1 if p>0 else -1;mat+=s*(100 if abs(p)==1 else 155)
   v+=P[p][i]+s*2*sum(not b[k] for k in R[p][i])
 if n<9 and mat:
  us=[i for i,p in enumerate(b) if p*mat>0 and abs(p)==2];them=[S[i] for i,p in enumerate(b) if p*mat<0]
  if them:v-=(1 if mat>0 else -1)*3*sum(min(abs(S[i][0]-x)+abs(S[i][1]-y) for x,y in them) for i in us)
 return v+mat*(24-n)//80
def search(b,s,d,a,z,q,h):
 global N
 N+=1
 if N>16000:raise RuntimeError
 if q>=40:return 0,None
 key=(tuple(b),s,q,h);old=T.get(key);alpha=a
 best=old[3] if old else None
 if old and old[0]>=d:
  v=old[1];flag=old[2]
  if flag==0 or flag==1 and v>=z or flag==2 and v<=a:return v,best
 moves=gen(b,s)
 if not moves:return h-10000,None
 if h>=400:return 0,None
 if d<=0 and not moves[0][2]:return ev(b)*s,None
 moves.sort(key=lambda m:(m[1]==best,len(m[1]),H.get((s,m[1]),0),abs(m[0][m[1][-1]])),reverse=True)
 value=-20000;chosen=moves[0][1]
 for i,(t,p,c) in enumerate(moves):
  r=int(i>2 and d>2 and not c and abs(t[p[-1]])==abs(b[p[0]]))
  v=-search(t,-s,max(0,d-1-r),-z if i==0 else -a-1,-a,0 if c else q+1,h+1)[0]
  if i and v>a and (r or v<z):v=-search(t,-s,max(0,d-1),-z,-a,0 if c else q+1,h+1)[0]
  if v>value:value=v;chosen=p
  if v>a:a=v
  if a>=z:
   H[s,p]=H.get((s,p),0)+d*d
   break
 T[key]=(d,value,1 if value>=z else 2 if value<=alpha else 0,chosen)
 return value,chosen
G=0
def choose(g):
 global N,T,H,G
 text,side,q=g['position'].split();b=[{'.':0,'b':1,'B':2,'w':-1,'W':-2}[p] for p in text];s=1 if side=='b' else -1
 if G!=g['game']:T={};H={};G=g['game']
 if len(T)>150000:T={}
 N=0;answer=gen(b,s)[0][1]
 if len(g['legal_moves'])==1:return g['legal_moves'][0]
 for d in range(1,80):
  try:v,p=search(b,s,d,-20000,20000,int(q),g['plies']);answer=p
  except RuntimeError:break
  if abs(v)>9000:break
 return ''.join(Z[i] for i in answer)
def run():
 u=urllib.parse.urlsplit(os.environ['MAKEFUN_ENV_URL']);c=http.client.HTTPConnection(u.hostname,u.port)
 def post(path,data):
  c.request('POST',u.path.rstrip('/')+path,json.dumps(data),{'Content-Type':'application/json'})
  r=c.getresponse();v=json.loads(r.read())
  if r.status!=200:raise ValueError(v)
  return v
 g=post('/game',{})
 while g['status']!='done':
  if g['status']=='over':
   print(g['game'],g['opponent'],g['outcome'],g['reason'],flush=True);g=post('/game',{})
  else:g=post('/move',{'game':g['game'],'move':choose(g)})
 print(json.dumps(g),flush=True)
if __name__=='__main__':run()
