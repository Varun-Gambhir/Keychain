from geom import *
from scipy.ndimage import binary_dilation,label
for v,pitch in [('W',.20),('U',.20),('W',.16),('U',.16)]:
 X=np.arange(-.25 if pitch==.2 else -.05,36,pitch)
 Y=np.arange(.15,41,pitch)
 X+=8.15-X[np.argmin(abs(X-8.15))]
 Y+=23.00-Y[np.argmin(abs(Y-23.00))]
 def loc(x,y):return (np.argmin(abs(Y-y+70)),np.argmin(abs(X-x+99.3)))
 print(v,pitch)
 for l,z,a,posts in copper(v):
  xx,yy=np.meshgrid(X+99.3,Y+70)
  A=sh.contains_xy(a,xx,yy);G=sh.contains_xy(z,xx,yy)
  G &= ~binary_dilation(A,structure=np.ones((3,3))) | ((yy>104.6)&(xx<(106.92 if v=='W' else 106.72)))
  T,n=label(A)
  print(l,'islands',n,'via',T[loc(107.45,97.8)],'feed',T[loc(107.45,105.35)],'short',T[loc(106.3 if v=='W' else 106.1,105.35)])
  contacts=binary_dilation(A)&G
  if contacts.any():print('RF ground contacts',np.round([xx[contacts].min(),xx[contacts].max(),yy[contacts].min(),yy[contacts].max()],3))
  if l=='B.Cu':
   j,i=loc(107.45,93)
   print('port at',Y[j], np.round(Y[j:j-6:-1],3),A[j:j-6:-1,i],G[j:j-6:-1,i])
   for x,y in posts:
    if A[loc(x,y)]:print('RF via',x,y)
