from math import sin,cos,pi,atan2,sqrt as bT,cosh as cP,sinh as cS
import numpy as g
m,bO,aQ,c=None,False,True,1
b,a,b9,cK=0,2,.011,.027
df,bg,de,cx=.082,.018,.057,.005
b8,cJ,cI,bH=.026,.019,.084,.044
b7,dj,b3,cl=1e-6,.002,.038,.007
ck,aD,cj,cG=.065,.015,.035,.004
X,E,cw,be=.003,.17,.001,.21
b6,dd,cv,D=.016,.006,.27,.37
b2,ci,b1,b0=.28,.22,.09,.045
c2,ch,cu,cg=.65,.72,.96,.68
b_,cf,bS,bG=.85,.36,.32,.009
bF,C,b5,bR=.42,.025,.01,.55
bZ,bt,bY,bM=.08,9.81,.04,.012
b4,bL,bX,bW=.15,.23,.13,.14
bK,bI,bQ,bs=.05,.31,.11,.18
br,a4,p,n=.1,.12,.02,1.
i,e,ca,c8=.5,0.,g.sqrt,g.tanh
aI,P,aJ=g.meshgrid,g.clip,g.linalg.inv
aa,I,cA=g.outer,g.asarray,g.sign
cb,R,cB=g.linalg.solve,g.maximum,g.minimum
G,ae,af=g.inf,g.linspace,g.concatenate
ad,cz,cy,Z=g.vstack,g.sin,g.cos,g.tri
ac,x,aG,l=g.arange,g.eye,g.diag,g.array
aH,F,r=g.zeros,g.r_,g.ndarray
bN,W,cm=r.ravel,r.copy,r.cumsum
Q,a1,bP=r.reshape,r.sum,r.clip
ct,f,o,O=r.any,max,abs,min
cn,t,co,cd=range,len,slice,'joint_pos'
cD,cs,aq='joint_vel','root_pos','racket_center_in_right_wrist'
ar,at,au='default_joint_qpos','joint_low','joint_high'
def z(x):return x.swapaxes(c,a)
def d(x,t,k):return j((x-t)*k)
def h(*x):return l(x)
def ab(x):return x is not m
def a8(x):return x[:,m]
cC,a_=a*g.pi,[c,b,a,c,c,b]
def j(x,b=e,a=n):return a if x>a or b>a else b if x<b else x
def k(x,a):
 if isinstance(x,g.ndarray):return bP(x,-a,a)
 return j(x,-a,a)
def ap(a,z):return h(a,a,z)
bJ,M=F[12:15,22:29],aH(3)
aS=h(M,[-.0039635,b,bH],M,[.0039563,-.10021,.24778],[b,-b3,-.013831],[b,-.00624,-.1032],[.015783,b,-.080518],[br,-.00188791,-b5],[b3,b,b],[.046,b,b])
az=h([[c,-.0002,b],[.000192,.961245,.275692],[-5.5e-5,-.275692,.961245]],[[c,b,b],[b,.961262,-.275637],[b,.275637,.961262]])
ak=h(a,b,c,c,b,a,c,b,c,a)
def bz(a,c):
 b,r,a=bp(a)
 p,n,a=b[-1]+r[-1]@c,r[-1,:,1],bu(a)
 return p,n,q(a,p-b).T,(a@n).T
bE=ap(.58,.87)
bC=(b6/h(.095,D,D,c,i,c,c,c,c,c))**a
by=l([18]*3+[90]*7)
bw=aG((b1/h(b0,b1,b1,.52,.48,c,c,c,c2,c))**a)
bD=h(bL,p,p,.86,b_,c,.77,c,.52,.46)
class bc:
 a=e
 def __init__(s,c):
  s.g,s.k,s.e=[I(c[a])[bJ]for a in(ar,at,au)]
  s.s=I(c[aq])
  s.k+=bs
  s.e-=bs
  s.e[4],s.e[8]=-br,1.28
  s.e[:3]=[2.35,.308,.308]
  s.x,s.w,s.b=W(s.g),aH(10),b
  s.g[0],s.g[3],s.g[6]=.73,-.4,1.1
def bk(s,U,w,t,P,x,Q):
 z,v=s.x,s.w
 g,C,J,I=s.b,s.d,s.E,s.c
 s.a*=b_
 r=g and-bZ<t<=-dd
 if P is m or t<-cl or r:
  q=39*(s.g-z)-11*v
  if r:
   r=bz(z,s.s)[2]
   T=a8(bD)*r.T
   q+=s.h*s.i*(38*(T@cb(r@T+bH*aK,[7.2,g*4.9,4.2]-(w+r@v)))-q)
  else:
   s.b=g=b
   q[0]=23*(s.g[0]-z[0])-8*v[0]
 else:
  if not g:
   s.b=g=s.o
   s.j=l([-E,a4,a4,-i,-c2,-.6,1.2,.8,.75,-b2]if g>b else[1.65,b,bQ,-.8,-.2,br,1.26,-b4,.8,br])
   s.f=s.j
  u,A,s.h=P-U-w*j(t,b,ci),x-[b,b5*g,cl],C
  G,u=Q-C*w,(c-C)*h(E,-g*.8,b1)+C*u
  r=d(t,b4,4)
  u[0]=(c-r)*j(u[0],-.238,.49)+r*(bs if g>b else.29)
  u[1]=-g*j(-u[1]*g,bS,.99 if g>b else cu)-g*cI*J
  u[2]=j(u[2],-s.l,bS)
  if ab(I):
   u+=I[:3]*[c,-c,c]
   G*=n+I[3]
  w,L,B=s.f,W(bC),W(s.j)
  K,H,x=u
  r=d(-g*H,.71,5)
  if t>bS:B[0]+=r*((-bI if g>b else 2.03)-B[0])
  else:
   B[0]=w[0]
   L[0]=(b6/.02185)**a
  B[3:5]+=r*([-1.18,-1.14]-B[3:5])
  B[8]+=r*.4
  M,F,r=bE,W(s.k),W(s.e)
  y=e
  if g<e and x<-.104 and t<D:
   K=bT(H**a+(x-be)**a+(K-bX)**a)
   y=d(K,.775,6.7)
   y*=f(d(H,.704,9.),d(-.313,x,19.))
   y*=d(-.128,x,9)
   y*=d(D,t,14.)
   s.a=f(s.a,cg*y)
   r[0]+=cv*y
   r[8]+=ck*y
   u+=y*h(aD,cJ,-.032)
   G*=n+br*y
   A[2]+=b6*y
  N=s.n*d(t,.085,7)*d(.92,t,6)*(n-.67*y)
  r[1]-=df*N
  r[2]-=.2*N
  if g>b:
   K=H**a+(x-bL)**a
   s.a=d(-x,.178,9)*d(K,.897,6)*d(cf,t,7)
   if ab(I):s.a=f(s.a,I[4])
   if t<.16 and K>1.12 and x<-.26 and C>b_ and A[1]>bs:G*=1.18
  elif u[0]<b4 and u[2]<-.322:s.a=j((-.322-u[2])*9,e,.97)*d(.34,t,8)
  s.h*=n-.7*s.a
  r[1]+=bW*s.a
  r[2]+=bQ*s.a
  r[1:3]+=J*(.523-r[1:3])
  r[8]=f(r[8],1.28+E*J)
  if g<e and Q[0]>5.36 and x>df and t>bs and H<.56:
   r[3]=-a4
   F[8]=-bY
   r[4]=-b2
  if t<.33:
   x=f(e,t)
   H,x=X+6.6*x**a,bP(z[:3]+x*v[:3],F[:3],r[:3])
   F[:3]=R(F[:3],x-H)
   r[:3]=cB(r[:3],x+H)
   w=bP(w,F,r)
  S=g*A
  for _ in cn(3):
   Q,N,H,x=bz(w,s.s)
   I,K=af((H,a8(M)*x)),w-bP(w,F,r)
   I=cb(I.T@I+aG(L+dj+2.*(K!=b)),I.T@af([u-Q,M*(S-N)])-L*(w-B)-2.*K)
   w=w+I*O(c,b2/(1e-5+bT(I@I)))
  s.f,M,B=w,H.T@(E*aK+a8(A)*A),.56*g*C
  r=M@G
  r[0]+=4*B
  r=cb(M@H+X*x.T@x+bK*(x[2,:,m]*x[2])+bw,r)
  r*=1.08*O(1.15,10/(o(r).max()+1e-5),G@A/f(br,A@H@r))
  x=j(t,df-aD*y,.48)
  if t>.48:
   w=w-r*b0
   r*=b
  y=O(t,x)
  q=6*(w-z-v*y)/x**a+(4-6*y/x)*(r-v)/x
  x=j(t-(.137 if g<e else bK),.155,.86)
  q[0]=6*(w[0]-z[0])/x**a-(4*v[0]+a*B)/x+12*B*d(ci,t,7)
 g=g<b and t>b
 if g and P[2]<U[2]-bX:q[4]=O(q[4],(bT(132*f(e,(-.2 if u[1]<ch and A[1]+A[2]<-.16 and t<bR else-b0)-z[4]))-v[4])/p)
 g=g and t>bW
 r,q=4.8 if g else 3,k(q,by)
 q[0]=j(q[0]if g else k(q[0],14.),-49*(r+v[0]),49*(r-v[0]))
 for g,r in((c,bW),(a,bQ)):
  r=.308+s.a*r
  r+=J*(.523-r)
  q[g]=k(j(v[g]+p*q[g],-bT(40*f(e,.308+z[g])),bT(40*f(e,r-z[g])))-v[g],i)/p
 s.x,s.w=z+p*v+.0002*q,v+p*q
 return z,v,q
