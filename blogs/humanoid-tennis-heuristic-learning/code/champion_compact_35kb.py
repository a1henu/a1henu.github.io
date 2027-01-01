X,Y=0,1
import numpy as np
Z,mn,mx,zr,ls,cat,sg,eye,em,ir,cl,op,stk=np.array,np.minimum,np.maximum,np.zeros,np.linalg.solve,np.concatenate,np.sign,np.eye,np.empty,np.arange,np.clip,np.outer,np.vstack
from math import sin,cos,atan2,pi,sqrt,cosh,sinh,ceil
la=[Y,X,2,Y,Y,X]
def bd(x,l):return mn(mx(x,-l),l)
ixA=np.r_[12:15,22:29]
def bat(q,tip):
 b,R,a=chain(q)
 x=b[-Y]+R[-Y]@tip
 n=R[-Y,:,Y]
 W=sv3(a)
 return x,n,mv(W,x-b).T,(W@n).T
class Arm:
 D=0.
 sd=None
 reg=(.016/Z([.095,.37,.37,Y,.5,Y,Y,Y,Y,Y]))**2
 O=Z([.58,.58,.87])
 hw=Z([.003,.003,.053])
 pen=np.diag((.09/Z([.045,.09,.09,.52,.48,Y,Y,Y,.65,Y]))**2)
 mob=Z([.23,.02,.02,.86,.85,Y,.77,Y,.52,.46])[:,None]
 def __init__(o,w):
  o.t1,o.q0=w.t1,w.q0[ixA]
  o.lo,o.hi=w.lo[ixA]+.18,w.hi[ixA]-.18
  o.hi[[X,Y,2,4,8]]=2.35,.308,.308,-.1,1.28
  o.q,o.dq=o.q0.copy(),zr(10)
  o.q0[[X,3,6]]=.73,-.4,1.1
 def ref(o,bs,V0,t,pt,nrm,V):
  q,v,s,g=o.q,o.dq,o.sd,o.e
  o.D*=.85
  a=39*(o.q0-q)-11*v
  if s and -.08<t<=-.006 and o.ca>X:
   J=bat(q,o.t1)[2]
   T=o.mob*J.T
   du=Z([7.2,s*4.9,4.2])-(V0+J@v)
   a+=o.F*o.ca*(38*(T@ls(J@T+.044*I,du))-a)
  elif pt is None or t<-.007:
   o.sd=s=None
   a[X]=23*(o.q0[X]-q[X])-8*v[X]
  else:
   if s is None:
    s=o.sd=o.ss
    o.qt=o.pr0=Z([-.17,.12,.12,-.5,-.65,-.6,1.2,.8,.75,-.28] if s>X else [1.65,X,.11,-.8,-.2,.1,1.26,-.15,.8,.1])
   f=s>X
   k=o.E
   u=V-k*V0
   n=nrm-[X,.01*s,.007]
   p=pt-bs-V0*C(t,X,.22)
   if k<Y:p=(Y-k)*Z([.17,-s*.8,.09])+k*p
   b=C((t-.15)*4)
   p[X]=(Y-b)*C(p[X],-.238,.49)+b*(.18 if f else .29)
   p[Y]=-s*C(-p[Y]*s,.32,.99 if f else .96)-s*.084*g
   p[2]=C(p[2],-.4,.32)
   x,y,z=p
   Q=o.qt
   P=o.pr0.copy()
   reg=o.reg.copy()
   e=C((-s*y-.71)*5)
   if t>.32:P[X]+=e*((-.31 if f else 2.03)-P[X])
   else:
    P[X]=Q[X]
    reg[X]=(.016/(.095*.23))**2
   if e:
    P[3]+=e*(-1.18-P[3])
    P[4]+=e*(-1.14-P[4])
    P[8]+=.4*e
   W,U=o.lo.copy(),o.hi.copy()
   L=0.
   if not f and z<-.104 and t<.37:
    L=C(((y*y+(z-.21)**2+(x-.13)**2)**.5-.775)*6.7)
    L*=max(C((y-.704)*9),C((-.313-z)*19))
    L*=C((-.128-z)*9)*C((.37-t)*14)
    o.D=max(o.D,.68*L)
    U[X]+=.27*L
    U[8]+=.065*L
    p+=L*Z([.015,.019,-.032])
    u*=Y+.1*L
    n[2]+=.016*L
   wt=o.bh*C((t-.085)*7)*C((.92-t)*6)*(Y-.67*L)
   U[Y]-=.082*wt
   U[2]-=.2*wt
   if f:
    rad=y*y+(z-.23)**2
    o.D=C((-z-.178)*9)*C((rad-.897)*6)*C((.36-t)*7)
   elif p[X]<.15 and p[2]<-.322:o.D=C((-.322-p[2])*9,X,.97)*C((.34-t)*8)
   o.F=k*(Y-.7*o.D)
   U[Y]+=.14*o.D
   U[2]+=.11*o.D
   if g>X:
    U[Y:3]+=g*(.523-U[Y:3])
    U[8]=max(U[8],1.28+.17*g)
   if t<.33:
    b=max(X,t)
    d=.003+6.6*b*b
    m=cl(q[:3]+b*v[:3],W[:3],U[:3])
    W[:3]=mx(W[:3],m-d)
    U[:3]=mn(U[:3],m+d)
    Q=cl(Q,W,U)
   wt0=reg+.002
   n0=s*n
   A=em((6,10))
   E1=em(6)
   for _ in range(3):
    x,d,j,h=bat(Q,o.t1)
    A[:3],A[3:]=j,o.O[:,None]*h
    E1[:3],E1[3:]=p-x,o.O*(n0-d)
    b=Q-mn(mx(Q,W),U)
    H=A.T@A
    H.flat[::11]+=wt0+2*(b!=X)
    ds=ls(H,A.T@E1-reg*(Q-P)-2*b)
    d=nm(ds)
    Q=Q+ds*min(Y,.28/(1e-5+d))
    if t>.4 and d<.05:break
   o.qt=Q
   J=j.T@(.17*I+n[:,None]*n)
   dv=.56*s*k
   b0=J@u
   b0[X]+=4*dv
   vf=ls(J@j+(h.T*o.hw)@h+o.pen,b0)
   vf*=1.08*min(1.15,10/(max(abs(vf))+1e-5),(u@n)/max(.1,n@j@vf))
   h=C(t,.082-.015*L,.48)
   if t>.48:
    Q=Q-vf*.045
    vf*=X
   b=min(t,h)
   a=6*(Q-q-v*b)/h**2+(4-6*b/h)*(vf-v)/h
   h=C(t-(.05 if f else .137),.155,.86)
   a[X]=6*(Q[X]-q[X])/h**2-(4*v[X]+2*dv)/h+12*dv*C((.22-t)*7)
   if not f and t>X and pt[2]<bs[2]-.13:
    c=-.2 if p[Y]<.72 and n[Y]+n[2]<-.16 and t<.55 else -.045
    a[4]=min(a[4],((132*max(X,c-q[4]))**.5-v[4])/.02)
  a=bd(a,90)
  fast=s==-Y and t>.14
  S,lim=(4.8,18) if fast else (3,14)
  a[X]=C(C(a[X],-lim,lim),-49*(S+v[X]),49*(S-v[X]))
  for i in (Y,2):
   U=.308+o.D*(.14 if i==Y else .11)
   U+=g*(.523-U)
   b=C(v[i]+.02*C(a[i],-18,18),-(40*max(X,.308+q[i]))**.5,(40*max(X,U-q[i]))**.5)
   a[i]=C(b-v[i],-.5,.5)/.02
  o.q,o.dq=q+.02*v+.0002*a,v+.02*a
  return q,v,a
I=eye(3)
ex,ey,ez=I
fs=Z([Y,-Y])
spin=np.cross(I,I[:,None]).reshape(3,9)
def sk(v):return (v@spin).reshape(3,3)
def sv3(x):return (x@spin).reshape(-Y,3,3)
def mv(H,v):return np.einsum('ijk,ik->ij',H,v)
def cx(a,b):
 if b.ndim==Y:return a@sk(b)
 return mv(sv3(a),b)
def rot(a,q):
 w=sk(a)
 return I+sin(q)*w+(Y-cos(q))*w@w
def Qrot(q):
 w,x,y,z=q
 return 2*Z([[w*w+x*x-.5,x*y-w*z,x*z+w*y],[x*y+w*z,w*w+y*y-.5,y*z-w*x],[x*z-w*y,y*z+w*x,w*w+z*z-.5]])
