exec(open('return.py').read().split(" for n in ('ANT'")[0]+"""
 from shapely.geometry import LineString
 path=LineString([(103.525,87.75),(112.3,87.75),(117.3,92.75),(117.3,101.6),(119.25,103.55),(119.25,105.35)])
 for d in [.5,.64,.8]:
  print(v,d,[round(100*planes['F.Cu'].intersection(t).length/t.length,2) for t in [path.offset_curve(d),path.offset_curve(-d)]])
""")