a5=h([b,a,c],[a,b,b],[c,b,b])
a3=g.cross(x(3),g.ones(3))
def bu(v):return v.take(a5,-c)*a3
def bq(a,b):return q(bu(a),b)
def q(A,x):return(A@x[...,m])[...,0]
def da(q):
 w,v=q[0],q[1:]
 return(a*w*w-c)*aK+a*a8(v)*v+a*w*bu(v)
aK,J=x(3),ac(29)
bb,aL,cc=aK
bV=h(c,-c)
aj=h([b,.064452,-.1027],[b,.052,-.030465],[.025001,b,-.12412],[-.078273,.0021489,-.17734],[b,-9.4445e-5,-.30001],[b,b,-.017558])
ah,ai=cy(.1749),cz(.1749)
aN=l([[[ah,b,ag],[b,c,b],[-ag,b,ah]]for ag in(-ai,ai)])
v=aK-a*aa(aL,aL)
ax=h([274,4779,-2606],[2981,-104,-8793],[-5771,-1098,-15078],[546,396,-12074],[-727,b,1114],[2651,b,-1642])
aw=h([b,-3589,-1163],[-23,-727,-6324],[1077,295,-7201],[6496,-445,-1006],[1714,-54,b],[2300,112,-112],[7459,-262,14766])
Y=ad((-7605*cc,ax,ax@v,[349,23,1803],M,[203,34,18457],aw@v,aw))/100000.
Y[22]=[.07082,.00019,.00162]
aC=[1.35,1.52,1.702,1.932,.074,.608]
aB=[.718,.643,.734,.6,.085445,.48405,.700219]
K=h(3.813,*aC,*aC,.214,.086,7.818,*aB[:-1],.8,*aB)
aF=h([1811,37,-34,1419,171,1281],[2377,-4,-391,2412,18,1660],[5777,-541,-2395,7612,-707,3149],[11329,48,-45,11277,-715,1517],[8,b,-3,19,b,13],[223,b,89,1616,b,1667])
aE=h([429,9,6,453,-23,423],[618,c,9,691,5,389],[999,-8,141,1060,29,435],[289,-65,17,415,6,420],[48,4,b,37,b,55],[166,12,12,430,-c,430])
am=h(c,-c,c,c,-c,c)
aY=h([10549,b,a,9309,b,7918],*aF,*am*aF,[107,3,-8,104,b,163],[7,b,b,6,b,8],[121698,31,-3742,109825,-16,27522],*am*aE,[150,38,-3,643,4,560],*aE,[27956,b,b,30104,b,2283])[:,[[0,1,2],[1,3,4],[2,4,5]]]*b7
_=[.01018,.0251]*a+[.00722]*a
aX=aG(1.025*l([b]*6+_*a+_[:1]+_[-2:]+([.00361]*5+[.00425]*a)*a))
L=Z(30,30)[:,1:]
L[7:,:6]=b
L[13:,6:12]=b
L[23:,15:22]=b
bv=h(6,12)
a7=h(cn(10),cn(6,16),cn(12,22),bJ).T
al=l([a_+[b]*4]*a+[ak]*a).T
U=aK[al]
S,an=U[...,m]*U[:,:,m,:],bu(U)
cU,c_=S[:,3],an[:,3]
u=g.tile(aK,(10,4,c,c))
u[[1,3],:2]=a8(aN)
u[3:5,3]=az
u[3:5,2]=v@az@v
aT,aV,aO=u@(aK-S),u@an,u@S
y=l([aS]*4).swapaxes(b,c)
y[:6,0]=aj
y[:6,1]=aj@v
y[3:,2]=y[3:,2]@v
V=F[0:24:4,1:24:4,2:40:4,15:40:4]
a0,aM=bN(al)[V],F[bv,:30]
A=L[aM]
av=af((g.ones((32,6)),A),c)[:,m,:].repeat(3,c)
ao,a6=aK*b,h(.034,b,-.037)
a9=co(m),3
def bp(d,R=m):
 e=a9
 if ab(R):d,e=d[a7],...
 d=d[...,m,m]
 r=aO[e]+aT[e]*cy(d)+aV[e]*cz(d)
 for i in(c,a,4,8):r[i:]=r[:-i]@r[i:]
 p=W(y[e])
 p[1:]=q(r[:-1],p[1:])
 p=cm(p,b)
 if R is m:return p,r,r[J[:10],:,ak]
 p,r=Q(p,-c,3)[V],Q(r,-c,3,3)[V]
 return af((M[m],p))@R.T,R@af((aK[m],r)),r[J,:,a0]@R.T
cO=bp
def dc(p,r,f,t,k,e):
 h,a,P=p+q(r,e.y),av*W(af((ao,aK,f)).T),bu(p[1:])
 i=q(P,f)
 T,g=av*W(af((aK,ao,i)).T),f*a8(k)
 b=t+A@g
 f,u=bu(b),A@(i*a8(k))
 i,l=q(f[3:],g),q(f[3:],p[1:])+u[3:]
 d,j,m=A@i,A@(bq(l,g)+q(P,i)),p[bv]+r[bv]@a6
 g=af((m,h))
 i,g=bu(g),q(f,g)+u
 i,l=j-q(i,d)+q(f,g),T-i@a
 J,L=l[:2],l[2:]
 s,v,o,F=g[:2],g[2:],i[:2],af((J,a[:2]),c)
 a,b,d=a[2:],b[2:],d[2:]
 l,g=Q(L,-c,35),Q(a,-c,35)
 G,n=l.T*e.m.repeat(3),r@aY@z(r)
 H=Q(n@a,-c,35).T
 M,f=G@l+H@g+aX,q(f[2:],q(n,b))
 g,a,T=G@bN(i[2:])+bt*M[:,2]+H@bN(d)+g.T@bN(f),z(a),z(T)
 e._=r[w],L,a[w],v,b[w]
 def x(b):return(T[-1]+a[-1]@bu(b)).T
 def y(a):
  c=bq(b[-1],a)+u[-1]
  return x(a),c,j[-1]+bq(d[-1],a)+bq(b[-1],c)
 i,f=J,a1(e.m)
 return M,g,F,m,s,af((o,d[bv]),c),b[bv],e.m@h/f,e.m@v/f,(a,i,M,d,k,e,t,p,r,b,y,x)
bB,bA=x(35)[:,6:],h(4.,4.,3.,4.,2.,n,n)
w=co(15,30,14)
N=l([bX]*29+[bQ]+[C]*3+[bK]*3+[bZ]*29+[.06]*29)
aZ=l([79.]*3+[6.]*3+[18.]*29)
aU=l([600,600,1400,50,100,45]*a)
def cr(R):return h(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1])*i
def cp(a):
 a,d=cos(a),sin(a)
 return h([a,-d,b],[d,a,b],[b,b,c])
def T(u):return bT(u@u)
def bx(u,a):
 d=T(u)/a
 return u/d if d>c else u