def fk(ax,pre,links,par,path,root):
 n=len(ax)
 v=I[ax]
 bias=(pre@v[:,:,None])*v[:,None]
 cc=pre-bias
 ss=pre@sv3(v)
 lvls=[Z([X,*par])]
 for i in range(3):
  t=lvls[-Y]
  lvls.append(t[t])
 rows=ir(Y,n+Y)
 def f(q,R=I):
  q=q[:,None,None]
  r=em((n+Y,3,3))
  r[X]=I
  r[Y:]=bias+np.cos(q)*cc+np.sin(q)*ss
  for t in lvls:r=r[t]@r
  if not root:r=R@r
  p=path@mv(r[par],links)
  return p,r[root:],r[rows,:,ax]
 return f
mir=Z([Y,-Y,Y])
legs=Z([[X,.064452,-.1027],[X,.052,-.030465],[.025001,X,-.12412],[-.078273,.0021489,-.17734],[X,-9.4445e-5,-.30001],[X,X,-.017558]])
p0=Z([[X,X,X],[-.0039635,X,.044],[X,X,X],[.0039563,-.10021,.24778],[X,-.038,-.013831],[X,-.00624,-.1032],[.015783,X,-.080518],[.1,-.00188791,-.01],[.038,X,X],[.046,X,X]])
links=stk((legs,legs*mir,p0[:3],p0[3:]*mir,p0[3:]))
pre=np.tile(I,(29,Y,Y))
pre[[Y,7]]=rot(ey,-.1749)
pre[[3,9]]=rot(ey,.1749)
pre[22:24]=[[[Y,-.0002,X],[.000192,.961245,.275692],[-.000055,-.275692,.961245]],[[Y,X,X],[X,.961262,-.275637],[X,.275637,.961262]]]
pre[15:17]=pre[22:24]*mir*mir[:,None]
ax=Z(la*2+[2,X,Y]+[Y,X,2,Y,X,Y,2]*2)
tree=np.tri(30,29,-Y)
tree[7:,:6]=tree[13:,6:12]=tree[23:,15:22]=X
par=ir(29)
par[[6,12,22]]=X,X,15
kin=fk(ax,pre,links,par,tree,X)
chain=fk(ax[ixA],pre[ixA],p0,ir(10),np.tri(10),Y)
feet=Z([6,12])
lc=Z([[274,4779,-2606],[2981,-104,-8793],[-5771,-1098,-15078],[546,396,-12074],[-727,X,1114],[2651,X,-1642]])
acm=Z([[X,-3589,-1163],[-23,-727,-6324],[1077,295,-7201],[6496,-445,-1006],[1714,-54,X],[2300,112,-112],[7459,-262,14766]])
cm=stk(([X,X,-7605],lc,lc*mir,[349,23,1803],[X,X,X],[203,34,18457],acm*mir,acm))/1e5
cm[22]=[.07082,.00019,.00162]
lm=[1.35,1.52,1.702,1.932,.074,.608]
am=[.718,.643,.734,.6,.085445,.48405]
mass=Z([3.813,*lm,*lm,.214,.086,7.818,*am,.8,*am,.700219])
li=Z([[1811,37,-34,1419,171,1281],[2377,-4,-391,2412,18,1660],[5777,-541,-2395,7612,-707,3149],[11329,48,-45,11277,-715,1517],[8,X,-3,19,X,13],[223,X,89,1616,X,1667]])
ai=Z([[429,9,6,453,-23,423],[618,Y,9,691,5,389],[999,-8,141,1060,29,435],[289,-65,17,415,6,420],[48,4,X,37,X,55],[166,12,12,430,-Y,430]])
fl=[Y,-Y,Y,Y,-Y,Y]
ib=stk(([10549,X,2,9309,X,7918],li,li*fl,[107,3,-8,104,X,163],[7,X,X,6,X,8],[121698,31,-3742,109825,-16,27522],ai*fl,[150,38,-3,643,4,560],ai,[27956,X,X,30104,X,2283]))[:,[X,Y,2,Y,3,4,2,4,5]].reshape(30,3,3)*1e-6
rotor=[.01018,.0251]*2+[.00722]*2
ia=1.025*Z(rotor*2+[rotor[X],.00722,.00722]+([.00361]*5+[.00425]*2)*2)
fs2=slice(6,13,6)
tt=stk((tree,tree[feet]))
mask=tt[:,None].repeat(3,Y)
sole=Z([.034,X,-.037])
gz=9.81*ez
def dyn(p,r,a,om,dq,grip):
 c=p+mv(r,grip.r)
 ft0=p[fs2]+r[fs2]@sole
 lines=mv(sv3(p[Y:]),a)
 turn=a*dq[:,None]
 off0=lines*dq[:,None]
 w=om+tt@turn
 u=tt@off0
 W=sv3(w)
 S=sv3(cat((c,ft0)))
 aa=tt@mv(W[Y:30],turn)
 ab=tt@(mv(W[Y:30],off0)+mv(sv3(u[Y:30]),turn))
 v=u-mv(S,w)
 acc=ab-mv(S,aa)+mv(W,v)
 D=em((32,3,35))
 D[:,:,:3]=I
 D[:,:,3:6]=-S
 t=a.T.copy()
 D[:,:,6:]=(lines.T.copy()-S@t)*mask
 B=em((30,3,32))
 B[:,:,:3]=I
 B[:,:,3:]=mask[:30]*t
 L,J=D[:30],D[30:]
 A=B.swapaxes(Y,2)
 fv,fd=v[30:],acc[30:]
 v,w,aa,acc,W=v[:30],w[:30],aa[:30],acc[:30],W[:30]
 def jac(x,i):
  U=sk(c[i]-x)
  d=U@w[i]
  K=L[i].copy()
  K[:,3:]+=U@B[i]
  return K,v[i]+d,acc[i]+U@aa[i]+W[i]@d
 lin=L.reshape(90,35)
 ang=B.reshape(90,32)
 G=lin.T*grip.m.repeat(3)
 H=r@ib@r.swapaxes(Y,2)
 K=(H@B).reshape(90,32).T
 M=G@lin
 M[3:,3:]+=K@ang
 M.flat[216::36]+=ia
 g=G@(acc+gz).ravel()
 g[3:]+=K@aa.ravel()+ang.T@mv(W,mv(H,w)).ravel()
 F=zr((2,6,35))
 F[:,:3]=J
 F[:,3:,3:]=B[fs2]
 def hit(n,x0,h,gl,bs,ofs,s):
  d=sg(r[-Y,X,Y])*r[-Y,:,Y]
  dv=cx(w[-Y],d)
  da=cx(aa[-Y],d)+cx(w[-Y],dv)
  tip=p[-Y]+r[-Y]@s.t1
  jt,u0,at=jac(tip,-Y)
  u=u0+bs
  E=x0-tip-h*u
  tan=E-(E@n)*n
  cp,cv,ca=jac(tip+ofs*bd(tan,.1),-Y)
  B=zr((3,35))
  B[X],B[Y:,3:]=n@cp,cx(A[-Y],d)[:,Y:].T
  T=max(.052,h)
  N=op(n,n)
  P=I-N
  Q=.31*N
  a=E/T**2
  a1=P@(2.44*a-.22*u/T)+Q@(6*a-2*(gl*n-u)/T)
  rhs=a1-(P+Q)@at
  v=cv+bs
  vn=v@n
  S=v-vn*n
  vi=s.vin
  dx=E@n-.5*h*(gl+.5-vn)
  dt=.86*C(dx/max(6,.5*(vn+gl+.55)-vi@n),-.018,.018)+.0008
  v1=gl+.805
  ph=C((.21-h)*9)
  pre=min(.024,.075/max(v1,2))*ph
  lag=dt*ph
  G=E+(vi-u)*lag+pre*(u-v1*n)
  T=max(.044,h+lag-pre)
  at0=3.42*G/T**2+.65*u/T
  x,y,z=s.pt
  D=float(y>X)
  rhs+=.66*(P@at0+Q@(6*G/T**2-2*(v1*n-u)/T)-a1)
  h+=dt
  f=s.dt
  L=f>1.274
  t=max(.02 if L else .024,h)
  b=max(.0156 if L else .018,h)
  K=C((f-1.28)*9)
  R=D*C(Y-abs(f-1.196)/.033)*C((-x-3.18)*5)
  dz0=-.008-.015*K+.022*R+L*(.0025-.003*D)
  if y<X and f<1.39:dz0-=.031*K*C((.944-z)*11)
  if D and x0[2]<-.11:
   low=C((-.11-x0[2])*6)*C((x0[Y]-.55)*6)
   gl+=.15*low
   dz0+=.012*low
  dz0+=.004*D+.24*s.kd0+.005*C((f-1.25)*10)
  gl+=.555-1.6*grip.r[-Y,2]
  n=n-(.018*sg(y)+.008*bs[Y])*ey
  y0=2*(n+dz0*ez-.005*S+.003*S[2]*ez-d-dv*t)/t**2-da
  dz=n[2]+dz0-.002*S[2]-d[2]
  y0[2]+=.41*C((h-.021)*31)*(4*dz/t-2*dv[2])/t
  off=jt+(.73 if f>1.135 else .5)*(cp-jt)
  j=d@off
  dr=ls(M,j)
  m=.057*(j@dr)
  cor=C(6.6*(m-.232),-.73,.73)
  if f>1.135:
   c=.057*(off@dr)-m*d
   w0=2*C((.069-h)*24)
   y0[2]+=w0*(-.001*S[2]+.003-.004*D+.23*c[2]+.00085*dv[2])/t**2
   y0[Y]+=w0*(.082*c[Y]+.0003*dv[Y])/t**2
   gl+=.13+.19*C((f-1.14)*5)-.14*D
   cor=C(C(.86*(gl-vi@n),7,11.2)*(m-.232),-1.05,1.05)
  a0=(gl+cor+.805+.27*K-.1*R-n@v)/b
  y0[X]=a0-n@ca
  cap=Z([98,155,258] if L else [89,155,155])
  return B,bd(y0,cap),tan,(P+Q)@jt,bd(rhs,115)
 def tap(s,q,R,pos,dd,tor,act,j):
  h=s.h1
  y0=s.bp-pos
  U=s.vin
  tip=p[-Y]+r[-Y]@s.t1
  d=sg(r[-Y,X,Y])*r[-Y,:,Y]
  w0=w[-Y]
  rt=cx(w0,d)
  jt,u0,at=jac(tip,-Y)
  v=s.v
  cur=u0+v
  T=C(h,.006,.02)
  kd,kp=s.kd,s.kp
  eff=kd*(.5*T)+kp*(T**2/6)
  H=M.copy()
  H[6:,6:]+=np.diag(eff)
  if j is not None:H+=J[j].T@J[j]*9
  spd=dq+.5*T*dd[6:35]
  frc=kp*(cl(act,s.lo,s.hi)-q-.5*T*dq)-kd*dq-eff*dd[6:35]
  lm=s.lim/.96
  diff=bd(frc,lm)-.05*spd-.19*np.tanh(3*spd)-tor
  G=ls(H,eye(35)[:,6:])
  b=dd[:35]+.75*(G@diff)
  alp=aa[-Y]+b[3:]@A[-Y]
  d2=cx(alp,d)+cx(w0,rt)
  ac=at+jt@b
  a=C(h,X,.05)
  for _ in range(2):
   x1=tip+a*(cur+.5*a*ac)
   N=d+a*(rt+.5*a*d2)
   N/=nm(N)
   y=y0+(a-h)*U-x1
   spd=cur+a*ac
   dv=spd-U
   a=C(a+(y@N-.0385)/max(4,dv@N),-.012,.07)
  y=y0+(a-h)*U-x1
  tan=y-(y@N)*N
  if nm(tan)>.145:return act
  D0=spd+cx(w0+a*alp,tan)
  jc=jac(tip+tan,-Y)[X]
  t=C(a,.001,.047)
  w1=om+t*b[3:6]
  bend=min(t,.02)**3/12*(G@(kd*b[6:]+kp*dq))
  D=sk(t*.5*(om+w1)+bend[3:6])
  O=(I+D+.5*D@D)@R
  P,r0,ax=chain((q+a*(dq+.5*a*b[6:])+bend[6:])[ixA])
  ax=ax@O.T
  P=P@O.T
  fr=O@r0[-Y]
  c=P[-Y]+fr@s.t1
  f=sg(fr[X,Y])*fr[:,Y]
  qd=dq[ixA]+t*b[6+ixA]
  w2=w1+qd@ax
  df=cx(w2,f)
  u=v+t*b[:3]+cx(w1,c)+qd@cx(ax,c-P)
  y=y0+(t-h)*U-(c+t*(v+.5*t*b[:3]))
  dt=C((y@f-.0385)/max(4,(u-U)@f),-.004,.004)
  shot=u+cx(w2,y-(y@f)*f)+dt*ac
  f+=dt*df
  k=C((.053-t)*40)
  N+=k*(f-N)
  D0+=k*(shot-D0)
  a+=k*dt
  if not .002<=a<=.044:return act
  W0=jc@ls(M,jc.T@N)
  e=1.8/(Y+.057*W0@N)
  wr=Z([-U[Y],U[X],X])*(.126+.65*s.ws)
  sl=U-D0-cx(wr,N)
  sl-=(sl@N)*N
  g0=rt+a*d2
  g0+=k*(df-g0)
  l=W0-(W0@N)*N
  unit=e*((D0-U)@N)
  out=U+unit*(N+.0015*g0-.013*l)-.11*sl
  i=min(a,.02)
  reach=a-.5*i
  basis=G[:,-7:]*i
  V=jc@basis
  Fd=cx(A[-Y],d).T@basis[3:]*reach
  dh=-(N@V)*reach/max(6,dv@N)
  Fd+=op(g0,dh)
  V+=op(ac,dh)
  L=.13*V+op(N,(e-.13)*(N@V))
  L+=unit*Fd+op(N,e*((D0-U)@Fd))
  gl=s.vg
  E=gl-out
  rt=C((a-.018)*40)
  l0=C(a-h,-.01,.01)
  l1=C((U[X]+6.5)*.5)
  E[X]+=-.14775+.1*nm(s.rv)*rt+.07*v[2]+1.55*grip.r[-Y,X]-10*l0+.085*l[2]-.12*l1
  E[Y]+=.013*g0[Y]-.15*v[Y]+.025*gl[Y]+.035*U[Y]
  E[2]+=.08998-.112*C((s.dt-1.07)*6)+.025*rt+.068*U[2]+.11*l[2]+3.3*s.kd0-.5*grip.r[-Y,2]-.0342*(W0@N)+.08*l1-.04*v[2]+4*l0
  ds=.82*gl[:2]/max((gl[2]**2+19.62*max(X,s.bp[2]-.0335))**.5,Y)
  E[:2]+=ds*E[2]
  L[:2]+=ds[:,None]*L[2]
  wt0=Z([6.8,9.6,9.5])
  L*=wt0[:,None]
  E*=wt0
  lm,kp=lm[-7:],kp[-7:]
  bs=bd(frc[-7:],lm)
  dh=frc[-7:]-kp*act[-7:]
  lo=mn(mx(-lm,kp*s.lo[-7:]+dh)-bs,X)
  hi=mx(mn(lm,kp*s.hi[-7:]+dh)-bs,X)
  z2=Z([4,4,3,4,2,Y,Y])*1.72
  x0=zr(7)
  for _ in range(3):
   T=z2[:,None]**2*L.T
   z1=x0+T@ls(L@T+I,E-L@x0)
   z0=cl(z1,lo,hi)
   ok=abs(z1-z0)>.001
   if not ok.any():break
   x0[ok]=z0[ok]
   z2[ok]=X
  act[-7:]+=1.06*C((.044-a)*60)*z0/kp
  return act
 grip.measure(r,L,A,v,w)
 return M,g,F,ft0,fv,np.hstack((fd,aa[feet])),w[feet],grip.m@c/grip.m.sum(),grip.m@v/grip.m.sum(),hit,tap
