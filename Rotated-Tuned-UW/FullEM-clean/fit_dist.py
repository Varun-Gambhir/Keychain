import numpy as np
from scipy.optimize import least_squares
C0=2.99792458e8
runs={
 'bare':('W1.2hood-clean100-zref1',dict(c13=0,l2=0,c14=0,bridge=True)),
 'nobridge':('W-nobridge-z1pilot',dict(c13=0,l2=0,c14=0,bridge=False)),
 'c13only':('W-C13-z1pilot',dict(c13=1.2e-12,l2=0,c14=0,bridge=False)),
 'l2only':('W-L2-p0-z1pilot',dict(c13=0,l2=3.0e-9,c14=0,bridge=False)),
 'c13l2':('W-M1-noC14-z1pilot',dict(c13=1.2e-12,l2=3.0e-9,c14=0,bridge=False)),
 'l2c14':('W-M1-noC13-z1pilot',dict(c13=0,l2=3.0e-9,c14=1.5e-12,bridge=False)),
 'all':('W-M1-z1pilot',dict(c13=1.2e-12,l2=3.0e-9,c14=1.5e-12,bridge=False)),
 'bridgec':('W-bridge-C13C14-z1pilot',dict(c13=1.2e-12,l2=0,c14=1.5e-12,bridge=True)),
}
# positions mm relative y, using model coordinates local (board-70)
yport=22.95; yc13=24.14; yrfmid=25.25; ygap0=25.5; ygap1=26.0; yantmid=26.21; yc14=27.16; yvia=27.8
# use node positions: shunt C13 at 24.14; series L at gap center 25.75; C14 at 27.16
yL=25.75
L1=yc13-yport; L2a=yL-yc13; L2b=yc14-yL; L3=yvia-yc14
Lopen=ygap0-yc13
# load measured
fg=np.arange(2100.,2801.,5.)
def load(run):
 d=np.genfromtxt(run+'/s11.csv',delimiter=',',names=True)
 f=d['MHz']; z=d['R_ohm']+1j*d['X_ohm']
 return np.interp(fg,f,z.real)+1j*np.interp(fg,f,z.imag)
data={k:load(v[0]) for k,v in runs.items()}
f=fg*1e6; w=2*np.pi*f
# ABCD helpers
def m_series(Z): return np.ones_like(Z),Z,0*Z,np.ones_like(Z)
def m_shunt(Y): return np.ones_like(Y),0*Y,Y,np.ones_like(Y)
def m_tl(l,z0,beta):
 th=beta*l; return np.cos(th),1j*z0*np.sin(th),1j*np.sin(th)/z0,np.cos(th)
def mul(m1,m2):
 a,b,c,d=m1; e,f,g,h=m2
 return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h
def ident(z): return np.ones_like(z),0*z,0*z,np.ones_like(z)
def zin(m,zl):
 a,b,c,d=m; return (a*zl+b)/(c*zl+d)
def zload(m,zin_):
 a,b,c,d=m; return (b-d*zin_)/(c*zin_-a)