ba=ae(-2.5,2.5,15)[:,m,m]
c6=l([bF]*12+[.74]*17)
c9=cg*l([dd,b9,.03,dj,cl,C]*a)
bU,B=aH((94,47)),x(47)
bU[6:12]=B[:6]
bU[12:29]=B[18:35]
bU[12:15,3:6]=aK
bU[41:53]=B[35:]
bU[53:65]=B[6:18]
c7=l([4.]*6+[bF,bF,1.3,bF,bF,.275,cf,cf,b]+[b3]*7+[E]*7+[b]*24+[bG,bG,.031,cl,X,X]*a+[.022]*29)
c4=g.square([bM,bM,aD,aD,.014,.013]*a)
cY=l([e,e,n,e,e,e]*a)
cW,cV=ap(380,180),ap(32,19)
a2,cq=Z(32),h(13,14,20,21,27,28,4,10)
cZ=cq+6
cX=l([cI]*a+[.06]*4+[b0]*a)
c3=l([.388]*a+[1.54]*4+[.875]*a)
c5=l([.388]*a+[1.54]*4+[G]*a)
c0=l([c,c]+[b]*6)
cT=l([660]*a+[690]*4+[870]*a)
cR=l([9]*a+[12]*4+[10]*a)
cL=l([.56**a]*a+[b1]*4+[bg]*a)
aP,aW,cM=h(3,9),h(4,5,10,11),g.full(24,-G)
aA,cH=F[aP,aW,15:22]+6,aH((66,47))
cH[29:42]=B[aA]
cQ=l([.3]*29+[.134**a]*a+[aD]*4+[p]*7+[c]*24)
c1=l([.25]*29+[b]*a+[5]*4+[4]*7+[.45]*24)
cN=l([G]*6+[12.]*4+[9.]*3)
cF=l([680]*a+[1180]*4+[710]*7)
cE=l([43]*a+[48]*4+[38]*7)
ay,ce=l([b]*a+[.021]*4+[.2]*7),aA-6
class aR:
 H=.315
 def __init__(s,o,d):
  s.m,s.y,s.T,s.l=K,W(Y),n,m
  s.V,s.q=aH(94),aG(N**a)
  for j in(36,65):s.q[j:j+29,j:j+29]-=N[j]**a/29
  s.s,s.R,s.v,s.N=I(d[aq]),b,aH(3),e
  s.a,s.h,s.g=[l(d[k])for k in('kps','kds',ar)]
  s.K,s.J,s.A=s.a,s.h,I(d['torque_limit'])*cu
  s.k,s.e=[I(d[k])for k in(at,au)]
  s.b,s.S,s.x,s.w=aH(a),aH(a),W(o[cd]),W(o[cD])
  s.L,s.D=o['ang_vel'],m
  u,f,i=.86,.072,.023
  d,y,z=Q(l(aI(bV,bV,bV)),3,-c)
  j=g.column_stack((i*d,f*y,g.full_like(d,-u,dtype=float)*(f+i),u*d*z,u*y*z,z))
  C=ad((x(6),-x(6)))
  C[ac(t(C))%6!=2,2]=-l([u,u,i,f,bK]*a)
  Q(C,-c,6,6)[:,:3]*=b4
  f=aH(t(C)+t(j))
  f[[2,8]]=h(600.,-140.)*b4
  d=aH((4,6))
  d[:,:2]=Q(l(aI(bV,bV,indexing='ij')),a,-c).T
  d[:,2]=-.94
  d*=.2
  s.W=ad((C,j,d)),F[f,aH(t(d))]
  s.C,s.Z,s.X=aH(a),aH((a,a)),int(o[cs][1]>-.62)
  s.I,s.d,s.u=e,aH(a),e
  s.g[15:19]=[b4,.66,bZ,.78]
  s.Y,s.P=s.k[ce]+ay,s.e[ce]-ay
  s.P[:2]=G
 U=b
def dh(s,O,r,d,M,P,F,l):
 j,h,A=af((s.v,d,r)),O[cd],s._
 d=s.l
 s.l=j,h,M,P,A,F,l
 if d is m or o(s.c)<.046:return
 d,u,y,S,L,x,v=d
 E,j,F,l=(j-d)/p,i*(M+y),i*(F+x),cB(l,v)
 I,v=h-u,r-d[6:]
 d,M,y=I/p,i*(h+u)-p/12*v,i*(r+d[6:])
 B,r=s.a,s.h
 H,u=r+bK,Q(F[l<C,:3],-c,35)
 h=aJ(j+u.T@u/cJ)[6:,6:]
 x=p/12*h@(H*v+p*B*y)
 G=.88*bP(.92-D*o(x),bs,.92)
 G[:12]*=D
 d+=G*(y+x/(c+o(.0004/60*(h@(H*(h@(H*x)))))/(C+o(x)))+.00025*E[6:]-d)
 O,M=O['last_action']-M+.00025*d,-(d-.0005*E[6:])
 d,v,B=O*B+M*r,o(i*(B*I+r*v)),s.A/cu
 I=R(e,o(d)+v-B)
 d=g.where(o(d)-v<B,d-cA(d)*(I**a/(4*v+cw)),k(d,B))
 H=-j@E-i*(P+S)
 H[6:]+=d-(bs*c8(4*y)+bK*y)
 B,h=aH((35,94)),c-bP(I/(a*v+cw),e,n)
 B[6:,36:65]=aG(-s.K*O*h)
 B[6:,65:]=aG(-s.J*M*h)
 M=aZ
 l,u=j*M@j.T,Q(F[l<cK],-c,35)
 u=u.T*aU[:t(u)]
 l+=u@u.T
 d=.0042*s.K+bQ+b9*o(d)+cl*o(y)+(.028*v+bs*I)
 d[:12]+=cv
 I=.165*(n-G)**a+G**a*(.013+.054*o(x))
 l.flat[::36]+=af(([4,4,4,c,c,c],d**a+I*r**a))
 P,d,F,_,y=[i*(u+v)for u,v in zip(A,L)]
 A,u,x=E[:3]+(A[3]-L[3])/p+bt*cc,(A[4]-L[4])/p,w
 V,d=Q(B[:,30:36],35,a,3).swapaxes(b,c),z(d)
 U,T,W=d[x],s.m[x,m,m],bu(y)
 G=bu(u)+W@W
 for v in cn(a):
  B[:,:30]=q(d,A).T*K
  V[:]=T*(U@G-F@bu(A[x]))@P
  y=B@s.q
  S=y@B.T
  E=aJ(l+S)
  if v:break
  v,O=E@H,E.diagonal()
  L=R(n,o(v)/ca(O)/2.6)
  if L.max()>n:
   l.flat[::36]+=(L**a-c)*3/O
   v=cb(l+S,H)
  L=M*(j.T@v)
  A+=z(d)@L
  G+=bu(z(F)@L)
  B[6+J,65+J]+=I*s.J*r*v[6:]*h
 d=E@y
 h=d.T@H
 u=c/f(n,(o(h)/N).max())
 s.q-=u*(d.T@y)
 x=s.V=k(s.V+u*h,N*1.85)
 s.m=K*(c+x[:30])
 s.T=a1(s.m)/a1(K)
 s.y[w]=Y[w]+Q(x[30:36],-c,3)
 s.a,s.h=s.K*(c+x[36:65]),s.J*(c+x[65:])
def di(s,v,b,a,m,u,x):
 q,w,l,n=s.G
 a,n=f(e,s.c-a),f(e,n+.187-a)
 t,n=h(a,n),f(c,int(g.ceil(n/m)))
 p=a8(t)-m*ac(n)
 r=bP(p,e,u)
 V=m/u*r
 P,u,p=V*(p-i*r),l*b,3.53 if l>e else 3.1
 r=j(((1.52+br*x if l>e else 1.81)-u)/p,e,a)
 r,p=u*a+p*r*(a-i*r),l*(q-v)
 x,q=j((p-.82-r+bF)*2.6)if a>bM else e,h(q-l*(.572+.054*j(p-.45)),w)-v-t*b
 t=l*(-bX+bW*x)-b
 P[1]+=.29*V[1]
 q[1]-=.29*b
 l=j((E-(p-cu-r))/.2)
 l=h(l/.072,c/.19,l/bR,1.36)
 if a<bM:l[0]=l[2]=e
 A=af((P,V))*a8(l)
 H=A.T@A
 H.flat[::n+1]+=.055
 p,t=A.T@(h(*q,t,-b)*l),m*a2[:n,:n]if n<32 else m*Z(n)
 u,v,m=3.53,-3.1,cb(H,p)
 for _ in cn(5):
  q=bP(m,v,u)
  w,r=b+t@q,o(m-q)>bY
  l=o(w)>1.8
  if not ct(r)and not ct(l):break
  H.flat[::n+1]+=3.*r
  p+=3.*q*r
  if ct(l):
   q=12.*t[l].T
   H+=q@t[l]
   p+=q@(k(w[l],1.77)-b)
  m=cb(H,p)
 return k(b+(.487+.095*d(a,.4,4)*x)*j(m[0],v,u),2.62)