class Fit:
 ids=slice(15,30,14)
 V=Z([79.]*3+[6.]*3+[18.]*29)
 frc=Z([600.,600,1400,50,100,45])[:,None]
 var=Z([.13]*29+[.11]+[.025]*3+[.05]*3+[.08]*29+[.06]*29)
 last=None
 sc=Y
 def __init__(s):
  s.m=mass
  s.r=cm.copy()
  s.c=np.diag(s.var**2)
  s.x=zr(94)
  for i in [36,65]:s.c[i:i+29,i:i+29]-=s.var[i]**2/29
 def measure(s,R,J,A,v,w):s.k=R[s.ids],J,A[s.ids],v,w[s.ids]
 def update(s,t,o,q,u,M,g,F,h):
  if t.it>135:return
  v=cat((t.v,u,q))
  p=o["joint_pos"]
  old,s.last=s.last,(v,p,M,g,F,h,s.k)
  if old is None or abs(t.h1)<.046:return
  y,z,D,G,U,H,k=old
  D=(M+D)*.5
  F=(F+U)*.5
  h=mn(h,H)
  a=(v-y)*50
  d=q-y[6:]
  b=q-.5*d
  K,L=t.kp,t.kd
  r=L+.05
  j=F[h<.025,:3].reshape(-Y,35)
  inv=np.linalg.inv
  W=inv(D+j.T@j/.019)[6:,6:]
  l=W@(r*d+.02*K*b)/600
  e=W@(r*(W@(r*l)))/150000
  f=abs(l)
  m=.88*mx(.92-.37*f,.18)
  m[:12]*=.37
  i=(p-z)*50
  i+=m*(b+l/(Y+abs(e)/(.025+f))+.0125*d-i)
  P=o["last_action"]-(p+z)/2+d/600+.00025*i
  Q=.025*d-i
  T=K*P+L*Q
  n=abs(K*(p-z)+L*d)/2
  cap=t.lim/.96
  y=mx(abs(T)+n-cap,X)
  free=Y
  if y.any():
   free=mx(Y-y/(2*n+.001),X)
   T=np.where(y>2*n,bd(T,cap),T-sg(T)*y*y/(4*n+.001))
  E=-D@a-(g+G)/2
  E[6:]+=T-.18*np.tanh(4*b)-.05*b
  V=s.V
  j=(F[h<.027]*s.frc).reshape(-Y,35)
  C=(D*V)@D.T+j.T@j
  e=.0042*s.kp+.11+.011*abs(T)+.007*abs(b)+.028*n+.18*y
  e[:12]+=.27
  f=.165*(Y-m)**2+m*m*(.013+.054*f)
  C.flat[::36]+=cat(([4,4,4,Y,Y,Y],e*e+f*L**2))
  R,J,A,_,w=((x+y)*.5 for x,y in zip(s.k,k))
  a=(s.k[3]-k[3])*50+a[:3]+9.81*ez
  u=(s.k[4]-k[4])*50
  B=zr((35,94))
  B[6:,36:65].flat[::30]=-s.kp*P*free
  x=sv3(w)
  x=x@x
  i=s.ids
  for step in (X,Y):
   B[6:,65:].flat[::30]=-s.kd*Q*free
   B[:,:30]=(a[:,None]@J)[:,X].T*mass
   T=J[i].swapaxes(Y,2)@(sv3(u)+x)
   T[:,3:]-=A@sv3(a[i])
   B[:,30:36]=(s.m[i,None,None]*T@R).transpose(Y,X,2).reshape(35,6)
   P=B@s.c
   H=C+P@B.T
   if step:break
   W=inv(H)
   r=W@E
   z=W.diagonal()
   n=mx(X,r*r/(6.76*z)-Y)*3/z
   if n.any():
    C.flat[::36]+=n
    H.flat[::36]+=n
    r=ls(H,E)
   y=V*(D.T@r)
   a+=J@y
   u+=A.swapaxes(Y,2)@y[3:]
   Q-=f*L*r[6:]
  W=(inv(H)@P).T
  z=W@E
  d=max(Y,abs(z/s.var).max())
  x=s.x=bd(s.x+z/d,s.var*1.85)
  s.c-=(W/d)@P
  s.m=mass*(Y+x[:30])
  s.sc=s.m.sum()/mass.sum()
  s.r[s.ids]=cm[s.ids]+x[30:36].reshape(2,3)
  t.kp=s.kp*(Y+x[36:65])
  t.kd=s.kd*(Y+x[65:])
