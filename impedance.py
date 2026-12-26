# Uniform quasi-static 2D field estimate, dimensions in mm. Python 3 with NumPy and SciPy.
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def solve(w,g,d=0,h=1.11):
 a=d/2;b=a+w if d else w/2;c=b+g
 def axis(points):
  return np.r_[np.concatenate([np.linspace(i,j,n,endpoint=False) for i,j,n in zip(points,points[1:],[max(1,min(46,int(round((j-i)/.01)))) for i,j in zip(points,points[1:])])]),points[-1]]
 x=axis(sorted(set([0,a,b,c,c+.25,c+1,6])))
 y=axis([-h,-.35,-.1,0,.035,.045,.2,.6,2,6])
 X,Y=np.meshgrid(x,y);I=np.arange(X.size).reshape(X.shape)
 P=(Y>=0)&(Y<=.035)
 signal=P&(X>=a)&(X<=b)
 fixed=signal|(P&(X>=c))|(Y==-h)|((X==0)&bool(d))
 u=signal.ravel().astype(float);f=~fixed.ravel()
 dx=np.diff(x)[None,:];dy=np.diff(y)[:,None]
 def C(er):
  e=np.where(y[:-1,None]<0,er,np.where(y[:-1,None]<.045,3.5 if er>1 else 1,1))
  i=I[:-1,:-1].ravel();j=I[1:,1:].ravel()
  p=np.r_[i,j,i,j];q=np.r_[i+1,j-1,i+len(x),j-len(x)]
  r=(e*dy/dx/2).ravel();t=(e*dx/dy/2).ravel()
  v=np.r_[r,r,t,t]
  A=coo_matrix((np.r_[v,v,-v,-v],(np.r_[p,q,p,q],np.r_[p,q,q,p])),shape=(u.size,u.size)).tocsr()
  u[f]=0;u[f]=spsolve(A[f][:,f],-(A@u)[f])
  return u@(A@u)*(1 if d else 2)
 return round(376.73*(2 if d else 1)/np.sqrt(C(1)*C(4.3)),1)
for w in [.54,.56,.58]:print("RF",w,solve(w,.15))
for w in [.28,.29,.30,.31]:print("USB",w,solve(w,.15,.5-w))