def bj(s,_,y):
 ax,aj,q=s.G,s.M,s.c
 ai,M=s.Z,s.R
 s.R+=c
 r,l,t,B=W(_[cd]),_[cD],_['ang_vel'],da(_['root_quat'])
 g=bu((t+s.L)*b5)
 B=B@(aK+g+i*g@g)
 if ab(s.D):
  D=T(t+s.L)*b5
  v=s.D@(aK+sin(D)/f(D,1e-8)*g+(c-cos(D))/f(D*D,1e-12)*g@g)
  u=cv*cr(B@v.T)
  g=bu(u)
  B=(aK+(g+i*g@g)/(c+.25*(u@u)))@v
 s.D,s.L=B,t
 r+=c6*(s.x+b5*(s.w+l)-r)
 s.x,s.w,Z=r,l,B@t
 g,K,A=cO(r,B)
 U,E,aL,al,aW,bz,bw,x,v,bo=dc(g,K,A,Z,l,s)
 ao=atan2(B[1,0],B[0,0])
 aa,a3=divmod(M+c,10)
 if not aa:a3=M
 a7,C=M<17,(aa+s.X)%a
 u,V,am=c-C,.2 if aa else bs,bY
 F,g=V-am,a3*p
 S,aQ,L=g>=F-b7,a1(s.m),al[:,2]-b1*o(K[bv,2,0])-.03*o(K[bv,2,1])
 z,aV=u if L[u]-L[C]<bM else C,U[3:6,3:]@af((Z,l))-bq(x,v*aQ)
 w=h(aV[1],-aV[0])/(aQ*.63)
 s.b+=s.S*p
 t,s.aa=_[cs]+(s.aa if M else x),x
 if not M:s.B,s.t=W(t),e
 t=t-s.B
 s.b+=t[:2]*3.5
 s.B[:2]+=bF*t[:2]+(s.b-w)*p
 s.t+=7*t[2]
 s.B[2]+=bR*t[2]+s.t*p
 ac,t=s.B-x,v-aW[z]
 if ac[2]+L[z]<.008 and not S:
  s.b+=ci*k(t[:2]+w-s.b,bL)
  s.t+=.4*k(t[2]-s.t,bF)
  ac[2]-=bS*(ac[2]+L[z]+b9)
 z=s.b
 t,H=z
 G,aT,I=ac
 s.v,aR,aI=h(*z-w,s.t)-v,ac+al,d(.67,_['time'],4)
 aU,ae=1.52+aI*(1.34-1.52),cp(ao)[:2,:2]
 a5,au=z@ae
 a_=o(au)
 if T(z)>1.15:aU+=k(atan2(H,t)%pi-aU,bS)
 s.u+=k(j(aU,ao-.67,ao+.67)-s.u,ck+aI*(.093-ck))
 bh,bD,t=j(a_-i),1.78+s.j*(2.18-1.78),V-g
 v,N=f(e,t-am),bT(16*V/F)
 X,ay,az=cP(N*v),cS(N*v),x[:2]-al[u,:2]
 w=X*z+N*ay*az
 av=aR[u,:2]+X*az+ay*z/N+(t-v)*w
 if ab(ax):
  bk,v,bp,v=ax
  bl=j((B[1,0]-.56)/bL)
  y[1]+=.97*(di(s,av[1],w[1],t,V,F,bl)-y[1])
  v=o(H)
  y[0]=k(y[0],1.29-.73*d(v,1.04,1.44))
  if H*y[1]>e and v>1.5:y[1]=k(y[1],f(a4,1.83+3.*(1.72-v)))
 aB,v=y@ae,.79+aI*(.94-.79)+s.j*(1.13-.79)
 aB[1]=k(aB[1],v)-a*(au-k(au,v))
 aB[0]*=n-.47*bh
 s.d+=bx(ae@aB-s.d,.74)
 y,v=s.d,br
 s.C+=bs*(bx((y-z)*v,v)-s.C)
 v=cr(B@cp(-s.u))
 v[:2]-=h(-s.C[1],s.C[0])*i
 v[0]+=.022*s.i+(.101+.077*s.r)*s.E
 J=bK*s.i
 bi,a0=.677-J-I-ck*s.v[2],d(.516-I,a4*s.v[2],16.)
 if S and bi>b3 and I+L[u]+b9<bG+cj*a0:S=bO
 G=bt*am/F
 bd,aA=-bt if S else G*1.04,(.652 if not aa else.677)+i*G*(g-F*i)**a-J
 aY=j(320*(aA-I)+24*(G*(g-F*i)-s.v[2]),-7,9+12*a0)+bd
 J,aM=W(bU),af((U,-Q(aL,12,35).T),c)
 J[:6]=aM[:6]
 J[29:41,:35]=Q(aL,12,35)
 bA,ap=af((bx((y-z)*6,8),[aY],-cW*v-cV*Z)),(s.g-r)*160-24*l
 v,an,aX=s.ab
 ap[bJ]=aX+44*(an-l[bJ])+920*(v-r[bJ])
 g=cy(v[:3])[:,m,m]
 P,g,G=g*aK+(c-g)*cU[:3]+cz(v[:3])[:,m,m]*c_[:3]
 g=P@g
 G,P=g@G,h(cc,P[:,0],g[:,1])
 ad,ar=an[:3]@P,l[12:15,m]*A[12:15]
 Y=Z+a1(ar,b)
 P=aX[:3]@P+an[0]*h(-ad[1],ad[0],b)+an[1]*an[2]*g[:,2]
 at,g=cr(G@K[15].T),k(v[0]-ao,2.25)-r[12]
 if o(g)>i:at[2]=g
 ap[12:15]=P+44*(ad-Y)+900*at-a1(bq(Z+cm(ar,b),ar),b)
 J[12:15,18:21]=A[12:15].T
 aS=j((.38-q)/.225)*j((q+.16)/a4)
 v=ch+.24*aS
 J[14,5]=v
 aC,G,bm,bH=310.+641.75*aS,21.+24.*aS,b,45
 if ab(aj):
  g=aj[1]>aT
  A=c if g else-c
  bB=d(A*at[2],br if g else b2,4)
  bm=(.45 if g else.48)*bB*d(A*(aj[1]-aT-.75*O(q,.44)*H),.77 if g else.76,10)*d(q,br if g else bQ,8)
 ap[14]=P[2]+k(aC*at[2]+G*(ad[2]-Y[2]+(c-v)*Z[2]),bH)
 ap[12:14]=k(ap[12:14],35.)
 aN,aO,aE,aD=aH((4,a,6))
 for g in(C,u):
  v,aw=g==C or S,s.v+aW[g]
  ba=s.u+k(aU-s.u,.35 if v else e)
  aE[g,3:]=-cr(K[bv[g]]@cp(-ba))*520-bw[g]*34
  if v:
   if g==u:
    t+=V
    az,X,ay=av-ai[C],cP(N*F),cS(N*F)
    v=X*w+N*ay*az
    av,w=ai[C]+X*az+ay*w/N+am*v,v
   ak,P,bb=bV[g],cp(ba)[:2,:2],y-br*(w-z)-1.16*(w-bx(w,bD-ci*bh))
   v=1.51-bS*O(.8,o(w[0]))
   if ab(ax)and bp>e:
    G=f(e,q-t)
    aZ,aF=bk-av[1]-w[1]*G,O(1.765*G**a,f(e,1.67-w[1])*G)
    at=aZ-aF
    aq=d(at,.77,5.)*d(q,bW,4)*d(I,.604,25.)*bl
    v+=.243*aq
    v+=1.31*aq*f(e,v-w[1])
   if ab(ax)and bp<e:
    ag=bk-aT-bW*H
    G=j((ag+ck)*4)*d(q,b4,4)
    v+=.26*G
    v+=1.28*G*f(e,v-w[1])
   bb[1]=O(bb[1],v-1.8*f(e,w[1]-v))
   G=P.T@w
   ah,bE=G
   bf=P.T@(w-bb)
   aJ,v=bf
   v,aC=.254 if not aa else.166 if aJ*ah>b else.2,.128 if a7 else.152
   v+=s.j*(.208-v)
   aC+=s.j*(.2-aC)
   v=(i*F+bM)*G+k(aC*bf,h(v,.103 if a7 else.126))
   v[0]+=(.0225-bM)*O(e,ah)
   au=P.T@x[:2]
   G=.9*ah*F-au[0]
   v[0]=j(v[0],G-.298,G+.298+ck)
   v[1]+=ak*(.043 if a7 else.073)
   v[1]=ak*j(v[1]*ak,f(-bZ,(P.T@((aR[u,:2]if g==C else ai[C])-av))[1]*ak+.096),.35)
   G,aG=d(ah,1.04,1.9)*j(aJ*1.56)if ab(ax)else e,d(ah,cu,2.8)*d(aJ,.88,1.25)
   aG*=d(aT+.35*H,1.26,4)
   aG*=d(-q,.19,15.)
   G=f(G,aG)
   v[0]+=.07*aG
   aF=s.H+.06*aG
   if ah>2.1 and aJ>e or a_>1.05:aF=.295
   v[0]=j(v[0],-.245,aF)
   if ab(ax):
    a2=o(ba-ao)
    bj=.132*d(f(o(bE),a_),bI,2.55)+.097*d(a2,b2,2.3)+.051*d(o(v[1]),.135,11.)
    v[0]=O(v[0]+.041*G,f(a4,aF-bj+.043*G))
    v[0]=f(v[0],-.245+.3*bj)
    v[0]=f(v[0],-j(.193+1.9*(I-.644),bX,bI)-ch*au[0]+p)
   be=ak*.066*P[:,1]
   ag=P@v+b_*x[:2]-be
   ad=av+be-b_*x[:2]+bx(ag,.316+b0*G)
   if t>=V+am-b7 or not aa and not a3:ai[g]=ad
   else:ai[g]+=bR*O(c,t/bZ)*bx(ad-ai[g],.52)
   Y,a6=f(t-cx,.07),ai[g]-aR[g,:2]
   aP,dk=(6*a6/Y-4*aw[:2])/Y,j(aJ*cA(ah)*c2)
   v=aw[:2]+p*aP
   v=bx(v,O(7.2,f(c2,135.*(t-cx))))
   if t<.145:
    a9,ag=v-z,al[g,:2]-x[:2]-ak*.073*P[:,1]+(aw[:2]-z)*b5
    bn=ag@a9/f(b5,T(a9))
    v=z+bx(a9,ca(144.*f(dj,ca(f(cw,(.315+.043*G)**a-ag@ag+bn**a))-bn)))
   if g==C and t<b1:
    A=6*g
    if t>.067 and H<1.15 and a6[1]>.265 and r[A+4]<-.802 and r[A]>-.578 and l[A]<-6.9:s.U=M+int(round(t/p))
    if M<s.U:v[1]=O(v[1],bS+52.*(t-p))
   aP,v=(v-aw[:2])/p,V+am
   v,bg=cC*(c-(t-(cl if not aa else cw))/v),cC/v
   aA,v,aY=b8*(c-cos(v)),b8*bg*sin(v),b8*bg**a*cos(v)
   aA+=-dd+bZ*o(K[bv[g],2,0])+.032*o(K[bv[g],2,1])
   aA-=.047*a0*d(bs,t,9.)
   bc,v=aY+1400*(aA-aR[g,2])+52*(v-aw[2]),e
   if q<.38 and H>1.35 and(I<.633 or H>2.12)and y[1]<cg:
    v=d(H,1.21,3.8)*d(a6[1]-2.43*t,bL,8.)
    aP[1]+=42.*v
    bc+=cj*1400*v*d(t,b3,17)
   aE[g,:3]=k(h(*aP,bc),195)
   aD[g]=[.392,.392,1.12,cK,cK,.055]
   aD[g,3:5]+=(.024*dk+bY*d(-a5,.54,a))*P[:,1]**a
   aD[g,1]+=.33*v+.168*G
   aO[g]=6
  else:
   aE[g,:3]=-18*aw
   aE[g,2]-=j(470*(I+L[g]+cG),b,16)
   aD[g]=[a]*3+[b6,b6,cj]
   aN[g,2]=337*s.T*(c+bd/bt)
   G,v=d(a5,.98,2.2)*j(((z-y)@ae)[0]),d(o(a5-aB[0]),.46,1.3)*(n-aI)
   v*=d(bL,q,5.)*j((q+.66)*4)
   P=ae@k((z-y)@ae*(.081+.036*v),h(de+bG*G+bM*v,.021))
   aN[g,3:5]=h(P[1],-P[0])*aN[g,2]
   aO[g]=[bG,bG,b9,.083,.16+bs*G+bs*v,bQ]
   g=aO[g,3:5]
   g+=.83*(ae**a@g-g)
 t=af((-E[:6],bA,ap[12:],bN(aE-bz),bN(aN),cY*(-350*r[:12]-30*l[:12]),-E[6:]))
 J[65:]=aM[6:]
 g=W(c7)
 g[8]+=O(2.1,38*f(b,bi-p))
 g[14]=.225+.48*aS**a+bm
 g[29:41]=bN(aD)
 g[41:53]=bN(aO)
 J*=a8(g)
 t*=g
 H,w=J.T@J,J.T@t
 H.flat[288:864:48]+=c4
 g=co(21,28)
 H.flat[1008:1344:48]+=cI**a
 w[g]+=cI**a*(95*(s.g[15:22]-r[15:22])-16*l[15:22])
 bC,ar=aM[6:],l[cq]
 t,g=r[cq]+cX*ar,W(c3)
 g[:2]+=.06*s.r
 v=t-bP(t,-g,c5+.06*s.r*c0)
 t=v!=b
 if ct(t):
  g=cZ[t]
  H[g,g]+=cL[t]
  w[g]+=(cL*(-cT*v-cR*ar))[t]
 if e<q<.201 and ab(aj):
  Y,g=q,aj-ac
  v=g-Y*s.v
  v,z,F=v
  if ci<o(z)<1.16 and-bS<v<cg:
   G,by,V,J,v=db(s.f,g,Y,s.f@s.o,s.v,.8,s,bo)
   g,y=.273*(d(.201,Y,16)*d(Y,b6,24)),d(.614,aj[2],5.)
   N=(.64+cf*y)*d(T(V),.054,8.)
   g*=n+.69*N
   H[:35,:35]+=g**a*(J.T@J)
   w[:35]+=g**a*(J.T@v)
   g,v=.45,1.1
   g=h(cg,g,v)*j((.078-q)/bY)
   if z>e and(F<-.07 or s.f[1]<-.24):
    v=d(.184,q,20)
    g=R(g,h(bX,a4,.75)*v)
   if e<z<.77 and F<-bX and s.f[1]<-bW and s.b[1]<.52:
    v=d(.183,q,24)
    g=R(g,h(a4,df,.74)*v)
   if s.F>1.274:
    v=d(.093,q,30.)
    g[0]=f(g[0],.625*v)
    P=d(.103,q,36.)
    g[2]=f(g[2],cu*P)
    g[1]=f(g[1],bL*P)
   v=d(a4,q,21.)
   g,v=R(g,h(cv,ci,.77)*v),e
   if z>e and F<-.104:v=d(-.104,F,7)*d(z,.57,6)
   if z>.54 and F<-bL:
    z=d(-bL,F,8)
    g[0]*=n+bZ*z
    g[2]*=n+a4*z
   g*=j(1.8+bF*v-.8*T(V)/b4,a4,n)
   g[0]*=n-.2*N
   g[1]*=n-cf*N
   H[:35,:35]+=G.T@(a8(g)**a*G)
   w[:35]+=G.T@(g**a*by)
 g=U[5]-x[0]*U[1]+x[1]*U[0]
 s.N+=c2*(g[6+bJ]@an-s.N)
 s.I+=c2*(aV[2]-s.I)
 a2=k(s.u-ao,.8)*b_
 H[:35,:35]+=a8(g)*g*.07
 w[:35]+=g*(k(.8*(g[6+bJ]@aX)-15*(s.I-s.N)+50*a2,16)-(E[5]-x[0]*E[1]+x[1]*E[0]))*.07
 z=co(35+6*u,35+6*(u+c))
 X,v=s.W
 g=W(aK)
 g[:2,:2]=K[bv[u],:2,:2]
 g,F=Q(Q(X,-c,3)@g.T,-c,6),cB(R(-s.A,s.a*(s.k-r)-s.h*l),b)
 G,J=R(cB(s.A,s.a*(s.e-r)-s.h*l),b),W(cH)
 J[:29]=bC
 if not S:J[42:,z]=g
 else:v=cM*-c
 g,D=r[ce],l[ce]
 y=R((s.Y-g)*cF-cE*D,(-cN-D)*33)
 y[7]=f(y[7],690*(-a4-r[16])-36*l[16])
 y[:2]=(.46+bZ*bP(-D[:2]/9.,b,c)-g[:2])*680-43*D[:2]
 G,F=af((F-E[6:],y,cM)),af((G-E[6:],cB((s.P-g)*cF-cE*D,(cN-D)*33),v))
 for g in cn(5):
  v=cb(H,w)
  if g==4:break
  g=J@v
  D=bP(g,G,F)
  t=o(g-D)>c1
  if not ct(t):break
  g=J[t]
  y=g.T*cQ[t]
  H+=y@g
  w+=y@D[t]
 w=(aM@v+E)[6:]
 if not S and aI<=e:
  aZ=I+L[u]+b6*(s.v+aW[u])[2]
  g=d(aZ,cG,115)*d(-w[6*u+3],56.,p)
  if g>e:w+=cg*g*(aL[u,:,6:].T@v[z])
 g=l+b5*v[6:35]
 g=r+b5*g+(w+s.h*g+.19*c8(3*g)+bK*g)/s.a
 g[:12]-=c9*l[:12]
 g[6*C+1]+=dd*l[6*C+1]
 for y in(b,6):
  A=y+4
  t=_[cd][A]
  if t<-.7 and l[A]<-5.5:g[A]=f(g[A],s.k[A]+.48*d(-.957-t,.03*l[A],9.))
  if t<-.982:
   aq=O(n,32.*(-.981-(t+cJ*O(e,l[A]))))
   g[A]=f(g[A],t+.73*aq)
   g[y+3]+=a4*aq
   g[y+0]-=bs*aq
 if ab(aj)and-cl<q<.058:g=dg(s,r,B,ac,v,w,g,m if S else u,bo)
 q=Q(v[35:],a,6)
 r=q[:,:3]
 q=a1(bq(al-x,r)+q[:,3:],b)
 s.S=(c-b_)*16*(x[:2]-al[u,:2])+b_*((a1(r[:,:2],b)+h(q[1],-q[0])/.63)/aQ)
 s.t+=p*((U[2]@v[:35]+E[2])/aQ-bt)
 if M<185:dh(s,_,l,Z,U,E,aL,I+L)
 return g