def nm(x):return sqrt(x@x)
def lv(x,l):
 d=x@x
 return x if d<=l*l else x*(l/sqrt(d))
def xy0(v):return complex(v[X],v[Y])
def lc(x,l):return x/max(Y,abs(x)/l)
def ang3(r):return Z([r[2,Y]-r[Y,2],r[X,2]-r[2,X],r[Y,X]-r[X,Y]])*.5
def rz(t):
 c,s=cos(t),sin(t)
 return Z([[c,-s,X],[s,c,X],[X,X,Y]])
tri=np.tri(18)
def plan(y,v,t,h,dt,ts,al,cfg):
 gl,back,s,end=cfg
 t=max(X,t-h)
 a=Z([t,max(X,end+.187-h)])
 n=max(Y,ceil(a[Y]/dt))
 u=a[:,None]-dt*ir(n)
 d=cl(u,X,ts)
 V=dt/ts*d
 P=V*(u-.5*d)
 P[Y]+=.29*V[Y]
 g=s*(gl-y)
 b=s*v
 r,k=(1.52+.1*al,3.53) if s>X else (1.81,3.1)
 x=C((r-b)/k,X,t)
 e=g-b*t-k*x*(t-.5*x)
 run=C((e-.4)*2.6) if t>.012 else X
 c=C((1.13-e)/.2) if t>=.012 else X
 w=Z([c/.072,Y/.19,c/.55,1.36])
 A=cat((P,V))*w[:,None]
 b=Z([gl-s*(.572+.054*C(g-.45))-y-t*v,back-y-a[Y]*v-.29*v,s*(-.13+.14*run)-v,-v])*w
 H=A.T@A+.055*eye(n)
 R=A.T@b
 T=dt*tri[:n,:n] if n<=18 else dt*np.tri(n)
 x=ls(H,R)
 for _ in range(4):
  l=cl(x,-3.1,3.53)
  z=v+T@l
  i=abs(x-l)>.04
  j=abs(z)>1.8
  if not (i.any() or j.any()) or abs(x[X])>5 and not j.any():break
  H.flat[::n+Y]+=3*i
  R+=3*l*i
  if j.any():
   E=T[j]
   H+=12*E.T@E
   R+=12*E.T@(bd(z[j],1.77)-v)
  x=ls(H,R)
 return B(v+(.487+.095*C((t-.4)*4)*run)*C(x[X],-3.1,3.53),2.62)
