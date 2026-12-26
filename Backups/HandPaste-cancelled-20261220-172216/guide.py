import matplotlib.pyplot as plt, json
from matplotlib.patches import Rectangle,Circle
from pathlib import Path
fig,axs=plt.subplots(1,2,figsize=(10,5.65))
for ax,(rects,holes),title in zip(axs,json.loads(Path('Panel/openings.json').read_text()),['Rev U    /    ESP32-H2','Rev W    /    CH592F']):
 ax.set_aspect('equal'); ax.set_xlim(-2.65,2.65);ax.set_ylim(-2.65,2.65);ax.set_facecolor('#084c4a')
 ax.set_title(title,pad=12,fontsize=14,weight='bold')
 for a,b,c,d in rects:
  ep=max(abs(a),abs(c))<1 and max(abs(b),abs(d))<1.45
  ax.add_patch(Rectangle((-c,b),c-a,d-b,facecolor='#ffc459' if ep else '#d5e9e6'))
 for x,y in holes:
  ax.add_patch(Circle((-x,y),.125,facecolor='#16333e',edgecolor='#9cceca',ls='dotted',lw=1.4))
 ax.set_xticks([]);ax.set_yticks([])
fig.suptitle('U4 solder-mask openings  ·  component side',fontsize=17,weight='bold')
fig.text(.5,.09,'Gold   Ground-pad openings          Dotted circles   Tented vias under the package',ha='center',fontsize=12)
fig.text(.5,.04,'Apply paste to exposed metal only. The four center rectangles share one ground connection.',ha='center',fontsize=10)
fig.subplots_adjust(top=.84,bottom=.16,wspace=.08,left=.04,right=.96)
fig.savefig('U4-guide.png',dpi=165)