class bd:
 s=-bt*cc
 a=c=-G
 k,r=C,n
 d=l=m
 f=t=b
 w=2.15
 o=.87,.775
 q=(.000246,.00043),(.00043,.00084)
 p=.33
def bi(s,e):
 d,o,s.h=e['ball_pos'],e['time']-.0205,e['return_target_xy']
 k,g=s.l=s.l or(o,d)
 n=o-k
 if d[0]==g[0]or n<=b7:return s.f
 s.l=o,d
 e=o-s.c
 if s.f and e>=b:
  s.f=e<=bR and d[0]<=g[0]and bl(s,e,d)
  return s.f
 v=(d-g)/n
 if not s.f:
  if g[0]<=.2 or v[0]>=-1.5 or v@v>=484:return b
  s.a,s.x,s.u=k-p,[k],[g]
  s.j,s.g=s.k,b
 s.f=v@v<=1024
 if not s.f:return b
 s.x+=[o]
 s.u+=[d]
 k,d=l(s.x)-o,l(s.u)
 n,q=k[1:]-k[:-1],d[1:]-d[:-1]
 g=q*a8(ca(a1(q*q,c))/n)
 B,r=cm(g,b),d*b
 r[1:]=cm((B-g/a)*a8(n),b)
 d[:,2]+=4.905*(k*k)
 u=k.mean()
 g=k-u
 D=g@g
 U,y=7.5e-5/D,g/D
 x=r-r.mean(b)-aa(g,y@r)
 s.A=A=a1(x*x)
 s.k=w=j((s.j*s.r-a1(x*d))/(s.r+A),b5,bY)
 d+=w*r
 v,x=y@d,d.mean(b)
 if t(k)>=12:
  A=ba*bT(U)
  g=W((d-x-aa(g,v)).T)-A*g
  z,y=g.min(a),g.max(a)
  g=R(.03045+z-y,b)
  g/=R(a1(g,b),.0001)
  x+=i*a1(g*(z+y),b)
  v+=a1(g*A[:,0],b)
 r=x-u*v-w*r[-1]
 v-=w*B[-1]
 z=v[2]
 k=(z+bT(z*z+19.62*f(cw,r[2]-.0335)))/bt
 for _ in cn(3):
  d,e=H(s,k,r,v)
  k-=(d[2]-.0335)/O(e[2],-.25)
 s.c=o+k
 if o-s.a<.186:
  u=k-u
  g=u/(c+w*u*T(v))
  k=g/f(-e[2],c)
  J=h([g,k*e[0]],[b,k])
  N=U*(J@J.T)
  x,_,z=s.u[0]
  q=j(3.08+.6*(.87-z),a,4)
  o=j(x/(x+q),.2,.8)
  r=f(.4,1.423+.64*f(b,1.16-z)-z*(c-o))
  u=bT(a*r/(bt*o*(c-o)))
  k=i*u*o/(x+q)*(z/r+(a*o-c)/(o*(c-o)))
  o,n=N@cb(i*h([c,k],[k,k*k+bM])+N,[-q-d[0],u-(s.c-s.a)])
  s.c+=n
  d[:2]+=(o,e[1]*n)
 g,k=s.o
 d+=.00022*e
 d[2]=.01715+.0033*(e[2]+5.5)+.062*(k-.775)
 s.z=w=.25*j(((bt*(s.c-s.a)+e[2])/f(c,T(e[:2]))-.73)/.29)
 g-=w*(c-g)
 s.b,s.n=d,e
 s.d=s.e=e*[g,g,-k]
 s.p,s.v=(2.36*(c-g)-.9*w)/g,m
 return c
