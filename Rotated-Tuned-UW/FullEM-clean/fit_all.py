import numpy as np
from scipy.optimize import least_squares
C0=299792458.
runs={
 'bare':('W1.2hood-clean100-zref1',dict(c13=0,c14=0,l2=0,series='bridge')),
 'nobridge':('W-nobridge-z1pilot',dict(c13=0,c14=0,l2=0,series=None)),
 'c13only':('W-C13-z1pilot',dict(c13=1.2,c14=0,l2=0,series=None)),
 'l2only':('W-L2-p0-z1pilot',dict(c13=0,c14=0,l2=3.0,series='L2')),
 'c13l2':('W-M1-noC14-z1pilot',dict(c13=1.2,c14=0,l2=3.0,series='L2')),
 'l2c14':('W-M1-noC13-z1pilot',dict(c13=0,c14=1.5,l2=3.0,series='L2')),
 'all':('W-M1-z1pilot',dict(c13=1.2,c14=1.5,l2=3.0,series='L2')),
 'bridgec':('W-bridge-C13C14-z1pilot',dict(c13=1.2,c14=1.5,l2=0,series='bridge')),
}
fg=np.arange(2100.,2701.,10.)
fsamp=fg*1e6; w=2*np.pi*fsamp
def load(run):
 d=np.genfromtxt(run+'/s11.csv',delimiter=',',names=True)
 f=d['MHz']; z=d['R_ohm']+1j*d['X_ohm']
 return np.interp(fg,f,z.real)+1j*np.interp(fg,f,z.imag)
data={k:load(v[0]) for k,v in runs.items()}
# nominal geometry mm
l0=1.275; l1=1.35; l2=1.15; l3=0.65
def m_series(Z):
    one=np.ones_like(Z); return one,Z,0*Z,one
def m_shunt(Y):
    one=np.ones_like(Y); return one,0*Y,Y,one
def m_tl(l,z0,beta):
    th=beta*l; c=np.cos(th); s=np.sin(th)
    return c,1j*z0*s,1j*s/z0,c
def mul(a,b):
    return a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3]
def ident():
    o=np.ones_like(w,dtype=complex); z=0*o; return o,z,z,o
def zin(m,zl):
    a,b,c,d=m; return (a*zl+b)/(c*zl+d)
def zload(m,z):
    a,b,c,d=m; return (b-d*z)/(c*z-a)
def build(p, cfg, return_ant=False):
    z0=np.exp(p[0]); er=np.exp(p[1]); ls=np.exp(p[2])
    cg13=p[3]*1e-12; cg14=p[4]*1e-12
    kc13=np.exp(p[5]); kc14=np.exp(p[6]); kl2=np.exp(p[7]); rl2=p[8]; lbridge=p[9]*1e-9
    beta=w*np.sqrt(er)/C0
    def tl(l): return m_tl(l*ls*1e-3,z0,beta)
    Y13=1j*w*(cg13 + cfg['c13']*1e-12*kc13)
    Y14=1j*w*(cg14 + cfg['c14']*1e-12*kc14)
    M=ident()
    M=mul(M,tl(l0)); M=mul(M,m_shunt(Y13)); M=mul(M,tl(l1))
    if cfg['series'] is None:
        # terminated by open at end of l1
        return zin(M,1e30), None
    if cfg['series']=='bridge':
        Zs=1j*w*lbridge*1e-9 + 0.0
    else:
        Zs=1j*w*cfg['l2']*1e-9*kl2 + rl2
    M=mul(M,m_series(Zs)); M=mul(M,tl(l2)); M=mul(M,m_shunt(Y14)); M=mul(M,tl(l3))
    if return_ant:
        return M
    return M
# connected list
conn=['bare','l2only','c13l2','l2c14','all','bridgec']
def resid(p, verbose=False):
    out=[]
    # direct impedance fits for open runs
    for k in ['nobridge','c13only']:
        zp,_=build(p,runs[k][1])
        e=(zp-data[k])/50
        out.extend(e.real); out.extend(e.imag)
        if verbose: print(k,'rms',np.sqrt(np.mean(abs(e)**2)))
    # inferred antenna consistency
    zants={}
    for k in conn:
        M=build(p,runs[k][1],return_ant=True)
        za=zload(M,data[k]); zants[k]=za
        if verbose: print(k,'Za rms',np.sqrt(np.mean(abs(za)**2)))
    # compare each to mean across runs (or bare? use pair differences to all, weighted)
    keys=conn
    for i in range(len(keys)):
        for j in range(i+1,len(keys)):
            e=(zants[keys[i]]-zants[keys[j]])/50
            wgt=0.5
            out.extend((wgt*e).real); out.extend((wgt*e).imag)
    if verbose:
        for k in keys:
            za=zants[k]
            for ff in [2300,2440,2600]:
                ii=np.argmin(abs(fg-ff)); print(f'  {k:8s} Za{ff} {za[ii].real:6.1f}{za[ii].imag:+6.1f}j')
    return np.array(out)
if __name__=='__main__':
    x0=np.array([np.log(50),np.log(3.0),np.log(1.0),0.0,0.0,np.log(1.0),np.log(1.0),np.log(1.0),0.0,0.1])
    lo=[np.log(15),np.log(1.2),np.log(.5),-1,-1,np.log(.4),np.log(.4),np.log(.3),0,0]
    hi=[np.log(150),np.log(8),np.log(2.5),1,1,np.log(2.5),np.log(2.5),np.log(2.5),10,5]
    for seed in range(1):
      r=least_squares(resid,x0,bounds=(lo,hi),max_nfev=6000,verbose=0)
      print('cost rms',np.sqrt(np.mean(r.fun**2)))
      print('z0 %.2f er %.3f ls %.3f cg13 %.4f cg14 %.4f kc13 %.3f kc14 %.3f kl2 %.3f rl2 %.2f lbridge %.3fnH'%(
        np.exp(r.x[0]),np.exp(r.x[1]),np.exp(r.x[2]),r.x[3],r.x[4],np.exp(r.x[5]),np.exp(r.x[6]),np.exp(r.x[7]),r.x[8],r.x[9]))
      resid(r.x,verbose=True)