class Walk:
 eq=zr((101,47))
 eq[47:94]=eye(47)
 tw=Z([4]*6+[.022]*29+[X]*12+[.42,.42,X,.42,.42,.275]+[.009,.009,.031,.007,.003,.003]*2+[.36,.36,X]+[.038]*7+[.17]*7+[X]*12+[.07**.5]+[X]*6)
 ra=6+ixA
 regs=Z([.012,.012,.015,.015,.014,.013]*2+[X]*3+[.084]*7)**2
 pv0=Z([13,14,20,21,27,28,4,10])
 pv,pb,pw,pg,pk=Z([[.084]*2+[.06]*4+[.045]*2,[.388]*2+[1.54]*4+[.875]*2,[.56**2]*2+[.09]*4+[.018]*2,[660]*2+[690]*4+[870]*2,[9]*2+[12]*4+[10]*2])
 ji=Z([3,9,4,5,10,11,*range(15,22)])
 box=zr((66,47))
 box[ir(29,42),ji+6]=Y
 mg0,st,damp=Z([[X]*2+[.021]*4+[.2]*7,[680]*2+[1180]*4+[710]*7,[43]*2+[48]*4+[38]*7])
 spd=Z([396]*4+[297]*3)
 tol=Z([.25]*29+[X]*2+[5]*4+[4]*7+[.45]*24)
 wt1=Z([.3]*29+[.134**2]*2+[.015]*4+[.02]*7+[Y]*24)
 it=Lz=L0=yr=vz=X
 damp0=.68*Z([.006,.011,.03,.002,.007,.025]*2)
 def __init__(o,obs,t):
  o.f1=g=Fit()
  o.t1,o.kp,o.kd,o.q0,o.lo,o.hi,o.lim=[Z(t[k]) for k in ('racket_center_in_right_wrist','kps','kds','default_joint_qpos','joint_low','joint_high','torque_limit')]
  g.kp,g.kd=o.kp,o.kd
  o.lim*=.96
  o.bl=em((2,66))
  l,u=o.bl
  l[29:42]=o.st*(o.lo[o.ji]+o.mg0)
  u[29:42]=o.st*(o.hi[o.ji]-o.mg0)
  l[29:31],u[29:31]=312.8,np.inf
  l[42:],u[42:]=-np.inf,np.inf
  o.q0[15:19]=.15,.66,.08,.78
  o.q,o.dq,o.om=obs['joint_pos'],obs['joint_vel'],obs['ang_vel']
  o.v=zr(3)
  o.bv,o.a0,o.ti,o.cmd=zr((4,2))
  o.g0=[X,X]
  o.i0=int(obs['root_pos'][Y]>-.62)
  x,y,z=Z(np.meshgrid(*[fs]*3)).reshape(3,8)
  L=zr((24,6))
  L[:6]=eye(6)
  L[6:12]=-L[:6]
  L[:12,2]=[-.86,-.86,Y,-.023,-.072,-.05,-.86,-.86,-Y,-.023,-.072,-.05]
  L[:12].reshape(2,6,6)[:,:3]*=.15
  L[12:20]=Z([.023*x,.072*y,x*X-.0817,.86*x*z,.86*y*z,z]).T
  L[20:,:3]=Z([.2*y[::2],.2*x[::2],x[::2]*X-.188]).T
  h=zr(24)
  h[2],h[8]=90,-21
  o.fc=L,h
 def step(o,obs,cmd):
  it=o.it
  o.it+=Y
  q,dq=obs['joint_pos'].copy(),obs['joint_vel']
  w=obs['ang_vel']
  R=Qrot(obs['root_quat'])
  d=(w+o.om)*.01
  m=sk(d)
  R=R@(I+m+.5*m@m)
  if it:
   t=d@d
   r=o.R@(I+(Y-t/6)*m+(.5-t/24)*m@m)
   u=.27*ang3(R@r.T)
   m=sk(u)
   R=(I+(m+.5*m@m)/(Y+.25*(u@u)))@r
  o.R,o.om=R,w
  d=o.q+.01*(o.dq+dq)-q
  q[:12]+=.42*d[:12]
  q[12:]+=.74*d[12:]
  o.q,o.dq=q,dq
  Om=R@w
  p,r,a=kin(q,R)
  M,g,F,ft,fv,fd,w,c,v,hit,tap=dyn(p,r,a,Om,dq,o.f1)
  yaw=atan2(R[Y,X],R[X,X])
  n,ph=divmod(it+Y,10)
  T=.2 if n else .18
  t=.02*(ph if n else it)
  ts=T-.04
  dt=T-t
  fl=t>=ts-1e-6
  i=(n+o.i0)%2
  j=Y-i
  rf=r[feet]
  dz=ft[:,2]-.09*abs(rf[:,2,X])-.03*abs(rf[:,2,Y])
  k=j if dz[j]-dz[i]<.012 else i
  mt=o.f1.m.sum()
  L=M[3:6,3:]@cat((Om,dq))-cx(c,v*mt)
  l=Z([L[Y],-L[X]])/(mt*.63)
  U=o.bv
  U+=o.a0*.02
  mp=obs['root_pos']+(o.c if it else c)
  o.c=c
  if not it:o.p0=mp.copy()
  d=mp-o.p0
  U+=d[:2]*3.5
  o.p0[:2]+=.42*d[:2]+(U-l)*.02
  o.vz+=7*d[2]
  o.p0[2]+=.55*d[2]+o.vz*.02
  xp=o.p0-c
  if xp[2]+dz[k]<.008 and not fl:
   vc=v-fv[k]
   U+=.22*bd(vc[:2]+l-U,.23)
   o.vz+=.4*B(vc[2]-o.vz,.42)
   xp[2]-=.32*(xp[2]+dz[k]+.011)
  o.v=bs=Z([U[X]-l[X],U[Y]-l[Y],o.vz])-v
  w0=xp+ft
  y,z=xp[Y:].tolist()
  vy=float(U[Y])
  t1,P=float(o.h1),o.pt
  go=C((.67-obs['time'])*4)
  yr=1.52-go*.18
  R0=rz(yaw)[:2,:2]
  vx,vy0=U@R0
  sl=abs(vy0)
  if nm(U)>1.15:yr+=B(atan2(vy,U[X])%pi-yr,.32)
  o.yr+=B(C(yr,yaw-.67,yaw+.67)-o.yr,.065+.028*go)
  ref=o.yr
  rk=C(sl-.5)
  br=float(o.br)
  ic=o.ic
  rem=max(X,dt-.04)
  f=sqrt(16*T/ts)
  u,b=cosh(f*rem),sinh(f*rem)
  vc=xy0(U)
  cc=xy0(c)
  d=cc-xy0(ft[j])
  vp=u*vc+f*b*d
  pc=xy0(w0[j])+u*d+b*vc/f+(dt-rem)*vp
  if ic:
   gl,_,sd,_=ic
   al=C((R[Y,X]-.56)/.23)
   cmd[Y]+=.97*(plan(pc.imag,vp.imag,t1,dt,T,ts,al,ic)-cmd[Y])
   rs=abs(vy)
   cmd[X]=B(cmd[X],1.29-.73*C((rs-1.04)*1.44))
   if vy*cmd[Y]>X and rs>1.5:cmd[Y]=B(cmd[Y],max(.12,1.83+3*(1.72-rs)))
  xy=cmd@R0
  h=.79+.15*go+.34*br
  xy[Y]=B(xy[Y],h)-2*(vy0-B(vy0,h))
  xy[X]*=Y-.47*rk
  o.cmd+=lv(R0@xy-o.cmd,.74)
  cmd=o.cmd
  dx0=cmd-U
  o.ti+=.18*(lv(dx0*.1,.1)-o.ti)
  er0=ang3(R@rz(-ref))
  er0[X]+=.5*o.ti[Y]+.022*o.b1+.101*o.e
  er0[Y]-=.5*o.ti[X]
  dz0=.677-.05*o.b1-z-.065*bs[2]
  sn=C((.516-z-.12*bs[2])*16)
  if dz0>.038 and z+dz[j]+.011<.009+.035*sn:fl=False
  az=9.81*.04/ts
  acc=-9.81 if fl else az*1.04
  h=t-ts*.5
  ht=(.677 if n else .652)+.5*az*h*h-.05*o.b1
  zdd=C(320*(ht-z)+24*(az*h-bs[2]),-7,9+12*sn)+acc
  A=o.eq.copy()
  G=A[47:94]
  J=A[35:47,:35]=F.reshape(12,35)
  A[:35,:35]=M
  A[:35,35:]=-J.T
  des=Z([*lv(dx0*6,8),zdd,*(-er0*[380,380,180]-Om*[32,32,19])])
  ddq=(o.q0-q)*160-24*dq
  aq,av,aa=o.up
  ddq[ixA]=aa+44*(av-dq[ixA])+920*(aq-q[ixA])
  cy,sy,cr,sr,cp,sp=cos(aq[X]),sin(aq[X]),cos(aq[Y]),sin(aq[Y]),cos(aq[2]),sin(aq[2])
  ax=Z([[X,X,Y],[cy,sy,X],[-sy*cr,cy*cr,sr]])
  ar=Z([[cy,-sy*cr,sy*sr],[sy,cy*cr,-cy*sr],[X,sr,cr]])@Z([[cp,X,sp],[X,Y,X],[-sp,X,cp]])
  er=ang3(ar@r[15].T)
  e=B(aq[X]-yaw,2.25)-q[12]
  if abs(e)>.5:er[2]=e
  e=er[2]
  v1=av[:3]@ax
  ws=Om+dq[12:15]@a[12:15]
  al0=aa[:3]@ax+Z([-av[X]*v1[Y],av[X]*v1[X],av[Y]*av[2]*cr])
  ddq[12:15]=al0+44*(v1-ws)+900*er-cx(Om,ws)
  G[18:21,3:6]=I
  G[18:21,18:21]=a[12:15].T
  im=C((.38-t1)/.225)*C((t1+.16)/.12)
  fc=G[20,5]=.72+.24*im
  tg=X
  if P is not None:
   l=P[Y]-y
   wd=l-.75*min(t1,.44)*vy
   tg=.45*C((e-.1)*4)*C((wd-.77)*10)*C((t1-.1)*8) if l>X else .48*C((-e-.28)*4)*C((-wd-.76)*10)*C((t1-.11)*8)
  ddq[14]=al0[2]+B((310+641.75*im)*e+(21+24*im)*(v1[2]-ws[2]+(Y-fc)*Om[2]),45)
  ddq[12:14]=bd(ddq[12:14],35)
  ff,fw,fa,wc=zr((4,2,6))
  for k in (i,j):
   sw=k==i or fl
   sv0=bs+fv[k]
   ar=ref+B(yr-ref,.35 if sw else X)
   fr=rz(ar)
   fa[k,3:]=-520*ang3(rf[k]@fr.T)-34*w[k]
   if sw:
    ft0=xy0(w0[j]) if k==i else o.g0[i]
    if k==j:
     dt+=T
     d=pc-ft0
     u,b=cosh(f*ts),sinh(f*ts)
     vn=u*vp+f*b*d
     pc=ft0+u*d+b*vp/f+.04*vn
     vp=vn
    s=Y-2*k
    rot=complex(cos(ar),sin(ar))
    tr=rot.conjugate()
    spd=xy0(cmd)-.1*(vp-vc)-1.16*(vp-lc(vp,1.78+br*.4-.22*rk))
    vm=1.51-.32*min(.8,abs(vp.real))
    if ic and sd<X:
     u=C((gl-y-.14*vy+.065)*4)*C((t1-.15)*4)
     vm+=.26*u
     vm+=1.28*u*max(X,vm-vp.imag)
    vs=vp*tr
    du=(vp-complex(spd.real,min(spd.imag,vm-1.8*max(X,vp.imag-vm))))*tr
    x,u=vs.real,du.real
    cap=.254 if not n else (.166 if u*x>X else .2)
    kp=.128 if it<17 else .152
    adj=(kp+br*(.2-kp))*du
    vy0=(cc*tr).real
    end=.9*x*ts-vy0
    dl=(.5*ts+.012)*vs
    l=C(dl.real+B(adj.real,cap+br*(.208-cap))+.0105*min(X,x),end-.298,end+.363)
    d=((ft0-pc)*tr).imag
    lat=s*min(.35,max((dl.imag+B(adj.imag,.103 if it<17 else .126))*s+(.043 if it<17 else .073),-.08,d*s+.096))
    bk=C((x-1.04)*1.9)*C(u*1.56) if ic else X
    rm=.295 if x>2.1 and u>X or sl>1.05 else .315
    l=C(l,-.245,rm)
    if ic:
     pen=.132*C((max(abs(vs.imag),sl)-.31)*2.55)+.097*C((abs(ar-yaw)-.28)*2.3)+.051*C((abs(lat)-.135)*11)
     l=max(min(l+.041*bk,max(.12,rm-pen+.043*bk)),-.245+.3*pen,-C(.193+1.9*(z-.644),.13,.31)-.72*vy0+.02)
    hip=s*.066j*rot-.85*cc
    aim=pc+hip+lc(rot*complex(l,lat)-hip,.316+.045*bk)
    if dt>=T+.04-1e-6 or not it:o.g0[k]=aim
    else:o.g0[k]+=.55*min(Y,dt/.08)*lc(aim-o.g0[k],.52)
    h=max(dt-.005,.07)
    dx=o.g0[k]-xy0(w0[k])
    sv=xy0(sv0)
    vn0=lc(sv+.02*((6*dx/h-4*sv)/h),min(7.2,max(.65,135*(dt-.005))))
    if dt<.145:
     rel=vn0-vc
     d=xy0(ft[k])-cc-s*.073j*rot+(sv-vc)*.01
     ds=(d.conjugate()*rel).real/max(.01,abs(rel))
     mg0=sqrt(max(.001,(.315+.043*bk)**2-abs(d)**2+ds**2))-ds
     vn0=vc+lc(rel,sqrt(144*max(.002,mg0)))
    axy=(vn0-sv)/.02
    T0=T+.04
    phi=2*pi*(Y-(dt-(.001 if n else .007))/T0)
    rt=2*pi/T0
    ht=.026*(Y-cos(phi))-.006+.08*abs(rf[k,2,X])+.032*abs(rf[k,2,Y])-.047*sn*C((.18-dt)*9)
    az=.026*rt**2*cos(phi)+1400*(ht-w0[k,2])+52*(.026*rt*sin(phi)-sv0[2])
    fa[k,:3]=B(axy.real,195),B(axy.imag,195),B(az,195)
    wc[k]=.392,.392+.168*bk,1.12,.027,.027,.055
    wc[k,3:5]+=(.024*C(u*sg(x)*.65)+.04*C((-vx-.54)*2))*fr[:2,Y]**2
    fw[k]=6
   else:
    fa[k,:3]=-18*sv0
    fa[k,2]-=C(470*(z+dz[k]+.004),X,16)
    wc[k]=2,2,2,.016,.016,.035
    ff[k,2]=337*o.f1.sc*(Y+acc/9.81)
    d=-dx0@R0
    bk=C((vx-.98)*2.2)*C(d[X])
    pu=C((abs(vx-xy[X])-.46)*1.3)*(Y-go)*C((.23-t1)*5)*C((t1+.66)*4)
    a1,b1=R0@bd(d*(.081+.036*pu),Z([.057+.009*bk+.012*pu,.021]))*ff[k,2]
    ff[k,3:5]=b1,-a1
    fw[k]=.009,.009,.011,.083,.16+.18*bk+.18*pu,.11
    pr=fw[k,3:5]
    pr+=.83*((R0**2)@pr-pr)
  V=o.box.copy()
  V[:29]=A[6:35]
  b=zr(101)
  b[:94]=cat((-g,(fa-fd).ravel(),des,ddq,ff.ravel()))
  b[53:65]=X
  b[55:65:6]=-350*q[2:12:6]-30*dq[2:12:6]
  w=o.tw.copy()
  w[35:47]=wc.ravel()
  w[49]=1.3+C(38*(dz0-.02),X,2.1)
  w[67]=.225+.48*im**2+tg
  w[82:94]=fw.ravel()
  m=A[94,:35]=M[5]-c[X]*M[Y]+c[Y]*M[X]
  t=m[o.ra]
  o.L0+=.65*(t@av-o.L0)
  o.Lz+=.65*(L[2]-o.Lz)
  b[94]=B(.8*(t@aa)-15*(o.Lz-o.L0)+42.5*B(o.yr-yaw,.8),16)-(g[5]-c[X]*g[Y]+c[Y]*g[X])
  h,p=o.h1,o.pt
  if X<h<.201 and p is not None:
   x,y,z=p-xp-h*o.v
   if .22<abs(y)<1.16 and -.32<x<.68:
    n=o.N
    A[98:,:35],b[98:],v,A[95:98,:35],b[95:98]=hit(n,p-xp,h,n@o.rv,o.v,.8,o)
    d=nm(v)
    f=(.64+.36*C((.614-p[2])*5))*C((d-.054)*8)
    w[95:98]=.273*C((.201-h)*16)*C((h-.016)*24)*(Y+.69*f)
    u=Z([.68,.45,1.1])*C((.078-h)*25)
    if y>X and (z<-.07 or n[Y]<-.24):u=mx(u,Z([.13,.12,.75])*C((.184-h)*20))
    if o.dt>1.274:
     t=C((.103-h)*36)
     u=mx(u,[.625*C((.093-h)*30),.23*t,.96*t])
    u=mx(u,Z([.27,.22,.77])*C((.12-h)*21))
    r0=C((-.23-z)*8) if y>.54 else X
    u*=[(Y+.08*r0)*(Y-.2*f),Y-.36*f,Y+.12*r0]
    w[98:]=u*C(1.8+.42*C((-.104-z)*7)*C((y-.57)*6)-.8*d/.15,.12,Y)
  A*=w[:,None]
  H=A.T@A
  rhs=A.T@(b*w)
  H.flat[288:1344:48]+=o.regs
  rhs[21:28]+=.084**2*(95*(o.q0[15:22]-q[15:22])-16*dq[15:22])
  t=o.pv0
  y=dq[t]
  x=q[t]+o.pv*y
  l=o.pb.copy()
  x-=mn(mx(x,-l),l)
  x[6:]=mn(x[6:],X)
  if x.any():
   w=o.pw*(x!=X)
   t=t+6
   H[t,t]+=w
   rhs[t]-=w*(o.pg*x+o.pk*y)
  l,u=o.bl.copy()
  y=dq[o.ji]
  t=o.st*q[o.ji]+o.damp*y
  l[29:42]-=t
  u[29:42]-=t
  l[29:31]+=mn(mx((-54.4/9)*y[:2],X),54.4)
  t=33*y[6:]
  l[35:42]=mx(l[35:42],-o.spd-t)
  u[35:42]=mn(u[35:42],o.spd-t)
  t=o.kd*dq
  l[:29]=mn(mx(o.kp*(o.lo-q)-t,-o.lim),X)-g[6:]
  u[:29]=mx(mn(o.kp*(o.hi-q)-t,o.lim),X)-g[6:]
  l[36]=max(l[36],690*(-.12-q[16])-36*dq[16])
  ix=slice(35+6*j,41+6*j)
  if not fl:
   T=I.copy()
   T[:2,:2]=r[feet[j],:2,:2]
   V[42:,ix]=(o.fc[X].reshape(-Y,3)@T.T).reshape(-Y,6)
   u[42:]=o.fc[Y]
  for k in range(4):
   dd=ls(H,rhs)
   z=V@dd
   if k==3:break
   yr=mn(mx(z,l),u)
   on0=abs(z-yr)>o.tol
   if not on0.any():break
   E=V[on0]
   T=E.T*o.wt1[on0]*(Y+(k==2))
   H+=T@E
   rhs+=T@yr[on0]
  tor=z[:29]+g[6:]
  if not fl and go<=X:
   gap=xp[2]+dz[j]+.016*(o.v[2]+fv[j,2])
   rl=C((gap-.004)*115)*C((-tor[j*6+3]-56)*.02)
   if rl:tor+=.68*rl*(F[j,:,6:].T@dd[ix])
  u=dq+.01*dd[6:35]
  a0=q+.01*u+(tor+o.kd*u+.19*np.tanh(3*u)+.05*u)/o.kp
  a0[:12]-=o.damp0*dq[:12]
  a0[6*i+Y]+=.006*dq[6*i+Y]
  for k in (4,10):
   x=obs['joint_pos'][k]
   if x<-.7 and dq[k]<-5.5:a0[k]=max(a0[k],o.lo[k]+.48*C((-.957-x-.03*dq[k])*9))
  if o.pt is not None and -.007<o.h1<.058:a0=tap(o,q,R,xp,dd,tor,a0,None if fl else j)
  W=dd[35:].reshape(2,6)
  F0=W[:,:3]
  a,b,_=(cx(ft-c,F0)+W[:,3:]).sum(X)
  o.a0=2.4*(c[:2]-ft[j,:2])+.85*((F0[:,:2].sum(X)+Z([b,-a])/.63)/mt)
  o.vz+=.02*((M[2]@dd[:35]+g[2])/mt-9.81)
  o.f1.update(o,obs,dq,Om,M,g,F,xp[2]+dz)
  return a0