def bm(s,f,e,g):
 t,p=s.l
 h=t-f
 if.046<h<.102 and s.g==b:s.g=h,p
 elif.216<h<b2 and s.g:
  d,a=s.g
  s.g=m
  if p[0]<a[0]+cg:return
  v,a,d=(p-a)/(h-d),i*(h+d),H(s,f)[1]
  a=(v*(c+s.k*T(v)*a)-s.s*a-d)@e/1.55+d@e-g@e+.212
  if o(a)<1.16:
   s.w+=c
   s.t+=k(a-s.t,.73)/s.w
def bl(s,t,p):
 v,w,r=s.n,s.z,s.e
 e=p-H(s,t,s.b,r)[0]
 if T(e)>.055:return b
 a=s.v
 if a is m:
  s.r+=s.A
  s.v=a=aG([6e-6,6e-6,8e-6,b,b,1.7e-5+.00068*w,.000357])
  a[3:5,3:5]=s.q
  a[5,6]=a[6,5]=5.3e-5
 if t<cG:return c
 x,y,z=t/(c+s.k*t*T(r))*v
 d=h([c,b,b,x*(c+w),b,x,b],[b,c,b,y*(c+w),b,y,b],[b,b,c,b,.062-z,b,-z])
 B=d@a
 G=cb(B@d.T+7.5e-5*aK,B).T
 a-=G@B
 d=G@e
 u=d[3:5]
 s.q,s.o=a[3:5,3:5],P(s.o+u,[ch,c2],[cu,.88])
 s.b+=d[:3]
 s.b[2]+=.062*d[4]
 x,y=u+d[5:]
 x+=w*d[3]
 s.e=r+v*[x,x,-y]
 q=v[0]/O(-i,s.e[0])
 s.p=2.36*(q-c)-.9*q*w
 return c
def H(s,t,p=m,v=m):
 if p is m:p,v,t=s.b,s.e,t-s.c
 a=s.s*t
 u=s.k*t*T(v+a/3)
 return p+t*((g.log1p(u)/u if u else c)*v+a*(i-u/6+u*u/8)),(v+(i*u+c)*a)/(c+u)
def bf(s,t,z):
 m,v=H(s,t)
 x,y=s.h
 X,Y,Z=m
 g,u,o=v
 q,h=j((7.25+g)/2.35),t-s.l[0]-p
 w,n,l,r=d(bF,h,3.6),k(s.i.b[1],1.55),cA(Y),a4*s.p*g
 e=b4+b_*q*(bI+.69*d(o+r,bR,i))
 x=x+.46*e*(3.19-x)-bZ*f(b,x-3.94)-.34*(c-bR*e)*f(b,x-3.78)
 u=y+a4*(y-Y)+a4*k(u,1.75)
 y+=e**a*(.115*Y-.87*y+1.395*c8(y*(1.31+2.11*y*y)))
 y-=.108*l+(E*w*n+.068*w*d(l*(Y-z-O(h,bI)*n),.74,5)*l)
 y-=.63*(c-.8*e)*(u-k(u,1.63))
 e=[x,y,bY]-m
 u,h=s.k*T(e),-X/f(e[0],i)
 n=j(bT(f(.24,(1.16+bZ*d(cf,Z,5)-(Z+h*e[2]))/f(br,4.905*h*(c-h)*(c+u*(a*h-c)/3))))+br,.78,1.02)
 r,q,h=.88*(o-bI*g)-r,bt*(c+u/6),n+(.53+.47*q)*(1.255-n)
 h+=.83*(j((r+bT(r**a+a*q*(f(b,bI*e[0]-e[2])*(c+i*u))))/q,n,h)-h)
 e=(e/h-h*s.s*(i-u/6+u*u/24))*(c+u/a+u*u/6)
 s.i.O,s.i.z,h=m,e,e-v
 v[2]+=s.p*g
 n=h+a4*v
 n/=T(n)
 v[2]=o
 e=h@n/1.55+v@n
 n[1]+=cJ*l
 n[2]+=bG-cx*l-dd*(g+6)+dd*d(t-s.a,1.05,6)
 e+=a4-.83*s.t
 n/=T(n)
 return m-.0385*n,n,e*n
