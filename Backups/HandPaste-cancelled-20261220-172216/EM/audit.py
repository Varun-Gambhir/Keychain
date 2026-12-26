from geom import *
from scipy.ndimage import binary_dilation,label
for v,pitch in [('W',.20),('U',.20),('W',.16),('U',.16)]:
 X=np.arange(-.25 if pitch==.2 else -.05,36,pitch)
 Y=np.arange(.15,41,pitch)
 X+=9.55-X[np.argmin(abs(X-9.55))]
 Y+=17.75-Y[np.argmin(abs(Y-17.75))]
 def loc(x,y):return (np.argmin(abs(Y-y+70)),np.argmin(abs(X-x+99.3)))
 print(v,pitch)
 for l,z,a,posts in copper(v):
  xx,yy=np.meshgrid(X+99.3,Y+70)
  A=sh.contains_xy(a,xx,yy);G=sh.contains_xy(z,xx,yy)
  G &= ~binary_dilation(A,structure=np.ones((3,3))) | ((yy>104.6)&(xx<118.52))
  T,n=label(A)
  print(l,'islands',n,'via',T[loc(103.525,87.75)],'feed',T[loc(119.25,105.35)],'short',T[loc(117.9,105.35)])
  contacts=binary_dilation(A)&G
  if contacts.any():print('RF ground contacts',np.round([xx[contacts].min(),xx[contacts].max(),yy[contacts].min(),yy[contacts].max()],3))
  if l=='B.Cu':
   j,i=loc(108.85,87.75)
   print('port at',X[i], np.round(X[i:i+6],3),A[j,i:i+6],G[j,i:i+6])
   for x,y in posts:
    if A[loc(x,y)]:print('RF via',x,y)
