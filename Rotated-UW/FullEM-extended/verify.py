from pathlib import Path
import numpy as np, xml.etree.ElementTree as ET, re
for v in 'UW':
 p=Path(v+'1.2hood')
 t=ET.parse(p/'model.xml')
 def xyz(box,k):return np.array([float(box.find(k).get(a)) for a in 'XYZ'])
 assert any(np.allclose(xyz(b,'P1'),[6.5,2.5,-8.865]) and np.allclose(xyz(b,'P2'),[26.5,32.5,-3.865]) for b in t.iter('Box'))
 a=np.loadtxt(p/'s11.csv',delimiter=',')
 b=np.loadtxt('original/'+v+'/previous.csv',delimiter=',')
 assert np.array_equal(a[:,0],b[:,0]) and np.isfinite(a).all()
 ref=35 if v=='U' else 50
 def band(d):
  z=d[1402:1481,2]+1j*d[1402:1481,3]
  return 20*np.log10(abs((z-ref)/(z+ref)))
 x,y=band(a),band(b)
 log=Path(str(p)+'.log').read_text()
 print(v,'20 x 30 x 5 mm conductor verified. Reference',ref,'ohms')
 print(re.findall('Time for .*',log)[-1])
 print('Reached -50 dB', 'end-criteria of -50dB reached' in log)
 print('Previous worst %.4f dB, new worst %.4f dB at %d MHz, max absolute change %.4f dB'%(max(y),max(x),2402+np.argmax(x),max(abs(x-y))))