def bh(s,obs,step):
 r,w,q=s.w,s.i,s.n
 x,l,A=obs['time'],bi(q,obs),ab(q.d)
 bm(q,s.c,s.f,s.o)
 s.v+=.56*(w.v-s.v)
 E,y=obs[cs]+p*s.v,W(s.v)
 I,K,M=E
 B=w.b
 L,z=B
 if l and(s.a!=q.a or s.c-x>cK):bn(s,x,E,y,B)
 t=s.c-x
 if t<-bK:s.e=m
 l=.138
 u=B+l*k(s.u*(s.k-B),s.t)
 G=E[:2]+l*(u+B)*i
 J=s.q-G
 v=(J-be*u)*4.6
 v[0]=k((J[0]-bL*u[0])*5.45,1.22)
 s.d,Q=bx(v,1.93),A and q.d[0]<-8.1 and q.d[1]>2. and q.b[1]>1.5 and q.b[1]>K+i
 if s.g and s.b<b and.085<x-s.a<.185:
  F=K-s.e[1]-.92+bI*z-1.48*(t-bI)
  if x-s.a<.105:s.s=-.25<F<.45 and T(B)<.41
  if x-s.a>.165:
   v=s.e[0]-I-bL*L
   s.j,s.p=t>.74 and bY<F<i and-bS<v<.88,(2.89,bS,br)if F>bL and v<bR else(2.52,cv,b0)
   s.C=s.B if v>i else s.E
 L,v,U=s.p
 I=s.s and s.g and t>.29
 if I:L=3.09
 S=I or s.j and s.g and t>v
 if s.g and t>l:
  G,R,v=t-l,s.b,s.h-G
  N=v-u*G
  if q.d[0]<-7.86 and G>.03:
   l=g.empty(a)
   l[0]=k((v[0]-.147*u[0])*6.2,1.24)
   l[1]=k((v[1]-bX*u[1])*6.2,2.42)
   if R<e and v[0]<e:l[0]=f(l[0],-.74-d(-1.25*N[1],cf,a)*i)
   if Q:
    l[0]=k(l[0],.8)
    l[1]=3.2
    s.d=l
   else:s.d=bx(l,2.46)
  else:
   l=k((v-(s.z+.074*o(u))*u)*s.F,1.82)
   l[0]=k(l[0],.9)
   s.d=bx(g.where(G>s.x+s.r*P(cA(s.h-s.q)*-N/.52,b,c),l,s.d),1.98)
  if S:
   s.d=h(k(l[0],.79),-k((-v[1]+C*u[1])*7.,L))
   if I:s.d[0]=k((v[0]-be*u[0])*4.3,bR)
 else:s.g=bO
 if not A and obs['ball_pos'][0]>b and obs['ball_vel_est'][0]<1.5:s.d=bx((J-.25*u)*3.8,1.5)
 s.k+=b2*(s.d-s.k)
 r.c=m
 if s.j and s.p==(2.52,cv,b0)and e<t<bI:r.c=s.C*d(bI,t,9.)
 l=s.e if x-s.a>.155 else m
 if ab(l):
  N=l-E-j(t,e,.19)*y
  R,L,G=N
  u=f(o(L)-1.065,o(R-.158)-.472)-d(-q.d[0],7.75,a)*.078
  v=u-.88*f(e,t-.16)
  u=j(n-v/bW)
  if s.j:u=j(n-(v-U)/bW)
  if Q:u=n
  v=W(s.f)
  if ab(r.c):
   u=O(n,u+r.c[-2])
   v[2]+=r.c[-1]
  if s.b>b and R<br:v[2]+=ci*d(-G,.365,10)*d(cf,t,9)
  if s.b>e and L<ch and G<-.125:v[2]-=bK*(d(-v[1]-v[2],.16,11)*d(.3,t,8))
  if s.b>e and G<-bW:
   G=f(d(L-O(t,bZ)*(z-y[1]),ch,8),d(-G,.33,17))*d(-G,bW,6)*d(bI,t,11)
   v[2]+=b8*G
  else:G=e
  v[2]+=X+.008*(s.b<b)
  L=s.o*(1.025+bQ*G)*u
 else:
  v=L=m
  u=e
 if ab(l)and x<q.c and N[0]<-.24 and(u<.62 or M<bR):l=m
 r.l,r.d=s.l,u
 if ab(l)and l[2]<.34:r.l=.452
 r.o,r.n=-s.b,d(z,.225,1.85)if s.b>b else e
 r.i,w.j=.71-.24*d(o(z),.67,a),d(t,.235,4)*d(-q.d[0],7.6,1.85)if A else e
 if A and t<-b1:w.j=f(w.j,.78*d(-J[0],.24,2.6)*d(1.31,o(z),1.65))
 if A and t>D and ab(s.e):
  J=o(s.e[1]-K-bI*z)
  w.j=f(w.j,d(J,1.13,a))
 w.H,w.i,w.r,x=aR.H+p*I,e,e,e
 if ab(l)and-bY<t<.46:
  G,I=s.b*(l[1]-K-j(t,e,.33)*(ch*z+b2*y[1])),d(.695,l[2],2.8)
  F=G+.056*I-.886
  x,F=j(F/bX)*d(.46,t,5.7)*(j((t+bY)*17)*d(.61,t,8)),G+.64*(l[2]-M-bX)**a
  K=j(n+(1.14+cu*f(e,t-bs)-F)/bQ)
  x*=K
  w.i=.82*I*x
  if s.b>e:
   F=G+.66*f(e,M+b4-l[2])**a
   F=d(F,.86,9.)*d(.52,l[2],7.)*(d(.41,t,8.)*j((t+bY)*20))
   w.i=f(w.i,.76*F)
  if s.b<e:
   I,J=d(.39,l[2],10.),d(G,.76,10.)
   F=I*J*d(.43,t,7.)
   w.i,w.r=f(w.i,1.25*F),d(G,1.043,14.)*d(be,t,11.)*d(-z,.62,3)*K*x
   r.d+=w.r*(n-r.d)
   L*=n+ci*w.r
  w.i*=K
  u=f(u,x)
  L*=n+(1.08-n)*x
 r.E,w.E=x,x*s.b
 if ab(l):
  x=d(t,cj,12)
  y[2]*=n-.7*x
  y[:2]+=.39*x*(B-y[:2])
 w.ab,w.Q,w.p=bk(r,E,y,t,l,v,L),q.k,q.p
 if ab(l)and-.008<t<be:w.n=H(q,s.c)[1]
 w.c,w.F=t,f(e,s.c-s.a)if A else e
 w.f,w.o,w.M,w.G=s.f,s.o,l if u>i else m,m
 if A and ab(s.e):w.G=s.e[1],s.q[1],s.b,f(.35,t+ch)
 return bj(w,obs,s.d)
class Policy:
 E=h(cj,cI,.014,e,.47,b0,b8)
 B=h(.053,.067,e,.054,cg,bQ,e)
 x,r=h(bs,b1),h(.16,.2)
 t,u=h(1.8,2.56),h(2.72,2.45)
 q,F,z=h(-4.31,-cj),h(4.3,5.3),h(.19,.075)
 l=D
 def reset(s,obs,task_info):
  s.i,s.w,s.n=aR(obs,task_info),bc(task_info),bd()
  s.c,s.a=-n,-a
  s.e=s.f=s.o=m
  s.v,s.g,s.b=aH(3),bO,c
  s.k,s.j,s.s=aH(a),bO,bO
  s.p=2.52,cv,b0
 A=ae(.047,.316,19)
 act=bh
def bo(s,x,y,q,m,w,v,D,E):
 h,p=s.n,s.A
 if h.b[0]>-2.28 and x-h.a>.187:p=ae(bK,f(.316,O(.46,1.45*f(h.e[2],1.5)/bt)),28)
 l=h.c+p
 j,d=R(l-x,e),p-.144
 u=d*(n-i*(h.k*T(v))*d)
 z,d=w[2]+v[2]*u-4.905*d**a,cB(j,.094)
 q,A=j-d,a8(q[:2]-m)*cB(.052,.61*j)
 B,C=.39*(n-g.exp(-q/.39)),.49*(n-g.exp(-q/.49))
 r=k(s.u*(s.k-m),s.t)
 j=w[0]+v[0]*u-b3-y[0]-(d*(m[0]+i*d*r[0])+B*(m[0]+d*r[0]))-A[0]
 m=s.b*(w[1]+v[1]*u-y[1]-(d*(m[1]+i*d*r[1])+C*(m[1]+d*r[1]))-A[1])
 j-=k(j-D+E,.62*(q-B))
 m-=k(m-.67,1.46*(q-C))
 q=z-y[2]
 d=7*(j-(D-E+cJ+b2*P(l-h.a-1.05,e,.25)))**a+7*(p-.135)**a+48.*R(e,.063-p)**a
 d+=53*(R(e,j-.415)**a+R(e,-.085-j)**a)
 d+=22*R(e,.385-m)**a
 d+=8*R(e,ca(m**a+(j-a4)**a+1.45*R(e,ck-q)**a)-.88)**a
 d+=24*R(e,o(q)-.39)**a
 if s.b>e and x>h.c-.29:
  h=P((m-.705)*8,b,c)
  d+=6.2*(n+2.7*h)*R(e,.353-z)**a
  d+=.38*R(e,j-.174)**a*h
 h=int(g.argmin(d))
 j=l[h]
 if b<h<t(l)-c:
  d,h=d[h-1]-d[h],d[h+1]-d[h]
  j+=i*(l[1]-l[0])*(d-h)/(d+h+b7)
 return float(j)
def bn(s,k,m,r,t):
 a=s.n
 l,s.a=s.a!=a.a,a.a
 g=a.c+.144
 p,v=H(a,g)
 if k-a.a<.155 or l:s.b=c if p[1]>b else-c
 f=s.b
 h,q=(.218,.62)if f<b else(.288,.582)
 g=d(f*(p[1]-m[1]-j(g-k,e,.26)*r[1]),.75,3)
 n,o=g*.092,j(1.17-(a.c-a.a),bW,.212)
 o,g=o+(.148-o)*d(-a.b[0],2.6,3),p[:2]-[h-n,f*(q+.024*g)]
 g[0]=j(a.b[0]+a.d[0]*o-h,-5.04,-3.43)
 g[1]+=v[1]*(o-.144)-b6*f
 if l:s.j,s.s,s.h,s.g=bO,bO,g,aQ
 else:s.h+=i*(g-s.h)
 f=bo(s,k,m,r,t,p,v,h,n)
 if not l and s.c-k<E:f=s.c+float(j(f-s.c,-bG,bG))
 s.c,a.i=f,s.i
 s.e,s.f,s.o=bf(a,s.c,m[1])
 s.f[2]-=bG*d(s.c-a.a,1.05,6)
