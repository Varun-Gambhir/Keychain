from pathlib import Path as P
import csv,html,json
from collections import defaultdict
def save(p,r):
 with open(p,'w') as f:csv.writer(f).writerows(r)
parts=defaultdict(lambda:[[],[]])
for i,v in enumerate('UV'):
 root=P('Rev'+v)
 for r,t,k,*_ in list(csv.reader(open(root/('Rev'+v+'-placement.csv'))))[1:]:
  if r.startswith('TP') or r=='J3':continue
  if r=='L1':t='TDK MHQ1005P22NGT000 • 22 nH'
  if r=='L2':t='Murata LQG15HS2N4S02D • 2.4 nH' if i==0 else '0 Ω jumper'
  if r=='BT1':t='Protected 1S 20 × 20 × 5 mm LiPo • confirm current rating'
  if r=='JP1':t='RUN 2-pin posts + shorting shunt'
  if r=='J1':t='1.3 inch 128×64 SH1106 • GND VCC SCL SDA + pins'
  if r[0] in 'CRL':
   k=k.split('_')[1]
   if r[0]=='C' and t!='DNP':t=t.replace('u 10V',' µF 10 V X5R/X7R').replace('1u','1 µF X5R/X7R').replace('n',' nF X5R/X7R').replace('p',' pF C0G')
   if r[0]=='R':t=t.replace('k',' kΩ')
  parts[(t,k)][i].append(r)
 for row in list(csv.reader(open('Validation/accessories.csv')))[1:]:
  if row[1] in ('H1 H2 H3 H4','BT1 accessory','Case'):
   parts[(row[2],row[3])][i].extend(row[1].split() if row[1].startswith('H') else ['plate' if row[1].startswith('BT') else 'case'])
head=['Part','Package','U refs','V refs','5U','5V','Needed','Stock stated','After assembly']
rows=[head]
for (n,k),(a,b) in sorted(parts.items()):
 q,u=[5*len(t) if n!='DNP' else 0 for t in (a,b)]
 stock={'10 kΩ':65,'10 kΩ 1%':15,'5.1 kΩ 1%':30,'10 µF 10 V X5R/X7R':65,'100 nF X5R/X7R':50,'1 µF X5R/X7R':30,'470 nF X5R/X7R':10,'15 pF C0G':15}.get(n,'')
 if stock:assert stock>=q+u
 if n.startswith('10 kΩ'):assert k=='0805'
 rows.append([n,k,' '.join(a),' '.join(b),q,u,q+u,stock,stock-q-u if stock else ''])
for j,v in enumerate('UV'):
 per=[['Qty','Refs','Part','Package']]+[[r[4+j]//5,r[2+j],*r[:2]] for r in rows[1:] if r[2+j]]
 save('Rev'+v+'/Rev'+v+'-BOM.csv',per)
save('Keychain-5U-5V.csv',rows)
s='<meta charset=utf-8><title>Keychain • 5U + 5V</title><style>body{font:15px system-ui;max-width:1260px;margin:3em auto;color:#132f40}table{border-collapse:collapse;width:100%;margin:2em 0}td,th{text-align:left;padding:9px;border-bottom:1px solid #d1e3e9}th{background:#124554;color:white;position:sticky;top:0}tr:nth-child(odd){background:#f1f7f7}td:nth-child(8){font-weight:bold;color:#117060}</style>'
s+='<h1>Keychain • 5 × H2 and 5 × CH592F</h1><p>Prototype assembly list. Blank stock means quantity unconfirmed. U uses ESP32-H2FH4S. V uses CH592F. Imperial passive sizes. DNP means leave empty. J3 and test pads require no components. Use the 0805 1% parts at R1. The extra 0402 100 nF parts are unused.</p><a href="Keychain-5U-5V.csv" download>Download CSV</a><table>'
for i,r in enumerate(rows):
 tag='th' if i==0 else 'td'
 s+='<tr><'+tag+'>'+('✓' if i==0 else '<input type=checkbox>')+'</'+tag+'>'+''.join(f'<{tag}>{html.escape(str(x))}</{tag}>' for x in r)+'</tr>'
P('Keychain-5U-5V.html').write_text(s+'</table>')
