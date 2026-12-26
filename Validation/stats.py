import csv,glob
for f in sorted(glob.glob('[UV]-*.csv')):
 if any(x in f for x in ['copper','feed','chip']):continue
 d=list(csv.DictReader(open(f)))
 for n in sorted({r.get('effective_pull_ohm',r.get('net',r.get('load_A')))for r in d}):
  a=[r for r in d if r.get('effective_pull_ohm',r.get('net',r.get('load_A')))==n]
  if 'tr' in a[0]:
   print(f,n,'tr ns',round(max(float(i['tr'])for i in a)*1e9),'fast misses',sum(float(i['tr'])>3e-7 for i in a))
  else:print(f,n,round(min(float(i['vmin'])for i in a),4),round(max(float(i['vmax'])for i in a),4),round(max(float(i.get('delay',0))for i in a)*1e9,2))