S=np.sqrt
G=Z([X,X,-9.81])
def C(x,l=X,h=Y):return l if x<l else h if x>h else x
def B(x,h):return C(x,-h,h)
def D(x):return mx(X,x)**2
class Ball:
 k=.025
 W=Y
 g=.33
 de=X
 N=2.15
 C=Z([.87,.775])
 P=Z([[.000246,.00043],[.00043,.00084]])
 s=t=-np.inf
 l=V=None
 on=False
 def update(b,o):
  p,t=o['ball_pos'],o['time']-.0205
  u,q=b.l or (t,p)
  if b.l and p[X]==q[X]:return b.on
  b.l=t,p
  if t<=u:return b.on
  h=t-u
  if not b.on:
   v=(p-q)/h
   if q[X]<=.2 or v[X]>=-1.5 or v@v>=484:return False
   b.s=u-.02
   b.t=b.s+Y
   b.ts,b.ps=[u],[q]
   b.K=b.k
   b.R=None
  if t<b.t:
   l=len(b.ts)
   if l==2 and abs((b.ps[X]+p)*.5-q).max()>.04:
    b.s=u-.02
    b.ts,b.ps=[u],[q]
   elif l>2 and nm(p-q)>32*h:
    b.on=False
    return False
   b.ts.append(t)
   b.ps.append(p)
   if 7<l and l%2 and b.t-t>.08:return False
   b.fit(t)
   b.on=True
  elif t>b.t+.55 or p[X]>q[X]:b.on=False
  elif b.on:b.on=b.fix(t-b.t,p)
  return b.on
 def fix(b,t,p):
  e=p-b.fly(b.p,b.v,t)[X]
  if nm(e)>.055:return False
  if b.E is None:
   b.W+=b.Q
   H=b.E=np.diag([6e-6,6e-6,8e-6,X,X,17e-6+.00068*b.r,.000357])
   H[3:5,3:5]=b.P
   H[5,6]=H[6,5]=53e-6
  if t>=.004:
   H=eye(3,7)
   h=t/(Y+b.k*t*nm(b.v))
   H[:2,3]=H[:2,5]=h*b.u[:2]
   H[:2,3]*=Y+b.r
   H[2,4]=H[2,6]=-h*b.u[2]
   H[2,4]+=.062
   P=H@b.E
   K=ls(P@H.T+75e-6*I,P).T
   b.E-=K@P
   d=K@e
   b.P=b.E[3:5,3:5]
   b.C=cl(b.C+d[3:5],[.72,.65],[.96,.88])
   b.p+=d[:3]
   b.p[2]+=.062*d[4]
   x,y=d[3:5]+d[5:]
   x+=b.r*d[3]
   b.v=b.v+b.u*[x,x,-y]
   r=b.u[X]/b.v[X]
   b.g=2.36*(r-Y)-.9*r*b.r
  return True
 def cal(b,h,n,r):
  t,p=b.l
  t-=h
  if .046<t<.102 and b.R is None:b.R=t,p
  if .216<t<.28 and b.R:
   u,q=b.R
   b.R=None
   if p[X]>=q[X]+.68:
    v=(p-q)/(t-u)
    f=.5*(t+u)
    a=v*(Y+b.k*nm(v)*f)-G*f
    i=b.at(h)[Y]
    d=(a-i)@n/1.55+i@n-r@n+.212
    if abs(d)<1.16:
     b.N+=Y
     b.de+=B(d-b.de,.73)/b.N
 def fit(b,T0):
  t=Z(b.ts)-T0
  p=Z(b.ps)
  d=p[Y:]-p[:-Y]
  h=t[Y:]-t[:-Y]
  f=d*(S((d*d).sum(Y))/h)[:,None]
  a=f.cumsum(X)
  z=np.zeros_like(p)
  z[Y:]=((a-f/2)*h[:,None]).cumsum(X)
  p-=t[:,None]**2/2*G
  m=t.sum()/len(t)
  u=t-m
  s=u/(u@u)
  q=z-z.sum(X)/len(t)-u[:,None]*(s@z)
  b.Q=(q*q).sum()
  b.k=C((b.K*b.W-(q*p).sum())/(b.W+b.Q),.01,.04)
  p+=b.k*z
  v=s@p
  c=p.sum(X)/len(t)
  if len(t)>12:
   e=p-c-u[:,None]*v
   c+=.5*(e.min(X)+e.max(X))
  p=c-m*v-b.k*z[-Y]
  v-=b.k*a[-Y]
  x=v[2]
  t=(x+S(x*x+19.62*max(.001,p[2]-.0335)))/9.81
  for _ in range(2):
   q,a=b.fly(p,v,t)
   t-=(q[2]-.0335)/min(a[2],-.25)
  b.t=T0+t
  x,y=b.C
  q+=.00022*a
  q[2]=.01715+.0033*(a[2]+5.5)+.062*(y-.775)
  b.r=.25*C(((9.81*(b.t-b.s)+a[2])/max(Y,nm(a[:2]))-.73)/.29)
  x-=b.r*(Y-x)
  b.p,b.u=q,a
  b.V=b.v=a*[x,x,-y]
  b.g=(2.36*(Y-x)-.9*b.r)/x
  b.E=None
 def fly(b,p,v,t):
  g=G*t
  u=b.k*t*nm(v+g/3)
  f=np.log1p(u)/u if u else Y
  return p+t*(f*v+g*(.5-u/6+u*u/8)),(v+(.5*u+Y)*g)/(Y+u)
 def at(b,t):return b.fly(b.p,b.v,t-b.t)
 def aim(b,t,hip,w,gl):
  p,v=b.at(t)
  x,y=gl[:2]
  ex,ey,ez=p
  a,j,c=v
  l=C((7.25+a)/2.35)
  h=t-b.l[X]-.02
  k=C((.42-h)*3.6)
  u=B(w.bv[Y],1.55)
  s=sg(ey)
  d=.17*k*u+.068*k*C((s*(ey-hip-min(h,.31)*u)-.74)*5)*s
  m=.15+.85*l*(.31+.69*C((c+.12*b.g*a-.55)*.5))
  r=y+.12*(y-ey)+.12*B(j,1.75)
  y+=m**2*(.115*ey-.87*y+1.395*np.tanh(y*(1.31+2.11*y*y)))
  y-=.108*s+d
  y-=.63*(Y-.8*m)*(r-B(r,1.63))
  x=x+.46*m*(3.19-x)-.08*max(X,x-3.94)-.34*(Y-.55*m)*max(X,x-3.78)
  q=Z([x,y,.04])-p
  u=b.k*nm(q)
  f=-ex/max(q[X],.5)
  h=4.905*f*(Y-f)*(Y+u*(2*f-Y)/3)
  e=C(S(max(.24,(1.16+.08*C((.36-ez)*5)-(ez+f*q[2]))/max(.1,h)))+.1,.78,1.02)
  r=.88*(c-.31*a)-.12*b.g*a
  z=max(X,.31*q[X]-q[2])*(Y+.5*u)
  g=9.81*(Y+u/6)
  d=e+(.53+.47*l)*(1.255-e)
  d+=.83*(C((r+S(r**2+2*g*z))/g,e,d)-d)
  w.bp=p
  w.vg=(q/d-d*G*(.5-u/6+u*u/24))*(Y+u/2+u*u/6)
  q=w.vg-v
  n=q+.12*v
  n[2]+=.12*b.g*a
  n/=nm(n)
  d=q@n/1.55+v@n
  late=C((t-b.s-1.05)*6)
  n[Y]+=.019*s
  n[2]+=.009-.005*s-.006*(a+6)+.006*late
  n/=nm(n)
  p=p-.0385*n
  r=(d+.12-.83*b.de)*n
  n[2]-=.009*late
  return p,n,r
