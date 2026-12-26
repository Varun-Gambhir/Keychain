exec(open('update.py').read().split("for v in 'UW'")[0])
for v in 'UW':
 b=sp.loads(P('Rev'+v+'/Keychain.kicad_pcb').read_text())
 print(v)
 for t in ls(b,'segment'):
  if min(max(abs(g(t,s)[1]-110.5),abs(g(t,s)[2]-89))for s in ['start','end'])<1.9:print(g(t,'layer')[1],g(t,'net')[1],g(t,'start')[1:],g(t,'end')[1:])
 for t in ls(b,'via'):
  if max(abs(g(t,'at')[1]-110.5),abs(g(t,'at')[2]-89))<2.8:print(g(t,'at')[1:],g(t,'net')[1])
