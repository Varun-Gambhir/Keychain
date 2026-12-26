from pathlib import Path as P
import csv
r=P('../RevN')
t=(r/'README.md').read_text().replace('Rev N','Rev P').replace('RevN','RevP').replace('feed and USB impedances','feed impedance').replace(' and narrow USB segments',' and bends').replace('bends and bends','bends').replace('USB enumeration','UART programming').replace('USB flashing','UART flashing')
t=t[:t.index(' The straight USB')]+'\n'+t[t.index('- Ground interruptions'):]
t=t[:t.index('- J2 is')] + '''- J2 is the [GCT USB4125-GF-A](https://gct.co/files/drawings/usb4125.pdf) with standard 1 mm shell stakes. Charging and power only. R3 and R4 independently pull CC1 and CC2 to ground with 5.1 kΩ. D2 is a [bidirectional VBUS TVS](https://assets.nexperia.com/documents/data-sheet/PESD5V0S1BA_BB_BL.pdf). CC pins have no dedicated TVS. ESD immunity is untested.
- [Program using the four plated J3 holes](Programming.md). Leave them unpopulated in the final assembly. GPIO18 and GPIO19 are open. The Rev N button cap and insulating plate remain in use.
''' + t[t.index('- RevP-BOM.csv'):]
P('README.md').write_text(t)
t=(r/'RevN-Full-BOM.csv').read_text().replace('1,U5,USBLC6-2SC6,SOT-23-6,USB ESD','1,D2,Nexperia PESD5V0S1BA,SOD323,Bidirectional VBUS ESD protection').replace('1,J2,GCT USB4105,16-pin USB-C top mount,Check USB4105 suffix against mounting slots','1,J2,GCT USB4125-GF-A,6-contact USB-C power only,1 mm shell stakes').replace('2,R5 R6,22 ohm,0402,','0,J3,UART programming holes,1x4 2.54 mm pitch 1 mm PTH,Leave empty after flashing')
P('RevP-Full-BOM.csv').write_text(t)
rows=list(csv.reader((r/'RevN-BOM.csv').open()))
with open('RevP-BOM.csv','w') as out:
 w=csv.writer(out)
 for row in rows:
  ref=row[0]
  if ref in ('R5','R6','U5'):continue
  if ref=='U4':row[-1]=row[-1].replace('DM DP   XN','    RX TX XN')
  if ref=='J2':
   w.writerow(['J3','UART 3V3 LOGIC','UART_1x04_P2.54_THT',6.9,29,0,'GND TX RX SCL'])
   w.writerow(['D2','PESD5V0S1BA','D_SOD-323',14.35,31.7,0,'VBUS GND'])
   row=['J2','GCT USB4125-GF-A','USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal',10.7,37.6,180,'CC1 VBUS GND CC2 VBUS GND GND GND GND GND']
  if ref in ['R3','R4']:row[3:6]=[11.3 if ref=='R3' else 10.1,32,-90]
  w.writerow(row)