def build(params):
 z0=np.exp(params[0]); ereff=np.exp(params[1]); ls=np.exp(params[2]); crf=params[3]*1e-12; cant=params[4]*1e-12
 # optional scales kc,kl
 kc=np.exp(params[5]) if len(params)>5 else 1.0
 kl=np.exp(params[6]) if len(params)>6 else 1.0
 beta=w*np.sqrt(ereff)/C0
 def tl(l): return m_tl(l*ls*1e-3,z0,beta)
 # deembed bare using full line and strays
 M=ident(w)
 M=mul(M,tl(L1)); M=mul(M,m_shunt(1j*w*crf))
 M=mul(M,tl(L2a)); # L2 bridge short no series
 M=mul(M,tl(L2b)); M=mul(M,m_shunt(1j*w*cant)); M=mul(M,tl(L3))
 zant=zload(M,data['bare'])
 out={}
 def sim(c13,l2,c14,bridge):
  M=ident(w)
  M=mul(M,tl(L1)); M=mul(M,m_shunt(1j*w*(crf+kc*c13)))
  if bridge:
   M=mul(M,tl(L2a)); M=mul(M,tl(L2b))
  elif l2:
   M=mul(M,tl(L2a)); M=mul(M,m_series(1j*w*kl*l2)); M=mul(M,tl(L2b))
  else:
   # open stub from C13 to RF pad end (gap start)
   Mo=ident(w)
   Mo=mul(Mo,tl(Lopen))
   # open load: zin_open = A/C? for open load zl=inf -> Zin=A/C
   a,b,c,d=Mo; zo=a/c
   # shunt open stub at C13 node
   M=mul(M,m_shunt(1/zo))
  # if l2 exists, continue with C14+ant
  if bridge or l2:
   M=mul(M,m_shunt(1j*w*(cant+kc*c14)))
   M=mul(M,tl(L3))
   return zin(M,zant)
  return zin(M,1e30) if False else (0 if False else None)
 # c13only & nobridge have open stub and no ant path
 def sim_open(c13):
  M=ident(w)
  M=mul(M,tl(L1)); M=mul(M,m_shunt(1j*w*(crf+kc*c13)))
  # open stub TLopen
  Mt=tl(Lopen); a,b,c,d=Mt; zo=a/c
  M=mul(M,m_shunt(1/zo))
  return zin(M,1e30)  # open load beyond network? Actually this is a 1-port: impedance of shunt network;
 # Hmm for 1-port built as cascade ending open: Zin? better use Y_total = Yin_shunt + Y_openstub
 # Let's compute directly: Z at node = 1/(j w (crf+kc*c13) + 1/zo) ; then transform through TL1
 def inp_from_node(ynode):
  M=tl(L1); a,b,c,d=M
  znode=1/ynode
  return (a*znode+b)/(c*znode+d)
 a,b,c,d=tl(Lopen); zo_open=a/c
 out['nobridge']=inp_from_node(1j*w*crf + 1/zo_open)
 out['c13only']=inp_from_node(1j*w*(crf+kc*1.2e-12) + 1/zo_open)
 out['l2only']=sim(0,3.0e-9,0,False)
 out['c13l2']=sim(1.2e-12,3.0e-9,0,False)
 out['l2c14']=sim(0,3.0e-9,1.5e-12,False)
 out['all']=sim(1.2e-12,3.0e-9,1.5e-12,False)
 out['bridgec']=sim(1.2e-12,0,1.5e-12,True)
 return out
def resid(p,verbose=False):
 out=build(p)
 r=[]
 for k in out:
  e=(out[k]-data[k])/50.
  r.extend(e.real); r.extend(e.imag)
  if verbose: print(k,'rms',np.sqrt(np.mean(np.abs(e)**2)))
 return np.array(r)
if __name__=='__main__':
 for x0 in [[np.log(50),np.log(3.3),np.log(1.0),0.2,0.2],[np.log(45),np.log(3.0),np.log(1.2),0.3,0.3]]:
  r=least_squares(resid,x0,max_nfev=4000)
  z0,ereff,ls,crf,cant=np.exp(r.x[:2]).tolist()+list(np.exp([r.x[2]]))+list(r.x[3:5])
  print('fit z0=%.1f ereff=%.2f ls=%.3f crf=%.3fpF cant=%.3fpF cost=%.4g'%(z0,ereff,np.exp(r.x[2]),crf*1e12,cant*1e12,np.sqrt(np.mean(r.fun**2))))
 # with scales
 for x0 in [[np.log(50),np.log(3.3),np.log(1.0),0.2,0.2,0.0,0.0]]:
  r=least_squares(resid,x0,max_nfev=5000)
  print('fit7 z0=%.1f ereff=%.2f ls=%.3f crf=%.3fpF cant=%.3fpF kc=%.2f kl=%.2f cost=%.4g'%(np.exp(r.x[0]),np.exp(r.x[1]),np.exp(r.x[2]),r.x[3]*1e12,r.x[4]*1e12,np.exp(r.x[5]),np.exp(r.x[6]),np.sqrt(np.mean(r.fun**2))))
  resid(r.x,verbose=True)
