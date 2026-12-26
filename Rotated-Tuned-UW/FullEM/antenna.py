from geom import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig,axes=plt.subplots(2,1,figsize=(10,8),layout='constrained')
for ax,v in zip(axes,'UW'):
 current=loads(P('../Rev'+v+'/Keychain.kicad_pcb').read_text())
 a=next(i for i in ls(current,'footprint') if g(i,'property')[2]=='AE1')
 lib=loads(P('../Rev'+v+'/Keychain.pretty/BottomIFA.kicad_mod').read_text())
 def rect(i):return np.array(g(i,'start')[1:]+g(i,'end')[1:])
 def shape(obj):return sh.union_all([box(*rect(i)) for i in ls(obj,'fp_rect')])
 assert shape(a).symmetric_difference(shape(lib)).area<1e-6
 pts=g(a,'at')[1:3]
 assert pts==[107.45,105.35]
 ax.add_patch(Rectangle((-2.8,-.65),16,.8,fc='#d7ebe5'))
 ax.add_patch(Rectangle((-.28,-.65),.56,1,fc='#007664'))
 for i in ls(a,'fp_rect'):
  x,y,u,w=rect(i)
  ax.add_patch(Rectangle((x,y),u-x,w-y,fc='#007664'))
 for x,y,u,w in [(-1.8,-.25,-.9,4.65),(11.54,1.26,12.04,4.65)]:
  ax.add_patch(Rectangle((x,y),u-x,w-y,fc='none',ec='#cf6630',ls='--',lw=1.7))
 for i in ls(a,'pad'):
  x,y=g(i,'at')[1:3];ax.plot(x,y,marker='o',color='#132e42',ms=5)
  ax.text(x,-.44,'Feed' if i[1]=='1' else 'Short',ha='center',size=10)
 ax.set_aspect('equal');ax.set_xlim(-2.5,12.9);ax.set_ylim(5,-.7)
 ax.set_title('Rev '+v+'   /   '+('ESP32-H2' if v=='U' else 'CH592F'),loc='left',weight='bold')
 ax.set_xlabel('Distance from feed center (mm)');ax.set_ylabel('mm')
 ax.grid(alpha=.1)
fig.suptitle('Front copper    ·    Green is tuned    ·    Dashed outlines show previous ends',fontsize=15)
fig.savefig('antennas.png',dpi=160)