def db(b,z,h,g,M,B,s,c):
 A,_,R,x,_,V,_,q,r,m,u,_=c
 t,c=cA(r[-1,0,1])*r[-1,:,1],s.F
 _,D,y=s.M
 v,w=c>1.274,bq(m[-1],t)
 I,x,q=bq(x[-1],t)+bq(m[-1],w),A[-1]@bu(t),q[-1]+r[-1]@s.s
 F,m,A=u(q)
 m=m+M
 r=z-q-h*m
 P=r-r@b*b
 J,B,U=u(q+B*k(P,br))
 E=aH((3,35))
 E[0],E[1:]=b@J,x[:,1:].T
 T,q=f(.052,h),a8(b)*b
 u=aK-q
 q*=bI
 x=a*r/T**a
 K=u@(x+bQ*(a*x-a*m/T))+q@(3*x-a*(g*b-m)/T)
 S,L,H=(u+q)@F,K-(u+q)@A,B+M
 x=H@b
 B=H-x*b
 Q=.86*k((r@b-i*h*(g+i-x))/f(6.,i*(x+g+bR)-s.n@b),bg)+.0008
 A,x=g+.805,d(be,h,9)
 x,G=O(.024,.075/f(A,2.))*x,Q*x
 x,r=r+(s.n-m)*G+x*(m-A*b),f(bH,h+G-x)
 N,T=3.42*x/r**a+c2*m/r,6.*x/r**a-2.*(A*b-m)/r
 if D>e and y<.54:
  A=d(.54,y,4.65)
  G=A*(.53+.47*d(s.n[2],2.,.79))
  N[2]+=G*(1.16*x[2]/r**a-(1.45*m[2]+.38)/r)
 L+=.66*(u@N+q@T-K)
 h+=Q
 K,u,x,r=f(.0156 if v else bg,h),f(p if v else.024,h),d(c,1.28,9.),n if D>e else e
 N=r*j(n-o(c-1.196)/.033)*d(-s.M[0],3.18,5)
 G=N*.022
 m=cG+x*-aD+G
 if D<e and c<1.39:m-=.031*x*d(.944,y,11.)
 G=(d(z[1],.91,11)if c>1.21 else e)*d(y,.77,12.)*(n-x)
 m-=bM*G
 m-=dd
 if v:m+=.0025-X*r
 if r>e and z[2]<-bQ:
  A=d(-bQ,z[2],6)*d(z[1],bR,6)
  g+=b4*A
  m+=bM*A
 m+=cG*r+.24*(s.Q-C)
 m+=cx*d(c,1.25,10.)
 g+=.315-1.6*(V.y[-1,2]-b4)
 b=b-(bg*cA(D)+.008*M[1])*aL
 q=a*(b+m*cc-cx*B+X*B[2]*cc-t-w*u)/u**a-I
 q[2]+=.41*d(h,.021,31.)*(4*(b[2]+m-dj*B[2]-t[2])/u-a*w[2])/u
 A=F+(.73 if c>1.135 else i)*(J-F)
 m=t@A
 D=cb(R,m)
 z=de*(m@D)
 if c>1.135:
  m=de*(A@D)-z*t
  m,A=-cw*B[2]+X-cG*r+bL*m[2],df*m[1]
  m+=.00085*w[2]
  A+=.0003*w[1]
  t=d(.069,h,24.)
  q[2]+=a*t*m/u**a
  q[1]+=a*t*A/u**a
  g+=bX+.19*d(c,1.14,5.)-bW*r
  s=k(j(.86*(g-s.n@b),7.,11.2)*(z-.232),1.05)
 else:s=k(6.6*(z-.232),.73)
 if v:
  c,m=d(c,1.274,22.),k(ch*(q[2]+I[2]),120.)
  q[2]+=c*d(.094,h,29.)*(m+a*(aD-dj*r-bM*d(y,.905,8.))/u**a)
  g+=bs*c
 c=b@U
 q[0]=(g+s+.805+cv*x+-br*N-be*G-b@H)/K-c
 if v and h<br:q[0]+=k(.0059*(q[0]+c-43.)+1.3*(z-ci)+(.097-br*r+a4*x),cg)/K
 return E,k(q,l([98.,155.,258.]if v else[89.,155.,155.])),P,S,k(L,115.)
def dg(b,L,Q,m,g,K,x,t,c):
 M,l,N,B,u,U,A,s,c,w,D,Z=c
 r,v,I,m=b.v,b.c,b.O-m,b.n
 E,z,y=s[-1]+c[-1]@b.s,cA(c[-1,0,1])*c[-1,:,1],w[-1]
 w=bq(y,z)
 J,c,D=D(E)
 G,s=c+r,j(v,dd,p)
 c,H=b.h*(i*s)+b.a*(s**a/6.),W(N)
 H[6:,6:]+=aG(c)
 if ab(t):H+=l[t].T@l[t]*9.
 l=u+i*s*g[6:35]
 F=b.a*(bP(x,b.k,b.e)-L-i*s*u)-b.h*u-c*g[6:35]
 S,H=b.A/cu,cb(H,bB)
 l=g[:35]+.75*(H@(k(F,S)-bK*l-.19*c8(3*l)-K))
 K=B[-1]+l@M[-1]
 P,B,g=bq(K,z)+bq(y,w),D+J@l,j(v,e,bK)
 for _ in cn(a):
  J,c=E+g*(G+i*g*B),z+g*(w+i*g*P)
  c/=T(c)
  t,D=I+(g-v)*m-J,G+g*B
  X=D-m
  g=j(g+(t@c-.0385)/f(4.,X@c),-bM,.07)
 t=I+(g-v)*m-J
 J=t-t@c*c
 y=D+bq(y+g*K,J)
 if T(J)>.145:return x
 t=j(g,cw,.047)
 Y,K=r+t*l[:3],A+t*l[3:6]
 D=O(t,p)**3/12*(H@(b.h*l[6:35]+b.a*u))
 A=bu(t*i*(A+K)+D[3:6])
 G=(aK+A+i*A@A)@Q
 D,Q,A=bp((L+g*(u+i*g*l[6:35]))[bJ]+D[6+bJ])
 A,D,G=A@G.T,D@G.T,G@Q[-1]
 G,u,Q=D[-1]+G@b.s,cA(G[0,1])*G[:,1],u[bJ]+t*l[6+bJ]
 V=K+Q@A
 K,D=bq(V,u),Y+bq(K,G)+Q@q(bu(A),G-D)
 l=I+(t-v)*m-(G+t*(r+i*t*l[:3]))
 A,G=k((l@u-.0385)/f(4.,(D-m)@u),cG),l-l@u*u
 u+=A*K
 l=d(.053,t,40.)
 c+=l*(u-c)
 y+=l*(D+bq(V,G)+A*B-y)
 g+=l*A
 if g<dj or g>bH:return x
 A,I=Z(E+J),(M[-1]@bu(z)).T
 u=A@cb(N,A.T@c)
 z,D=1.8/(n+de*u@c),m-y-bq(h(-m[1],m[0],e)*(cf+c2*(b.p-cf)),c)
 D-=D@c*c
 t=w+g*P
 t+=l*(K-t)
 E,G=u-u@c*c,z*((y-m)@c)
 D,s=m+G*(c+.0015*t-.013*E)-bQ*D,O(g,p)
 s,l=g-i*s,H[:,-7:]*s
 V,l=A@l,I@l*s
 s=-(c@V)*s/f(6.,X@c)
 l+=a8(t)*s
 V+=a8(B)*s
 s=bX*V+a8(c)*((z-bX)*(c@V))+(G*l+a8(c)*(z*((y-m)@l)))
 l,w=b.z-D,d(g,bg,40.)
 l[0]+=-cK+(.47+br*(T(b.o)-4.7))*w
 l[0]+=be*(r[2]+bK)
 l[1]+=.013*t[1]-bX*r[1]
 l[2]+=.165-.112*d(b.F,1.07,6.)+C*w
 l[2]+=.068*(m[2]-2.64)+bQ*E[2]
 l[2]+=3.3*(b.Q-C)
 l[2]-=i*(U.y[-1,2]-b4)+.6*(de*(u@c)-.2)
 c,t=k(g-v,b5),j((m[0]+6.5)*i)
 l[0]+=1.55*(U.y[-1,0]-.075)-bW*r[2]-10*c
 l[0]+=.085*E[2]-a4*t
 l[1]+=C*b.z[1]+cj*m[1]-p*r[1]
 l[2]+=bZ*t-bY*r[2]+4*c
 c=.82*b.z[:2]/f(bT(b.z[2]**a+19.62*f(e,b.O[2]-.0335)),n)
 l[:2]+=c*l[2]
 s[:2]+=a8(c)*s[2]
 c=h(6.8,9.6,9.5)
 t,v,m=s*a8(c),c*l,S[-7:]
 r,l,c=k(F[-7:],m),L[-7:],b.a[-7:]
 s=c*(x[-7:]-l)-F[-7:]
 r,s=R(-m,c*(b.k[-7:]-l)-s)-r,cB(m,c*(b.e[-7:]-l)-s)-r
 r,s,m,l=cB(r,e),R(s,e),aH(7),a8(bA*1.72)**a*t.T
 for _ in cn(3):
  b=m+l@cb(t@l+aK,v-t@m)
  u=bP(b,r,s)
  b=o(b-u)>cw
  if not ct(b):break
  m[b]=u[b]
  l[b]=e
 x[-7:]+=1.04*d(bH,g,60.)*u/c
 return x