class Policy:
 home=Z([-4.31,-.035])
 delays=np.linspace(.055,.316,19)
 coast=Z([[.39],[.49]])
 ac=Z([1.8,2.56])
 gain=Z([2.72,2.45])
 def reset(o,obs,task_info):
  o.w=Walk(obs,task_info)
  o.a,o.b=Arm(o.w),Ball()
  o.h=o.t=-Y
  o.p=o.n=o.r=None
  o.v=zr(3)
  o.q=zr(2)
  o.s=Y
 def plan(o,T0,P,V,L,U,gl):
  b=o.b
  j0=o.t!=b.s
  o.t=b.s
  t=b.t+.144
  p,v=b.at(t)
  if j0 or T0-o.t<.155:o.s=Y if p[Y]>X else -Y
  s=o.s
  x,y=(.218,.62) if s<X else (.288,.582)
  r=C((s*(p[Y]-P[Y]-C(t-T0,X,.26)*V[Y])-.75)*3)
  u=C(1.17-(b.t-o.t),.14,.212)
  u+=(.148-u)*C((-b.p[X]-2.6)*3)
  q=Z([C(b.p[X]+b.V[X]*u-x,-5.04,-3.43),p[Y]-s*(y+.024*r)+(v[Y]*(u-.144)-.016*s)])
  o.T=q if j0 else (q+o.T)/2
  d=o.delays
  if b.p[X]>-2.28:d=np.linspace(.055,.46,28)
  T=b.t+d
  h=mx(T-T0,X)
  t=d-.144
  f=t*(Y-.5*(b.k*nm(v))*t)
  z=p[2]+v[2]*f-4.905*t**2
  w=mn(h,.094)
  m=h-w
  c=o.coast*(Y-np.exp(-m/o.coast))
  a=(w+c)*L[:,None]+w*(.5*w+c)*U[:,None]
  R=p[:2,None]+v[:2,None]*f
  R[X]-=.038
  ex,ey=R-P[:2,None]-a-(V[:2]-L)[:,None]*mn(.052,.61*h)
  ey*=s
  ex-=bd(ex-x+.092*r,.62*(m-c[X]))
  ey-=bd(ey-.67,1.46*(m-c[Y]))
  ez=z-P[2]
  R=x-.092*r+.019+.28*cl(T-o.t-1.05,X,.25)
  F=7*((ex-R)**2+(d-.135)**2)+53*D(abs(ex-.165)-.25)+22*D(.385-ey)
  F+=8*D(S(ey**2+(ex-.12)**2+1.45*D(.065-ez))-.88)
  F+=24*D(abs(ez)-.39)
  if s>X:F+=10*D(.353-z)
  i=F.argmin()
  t=T[i]
  if X<i<len(T)-Y:
   x,y=F[i-Y]-F[i],F[i+Y]-F[i]
   t+=.5*(T[Y]-T[X])*(x-y)/(x+y+1e-6)
  o.h=t if j0 or o.h-T0>=.17 else o.h+B(t-o.h,.009)
  o.p,o.n,o.r=b.aim(o.h,P[Y],o.w,gl)
 def act(o,obs,step):
  w,a,b=o.w,o.a,o.b
  T0=obs['time']
  on=b.update(obs)
  tr=b.V is not None
  if tr and not on:b.cal(o.h,o.n,o.r)
  o.v+=.56*(w.v-o.v)
  P,V=obs['root_pos']+.02*o.v,o.v.copy()
  L=w.bv
  U=bd(o.gain*(o.q-L),o.ac)
  if on and (o.t!=b.s or o.h-T0>.027):o.plan(T0,P,V,L,U,obs['return_target_xy'])
  t=o.h-T0
  if t<-.05:o.p=None
  p=o.p if T0-o.t>.155 else None
  s=o.s
  y,z=P[Y:]
  l=L[Y]
  E=L+.138*U
  f,g=E
  J=P[:2]+.138*(E+L)*.5
  d=o.home-J
  R=(d-.21*E)*4.6
  R[X]=B((d[X]-.23*f)*5.45,1.22)
  cmd=lv(R,1.93)
  if t>.138:
   h=t-.138
   ex,ey=o.T-J
   if b.V[X]<-7.86 and h>.03:cmd=lv(Z([B((ex-.147*f)*6.2,1.24),B((ey-.13*g)*6.2,2.42)]),2.46)
   else:
    u=B((ex-(.19+.074*abs(f))*f)*4.3,.9)
    v=B((ey-(.075+.074*abs(g))*g)*5.3,1.82)
    if h>.18+.16*C(sg(o.T[X]+4.31)*(f*h-ex)/.52):cmd[X]=u
    if h>.09+.2*C(s*(g*h-ey)/.52):cmd[Y]=v
    cmd=lv(cmd,1.98)
  o.q+=.28*(cmd-o.q)
  n=r=None
  H=X
  if p is not None:
   ex,ey,ez=p-P-C(t,X,.19)*V
   f=max(abs(ey)-1.065,abs(ex-.158)-.472)-C((-b.V[X]-7.75)*2)*.078-.88*max(X,t-.16)
   H=C(Y-f/.14)
   n=o.n.copy()
   u=C((ey-.72)*8)*C((-ez-.14)*6)*C((.31-t)*11) if s>X else X
   n[2]+=.026*u+.003+.008*(s<X)
   r=o.r*(1.025+.11*u)*H
   if T0<b.t and ex<-.24 and (H<.62 or z<.55):p=None
  a.E=H
  a.ss=-s
  a.bh=C((l-.225)*1.85) if s>X else X
  a.ca=.71-.24*C((abs(l)-.67)*2)
  w.br=C((t-.235)*4)*C((-b.V[X]-7.6)*1.85) if tr else X
  if t<-.09:w.br=.78*C((-d[X]-.24)*2.6)*C((1.31-abs(l))*1.65)
  w.b1=e=X
  if p is not None and -.04<t<.46:
   h=p[2]
   f=s*(p[Y]-y-C(t,X,.33)*(.72*l+.28*V[Y]))
   j=C((.695-h)*2.8)
   e=C((f+.056*j-.886)/.13)*C((.46-t)*5.7)
   e*=C((t+.04)*17)*C((1.25+.96*max(X,t-.18)-f-.64*(h-z-.13)**2)/.11)
   w.b1=.82*j*e
   H=max(H,e)
   r*=Y+.08*e
  a.e=e
  w.e=e*s
  if p is not None:
   c=C((t-.035)*12)
   V[2]*=Y-.7*c
   V[:2]+=.39*c*(L-V[:2])
  w.up=a.ref(P,V,t,p,n,r)
  w.kd0,w.ws=b.k,b.g
  if p is not None and t<.21:w.vin=b.at(o.h)[Y]
  w.h1=t
  w.dt=o.h-o.t
  w.N,w.rv,w.pt=o.n,o.r,p if H>.5 else None
  w.ic=(o.p[Y],-.035,s,max(.35,t+.72)) if o.p is not None else None
  return w.step(obs,cmd)
